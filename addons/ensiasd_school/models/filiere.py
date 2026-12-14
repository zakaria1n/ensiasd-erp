# -*- coding: utf-8 -*-
from odoo import _, api, fields, models


class EnsiasdFiliere(models.Model):
    """Filière de formation (ex. : Management et Gouvernance des Systèmes d'Information — 1re année du cycle ingénieur)."""

    _name = "ensiasd.filiere"
    _description = "Filière"
    _order = "code"

    name = fields.Char("Intitulé de la filière", required=True)
    code = fields.Char("Code", required=True)
    niveau = fields.Char("Niveau", required=True, default="1re année du cycle ingénieur")
    annee_id = fields.Many2one(
        "ensiasd.annee", "Année universitaire", required=True,
        default=lambda self: self.env["ensiasd.annee"]._courante(),
    )
    department_id = fields.Many2one(
        "hr.department", "Département (Employés)",
        help="Département Odoo correspondant, utilisé par l'annuaire des enseignants (module Employés).",
    )
    module_ids = fields.One2many("ensiasd.module", "filiere_id", "Modules de la filière")
    etudiant_ids = fields.One2many("ensiasd.etudiant", "filiere_id", "Étudiants inscrits")
    nb_etudiants = fields.Integer("Nombre d'étudiants", compute="_compute_indicateurs")
    nb_modules = fields.Integer("Nombre de modules", compute="_compute_indicateurs")
    nb_professeurs = fields.Integer("Nombre de professeurs", compute="_compute_indicateurs")
    moyenne_generale = fields.Float(
        "Moyenne générale", compute="_compute_indicateurs", digits=(5, 2),
        help="Moyenne des notes finales des étudiants de la filière, pondérée par les coefficients "
             "des modules (uniquement les modules dotés d'une note finale).",
    )
    taux_reussite = fields.Float(
        "Taux de réussite (%)", compute="_compute_indicateurs", digits=(5, 1),
        help="Part des notes finales supérieures ou égales à 10/20 (hypothèse du projet).",
    )
    active = fields.Boolean(default=True)

    _check_code_uniq = models.Constraint(
        "UNIQUE(code)", "Le code de filière doit être unique."
    )

    def _compute_display_name(self):
        for rec in self:
            rec.display_name = "%s — %s" % (rec.code, rec.name) if rec.code else rec.name

    @api.depends("etudiant_ids", "module_ids", "module_ids.professeur_ids",
                 "module_ids.coefficient")
    def _compute_indicateurs(self):
        Note = self.env["ensiasd.note"]
        for rec in self:
            etudiants = rec.etudiant_ids.filtered("active")
            rec.nb_etudiants = len(etudiants)
            rec.nb_modules = len(rec.module_ids)
            rec.nb_professeurs = len(rec.module_ids.mapped("professeur_ids"))
            notes = Note.search([
                ("type", "=", "finale"), ("etudiant_id", "in", etudiants.ids),
            ])
            poids = sum(n.module_id.coefficient for n in notes)
            rec.moyenne_generale = (
                sum(n.valeur * n.module_id.coefficient for n in notes) / poids if poids else 0.0)
            rec.taux_reussite = (
                100.0 * sum(1 for n in notes if n.valeur >= 10) / len(notes) if notes else 0.0)

    @api.model_create_multi
    def create(self, vals_list):
        filieres = super().create(vals_list)
        filieres._sync_departement()
        return filieres

    def write(self, vals):
        res = super().write(vals)
        if "name" in vals or "department_id" in vals:
            self._sync_departement()
        return res

    def _sync_departement(self):
        """Un département Odoo (module Employés) par filière : il structure l'annuaire
        des enseignants et l'organigramme de l'établissement."""
        Department = self.env["hr.department"]
        for rec in self:
            if rec.department_id:
                if rec.department_id.name != rec.name:
                    rec.department_id.name = rec.name
                continue
            dept = Department.search([("name", "=", rec.name)], limit=1)
            if not dept:
                dept = Department.create({"name": rec.name})
            rec.department_id = dept
