# -*- coding: utf-8 -*-
"""Évaluations (contrôles et examens) : cycle de vie et intégration standard.

Mixin commun :
- état « planifié / annulé » ; l'annulation supprime l'événement Calendrier et
  les surveillances associées (correction A-14/lifecycle de l'audit V2) ;
- un seul moteur de conflits partagé avec les séances (RG-09/10/16/17/20),
  appliqué à la création ET à la modification ;
- session « normale / rattrapage » : le lien note ↔ évaluation (RG-18) s'appuie
  sur ce champ pour rattacher automatiquement chaque note à son évaluation.
"""
from odoo import api, fields, models
from odoo.exceptions import ValidationError

from .ensiasd_activite import EnsiasdActiviteMixin
from .ensiasd_rules import erreur


class EnsiasdEvaluationMixin(EnsiasdActiviteMixin):
    _name = "ensiasd.evaluation.mixin"
    _description = "Mixin évaluation (hérite du créneau daté)"
    _inherit = ["ensiasd.activite.mixin", "mail.thread"]

    date_activite = fields.Date("Date de l'évaluation", required=True, index=True)
    salle = fields.Char("Salle", required=True, index=True, default="Amphi A")
    state = fields.Selection(
        [("planifie", "Planifié"), ("annule", "Annulé")],
        "État", required=True, default="planifie", tracking=True, index=True,
    )
    session = fields.Selection(
        [("normale", "Normale"), ("rattrapage", "Rattrapage")],
        "Session", required=True, default="normale", tracking=True, index=True,
    )
    duree_heures = fields.Float("Durée (h)", required=True, default=1.5)
    # default=None + required=False neutralisent les attributs hérités du mixin :
    # la fin est calculée (duree_heures), pas saisie.
    heure_fin = fields.Float(
        "Heure de fin", compute="_compute_heure_fin", store=True, readonly=False,
        default=None, required=False)
    event_id = fields.Many2one(
        "calendar.event", "Événement d'agenda", readonly=True, copy=False,
        help="Événement du module Calendrier partagé par le professeur responsable et les surveillants.",
    )

    @api.depends("heure_debut", "duree_heures")
    def _compute_heure_fin(self):
        for rec in self:
            rec.heure_fin = (rec.heure_debut or 0.0) + (rec.duree_heures or 0.0)

    @api.constrains("duree_heures")
    def _check_duree(self):
        for rec in self:
            if (rec.duree_heures or 0.0) <= 0:
                raise ValidationError(erreur("RG-11"))

    # ------------------------------------------------------------ cycle de vie
    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        records._sync_surveillances()
        records._sync_calendar_event()
        return records

    def write(self, vals):
        res = super().write(vals)
        if set(vals) - {"event_id", "filiere_id"}:
            self._sync_surveillances()
            self._sync_calendar_event()
        return res

    def action_annuler(self):
        """Annule l'évaluation : le créneau est libéré et l'agenda nettoyé."""
        for rec in self:
            if rec.state != "annule":
                rec.state = "annule"

    def action_replanifier(self):
        """Réintègre une évaluation annulée dans le planning (contrôles relancés)."""
        for rec in self:
            if rec.state != "planifie":
                rec.state = "planifie"

    def unlink(self):
        events = self.mapped("event_id")
        res = super().unlink()
        events.unlink()
        return res

    # ------------------------------------------------------------ intégration
    def _sync_surveillances(self):
        """Reflète surveillant_ids dans l'entité dédiée ensiasd.surveillance ;
        une évaluation annulée n'a plus de surveillance."""
        Surveillance = self.env["ensiasd.surveillance"]
        for rec in self:
            eval_type = "controle" if rec._name == "ensiasd.controle" else "examen"
            champ = "%s_id" % eval_type
            existantes = Surveillance.search([(champ, "=", rec.id)])
            attendus = rec.surveillant_ids.ids if rec.state == "planifie" else []
            existants = set(existantes.mapped("professeur_id").ids)
            existantes.filtered(lambda s: s.professeur_id.id not in attendus).unlink()
            for prof_id in attendus:
                if prof_id not in existants:
                    Surveillance.create({champ: rec.id, "professeur_id": prof_id})

    def _sync_calendar_event(self):
        """Synchronise l'événement Calendrier ; suppression propre à l'annulation."""
        for rec in self:
            if rec.state == "annule":
                if rec.event_id:
                    rec.event_id.unlink()
                    rec.event_id = False
                continue
            if not rec.date_activite:
                continue
            type_lib = "Contrôle" if rec._name == "ensiasd.controle" else "Examen"
            partners = (rec.professeur_id | rec.surveillant_ids).mapped("partner_id")
            vals = {
                "name": "%s %s — %s (%s)" % (type_lib, rec.module_id.code or "",
                                             rec.filiere_id.code or "", rec.session),
                "start": rec.calendrier_start,
                "stop": rec.calendrier_stop,
                "location": rec.salle,
                "partner_ids": [(6, 0, partners.ids)],
                "privacy": "confidential",
            }
            if rec.event_id:
                rec.event_id.write(vals)
            else:
                rec.event_id = self.env["calendar.event"].create(vals)


class EnsiasdControle(models.Model):
    """Contrôle continu, par filière et par module."""

    _name = "ensiasd.controle"
    _description = "Contrôle"
    _inherit = ["ensiasd.evaluation.mixin"]
    _order = "date_activite desc, heure_debut"

    note_ids = fields.One2many("ensiasd.note", "controle_id", "Notes")
    surveillant_ids = fields.Many2many(
        "ensiasd.professeur", "ensiasd_controle_surveillant_rel",
        "controle_id", "professeur_id", "Surveillants",
    )

    def _type_evaluation(self):
        return "controle"


class EnsiasdExamen(models.Model):
    """Examen final, par filière et par module."""

    _name = "ensiasd.examen"
    _description = "Examen"
    _inherit = ["ensiasd.evaluation.mixin"]
    _order = "date_activite desc, heure_debut"

    note_ids = fields.One2many("ensiasd.note", "examen_id", "Notes")
    surveillant_ids = fields.Many2many(
        "ensiasd.professeur", "ensiasd_examen_surveillant_rel",
        "examen_id", "professeur_id", "Surveillants",
    )

    def _type_evaluation(self):
        return "examen"
