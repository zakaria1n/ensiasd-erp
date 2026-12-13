# Évaluation de la qualité des résumés IA

Date d'évaluation : 2026-12-13
Modèle : `mistralai/mistral-large-4-1t-a52b` via API compatible OpenAI (NVIDIA NIM)
Méthode : extraction pdfminer.six → 1 segment par document (2 500 à 3 600 caractères) →
prompt système structuré (introduction / concepts / définitions / mécanismes / conclusion)
avec consigne anti-hallucination et traitement du document comme donnée non fiable.

## Contexte d'évaluation

| Élément | Valeur |
|---|---|
| Supports évalués | 3 PDF textuels créés pour la démonstration (ERP, Administration BDD, Génie logiciel/UML) |
| Évaluateur | Agent IA (revue automatique comparative résumé ↔ source) — **évaluation humaine restant à confirmer** par le trinôme |
| Données brutes | `docs/evaluation_ia/contenu_resumes.json` (extraits complets) et `resultats_generation.json` |
| Vérification de fidélité thématique | mots-clés du domaine présents dans le bon résumé (UML → GI-103, sauvegarde → SD-202, ERP → SD-203) ✓ |

## Grille d'évaluation (échelle 1 à 5)

| Critère | GI-103 (Génie logiciel) | SD-202 (Admin BDD) | SD-203 (ERP) | Moyenne |
|---|---|---|---|---|
| **Fidélité au document source** | 5 — toutes les notions présentes et correctement attribuées, aucune invention relevée | 5 | 5 | **5,0** |
| **Couverture des concepts** | 4 — les 4 sections du cours couvertes ; quelques détails secondaires omis (ex. liste complète des attributs de qualité) | 4 | 5 — les 4 phases du projet ERP présentes | **4,3** |
| **Clarté** | 5 — structure h3 demandée respectée, phrases pédagogiques adaptées à un étudiant ingénieur | 5 | 5 | **5,0** |
| **Concision** | 4 — résumé d'environ 3 700 caractères pour un cours de 2 600 : un peu verbeux en « Concepts essentiels » | 4 | 4 | **4,0** |
| **Absence d'hallucinations** | 5 — aucune définition ou exemple absent du source détecté | 5 | 5 | **5,0** |
| **Qualité pédagogique** | 4 — hiérarchisation claire, vocabulaire technique correct ; l'aspect « à retenir pour l'examen » pourrait être renforcé | 4 | 4 | **4,0** |
| **Temps de génération (s)** | 101,5 | 146,3 | 141,8 | ~130 s |

**Score moyen global : 4,6 / 5**

## Résultats d'exécution réels

| Support | État final | Modèle | Temps | Segments | Caractères source | Publié |
|---|---|---|---|---|---|---|
| Intégration d'un ERP | à vérifier → publié | mistral-large-4-1t | 141,9 s | 1 | 3 528 | ✓ |
| Administration BDD | à vérifier → publié | mistral-large-4-1t | 146,3 s | 1 | 2 533 | ✓ |
| Génie logiciel UML | à vérifier → publié | mistral-large-4-1t | 101,5 s | 1 | 2 631 | ✓ |

Toutes les générations ont réussi du premier coup, avec enregistrement durable en base
(modèle `ensiasd.resume_ia`, états brouillon → en génération → à vérifier → publié) et
consultation possible par les étudiants de la filière concernée (record rule RG-14).

## Limites constatées

1. **Latence** : 1,7 à 2,5 minutes par document (modèle raisonneur : environ 1 300 jetons de
   réflexion avant la rédaction). Un indicateur d'état « En génération » existe, mais une
   exécution asynchrone (job/cron) serait plus confortable en production.
2. **Modèle raisonneur** : la première tentative avec `max_tokens` insuffisant a produit un
   contenu vide (tout le budget consommé par le raisonnement) — corrigé avec max_tokens ≥ 1 500.
   Ce point est important à documenter : le comportement varie selon le modèle choisi.
3. **Documents longs** : la segmentation (chunks de ~6 000 caractères + fusion) n'a pas été
   sollicitée par les supports de démonstration (1 segment chacun) ; sa qualité sur de très
   longs cours reste à évaluer.
4. **PDF scannés** : non supportés par design (extraction textuelle uniquement, message
   d'erreur explicite) ; un OCR serait nécessaire pour ces documents.
5. **Langue** : le prompt impose le français ; une mauvaise qualité d'OCR d'un document source
   en français pourrait dégrader le résumé (non testé).
6. **Traçabilité des vérifications** : le champ « Vérifié par » est renseigné par le compte
   déclencheur ; en situation réelle, la vérification doit être faite par un autre professeur
   ou par le responsable du module (organisation à définir côté établissement).

## Distinction des sources de validation

- **Automatisé** : extraction, workflow d'états, persistance, publication, refus de publication
  sans génération — couverts par les 31 tests unitaires (0 échec).
- **Évaluation par agent (ce document)** : fidélité, couverture, clarté, concision,
  hallucinations — scores ci-dessus, dérivés d'une lecture comparative résumé ↔ source.
- **Restant à confirmer humainement** : pertinence pédagogique pour de vrais étudiants,
  acceptabilité du temps de génération, choix final du modèle par l'établissement.
