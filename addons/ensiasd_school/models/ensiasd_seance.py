# -*- coding: utf-8 -*-
from datetime import datetime, timedelta

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError

JOURS = [
    ("lundi", "Lundi"),
    ("mardi", "Mardi"),
    ("mercredi", "Mercredi"),
    ("jeudi", "Jeudi"),
    ("vendredi", "Vendredi"),
    ("samedi", "Samedi"),
]

TYPES = [("cours", "Cours"), ("td", "TD"), ("tp", "TP")]


def heure_float(dt):
    return dt.hour + dt.minute / 60.0


class EnsiasdSeance(models.Model):
    """Séance d'enseignement (ligne d'emploi du temps hebdomadaire)."""

    _name = "ensiasd.seance"
    _description = "Séance d'enseignement"
    _order = "jour, heure_debut"

    name = fields.Char("Libellé", compute="_compute_name", store=True)
    jour = fields.Selection(JOURS, "Jour", required=True, default="lundi")
    heure_debut = fields.Float("Heure de début", required=True, default=8.5)
    heure_fin = fields.Float("Heure de fin", required=True, default=10.5)
    module_id = fields.Many2one("ensiasd.module", "Module", required=True, ondelete="cascade")
    filiere_id = fields.Many2one(
        "ensiasd.filiere", "Filière", ondelete="cascade",
        compute="_compute_filiere", store=True, readonly=False,
    )
    professeur_id = fields.Many2one(
        "ensiasd.professeur", "Professeur", ondelete="restrict",
        compute="_compute_prof", store=True, readonly=False,
    )
    salle = fields.Char("Salle", required=True)
    type_seance = fields.Selection(TYPES, "Type", required=True, default="cours")
    annee_id = fields.Many2one(
        "ensiasd.annee",
        "Année universitaire",
        required=True,
        default=lambda self: self.env["ensiasd.annee"].search([("est_courante", "=", True)], limit=1),
    )
    active = fields.Boolean(default=True)
    calendrier_start = fields.Datetime(compute="_compute_calendrier", store=True)
    calendrier_stop = fields.Datetime(compute="_compute_calendrier", store=True)

    @api.depends("jour", "heure_debut", "module_id", "salle")
    def _compute_name(self):
        heures = {v: k for k, v in {
            "lundi": "Lundi", "mardi": "Mardi", "mercredi": "Mercredi",
            "jeudi": "Jeudi", "vendredi": "Vendredi", "samedi": "Samedi",
        }.items()}
        for rec in self:
            h = f"{int(rec.heure_debut)}h{int(round((rec.heure_debut % 1) * 60)):02d}"
            rec.name = "%s · %s · %s (%s)" % (
                rec.module_id.code or "", heures.get(rec.jour, rec.jour), h, rec.salle or "",
            )

    @api.depends("module_id")
    def _compute_filiere(self):
        for rec in self:
            rec.filiere_id = rec.module_id.filiere_id

    @api.depends("module_id")
    def _compute_prof(self):
        for rec in self:
            rec.professeur_id = rec.module_id.responsable_id or rec.module_id.professeur_ids[:1]

    @api.depends("jour", "heure_debut", "heure_fin")
    def _compute_calendrier(self):
        """Ancre les séances sur une semaine de démonstration pour la vue calendrier."""
        base = datetime(2026, 3, 9)  # lundi
        offset = {j: i for i, (j, _l) in enumerate(JOURS)}
        for rec in self:
            jour_dt = base + timedelta(days=offset.get(rec.jour, 0))
            start = jour_dt.replace(hour=int(rec.heure_debut), minute=round((rec.heure_debut % 1) * 60))
            stop = jour_dt.replace(hour=int(rec.heure_fin), minute=round((rec.heure_fin % 1) * 60))
            rec.calendrier_start = start
            rec.calendrier_stop = stop

    @api.constrains("heure_debut", "heure_fin")
    def _check_horaires(self):
        for rec in self:
            if rec.heure_fin <= rec.heure_debut:
                raise ValidationError(
                    _("RG-11 : l'heure de fin (%s) doit être postérieure à l'heure de début (%s).")
                    % (rec.heure_fin, rec.heure_debut)
                )
            if not (6.0 <= rec.heure_debut < 22.0 and 6.0 < rec.heure_fin <= 22.0):
                raise ValidationError(_("Les séances doivent se dérouler entre 06h00 et 22h00."))

    @api.constrains("jour", "heure_debut", "heure_fin", "professeur_id", "salle", "filiere_id")
    def _check_conflits(self):
        """RG-09 : pas de chevauchement pour un même professeur, une même salle
        ou une même filière le même jour (conflits 'injustifiés')."""
        for rec in self:
            domain = [
                ("id", "!=", rec.id),
                ("jour", "=", rec.jour),
                ("active", "=", True),
                ("annee_id", "=", rec.annee_id.id),
            ]
            others = self.env["ensiasd.seance"].search(domain)
            for other in others:
                chevauche = other.heure_debut < rec.heure_fin and rec.heure_debut < other.heure_fin
                if not chevauche:
                    continue
                if other.professeur_id == rec.professeur_id:
                    raise ValidationError(
                        _("RG-09 : conflit d'emploi du temps — le professeur %s a déjà une séance "
                          "%s de %sh à %sh le %s.")
                        % (rec.professeur_id.display_name, other.module_id.code,
                           other.heure_debut, other.heure_fin, rec.jour)
                    )
                if other.salle == rec.salle:
                    raise ValidationError(
                        _("RG-09 : conflit de salle — la salle %s est déjà occupée par %s le %s.")
                        % (rec.salle, other.module_id.code, rec.jour)
                    )
                if other.filiere_id == rec.filiere_id:
                    raise ValidationError(
                        _("RG-09 : conflit d'emploi du temps — la filière %s a déjà une séance "
                          "(%s) le %s à %sh.")
                        % (rec.filiere_id.code, other.module_id.code, rec.jour, other.heure_debut)
                    )
