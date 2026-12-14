# -*- coding: utf-8 -*-
"""Espace étudiant : portail natif Odoo (/my), pas de back-office.

Correctif A-11 de l'audit V2 : l'étudiant est un utilisateur PORTAL. Son espace
est servi par ces contrôleurs, avec les droits de l'étudiant (les restrictions
ir.access s'appliquent ; aucun sudo d'affichage). Toute page exige un profil
étudiant : les autres utilisateurs sont ramenés vers /my.
"""
from collections import defaultdict
from datetime import timedelta

from odoo import fields, http
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal

JOURS_FR = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
MOIS_FR = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet",
           "août", "septembre", "octobre", "novembre", "décembre"]


def date_fr(date):
    return "%s %02d %s %d" % (JOURS_FR[date.weekday()], date.day,
                              MOIS_FR[date.month - 1], date.year)


def heure_fr(heure_float):
    return "%02dh%02d" % (int(heure_float), int(round((heure_float % 1) * 60)))


def _etudiant_ou_redirection():
    etudiant = request.env["ensiasd.etudiant"]._get_etudiant_courant()
    if not etudiant:
        return None
    return etudiant


class EnsiasdPortalHome(CustomerPortal):

    # La route /my est redéclarée : c'est le contrôle qui porte la route qui
    # est instancié par Odoo, ses méthodes héritées passent donc par cette classe.
    @http.route(["/my", "/my/home"], type="http", auth="user", website=True)
    def home(self, **kw):
        return super().home(**kw)

    def _prepare_portal_layout_values(self, **kwargs):
        values = super()._prepare_portal_layout_values(**kwargs)
        etudiant = request.env["ensiasd.etudiant"]._get_etudiant_courant()
        values["ensiasd_etudiant"] = etudiant
        if etudiant:
            today = fields.Date.today()
            values["ensiasd_moyenne"] = etudiant.moyenne_generale
            values["ensiasd_valides"] = etudiant.nb_modules_valides
            values["ensiasd_attente"] = etudiant.nb_modules_attente
            values["ensiasd_edt_a_venir"] = request.env["ensiasd.seance"].search_count([
                ("filiere_id", "=", etudiant.filiere_id.id),
                ("date_activite", ">=", today),
            ])
        return values


class EnsiasdPortal(http.Controller):

    # ------------------------------------------------------------ /my/notes
    @http.route("/my/notes", type="http", auth="user", website=True)
    def portal_notes(self, **kw):
        etudiant = _etudiant_ou_redirection()
        if not etudiant:
            return request.redirect("/my")
        lignes = [{
            "module": l["module"].name, "code": l["module"].code,
            "coefficient": l["module"].coefficient,
            "controle": ("AB" if l["controle"].absent else l["controle"].valeur) if l["controle"] else "—",
            "examen": ("AB" if l["examen"].absent else l["examen"].valeur) if l["examen"] else "—",
            "finale": l["finale"].valeur if l["finale"] else "—",
            "en_attente": l["en_attente"],
        } for l in etudiant._lignes_resultats()]
        values = {
            "etudiant": etudiant,
            "lignes": lignes,
            "moyenne": etudiant.moyenne_generale,
            "valides": etudiant.nb_modules_valides,
            "attente": etudiant.nb_modules_attente,
            "page_name": "Mes notes",
        }
        return request.render("ensiasd_school.portal_my_home_notes", values)

    # ------------------------------------------------------------ /my/emploi-du-temps
    @http.route("/my/emploi-du-temps", type="http", auth="user", website=True)
    def portal_edt(self, **kw):
        etudiant = _etudiant_ou_redirection()
        if not etudiant:
            return request.redirect("/my")
        Env, today = request.env, fields.Date.today()
        seances = Env["ensiasd.seance"].search([
            ("filiere_id", "=", etudiant.filiere_id.id),
            ("date_activite", ">=", today - timedelta(days=7)),
            ("date_activite", "<=", today + timedelta(days=21)),
        ], order="date_activite, heure_debut")
        par_jour = defaultdict(list)
        for s in seances:
            par_jour[s.date_activite].append({
                "heure": "%s – %s" % (heure_fr(s.heure_debut), heure_fr(s.heure_fin)),
                "module": s.module_id.display_name,
                "type": dict(s._fields["type_seance"].selection).get(s.type_seance, ""),
                "type_key": s.type_seance,
                "salle": s.salle,
                "professeur": s.professeur_id.display_name,
            })
        evals_records = []
        for modele in ("ensiasd.controle", "ensiasd.examen"):
            evals_records += Env[modele].search([
                ("filiere_id", "=", etudiant.filiere_id.id),
                ("state", "=", "planifie"), ("date_activite", ">=", today),
            ])
        evals_records.sort(key=lambda e: (e.date_activite, e.heure_debut))
        evals = [{
            "date": date_fr(e.date_activite),
            "heure": "%s – %s" % (heure_fr(e.heure_debut), heure_fr(e.heure_fin)),
            "type": "Contrôle" if e._name == "ensiasd.controle" else "Examen",
            "session": "Rattrapage" if e.session == "rattrapage" else "Normale",
            "module": e.module_id.display_name,
            "salle": e.salle,
        } for e in evals_records]
        jours = [{"date": date_fr(d), "date_cle": d.strftime("%Y-%m-%d"), "seances": v}
                 for d, v in sorted(par_jour.items())]
        return request.render("ensiasd_school.portal_my_home_edt", {
            "etudiant": etudiant, "jours": jours, "evaluations": evals,
            "page_name": "Mon emploi du temps",
        })

    # ------------------------------------------------------------ /my/supports
    @http.route("/my/supports", type="http", auth="user", website=True)
    def portal_supports(self, **kw):
        etudiant = _etudiant_ou_redirection()
        if not etudiant:
            return request.redirect("/my")
        Support = request.env["ensiasd.support"]
        supports = Support.search([
            ("etat", "=", "publie"),
            ("module_id.filiere_id", "=", etudiant.filiere_id.id),
        ], order="date_publication desc")
        return request.render("ensiasd_school.portal_my_home_supports", {
            "etudiant": etudiant,
            "supports": supports,
            "page_name": "Supports de cours",
        })

    # ------------------------------------------------------------ /my/resume/<id>
    @http.route("/my/resume/<int:resume_id>", type="http", auth="user", website=True)
    def portal_resume(self, resume_id, **kw):
        etudiant = _etudiant_ou_redirection()
        if not etudiant:
            return request.redirect("/my")
        resume = request.env["ensiasd.resume_ia"].browse(resume_id)
        # Double contrôle : publié, filière de l'étudiant (les restrictions
        # ir.access s'appliquent déjà ; on refuse explicitement le reste).
        if not (resume.exists() and resume.etat == "publie"
                and resume.module_id.filiere_id == etudiant.filiere_id):
            return request.redirect("/my/supports")
        return request.render("ensiasd_school.portal_my_home_resume_page", {
            "etudiant": etudiant,
            "resume": resume,
            "page_name": resume.name,
        })
