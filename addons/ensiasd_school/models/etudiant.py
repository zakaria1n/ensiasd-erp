# -*- coding: utf-8 -*-
from odoo import api, fields, models
from odoo.exceptions import ValidationError


class EnsiasdEtudiant(models.Model):
    """Étudiant inscrit dans une filière (portail étudiant : compte utilisateur externe)."""

    _name = "ensiasd.etudiant"
    _description = "Étudiant"
    _inherit = ["ensiasd.person.mixin", "mail.thread", "mail.activity.mixin"]
    _order = "matricule"

    matricule = fields.Char("Matricule", required=True, tracking=True, index=True)
    date_naissance = fields.Date("Date de naissance")
    ville = fields.Char("Ville")
    filiere_id = fields.Many2one(
        "ensiasd.filiere", "Filière", required=True, ondelete="restrict", tracking=True)
    groupe = fields.Char("Groupe")
    annee_id = fields.Many2one(
        "ensiasd.annee", "Année universitaire", required=True,
        default=lambda self: self.env["ensiasd.annee"]._courante())
    note_ids = fields.One2many("ensiasd.note", "etudiant_id", "Notes")
    active = fields.Boolean(default=True, tracking=True)
    moyenne_generale = fields.Float(
        "Moyenne générale", compute="_compute_resultats", digits=(5, 2),
        help="Moyenne des notes finales pondérée par les coefficients des modules (modules dotés d'une note finale).")
    nb_modules_valides = fields.Integer("Modules validés", compute="_compute_resultats")
    nb_modules_attente = fields.Integer("Modules en attente", compute="_compute_resultats")

    _check_matricule_uniq = models.Constraint(
        "UNIQUE(matricule)", "RG-01 — Matricule étudiant unique : ce matricule existe déjà.")

    @api.constrains("date_naissance")
    def _check_date_naissance(self):
        for rec in self:
            if rec.date_naissance and rec.date_naissance >= fields.Date.context_today(rec):
                raise ValidationError("La date de naissance doit être dans le passé.")

    def _compute_display_name(self):
        for rec in self:
            rec.display_name = "%s — %s" % (rec.matricule, rec._nom_complet()) if rec.matricule else rec._nom_complet()

    def _vals_partenaire_specifiques(self):
        categorie = self.env.ref("ensiasd_school.partner_category_etudiant", raise_if_not_found=False)
        return {"category_id": [(6, 0, categorie.ids)]} if categorie else {}

    @api.model
    def _get_etudiant_courant(self):
        """Identification fiable de l'étudiant connecté (lecture sudo : les
        restrictions de lecture inter-étudiants ne doivent pas empêcher un
        étudiant de retrouver sa propre fiche)."""
        return self.sudo().search([("user_id", "=", self.env.user.id)], limit=1)

    def action_creer_compte(self):
        self._creer_compte("ensiasd_school.group_ensiasd_etudiant", "ENSIASD_DEMO_PASSWORD_ETU")
        return True

    # ------------------------------------------------------------ résultats
    def _lignes_resultats(self):
        """Résultats de l'étudiant par module de sa filière (session normale)."""
        self.ensure_one()
        Note = self.env["ensiasd.note"]
        notes = Note.search([("etudiant_id", "=", self.id), ("session", "=", "normale")])
        lignes = []
        for module in self.filiere_id.module_ids.filtered("active"):
            notes_module = notes.filtered(lambda n: n.module_id == module)
            controle = notes_module.filtered(lambda n: n.type == "controle")[:1]
            examen = notes_module.filtered(lambda n: n.type == "examen")[:1]
            finale = notes_module.filtered(lambda n: n.type == "finale")[:1]
            lignes.append({
                "module": module,
                "controle": controle,
                "examen": examen,
                "finale": finale,
                "en_attente": not finale,
            })
        return lignes

    @api.depends("note_ids.valeur", "note_ids.type", "note_ids.absent", "filiere_id.module_ids.coefficient")
    def _compute_resultats(self):
        for rec in self:
            finales = rec.note_ids.filtered(lambda n: n.type == "finale" and n.session == "normale")
            poids = sum(n.module_id.coefficient for n in finales)
            rec.moyenne_generale = sum(n.valeur * n.module_id.coefficient for n in finales) / poids if poids else 0.0
            rec.nb_modules_valides = len(finales.filtered(lambda n: n.valeur >= 10))
            rec.nb_modules_attente = len(rec.filiere_id.module_ids) - len(finales)
