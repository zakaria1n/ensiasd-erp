# -*- coding: utf-8 -*-
"""Supports pédagogiques : dépôt limité aux modules de son professeur (RG-12).

Le contrôle RG-12 est appliqué côté serveur à la création comme à la
modification : la visibilité côté étudiant (RG-14 : supports publiés de sa
filière) relève des domaines de sécurité définis dans security/.
"""
from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError

from .ensiasd_rules import erreur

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
                    "Format non supporté : seuls les fichiers PDF textuels sont acceptés."
                )
            taille = len(bytes(rec.with_context().fichier or b""))
            if taille > MAX_FILE_MB * 1024 * 1024:
                raise ValidationError(
                    "Fichier trop volumineux : la limite est de %s Mo." % MAX_FILE_MB
                )

    # ------------------------------------------------------------ RG-12
    def _professeur_courant(self):
        return self.env["ensiasd.professeur"].sudo().search(
            [("user_id", "=", self.env.user.id)], limit=1)

    def _verifier_professeur_module(self):
        prof = self._professeur_courant()
        if prof and not self.env.su:
            interdits = self.filtered(lambda s: s.module_id not in prof.module_ids)
            if interdits:
                raise UserError(erreur("RG-12"))

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        records._verifier_professeur_module()
        return records

    def write(self, vals):
        res = super().write(vals)
        self._verifier_professeur_module()
        return res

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

    def action_generer_resume_ia(self):
        """Demande (ou re-demande) la génération IA du dernier résumé du support.

        La génération est asynchrone : le résumé passe en file d'attente et la
        tâche planifiée le traite (correction A-27). Toute demande en cours est
        refusée par le modèle (pas de génération dupliquée).
        """
        for rec in self:
            resume = (rec.resume_ids.filtered(lambda r: r.etat in ("attente", "en_cours"))[:1]
                      or rec.resume_ids[:1]
                      or self.env["ensiasd.resume_ia"].create({"support_id": rec.id}))
            resume.action_generer()
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": "Génération IA",
                "message": "Le résumé est en file d'attente : il apparaîtra dans « Résumés IA » "
                           "dès que le moteur d'IA aura terminé.",
                "type": "info",
            },
        }
