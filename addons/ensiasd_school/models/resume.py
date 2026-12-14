# -*- coding: utf-8 -*-
"""Résumé pédagogique d'un support de cours, généré par IA — file d'attente réelle.

Cycle de vie V2 (correction A-27 et exigence asynchrone de l'audit) :

    attente ──cron──▶ en cours ──▶ à vérifier ──prof.──▶ publié
                        │               │
                        ▼               ▼
                     erreur ──reprendre──▶ attente

- le bouton « Générer » met le résumé en file d'attente (état « attente ») et
  réveille immédiatement la tâche planifiée via ir.cron._trigger() ;
- aucune demande dupliquée : un seul résumé en attente ou en cours par support ;
- la vérification humaine est obligatoire avant publication et est attribuée à
  l'utilisateur connecté (correctif A-17 : plus jamais « OdooBot ») ;
- le résumé reste rattaché à son support (RG-13) et n'est visible des étudiants
  que publié, dans leur filière (RG-14).
"""
import logging

import odoo
from odoo import _, api, fields, models
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)

CRON_XMLID = "ensiasd_school.ir_cron_generer_resumes"


class EnsiasdResumeIa(models.Model):
    _name = "ensiasd.resume_ia"
    _description = "Résumé de cours généré par IA"
    _inherit = ["mail.thread"]
    _order = "date_soumission desc, id desc"

    name = fields.Char("Titre", compute="_compute_name", store=True)
    support_id = fields.Many2one(
        "ensiasd.support", "Support de cours", required=True, ondelete="cascade", index=True)
    module_id = fields.Many2one(related="support_id.module_id", store=True)
    resume = fields.Html(
        "Résumé", sanitize=True, help="Résumé pédagogique généré par le modèle d'IA.")
    etat = fields.Selection(
        [
            ("attente", "En attente"),
            ("en_cours", "En cours de génération"),
            ("a_verifier", "À vérifier"),
            ("publie", "Publié"),
            ("erreur", "Erreur"),
        ],
        "État", default="attente", required=True, tracking=True, index=True,
    )
    message_erreur = fields.Text("Message d'erreur", readonly=True)
    modele_utilise = fields.Char("Modèle IA", readonly=True)
    temps_generation = fields.Float("Temps de génération (s)", readonly=True)
    nb_caracteres_source = fields.Integer("Caractères du document source", readonly=True)
    nb_segments = fields.Integer("Segments traités", readonly=True)
    date_soumission = fields.Datetime("Demande de génération", readonly=True)
    date_generation = fields.Datetime("Génération terminée", readonly=True)
    date_publication = fields.Datetime("Date de publication", readonly=True)
    tentatives = fields.Integer("Tentatives", default=0, readonly=True)
    verifie_par = fields.Many2one(
        "res.users", "Vérifié par", readonly=True,
        help="Professeur ayant relu et validé le résumé avant publication.")
    verifie_le = fields.Datetime("Vérifié le", readonly=True)

    @api.depends("support_id")
    def _compute_name(self):
        for rec in self:
            rec.name = _("Résumé IA — %s") % (rec.support_id.name or "")

    # ------------------------------------------------------------ file d'attente
    def _declencher_cron(self):
        """Réveille immédiatement la tâche planifiée (pg_notify, thread cron dédié)."""
        cron = self.env.ref(CRON_XMLID, raise_if_not_found=False)
        if not cron:
            raise UserError(_(
                "La tâche planifiée de génération est introuvable : mettez le module à jour."))
        cron._trigger()

    def _mettre_en_attente(self):
        self.ensure_one()
        if not self.support_id.fichier:
            raise UserError(_("Le support de cours n'a pas de fichier attaché."))
        en_cours = self.env["ensiasd.resume_ia"].search_count([
            ("support_id", "=", self.support_id.id),
            ("etat", "in", ["attente", "en_cours"]),
            ("date_soumission", "!=", False),
            ("id", "!=", self.id),
        ])
        if en_cours:
            raise UserError(_(
                "Une génération est déjà en attente ou en cours pour ce support : "
                "attendez la fin (une seule demande à la fois)."))
        self.write({
            "etat": "attente",
            "message_erreur": False,
            "date_soumission": fields.Datetime.now(),
            "tentatives": self.tentatives + 1,
            "date_generation": False,
            "verifie_par": False,
            "verifie_le": False,
            "date_publication": False,
        })
        self._declencher_cron()
        # La file doit être visible du thread cron avant le réveil immédiat.
        # Interdit pendant les tests (curseur de test) : le savepoint du test
        # suffit alors, la génération y est déclenchée explicitement.
        if not odoo.tools.config["test_enable"] and not self.env.context.get("skip_bg_worker"):
            self.env.cr.commit()  # noqa: SLF001 — transfert explicite vers la file d'attente
            self._demarrer_worker_immediat()
        self.message_post(body=_("Génération mise en file d'attente (tentative n°%s).")
                          % self.tentatives)

    def _demarrer_worker_immediat(self):
        """Lance un thread léger pour traiter la file sans attendre le prochain cycle cron."""
        import threading

        pool = self.pool

        def _run():
            try:
                with pool.cursor() as cr:
                    env_bg = api.Environment(cr, odoo.SUPERUSER_ID, {})
                    env_bg["ensiasd.resume_ia"]._traiter_attente()
                    cr.commit()
            except Exception:  # noqa: BLE001
                _logger.exception("Erreur dans le worker IA immédiat")

        threading.Thread(target=_run, daemon=True, name="ensiasd-ai-worker").start()

    @api.model
    def _traiter_attente(self):
        """Méthode de la tâche planifiée : traite les résumés « en attente ».

        Chaque résumé est isolé par un savepoint : un échec n'interrompt pas le
        traitement des suivants et l'état « erreur » est enregistré.
        """
        # Verrou SQL non bloquant : empêche cron0 et le worker immédiat de traiter le même résumé
        self.env.flush_all()
        self.env.cr.execute(
            "SELECT id FROM ensiasd_resume_ia WHERE etat = 'attente' "
            "ORDER BY date_soumission NULLS LAST, id FOR UPDATE SKIP LOCKED"
        )
        ids = [row[0] for row in self.env.cr.fetchall()]
        attente = self.browse(ids)
        traites = 0
        for rec in attente:
            try:
                with self.env.cr.savepoint():
                    rec.write({"etat": "en_cours"})
                    rec._generer_maintenant()
                traites += 1
            except Exception as err:  # noqa: BLE001 — l'état doit refléter l'échec réel
                _logger.warning("Génération IA échouée pour %s : %s", rec.display_name, err)
                try:
                    with self.env.cr.savepoint():
                        rec.write({
                            "etat": "erreur",
                            "message_erreur": str(err)[:2000],
                            "date_generation": fields.Datetime.now(),
                        })
                        rec.message_post(body=_("Échec de génération : %s") % err)
                except Exception:  # noqa: BLE001
                    _logger.exception("Impossible d'enregistrer l'échec IA de %s", rec.display_name)
        if attente:
            _logger.info("Génération IA : %s/%s résumés traités.", traites, len(attente))
        return True

    def _generer_maintenant(self):
        """Appel réel du fournisseur IA (services.ai_provider) — à l'état « en cours »."""
        import time

        from ..services.ai_provider import get_provider, AiProviderError

        self.ensure_one()
        provider = get_provider(self.env)
        debut = time.monotonic()
        try:
            resultat = provider.generer_resume(
                titre=self.support_id.name,
                donnees_binaires=self.support_id.fichier,
                nom_fichier=self.support_id.fichier_nom,
            )
        except AiProviderError as err:
            raise AiProviderError(str(err)) from err
        temps = time.monotonic() - debut
        self.write({
            "resume": resultat["resume_html"],
            "etat": "a_verifier",
            "modele_utilise": resultat["modele"],
            "temps_generation": round(temps, 2),
            "nb_caracteres_source": resultat["nb_caracteres_source"],
            "nb_segments": resultat["nb_segments"],
            "date_generation": fields.Datetime.now(),
            "message_erreur": False,
        })
        self.message_post(body=_(
            "Résumé généré par %s en %.1f s (%s segments, %s caractères source).")
            % (resultat["modele"], temps, resultat["nb_segments"],
               resultat["nb_caracteres_source"]))

    # ------------------------------------------------------------ actions
    def action_generer(self):
        """Met le résumé en file d'attente (asynchrone) puis réveille le cron."""
        for rec in self:
            if rec.etat == "publie":
                raise UserError(_(
                    "Un résumé publié ne peut pas être régénéré : dépubliez-le d'abord."))
            deja_demande = rec.date_soumission and rec.etat in ("attente", "en_cours")
            if deja_demande:
                raise UserError(_(
                    "Une génération est déjà en file d'attente ou en cours pour ce résumé : "
                    "attendez la fin (une seule demande à la fois)."))
            rec._mettre_en_attente()
        return True

    def action_reprendre(self):
        """Après une erreur (ou pour régénérer) : repasse en file d'attente."""
        for rec in self:
            if rec.etat not in ("erreur", "a_verifier"):
                raise UserError(_(
                    "Seuls les résumés « Erreur » ou « À vérifier » peuvent être relancés."))
            rec._mettre_en_attente()
        return True

    def action_verifier(self):
        """Le professeur connecté confirme sa relecture du résumé (contrôle humain).

        Correctif A-17 : la vérification est toujours attribuée à l'utilisateur
        connecté, jamais à OdooBot, et un utilisateur interne non professeur ne
        peut pas valider.
        """
        prof = self.env["ensiasd.professeur"].sudo().search(
            [("user_id", "=", self.env.user.id)], limit=1)
        if not prof and not self.env.user.has_group("ensiasd_school.group_ensiasd_admin"):
            raise UserError(_("Seul un professeur peut valider la relecture d'un résumé."))
        for rec in self:
            if rec.etat != "a_verifier":
                raise UserError(_("Seul un résumé « À vérifier » peut être marqué vérifié."))
            rec.write({"verifie_par": self.env.user.id, "verifie_le": fields.Datetime.now()})
        return True

    def action_publier(self):
        for rec in self:
            if rec.etat != "a_verifier" or not rec.verifie_par:
                raise UserError(_(
                    "Le résumé doit être généré puis relu par un professeur avant publication."))
            rec.write({"etat": "publie", "date_publication": fields.Datetime.now()})
        return True

    def action_depublier(self):
        self.filtered(lambda r: r.etat == "publie").write({"etat": "a_verifier"})
