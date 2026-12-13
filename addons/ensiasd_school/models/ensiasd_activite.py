# -*- coding: utf-8 -*-
"""Créneau horaire daté partagé par les séances et les évaluations.

Un seul moteur de contrôle garantit la cohérence de l'emploi du temps sur la
création ET la modification (corrections de l'audit V2 A-14) :
- RG-09  séance vs séance : professeur, salle ou filière en double ;
- RG-10  un professeur jamais affecté à deux activités simultanées
         (enseignement, surveillance, responsabilité d'évaluation) ;
- RG-16  le professeur doit enseigner le module concerné ;
- RG-17  la date appartient à la période académique de l'année ;
- RG-20  salle ou filière concernées par deux activités simultanées
         (séance croisée avec une évaluation) ;
- RG-11  fin postérieure au début ; fenêtre horaire 06h00–22h00 (hypothèse).

Les créneaux adjacents (10h30–12h30 puis 12h30–14h30) sont autorisés : deux
intervalles ne se chevauchent que si leurs bornes se recouvrent strictement.
Les heures sont saisies à la montre locale (Africa/Casablanca) ; les champs
calendrier sont stockés en UTC (convention Odoo) via zoneinfo.
"""
from datetime import datetime, time as dtime, timedelta, timezone

from odoo import api, fields, models
from odoo.exceptions import ValidationError

from .ensiasd_rules import erreur, creneau, HYPOTHESES

HEURE_MIN = 6.0
HEURE_MAX = 22.0
FUSEAU = "Africa/Casablanca"


def heure_vers_time(heure_float):
    """8.5 → datetime.time(8, 30)."""
    minute = int(round((heure_float % 1) * 60))
    return dtime(int(heure_float) + (1 if minute == 60 else 0), minute % 60)


def local_vers_utc(naive_local):
    """Datetime naïf local (Casablanca) → datetime naïf UTC, convention Odoo."""
    try:
        from zoneinfo import ZoneInfo
        locale = ZoneInfo(FUSEAU)
    except Exception:  # noqa: BLE001
        locale = timezone.utc
    return naive_local.replace(tzinfo=locale).astimezone(timezone.utc).replace(tzinfo=None)


