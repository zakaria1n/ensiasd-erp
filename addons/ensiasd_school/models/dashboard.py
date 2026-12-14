# -*- coding: utf-8 -*-
"""Indicateurs réels des tableaux de bord (aucune valeur codée en dur).

Les tableaux de bord OWL interrogent ce modèle : chaque chiffre provient de la
base au moment de l'appel (correctif A-26 : plus d'indicateurs décoratifs).
"""
from datetime import timedelta

from odoo import api, fields, models


class EnsiasdDashboard(models.AbstractModel):
    _name = "ensiasd.dashboard"
    _description = "Indicateurs des tableaux de bord ENSIASD"

    # ------------------------------------------------------------ ADMINISTRATION
    @api.model
    def kpis_admin(self):
        Env = self.env
        aujourdhui = fields.Date.today()
        dans_sept_jours = aujourdhui + timedelta(days=7)
        modules = Env["ensiasd.module"].search([])
        notes_a_saisir = sum(m.nb_notes_a_saisir for m in modules)
        resumes = Env["ensiasd.resume_ia"].search([])
        return {
            "etudiants": Env["ensiasd.etudiant"].search_count([("active", "=", True)]),
            "professeurs": Env["ensiasd.professeur"].search_count([("active", "=", True)]),
            "filieres": Env["ensiasd.filiere"].search_count([("active", "=", True)]),
            "modules": len(modules),
            "seances_7j": Env["ensiasd.seance"].search_count([
                ("active", "=", True),
                ("date_activite", ">=", aujourdhui),
                ("date_activite", "<=", dans_sept_jours),
            ]),
            "evaluations_7j": (len(Env["ensiasd.controle"].search([
                ("state", "=", "planifie"), ("date_activite", ">=", aujourdhui),
                ("date_activite", "<=", dans_sept_jours)]))
                + len(Env["ensiasd.examen"].search([
                    ("state", "=", "planifie"), ("date_activite", ">=", aujourdhui),
                    ("date_activite", "<=", dans_sept_jours)]))),
            "notes_a_saisir": notes_a_saisir,
            "resumes_attente": len(resumes.filtered(lambda r: r.etat in ("attente", "en_cours"))),
            "resumes_a_verifier": len(resumes.filtered(lambda r: r.etat == "a_verifier")),
            "resumes_erreur": len(resumes.filtered(lambda r: r.etat == "erreur")),
        }

    @api.model
    def graph_admin(self):
        Env = self.env
        filieres = Env["ensiasd.filiere"].search([])
        barre = {
            "labels": [f.code for f in filieres],
            "data": [round(f.moyenne_generale, 2) for f in filieres],
            "taux": [round(f.taux_reussite, 1) for f in filieres],
            "etudiants": [f.nb_etudiants for f in filieres],
        }
        finales = Env["ensiasd.note"].search([("type", "=", "finale")])
        valides = len(finales.filtered(lambda n: n.valeur >= 10))
        echecs = len(finales.filtered(lambda n: n.valeur < 10))
        attendus = 0
        for f in filieres:
            attendus += f.nb_etudiants * len(f.module_ids.filtered("active"))
        anneau = {
            "valides": valides,
            "echecs": echecs,
            "attente": max(0, attendus - len(finales)),
        }
        return {"barre": barre, "anneau": anneau}

    # ------------------------------------------------------------ PROFESSEUR
    @api.model
    def data_professeur(self):
        prof = self.env["ensiasd.professeur"]._get_professeur_courant()
        if not prof:
            return {}
        Env = self.env
        aujourdhui = fields.Date.today()
        dans_sept_jours = aujourdhui + timedelta(days=7)

        modules = [{
            "code": m.code, "nom": m.name, "filiere": m.filiere_id.code,
            "etudiants": m.nb_etudiants, "notes_a_saisir": m.nb_notes_a_saisir,
        } for m in prof.module_ids]
        seances = [{
            "date": fields.Date.to_string(s.date_activite),
            "heures": "%s – %s" % (self._heure(s.heure_debut), self._heure(s.heure_fin)),
            "module": s.module_id.code, "salle": s.salle,
            "type": dict(s._fields["type_seance"].selection).get(s.type_seance, ""),
        } for s in prof.seance_ids.filtered(
            lambda s: s.active and s.date_activite >= aujourdhui).sorted(
            lambda s: (s.date_activite, s.heure_debut))[:6]]
        surveillances = [{
            "date": fields.Date.to_string(sv.date_activite),
            "heures": "%s – %s" % (self._heure(sv.heure_debut), self._heure(sv.heure_fin)),
            "module": sv.module_id.code, "salle": sv.salle,
        } for sv in Env["ensiasd.surveillance"].search([
            ("professeur_id", "=", prof.id), ("date_activite", ">=", aujourdhui)],
            order="date_activite, heure_debut", limit=6)]
        resumes = [{
            "nom": r.name, "etat": r.etat,
            "etat_label": dict(r._fields["etat"].selection).get(r.etat, r.etat),
            "modele": r.modele_utilise or "",
        } for r in Env["ensiasd.resume_ia"].search(
            [("support_id.professeur_id", "=", prof.id)], limit=6)]
        notes_a_saisir = sum(m.nb_notes_a_saisir for m in prof.module_ids)
        return {
            "prof": {"nom": prof._nom_complet(), "matricule": prof.matricule},
            "kpis": {
                "modules": len(prof.module_ids),
                "etudiants": len(prof.module_ids.mapped("filiere_id").etudiant_ids.filtered("active")),
                "notes_a_saisir": notes_a_saisir,
                "seances_7j": len(prof.seance_ids.filtered(
                    lambda s: s.active and aujourdhui <= s.date_activite <= dans_sept_jours)),
                "surveillances_7j": len([sv for sv in surveillances
                                         if sv["date"] <= fields.Date.to_string(dans_sept_jours)]),
            },
            "modules": modules,
            "seances": seances,
            "surveillances": surveillances,
            "resumes": resumes,
        }

    @staticmethod
    def _heure(h):
        return "%02dh%02d" % (int(h), int(round((h % 1) * 60)))
