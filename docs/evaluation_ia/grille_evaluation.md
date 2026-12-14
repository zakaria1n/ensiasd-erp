# Évaluation de la qualité des résumés IA (V2)

Date d'évaluation : 2026-12-13  
Modèle retenu en V2 : `gemini-3.5-flash-lite` via API compatible OpenAI (`generativelanguage.googleapis.com/v1beta/openai`)  
Méthode : extraction `pdfminer.six` → segmentation (1 segment par support de démonstration, 2 546 à 3 545 caractères) → prompt système structuré en 5 rubriques HTML (`Introduction`, `Concepts essentiels`, `Définitions importantes`, `Mécanismes et points clés`, `Conclusion`) avec consigne anti-hallucination et traitement du document comme donnée non fiable (streaming SSE UTF-8).

> **Note de transition V1 → V2** : en V1, trois générations avaient été exécutées sur `mistralai/mistral-large-4-1t-a52b` (NVIDIA NIM) avec des délais de 101,5 s à 146,3 s (modèle raisonneur). Lors de la reprise V2, cet endpoint a dépassé 240 s puis bloqué en file ; le trinôme a décidé de basculer l'API compatible OpenAI sur `gemini-3.5-flash-lite` (clé gratuite Google AI Studio dans `.env`), sans aucune modification architecturale, ramenant la latence entre **2,55 s et 12,88 s** (moyenne **6,02 s**).

## 1. Résultats d'exécution réels sur la base `ensiasd_erp`

| Support | Module | Filière | Temps (s) | Caractères source | Caractères résumé | Segments | Vérification & État |
|---|---|---|---|---|---|---|---|
| Génie logiciel : modélisation UML et cycle de développement | `MGS-103` | MGSI | **2,55** | 2 646 | 2 991 | 1 | Relecture `El Mansouri Ahmed` → **Publié** |
| Administration de bases de données : sauvegarde, sécurité et performances | `SDB-202` | SDBDIA | **2,62** | 2 546 | 3 091 | 1 | Relecture prof/admin → **Publié** |
| Intégration d'un ERP : méthodologie et bonnes pratiques | `SDB-203` | SDBDIA | **12,88** | 3 545 | 2 955 | 1 | Relecture prof/admin → **Publié** |

Source : [resultats_generation.json](file:///d:/Dev/ERP_PROJET/docs/evaluation_ia/resultats_generation.json) et [contenu_resumes.json](file:///d:/Dev/ERP_PROJET/docs/evaluation_ia/contenu_resumes.json).

## 2. Grille d'évaluation (échelle 1 à 5)

| Critère | MGS-103 (UML) | SDB-202 (BDD) | SDB-203 (ERP) | Moyenne (Agent) | Validation humaine |
|---|---|---|---|---|---|
| **Fidélité au document source** | 5 — notions UML, qualité, agile fidèles au PDF | 5 — sauvegarde, moindre privilège, audit fidèles | 5 — ERP, architecture Odoo, sécurité, risques fidèles | **5,0** | ☐ À confirmer |
| **Couverture des concepts** | 4,5 — 4 parties majeures couvertes ; quelques détails de métriques omis | 4,5 — les 3 piliers (sauvegarde, sécurité, perf) couverts | 5 — processus, phases, sécurité ACL/domaines et risques | **4,7** | ☐ À confirmer |
| **Clarté et structuration** | 5 — 5 balises `h3` respectées, listes lisibles | 5 — structure homogène, puces hiérarchisées | 5 — vocabulaire adapté à des élèves ingénieurs | **5,0** | ☐ À confirmer |
| **Concision** | 4 — ~2 991 car. pour 2 646 car. source (synthèse développée) | 4 — ~3 091 car. pour 2 546 car. source | 4,5 — ~2 955 car. pour 3 545 car. source | **4,2** | ☐ À confirmer |
| **Absence d'hallucinations (constatée)** | 5 — aucune notion inventée détectée à la relecture source↔résumé | 5 — aucune dérive hors support | 5 — termes techniques conformes au support | **5,0** | ☐ À confirmer |

## 3. Limites constatées

1. **PDF scannés (images)** : non supportés par conception — `pdfminer.six` extrait uniquement le texte natif et lève une erreur explicite si le document contient moins de 40 caractères exploitables (aucun OCR installé).
2. **Documents très longs** : le découpage par tranches de 6 000 caractères (chevauchement 200) suivi d'une passe de fusion (`PROMPT_REDUCE`) est implémenté dans `services/ai_provider.py`, mais les 3 supports de démonstration tenaient en 1 segment chacun ; la qualité de fusion multi-segments reste à éprouver sur un polycopié de 40+ pages.
3. **Variabilité réseau et disponibilité du palier gratuit** : un appel sur `SDB-203` a retourné temporairement une erreur `HTTP 503 UNAVAILABLE` lors d'un pic de charge, capturée proprement par l'état `Erreur` + bouton « Relancer la génération ».
4. **Encodage SSE** : les flux `text/event-stream` sans `charset=utf-8` explicite étaient décodés par défaut en ISO-8859-1 par `requests` ; corrigé en forçant `reponse.encoding = "utf-8"`.
5. **Relecture pédagogique indispensable** : le système impose une validation humaine (`Marquer vérifié` puis `Publier aux étudiants`) avant exposition aux étudiants.

## 4. Distinction entre évaluation par l'agent et évaluation humaine

- **Vérification automatisée** : file d'attente, anti-doublon, états (`attente` → `en_cours` → `a_verifier` → `publie` / `erreur`), attribution de `verifie_par`, isolation étudiante RG-14 — couverts par les tests automatisés (`test_ia_async.py`, `test_securite_profils.py`).
- **Évaluation par l'agent (tableau ci-dessus)** : scores et constats issus de la comparaison directe entre les 3 PDF sources et les 3 résumés HTML générés par `gemini-3.5-flash-lite`.
- **Évaluation humaine (à compléter par le trinôme / l'enseignant)** : la colonne « Validation humaine » reste volontairement ouverte pour apprécier l'utilité pédagogique réelle lors de la soutenance.