class EnsiasdActiviteMixin(models.AbstractModel):
    _name = "ensiasd.activite.mixin"
    _description = "Créneau horaire daté d'une activité scolaire (séance ou évaluation)"

    name = fields.Char("Libellé", compute="_compute_name", store=True)
    date_activite = fields.Date("Date", required=True, index=True)
    heure_debut = fields.Float("Heure de début", required=True, default=8.5)
    heure_fin = fields.Float("Heure de fin", required=True, default=10.5)
    module_id = fields.Many2one("ensiasd.module", "Module", required=True, ondelete="cascade", index=True)
    filiere_id = fields.Many2one(
        "ensiasd.filiere", "Filière", ondelete="cascade",
        compute="_compute_filiere", store=True, readonly=False,
    )
    professeur_id = fields.Many2one(
        "ensiasd.professeur", "Professeur", ondelete="restrict",
        compute="_compute_professeur", store=True, readonly=False,
    )
    salle = fields.Char("Salle", index=True)
    annee_id = fields.Many2one(
        "ensiasd.annee", "Année universitaire", required=True,
        default=lambda self: self.env["ensiasd.annee"]._courante(),
    )
    calendrier_start = fields.Datetime(compute="_compute_calendrier", store=True)
    calendrier_stop = fields.Datetime(compute="_compute_calendrier", store=True)

    _check_periode_cours = models.Constraint(
        "CHECK (heure_debut IS NULL OR heure_fin IS NULL OR heure_debut < heure_fin)",
        "RG-11 — Fin postérieure au début : la fin doit suivre le début.",
    )

    @api.depends("module_id")
    def _compute_filiere(self):
        for rec in self:
            rec.filiere_id = rec.module_id.filiere_id

    @api.depends("module_id")
    def _compute_professeur(self):
        for rec in self:
            rec.professeur_id = rec.module_id.responsable_id or rec.module_id.professeur_ids[:1]

    @api.depends("date_activite", "heure_debut", "heure_fin", "module_id", "salle")
    def _compute_name(self):
        for rec in self:
            rec.name = rec._libelle_activite()

    @api.depends("date_activite", "heure_debut", "heure_fin")
    def _compute_calendrier(self):
        """Bornes UTC du créneau (date + heures locales Casablanca), pour les vues calendrier."""
        for rec in self:
            date = rec.date_activite or fields.Date.today()
            debut_local = datetime.combine(date, heure_vers_time(rec.heure_debut or 0.0))
            fin_locale = datetime.combine(date, heure_vers_time(rec.heure_fin or 0.0))
            rec.calendrier_start = local_vers_utc(debut_local)
            rec.calendrier_stop = local_vers_utc(fin_locale)

    # ------------------------------------------------------------ helpers
    def _libelle_activite(self):
        """Libellé court, réutilisé par les vues et les messages de conflit."""
        self.ensure_one()
        date = self.date_activite or fields.Date.today()
        debut = datetime.combine(date, heure_vers_time(self.heure_debut or 0.0))
        fin = datetime.combine(date, heure_vers_time(self.heure_fin or 0.0))
        return "%s · %s → %s · %s" % (
            self.module_id.code or self.module_id.name or "",
            debut.strftime("%d/%m %H:%M"), fin.strftime("%H:%M"), self.salle or "",
        )

    def _profs_impliques(self):
        """Professeurs mobilisés par l'activité : responsable + surveillants éventuels."""
        self.ensure_one()
        profs = self.professeur_id
        if "surveillant_ids" in self._fields:
            profs |= self.surveillant_ids
        return profs

    def _creneau_passee(self):
        """Créneau entièrement révolu à la montre locale (RG-18)."""
        self.ensure_one()
        if not self.date_activite:
            return False
        maintenant_local = fields.Datetime.context_timestamp(
            self, fields.Datetime.now()).replace(tzinfo=None)
        fin_locale = datetime.combine(self.date_activite, heure_vers_time(self.heure_fin or 0.0))
        return fin_locale <= maintenant_local

    # ------------------------------------------------------------ contrôles
    def _verifier_activite(self):
        """RG-11, fenêtre horaire, RG-16, RG-17 puis conflits RG-09/RG-10/RG-20."""
        for rec in self:
            if getattr(rec, "state", None) == "annule":
                continue  # une évaluation annulée n'occupe plus le planning
            rec._check_fenetre_horaire()
            rec._check_professeur_module()
            rec._check_periode_academique()
            rec._check_conflits()

    def _check_fenetre_horaire(self):
        self.ensure_one()
        if (self.heure_fin or 0.0) <= (self.heure_debut or 0.0):
            raise ValidationError(erreur("RG-11"))
        if not (HEURE_MIN <= self.heure_debut and self.heure_fin <= HEURE_MAX):
            raise ValidationError(
                "Hypothèse — %s" % HYPOTHESES["horaires"])

    def _check_professeur_module(self):
        """RG-16 : le professeur affecté à l'activité enseigne bien le module."""
        self.ensure_one()
        if self.professeur_id and self.professeur_id not in self.module_id.professeur_ids:
            raise ValidationError(erreur(
                "RG-16", prof=self.professeur_id.display_name, module=self.module_id.display_name))

    def _check_periode_academique(self):
        """RG-17 : la date appartient à la période académique de l'année."""
        self.ensure_one()
        if self.date_activite and not self.annee_id._date_dans_periode(self.date_activite):
            raise ValidationError(erreur(
                "RG-17",
                date=fields.Date.to_string(self.date_activite),
                annee=self.annee_id.name,
                periode=self.annee_id._libelle_periode(),
            ))

    def _activites_concurrentes(self):
        """Séances actives et évaluations planifiées du même jour et de la même année."""
        self.ensure_one()
        domain_date = [("annee_id", "=", self.annee_id.id), ("date_activite", "=", self.date_activite)]
        autres = list(self.env["ensiasd.seance"].search(domain_date + [("active", "=", True)]))
        for modele in ("ensiasd.controle", "ensiasd.examen"):
            autres += list(self.env[modele].search(domain_date + [("state", "=", "planifie")]))
        return [a for a in autres if (a._name, a.id) != (self._name, self.id)]

    def _check_conflits(self):
        for rec in self:
            for other in rec._activites_concurrentes():
                if not (other.heure_debut < rec.heure_fin and rec.heure_debut < other.heure_fin):
                    continue  # créneaux adjacents : autorisés
                cible = creneau(other.calendrier_start, other.calendrier_stop)
                profs = rec._profs_impliques() & other._profs_impliques()
                if profs:
                    rg = "RG-09" if other._name == rec._name == "ensiasd.seance" else "RG-10"
                    raise ValidationError(erreur(
                        rg, prof=profs[0].display_name,
                        autre=other.name or other._libelle_activite(), creneau=cible))
                meme_type_seance = other._name == rec._name == "ensiasd.seance"
                if rec.salle and other.salle and rec.salle == other.salle:
                    raise ValidationError(erreur(
                        "RG-09" if meme_type_seance else "RG-20",
                        cible="la salle %s" % rec.salle,
                        autre=other.name or other._libelle_activite(), creneau=cible))
                if rec.filiere_id and rec.filiere_id == other.filiere_id:
                    raise ValidationError(erreur(
                        "RG-09" if meme_type_seance else "RG-20",
                        cible="la filière %s" % rec.filiere_id.code,
                        autre=other.name or other._libelle_activite(), creneau=cible))

    # ------------------------------------------------------------ cycle de vie
    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        records._verifier_activite()
        return records

    def write(self, vals):
        res = super().write(vals)
        self._verifier_activite()
        return res
