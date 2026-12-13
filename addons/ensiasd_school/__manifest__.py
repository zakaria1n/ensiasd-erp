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
        "views/ensiasd_annee_views.xml",
        "views/ensiasd_filiere_views.xml",
        "views/ensiasd_module_views.xml",
        "views/ensiasd_etudiant_views.xml",
        "views/ensiasd_professeur_views.xml",
        "views/ensiasd_seance_views.xml",
        "views/ensiasd_evaluation_views.xml",
        "views/ensiasd_surveillance_views.xml",
        "views/ensiasd_note_views.xml",
        "views/ensiasd_support_views.xml",
        "views/ensiasd_resume_views.xml",
        "views/ensiasd_dashboard_views.xml",
        "views/ensiasd_menus.xml",
        "views/ensiasd_settings_views.xml",
        "views/ensiasd_portal_templates.xml",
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
