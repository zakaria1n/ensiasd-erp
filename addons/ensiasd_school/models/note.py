# -*- coding: utf-8 -*-
"""Notes des étudiants : saisie contrôlée, absence explicite, finales calculées.

Corrections de l'audit V2 appliquées ici :
- A-12 : un professeur ne peut plus modifier une note finale (RG-19, contrôlé
  côté serveur, pas seulement côté vue) ;
- A-13 : un professeur peut à nouveau créer des notes, mais uniquement pour ses
  modules (RG-05) et uniquement pour une évaluation passée et non annulée
  (RG-18) ;
- absence (RG-03) : une absence est signalée (« AB ») et ne vaut pas zéro — le
  module concerné n'a pas de note finale tant que la situation n'est pas
  régularisée (hypothèse du projet) ;
- RG-18 : la note est rattachée automatiquement à l'évaluation (contôle ou
  examen) correspondante du module et de la session ;
- le calcul des notes finales est réservé à l'administration.
"""
from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError

from .regles import erreur


class EnsiasdNote(models.Model):
    _name = "ensiasd.note"
    _description = "Note"
    _inherit = ["mail.thread"]
    _order = "etudiant_id, module_id, type"
    _rec_names_search = ["etudiant_id", "module_id"]

    etudiant_id = fields.Many2one("ensiasd.etudiant", "Étudiant", required=True, ondelete="cascade", index=True)
    module_id = fields.Many2one("ensiasd.module", "Module", required=True, ondelete="cascade", index=True)
    filiere_id = fields.Many2one(related="etudiant_id.filiere_id", store=True)
    annee_id = fields.Many2one(related="etudiant_id.annee_id", store=True)
    type = fields.Selection(
        [("controle", "Contrôle"), ("examen", "Examen"), ("finale", "Note finale")],
        "Type", required=True, default="controle", index=True,
    )
    valeur = fields.Float("Note", required=True, digits=(5, 2), default=0.0, tracking=True,
                          help="Note sur 20. En cas d'absence, cocher « Absence signalée » : "
                               "la valeur reste à 0 mais l'absence ne vaut pas zéro.")
    absent = fields.Boolean(
        "Absence signalée", tracking=True,
        help="L'étudiant n'a pas passé l'évaluation : aucune note finale n'est calculée "
             "pour ce module tant que la situation n'est pas régularisée.")
    session = fields.Selection(
        [("normale", "Normale"), ("rattrapage", "Rattrapage")],
        "Session", required=True, default="normale", index=True,
    )
    controle_id = fields.Many2one("ensiasd.controle", "Contrôle", ondelete="set null", copy=False,
                                  help="Rattaché automatiquement à l'évaluation du module (RG-18).")
    examen_id = fields.Many2one("ensiasd.examen", "Examen", ondelete="set null", copy=False,
                                help="Rattaché automatiquement à l'évaluation du module (RG-18).")
    professeur_id = fields.Many2one(
        "ensiasd.professeur", "Saisie par", ondelete="set null",
        compute="_compute_professeur", store=True, readonly=False,
    )
    appreciation = fields.Char("Appréciation", compute="_compute_appreciation")
    active = fields.Boolean(default=True)

    _check_valeur_0_20 = models.Constraint(
        "CHECK(valeur >= 0 AND valeur <= 20)",
        "RG-03 — Note comprise entre 0 et 20 : la note doit être comprise entre 0 et 20.")
    _check_note_uniq = models.Constraint(
        "UNIQUE(etudiant_id, module_id, type, session)",
        "RG-15 — Une seule note par étudiant et évaluation : une note existe déjà pour cet étudiant, "
        "ce module et cette session.")

    @api.depends("module_id")
    def _compute_professeur(self):
        for rec in self:
            rec.professeur_id = rec.module_id.responsable_id or rec.module_id.professeur_ids[:1]

    @api.depends("valeur", "absent")
    def _compute_appreciation(self):
        for rec in self:
            if rec.absent:
                rec.appreciation = "Absent (AB)"
            elif rec.valeur >= 16:
                rec.appreciation = "Très bien"
            elif rec.valeur >= 14:
                rec.appreciation = "Bien"
            elif rec.valeur >= 12:
                rec.appreciation = "Assez bien"
            elif rec.valeur >= 10:
                rec.appreciation = "Passable"
            else:
                rec.appreciation = "Insuffisant"

    # ------------------------------------------------------------ RG-04 / RG-18
    @api.constrains("etudiant_id", "module_id")
    def _check_etudiant_module_compatibles(self):
        """RG-04 : l'étudiant doit appartenir à la filière du module."""
        for rec in self:
            if rec.etudiant_id.filiere_id != rec.module_id.filiere_id:
                raise ValidationError(erreur(
                    "RG-04",
                    etudiant=rec.etudiant_id.display_name,
                    filiere_etu=rec.etudiant_id.filiere_id.code,
                    module=rec.module_id.display_name,
                    filiere_mod=rec.module_id.filiere_id.code,
                ))

    def _evaluation_liee(self):
        """Évaluation (contrôle ou examen) correspondant à module + session + type.

        Renvoie une évaluation planifiée et non annulée ; le rattachement de la
        note est donc automatique (RG-18).
        """
        self.ensure_one()
        if self.type not in ("controle", "examen"):
            return self.env["ensiasd.controle"]
        modele = "ensiasd.controle" if self.type == "controle" else "ensiasd.examen"
        return self.env[modele].search(
            [("module_id", "=", self.module_id.id), ("session", "=", self.session),
             ("state", "=", "planifie")],
            order="date_activite desc, id desc", limit=1,
        )

    def _verifier_evaluation(self):
        """RG-18 : évaluation passée, planifiée ; rattachement automatique du FK."""
        for rec in self:
            if rec.type not in ("controle", "examen"):
                continue
            evaluation = rec._evaluation_liee()
            if not evaluation or not evaluation._creneau_passee():
                raise ValidationError(erreur("RG-18"))
            if rec.type == "controle":
                rec.controle_id = evaluation.id
                if rec.examen_id:
                    rec.examen_id = False
            else:
                rec.examen_id = evaluation.id
                if rec.controle_id:
                    rec.controle_id = False

    # ------------------------------------------------------------ RG-05 / RG-19
    def _professeur_courant(self):
        return self.env["ensiasd.professeur"].sudo().search(
            [("user_id", "=", self.env.user.id)], limit=1)

    def _verifier_professeur_modules(self):
        """RG-05 : le professeur connecté ne touche qu'aux notes de ses modules."""
        prof = self._professeur_courant()
        if prof and not self.env.su:
            interdits = self.filtered(lambda n: n.module_id not in prof.module_ids)
            if interdits:
                raise UserError(erreur("RG-05"))

    def _verifier_finale_protegee(self):
        """RG-19 : seuls le moteur de calcul et l'administration écrivent une finale."""
        if self.env.su or self.env.context.get("calcul_finales"):
            return
        finales = self.filtered(lambda n: n.type == "finale")
        if finales:
            raise UserError(erreur("RG-19"))

    @api.model_create_multi
    def create(self, vals_list):
        # Validations PRÉ-insertion : un refus ne doit jamais laisser une ligne
        # insérée (correctif V2 — une exception post-insert attrapée par un
        # script laissait sinon une note fantôme dans la transaction).
        if not self.env.context.get("calcul_finales"):
            for vals in vals_list:
                self._verifier_vals_pre_creation(vals)
        records = super().create(vals_list)
        if self.env.context.get("calcul_finales"):
            return records  # moteur de calcul RG-19 : il est seul à écrire les finales
        finales = records.filtered(lambda n: n.type == "finale")
        if finales and not self.env.su:
            raise UserError(erreur("RG-19"))
        prof = self._professeur_courant()
        if prof:
            interdits = records.filtered(lambda n: n.module_id not in prof.module_ids)
            if interdits:
                raise UserError(erreur("RG-05"))
        return records

    def _verifier_vals_pre_creation(self, vals):
        """Contrôles RG réalisables avant insertion (create) : RG-19, RG-05, RG-18.

        RG-18 s'applique MÊME en sudo : c'est une règle d'intégrité (une note
        sans évaluation passée est une donnée fausse, y compris saisie par
        l'administration). RG-19 et RG-05 restent des contrôles de périmètre.
        """
        if self.env.context.get("calcul_finales"):
            return
        if vals.get("type") == "finale" and not self.env.su:
            raise UserError(erreur("RG-19"))
        module = self.env["ensiasd.module"].browse(vals.get("module_id") or False)
        prof = self._professeur_courant()
        if prof and module and module not in prof.module_ids:
            raise UserError(erreur("RG-05"))
        if vals.get("type") in ("controle", "examen"):
            fantome = self.new({
                "module_id": module.id, "type": vals.get("type"),
                "session": vals.get("session") or "normale"})
            evaluation = fantome._evaluation_liee()
            if not evaluation or not evaluation._creneau_passee():
                raise ValidationError(erreur("RG-18"))
            if vals.get("type") == "controle":
                vals["controle_id"] = evaluation.id
                vals["examen_id"] = False
            else:
                vals["examen_id"] = evaluation.id
                vals["controle_id"] = False

    def write(self, vals):
        res = super().write(vals)
        if self.env.context.get("calcul_finales"):
            return res
        self._verifier_finale_protegee()
        self._verifier_professeur_modules()
        if set(vals) & {"module_id", "type", "session"}:
            self._verifier_evaluation()
        return res

    # ------------------------------------------------------------ calcul des finales
    @api.model
    def _poids_controle(self):
        """Poids du contrôle dans la note finale (configurable, défaut 40 %)."""
        w = self.env["ir.config_parameter"].sudo().get_float(
            "ensiasd_school.final_weight_control", 0.4)
        if not (0.0 <= w <= 1.0):
            raise UserError(
                "Le poids du contrôle doit être entre 0 et 1 (paramètre "
                "ensiasd_school.final_weight_control = %s)." % w)
        return w

    @api.model
    def calculer_notes_finales(self, module_id=None):
        """Calcule et enregistre les notes finales : w × contrôle + (1 − w) × examen.

        Réservé à l'administration (RG-19). Un module avec une absence non
        régularisée (contrôle ou examen « AB ») reste sans note finale.
        """
        if not self.env.su and not self.env.user.has_group("ensiasd_school.group_ensiasd_admin"):
            raise UserError(
                "Le calcul des notes finales est réservé à l'administration (RG-19).")
        calcul = self.with_context(calcul_finales=True)
        domain = [("type", "=", "examen")]
        if module_id:
            domain.append(("module_id", "=", module_id))
        notes_examen = self.search(domain)
        created = updated = skipped = 0
        poids = self._poids_controle()
        for nex in notes_examen:
            if nex.absent:
                skipped += 1
                continue
            nctrl = self.search(
                [("etudiant_id", "=", nex.etudiant_id.id), ("module_id", "=", nex.module_id.id),
                 ("type", "=", "controle"), ("session", "=", nex.session)], limit=1)
            if not nctrl or nctrl.absent:
                skipped += 1
                continue
            finale = round(poids * nctrl.valeur + (1 - poids) * nex.valeur, 2)
            existante = self.search(
                [("etudiant_id", "=", nex.etudiant_id.id), ("module_id", "=", nex.module_id.id),
                 ("type", "=", "finale"), ("session", "=", nex.session)], limit=1)
            if existante:
                existante.with_context(calcul_finales=True).write({"valeur": finale})
                updated += 1
            else:
                calcul.create({
                    "etudiant_id": nex.etudiant_id.id,
                    "module_id": nex.module_id.id,
                    "type": "finale",
                    "session": nex.session,
                    "valeur": finale,
                })
                created += 1
        return {"created": created, "updated": updated, "skipped": skipped}
