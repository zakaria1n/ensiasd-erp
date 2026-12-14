# -*- coding: utf-8 -*-
from odoo import api, fields, models


class EnsiasdProfesseur(models.Model):
    """Professeur : une identité (contact), une fiche employé (module Employés), un compte."""

    _name = "ensiasd.professeur"
    _description = "Professeur"
    _inherit = ["ensiasd.person.mixin", "mail.thread", "mail.activity.mixin"]
    _order = "matricule"

    matricule = fields.Char("Identifiant", required=True, tracking=True, index=True)
    grade = fields.Selection(
        [("pes", "PES"), ("ph", "PH"), ("pa", "PA"), ("vacataire", "Vacataire")],
        "Grade", default="vacataire",
    )
    module_ids = fields.Many2many(
        "ensiasd.module", "ensiasd_module_prof_rel", "professeur_id", "module_id",
        string="Modules enseignés", tracking=True)
    employee_id = fields.Many2one("hr.employee", "Fiche employé", ondelete="set null", copy=False)
    seance_ids = fields.One2many("ensiasd.seance", "professeur_id", "Séances assurées")
    support_ids = fields.One2many("ensiasd.support", "professeur_id", "Supports déposés")
    active = fields.Boolean(default=True, tracking=True)

    _check_matricule_uniq = models.Constraint(
        "UNIQUE(matricule)", "RG-02 — Identifiant professeur unique : cet identifiant existe déjà.")

    def _compute_display_name(self):
        for rec in self:
            rec.display_name = "%s — %s" % (rec.matricule, rec._nom_complet()) if rec.matricule else rec._nom_complet()

    def _vals_partenaire_specifiques(self):
        categorie = self.env.ref("ensiasd_school.partner_category_professeur", raise_if_not_found=False)
        return {"category_id": [(6, 0, categorie.ids)]} if categorie else {}

    @api.model_create_multi
    def create(self, vals_list):
        professeurs = super().create(vals_list)
        professeurs._creer_employes_manquants()
        return professeurs

    def write(self, vals):
        res = super().write(vals)
        if set(vals) & {"nom", "prenom", "grade", "module_ids"}:
            self._sync_vers_employe()
        return res

    @api.model
    def _get_professeur_courant(self):
        """Identification fiable du professeur connecté (lecture sudo : l'accès
        aux autres fiches ne doit pas conditionner les contrôles serveur)."""
        return self.sudo().search([("user_id", "=", self.env.user.id)], limit=1)

    def _libelle_grade(self):
        self.ensure_one()
        return dict(self._fields["grade"].selection).get(self.grade, "") if self.grade else ""

    def _departement(self):
        """Département Odoo = celui de la filière du premier module enseigné."""
        self.ensure_one()
        module = self.module_ids.sorted("code")[:1]
        return module.filiere_id.department_id if module else self.env["hr.department"].browse()

    def _vals_employe(self):
        self.ensure_one()
        return {
            "name": self._nom_complet(),
            "work_contact_id": self.partner_id.id,
            "job_title": self._libelle_grade() or "Enseignant",
            "department_id": self._departement().id,
        }

    def _creer_employes_manquants(self):
        Employee = self.env["hr.employee"]
        for rec in self:
            if not rec.employee_id:
                rec.employee_id = Employee.create(rec._vals_employe())

    def _sync_vers_employe(self):
        """La fiche employé porte la même identité et les mêmes coordonnées que la fiche professeur."""
        for rec in self:
            if not rec.employee_id:
                rec._creer_employes_manquants()
            else:
                rec.employee_id.write(rec._vals_employe())

    def action_creer_compte(self):
        self._creer_compte("ensiasd_school.group_ensiasd_professeur", "ENSIASD_DEMO_PASSWORD_PROF")
        # Le compte est l'utilisateur de la fiche employé (un seul contact pour la personne)
        for rec in self:
            if rec.user_id and rec.employee_id and rec.employee_id.user_id != rec.user_id:
                rec.employee_id.user_id = rec.user_id
        return True
