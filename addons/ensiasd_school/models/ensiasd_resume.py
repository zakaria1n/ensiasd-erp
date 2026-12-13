# -*- coding: utf-8 -*-
from odoo import _, api, fields, models
from odoo.exceptions import UserError


class EnsiasdResumeIa(models.Model):
    """Résumé pédagogique d'un support de cours, généré par un modèle d'IA.

    Workflow : brouillon → en_generation → a_verifier → publie (ou erreur).
    Le professeur dépose le support, déclenche la génération, vérifie puis publie.
    """

    _name = "ensiasd.resume_ia"
    _description = "Résumé de cours généré par IA"
    _inherit = ["mail.thread"]
    _order = "date_generation desc"

    name = fields.Char("Titre", compute="_compute_name", store=True)
    support_id = fields.Many2one(
        "ensiasd.support", "Support de cours", required=True, ondelete="cascade", index=True
    )
    module_id = fields.Many2one(related="support_id.module_id", store=True)
    resume = fields.Html(
        "Résumé", sanitize=True, help="Résumé pédagogique généré par le modèle d'IA."
    )
    etat = fields.Selection(
        [
            ("brouillon", "Brouillon"),
            ("en_generation", "En génération"),
            ("a_verifier", "À vérifier"),
            ("publie", "Publié"),
            ("erreur", "Erreur"),
        ],
        "État", default="brouillon", required=True, tracking=True,
    )
    message_erreur = fields.Text("Message d'erreur", readonly=True)
    modele_utilise = fields.Char("Modèle IA", readonly=True)
    temps_generation = fields.Float("Temps de génération (s)", readonly=True)
    nb_caracteres_source = fields.Integer("Caractères du document source", readonly=True)
    nb_segments = fields.Integer("Segments traités", readonly=True)
    date_generation = fields.Datetime("Date de génération", readonly=True)
    date_publication = fields.Datetime("Date de publication", readonly=True)
    verifie_par = fields.Many2one(
        "res.users", "Vérifié par", readonly=True,
        help="Professeur ayant vérifié le résumé avant publication.",
    )

    @api.depends("support_id")
    def _compute_name(self):
        for rec in self:
            rec.name = _("Résumé IA — %s") % (rec.support_id.name or "")

    def _get_professeur_courant(self):
        return self.env["ensiasd.professeur"].sudo().search(
            [("user_id", "=", self.env.user.id)], limit=1
        )

    def action_generer(self):
        """Déclenche la génération réelle du résumé via le fournisseur IA configuré."""
        for rec in self:
            if rec.etat in ("publie",):
                raise UserError(_("Un résumé publié ne peut pas être régénéré. Dépubliez-le d'abord."))
            if not rec.support_id.fichier:
                raise UserError(_("Le support de cours n'a pas de fichier attaché."))
            rec.write({"etat": "en_generation", "message_erreur": False})
            rec._lancer_generation()

    def _lancer_generation(self):
        """Appel réel du fournisseur IA (services.ai_provider)."""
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
            temps = time.monotonic() - debut
            self.write(
                {
                    "resume": resultat["resume_html"],
                    "etat": "a_verifier",
                    "modele_utilise": resultat["modele"],
                    "temps_generation": round(temps, 2),
                    "nb_caracteres_source": resultat["nb_caracteres_source"],
                    "nb_segments": resultat["nb_segments"],
                    "date_generation": fields.Datetime.now(),
                    "message_erreur": False,
                }
            )
            self.message_post(
                body=_("Résumé généré par %s en %.1f s (%s segments).")
                % (resultat["modele"], temps, resultat["nb_segments"])
            )
        except AiProviderError as err:
            self.write(
                {
                    "etat": "erreur",
                    "message_erreur": str(err),
                    "date_generation": fields.Datetime.now(),
                }
            )
            self.message_post(body=_("Échec de génération : %s") % err)
        except Exception as err:  # noqa: BLE001 — l'état doit refléter l'échec réel
            self.write(
                {
                    "etat": "erreur",
                    "message_erreur": _("Erreur inattendue : %s") % err,
                    "date_generation": fields.Datetime.now(),
                }
            )
            self.message_post(body=_("Échec de génération : %s") % err)

    def action_verifier(self):
        """Le professeur confirme la lecture du résumé (contrôle humain)."""
        for rec in self:
            if rec.etat != "a_verifier":
                raise UserError(_("Seul un résumé 'À vérifier' peut être marqué vérifié."))
            prof = rec._get_professeur_courant()
            rec.write(
                {
                    "verifie_par": self.env.user.id,
                }
            )
        return True

    def action_publier(self):
        for rec in self:
            if rec.etat not in ("a_verifier",):
                raise UserError(
                    _("Le résumé doit être généré et vérifié avant publication (état actuel : %s).")
                    % rec.etat
                )
            rec.write(
                {
                    "etat": "publie",
                    "date_publication": fields.Datetime.now(),
                }
            )

    def action_depublier(self):
        self.write({"etat": "a_verifier"})

    def action_reprendre(self):
        """Après une erreur : repasse en brouillon pour retenter."""
        self.filtered(lambda r: r.etat == "erreur").write({"etat": "brouillon", "message_erreur": False})
