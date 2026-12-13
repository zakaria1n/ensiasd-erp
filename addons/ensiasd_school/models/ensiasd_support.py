# -*- coding: utf-8 -*-
from odoo import _, api, fields, models
from odoo.exceptions import ValidationError

MAX_FILE_MB = 10
TYPES_FICHIER = [".pdf"]


class EnsiasdSupport(models.Model):
    """Support pédagogique déposé par un professeur, rattaché à un module."""

    _name = "ensiasd.support"
    _description = "Support pédagogique"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "date_depot desc"

    name = fields.Char("Titre", required=True, tracking=True)
    module_id = fields.Many2one(
        "ensiasd.module", "Module", required=True, ondelete="cascade", tracking=True
    )
    professeur_id = fields.Many2one(
        "ensiasd.professeur", "Professeur", ondelete="restrict",
        compute="_compute_prof", store=True, readonly=False, tracking=True,
    )
    fichier = fields.Binary("Fichier du support", attachment=True, required=True)
    fichier_nom = fields.Char("Nom du fichier", required=True)
    taille_fichier = fields.Integer("Taille (octets)", compute="_compute_taille")
    etat = fields.Selection(
        [
            ("brouillon", "Brouillon"),
            ("publie", "Publié"),
        ],
        "État", default="brouillon", required=True, tracking=True,
    )
    date_depot = fields.Datetime("Date de dépôt", default=fields.Datetime.now)
    date_publication = fields.Datetime("Date de publication")
    resume_ids = fields.One2many("ensiasd.resume_ia", "support_id", "Résumés IA")
    nb_resumes = fields.Integer(compute="_compute_resumes")

    @api.depends("module_id")
    def _compute_prof(self):
        for rec in self:
            if not rec.professeur_id:
                rec.professeur_id = (
                    rec.module_id.responsable_id or rec.module_id.professeur_ids[:1]
                )

    @api.depends("fichier")
    def _compute_taille(self):
        for rec in self:
            rec.taille_fichier = len(bytes(rec.with_context().fichier or b""))

    @api.depends("resume_ids")
    def _compute_resumes(self):
        for rec in self:
            rec.nb_resumes = len(rec.resume_ids)

    @api.constrains("fichier_nom", "fichier")
    def _check_fichier(self):
        for rec in self:
            ext = (rec.fichier_nom or "").lower()
            if ext and not ext.endswith(tuple(TYPES_FICHIER)):
                raise ValidationError(
                    _("Format non supporté : seuls les fichiers PDF textuels sont acceptés.")
                )
            taille = len(bytes(rec.with_context().fichier or b""))
            if taille > MAX_FILE_MB * 1024 * 1024:
                raise ValidationError(
                    _("Fichier trop volumineux : la limite est de %s Mo.") % MAX_FILE_MB
                )

    def action_publier(self):
        for rec in self:
            rec.write(
                {
                    "etat": "publie",
                    "date_publication": fields.Datetime.now(),
                }
            )

    def action_depublier(self):
        self.write({"etat": "brouillon"})
