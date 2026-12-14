# -*- coding: utf-8 -*-
from odoo import api, fields, models


class EnsiasdModule(models.Model):
    """Module (matière) enseigné dans une filière, sur une période du semestre."""

    _name = "ensiasd.module"
    _description = "Module scolaire"
    _order = "code"

    name = fields.Char("Intitulé du module", required=True)
    code = fields.Char("Code", required=True)
    filiere_id = fields.Many2one("ensiasd.filiere", "Filière", required=True, ondelete="restrict")
    coefficient = fields.Integer("Coefficient", default=1)
    volume_horaire = fields.Integer("Volume horaire (h)", default=24)
    date_debut_cours = fields.Date(
        "Début des cours",
        help="Premier jour de la période d'enseignement du module (utilisée par le planificateur).",
    )
    date_fin_cours = fields.Date(
        "Fin des cours",
        help="Dernier jour de la période d'enseignement du module (utilisée par le planificateur).",
    )
    professeur_ids = fields.Many2many(
        "ensiasd.professeur", "ensiasd_module_prof_rel", "module_id", "professeur_id",
        string="Professeurs affectés",
    )
    responsable_id = fields.Many2one(
        "ensiasd.professeur", "Professeur responsable",
        compute="_compute_responsable", store=True, readonly=False,
    )
    seance_ids = fields.One2many("ensiasd.seance", "module_id", "Séances")
    controle_ids = fields.One2many("ensiasd.controle", "module_id", "Contrôles")
    examen_ids = fields.One2many("ensiasd.examen", "module_id", "Examens")
    support_ids = fields.One2many("ensiasd.support", "module_id", "Supports pédagogiques")
    nb_etudiants = fields.Integer("Étudiants", compute="_compute_effectif")
    nb_notes_a_saisir = fields.Integer(
        "Évaluations avec notes manquantes", compute="_compute_effectif",
        help="Évaluations passées de ce module pour lesquelles il manque au moins une note.",
    )
    active = fields.Boolean(default=True)

    _check_code_uniq = models.Constraint("UNIQUE(code)", "Le code de module doit être unique.")
    _check_coef_pos = models.Constraint("CHECK(coefficient > 0)", "Le coefficient doit être strictement positif.")
    _check_periode_cours = models.Constraint(
        "CHECK (date_debut_cours IS NULL OR date_fin_cours IS NULL OR date_fin_cours >= date_debut_cours)",
        "La fin des cours doit être postérieure ou égale à leur début.",
    )

    def _compute_display_name(self):
        for rec in self:
            rec.display_name = ("%s — %s" % (rec.code, rec.name)) if rec.code else rec.name

    @api.depends("professeur_ids")
    def _compute_responsable(self):
        for rec in self:
            if not rec.responsable_id or rec.responsable_id not in rec.professeur_ids:
                rec.responsable_id = rec.professeur_ids[:1]

    def _compute_effectif(self):
        for rec in self:
            etudiants = rec.filiere_id.etudiant_ids.filtered("active")
            rec.nb_etudiants = len(etudiants)
            rec.nb_notes_a_saisir = rec._evaluations_avec_notes_manquantes(etudiants)

    def _evaluations_avec_notes_manquantes(self, etudiants=None):
        """Évaluations passées du module ayant au moins une note manquante."""
        self.ensure_one()
        etudiants = etudiants if etudiants is not None else self.filiere_id.etudiant_ids.filtered("active")
        aujourdhui = fields.Date.context_today(self)
        total = 0
        for eval_model in ("ensiasd.controle", "ensiasd.examen"):
            for evaluation in self.env[eval_model].search([
                ("module_id", "=", self.id), ("state", "=", "planifie"), ("date_activite", "<=", aujourdhui),
            ]):
                notes = self.env["ensiasd.note"].search_count([
                    ("module_id", "=", self.id), ("type", "=", evaluation._type_evaluation()),
                    ("session", "=", evaluation.session), ("etudiant_id", "in", etudiants.ids),
                ])
                if notes < len(etudiants):
                    total += 1
        return total

    def action_calculer_finales(self):
        """Recalcule les notes finales du module (administration, RG-19)."""
        self.ensure_one()
        res = self.env["ensiasd.note"].calculer_notes_finales(module_id=self.id)
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": "Notes finales recalculées",
                "message": "%s créée(s), %s mise(s) à jour, %s ignorée(s) "
                           "(absence non régularisée ou contrôle manquant)."
                           % (res["created"], res["updated"], res["skipped"]),
                "type": "success",
            },
        }
