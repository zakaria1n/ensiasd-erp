# -*- coding: utf-8 -*-
{
    "name": "ENSIASD Scolarité",
    "summary": "Gestion scolaire de l'ENSIASD Taroudant : étudiants, professeurs, filières, modules, emplois du temps, contrôles, examens, notes et résumés de cours par IA.",
    "description": """
Module personnalisé du projet ERP ENSIASD Taroudant.
Centralise la scolarité : filières, modules, étudiants, professeurs,
séances, contrôles, examens, surveillances, notes, supports pédagogiques
et résumés de cours générés par intelligence artificielle.
    """,
    "author": "BELLAOUI BRAHIM, DAHKOUNE ZAKARIA, SANBOULI MOUNIR",
    "website": "https://github.com/ensiasd-erp/ensiasd-school",
    "category": "Education/ENSIASD",
    "version": "20.0.1.0.0",
    "license": "LGPL-3",
    "depends": ["base", "contacts", "calendar", "hr", "mail"],
    "data": [
        "security/ensiasd_security.xml",
        "security/ir.access.csv",
        "data/ensiasd_data.xml",
        "views/annee_views.xml",
        "views/filiere_views.xml",
        "views/module_views.xml",
        "views/etudiant_views.xml",
        "views/professeur_views.xml",
        "views/seance_views.xml",
        "views/evaluation_views.xml",
        "views/surveillance_views.xml",
        "views/note_views.xml",
        "views/support_views.xml",
        "views/resume_views.xml",
        "views/dashboard_views.xml",
        "views/menus.xml",
        "views/settings_views.xml",
        "views/portal_templates.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "ensiasd_school/static/src/ensiasd_dashboard/*",
        ],
    },
    "demo": [],
    "installable": True,
    "application": True,
}
