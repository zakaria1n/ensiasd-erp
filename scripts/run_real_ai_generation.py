# -*- coding: utf-8 -*-
"""Dépose les 3 supports de cours dans Odoo et déclenche la GÉNÉRATION IA RÉELLE.

À exécuter depuis Odoo Shell avec l'environnement .env chargé :
  (chargez les variables d'environnement avant le lancement — voir scripts/run_ai_demo.ps1)

Étapes : dépôt des supports (professeurs réels migrés) → création des résumés →
génération réelle via le fournisseur configuré → vérification → publication.
Idempotent : un support existant (même titre) est réutilisé.
"""
import base64
import json
import time
from pathlib import Path

ROOT = Path(r"D:\Dev\ERP_PROJET")
SUPPORTS = ROOT / "docs" / "supports_cours"
REPORT = ROOT / "docs" / "evaluation_ia" / "resultats_generation.json"
REPORT.parent.mkdir(parents=True, exist_ok=True)

# idempotence du fournisseur : mode réel
env["ir.config_parameter"].sudo().set_str("ensiasd_school.ai_provider", "openai_compatible")

CAHIERS = [
    {"fichier": "Cours_ERP_Integration.pdf", "titre": "Intégration d'un ERP : méthodologie et bonnes pratiques",
     "prof": "P008", "module": "SD-203"},
    {"fichier": "Cours_Administration_Bases_Donnees.pdf", "titre": "Administration de bases de données : sauvegarde, sécurité et performances",
     "prof": "P007", "module": "SD-202"},
    {"fichier": "Cours_Genie_Logiciel_UML.pdf", "titre": "Génie logiciel : modélisation UML et cycle de développement",
     "prof": "P001", "module": "GI-103"},
]

Support = env["ensiasd.support"].sudo()
Resume = env["ensiasd.resume_ia"].sudo()
resultats = []

for cahier in CAHIERS:
    contenu = (SUPPORTS / cahier["fichier"]).read_bytes()
    prof = env["ensiasd.professeur"].sudo().search([("matricule", "=", cahier["prof"])], limit=1)
    module = env["ensiasd.module"].sudo().search([("code", "=", cahier["module"])], limit=1)
    support = Support.search([("name", "=", cahier["titre"])], limit=1)
    if not support:
        support = Support.create({
            "name": cahier["titre"],
            "module_id": module.id,
            "professeur_id": prof.id,
            "fichier": base64.b64encode(contenu).decode(),
            "fichier_nom": cahier["fichier"],
        })
        etat_support = "créé"
    else:
        etat_support = "existant"
    support.action_publier()

    resume = Resume.search([("support_id", "=", support.id)], limit=1)
    if not resume:
        resume = Resume.create({"support_id": support.id})
    entree = {
        "support": support.name,
        "module": module.code,
        "professeur": f"{prof.nom} {prof.prenom}",
        "support_etat": etat_support,
        "taille_fichier_o": len(contenu),
    }
    t0 = time.time()
    try:
        resume.action_generer()
        duree = time.time() - t0
        entree.update({
            "etat_apres_generation": resume.etat,
            "modele": resume.modele_utilise,
            "temps_generation_s": round(duree, 1),
            "nb_caracteres_source": resume.nb_caracteres_source,
            "nb_segments": resume.nb_segments,
            "erreur": resume.message_erreur or None,
            "taille_resume": len(resume.resume or ""),
        })
        if resume.etat == "a_verifier":
            resume.action_verifier()
            resume.action_publier()
            entree["publie"] = True
        else:
            entree["publie"] = False
    except Exception as err:
        entree.update({
            "etat_apres_generation": resume.etat,
            "erreur": str(err)[:300],
            "publie": False,
        })
    resultats.append(entree)
    print("==", cahier["fichier"], "→", entree.get("etat_apres_generation"),
          f"({entree.get('temps_generation_s', '-')} s) publie={entree.get('publie')}")

env.cr.commit()
REPORT.write_text(json.dumps(resultats, ensure_ascii=False, indent=2), encoding="utf-8")
print("RÉSULTATS →", REPORT)
