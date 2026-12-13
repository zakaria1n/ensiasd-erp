# -*- coding: utf-8 -*-
"""Génère les 3 supports de cours PDF réels utilisés pour la démonstration IA.

docs/supports_cours/ :
  Cours_ERP_Integration.pdf
  Cours_Administration_Bases_Donnees.pdf
  Cours_Genie_Logiciel_UML.pdf
"""
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "supports_cours"
OUT.mkdir(parents=True, exist_ok=True)

TITRE = ParagraphStyle("titre", fontName="Helvetica-Bold", fontSize=20, spaceAfter=14, leading=24)
H2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=14, spaceBefore=14, spaceAfter=6, leading=18)
CORPS = ParagraphStyle("corps", fontName="Helvetica", fontSize=10.5, leading=15, spaceAfter=6)


def ecrire(nom_fichier, titre, sections):
    doc = SimpleDocTemplate(str(OUT / nom_fichier), pagesize=A4,
                            leftMargin=2 * cm, rightMargin=2 * cm,
                            topMargin=2 * cm, bottomMargin=2 * cm,
                            title=titre, author="ENSIASD Taroudant")
    histoire = [Paragraph(titre, TITRE)]
    for sous_titre, paragraphes in sections:
        histoire.append(Paragraph(sous_titre, H2))
        for p in paragraphes:
            histoire.append(Paragraph(p, CORPS))
        histoire.append(Spacer(1, 6))
    doc.build(histoire)
    print(f"OK {nom_fichier}")


ecrire("Cours_ERP_Integration.pdf", "Intégration d'un ERP : méthodologie et bonnes pratiques", [
    ("1. Introduction aux systèmes ERP", [
        "Un système ERP (Enterprise Resource Planning) est un logiciel intégré qui couvre l'ensemble des processus d'une organisation : achats, ventes, stocks, production, comptabilité et ressources humaines. Contrairement à une juxtaposition d'applications isolées, l'ERP repose sur une base de données unique et des processus standardisés.",
        "L'intégration ERP désigne l'ensemble des travaux qui permettent d'adapter le progiciel standard aux besoins spécifiques d'une organisation : paramétrage, personnalisations, migrations de données, interfaces et formation des utilisateurs.",
    ]),
    ("2. Les phases d'un projet d'intégration ERP", [
        "La phase de cadrage détermine les objectifs, le périmètre et les acteurs du projet. Elle produit une analyse des besoins fonctionnels et non fonctionnels, ainsi qu'une cartographie des processus existants (situation AS-IS) et cibles (situation TO-BE).",
        "La phase de conception consiste à choisir les modules du progiciel qui couvrent les besoins, à définir le modèle de données, les rôles et les droits d'accès. Le paramétrage rend ensuite ces choix opérationnels dans l'outil.",
        "La migration des données constitue une étape critique : elle comprend le profilage des données sources, le nettoyage des anomalies (doublons, formats incohérents, valeurs manquantes), le mapping entre les champs sources et les champs cibles, l'import, puis le contrôle qualité avec identification des lignes rejetées.",
        "Les tests de recette vérifient que le système configuré répond aux exigences : tests unitaires, tests d'intégration, tests de sécurité et tests de bout en bout. Chaque scénario documente le résultat attendu et le résultat obtenu.",
        "La conduite du changement couvre la formation des utilisateurs, la gestion des résistances, le plan de déploiement pilote et le plan de retour arrière en cas d'incident majeur.",
    ]),
    ("3. Personnalisation et développement", [
        "Un ERP moderne propose un environnement de développement structuré : un cadre objet de mappage objet-relationnel (ORM), des modèles de données déclaratifs, des vues de présentation en XML, et des mécanismes de sécurité basés sur des groupes, des listes de contrôle d'accès (ACL) et des règles d'enregistrement (record rules).",
        "Les contraintes d'intégrité doivent être appliquées au niveau du serveur, et pas uniquement dans les formulaires : contraintes SQL d'unicité, contraintes de vérification de domaines, et contraintes métier validées à chaque création ou modification d'enregistrement.",
        "Les règles de sécurité s'appuient sur trois niveaux complémentaires : les groupes d'utilisateurs qui définissent des profils, les ACL qui autorisent les opérations de lecture, création, modification et suppression sur chaque modèle, et les règles d'enregistrement qui filtrent les lignes visibles par profil.",
    ]),
    ("4. Facteurs clés de succès et risques", [
        "Les facteurs clés de succès d'un projet ERP sont l'engagement de la direction, la qualité des données migrées, la formation des utilisateurs et un pilotage par jalons avec critères de validation mesurables.",
        "Les risques principaux sont la sous-estimation de la complexité de la migration, la résistance au changement des équipes, la dérive du périmètre (ajout continu de personnalisations) et l'absence de stratégie de repli lors de la mise en production.",
        "Une stratégie de déploiement pilote consiste à démarrer avec un périmètre réduit sur une entité testée, avant l'extension progressive aux autres entités après consolidation des enseignements.",
    ]),
])

ecrire("Cours_Administration_Bases_Donnees.pdf", "Administration de bases de données : sauvegarde, sécurité et performances", [
    ("1. Rôle de l'administrateur de bases de données", [
        "L'administrateur de bases de données (DBA) est responsable de la disponibilité, de l'intégrité, de la sécurité et des performances du système de gestion de bases de données. Ses missions couvrent la conception physique, la gestion des droits, les sauvegardes, la surveillance et l'optimisation.",
        "L'administrateur définit également les politiques de nommage, documente le schéma et veille à la cohérence entre les environnements de développement, de test et de production.",
    ]),
    ("2. Sauvegarde et restauration", [
        "Une stratégie de sauvegarde combine des sauvegardes complètes périodiques et des sauvegardes différentielles ou incrémentales plus fréquentes. Le journal des transactions permet la récupération à un instant précis (restauration à un point dans le temps).",
        "La règle fondamentale est qu'une sauvegarde non testée n'est pas une sauvegarde : les procédures de restauration doivent être répétées régulièrement sur un environnement de test, et les durées de restauration mesurées et comparées aux objectifs de continuité de service.",
        "Les sauvegardes doivent être chiffrées et stockées hors site pour résister aux incidents matériels comme aux attaques par rançongiciel.",
    ]),
    ("3. Sécurité des données", [
        "La sécurité repose sur le principe du moindre privilège : chaque compte dispose uniquement des droits nécessaires à sa mission. Les rôles regroupent des privilèges et sont attribués aux comptes plutôt que des droits directs.",
        "L'authentification et la traçabilité complètent le dispositif : mots de passe robustes, chiffrement des connexions, journalisation des accès et des opérations sensibles, et audit régulier des comptes et privilèges.",
        "La protection des données personnelles impose de limiter la collecte, de chiffrer les données sensibles au repos, et de documenter les durées de conservation.",
    ]),
    ("4. Optimisation des performances", [
        "L'optimisation commence par l'analyse des requêtes lentes : le plan d'exécution révèle les parcours de table complets qui justifient la création d'index. Un index accélère la lecture mais pénalise l'écriture ; il doit donc être justifié par les statistiques d'utilisation.",
        "Le réglage mémoire du serveur (cache de données, mémoire de travail) et l'architecture de stockage influent fortement sur les performances globales. La surveillance continue des indicateurs (temps de réponse, verrous, connexions actives) permet de détecter les dégradations avant que les utilisateurs ne les subissent.",
    ]),
])

ecrire("Cours_Genie_Logiciel_UML.pdf", "Génie logiciel : modélisation UML et cycle de développement", [
    ("1. Le génie logiciel", [
        "Le génie logiciel est l'application d'une approche systématique, disciplinée et mesurable au développement, à l'exploitation et à la maintenance des logiciels. Il couvre les méthodes d'analyse, de conception, de programmation, de test et de gestion de projet.",
        "La qualité logicielle s'évalue par des attributs externes (correction fonctionnelle, fiabilité, performance, utilisabilité) et internes (maintenabilité, testabilité, réutilisabilité).",
    ]),
    ("2. Les diagrammes UML essentiels", [
        "UML (Unified Modeling Language) est un langage de modélisation visuelle standardisé. Les diagrammes de cas d'utilisation décrivent les interactions entre les acteurs et le système : chaque cas d'utilisation représente un objectif d'un acteur, décrit par un scénario nominal et des scénarios alternatifs.",
        "Le diagramme de classes représente la structure statique : classes, attributs, opérations et associations avec leurs cardinalités. C'est le pont naturel vers le modèle de données de l'application.",
        "Les diagrammes de séquence modélisent les interactions temporelles entre objets pour un scénario donné : ils mettent en évidence l'ordre des messages et les responsabilités de chaque classe.",
        "Le diagramme d'états-transitions décrit le cycle de vie d'un objet : les états possibles et les événements qui provoquent les transitions. Il est particulièrement utile pour les entités ayant un workflow (commandes, documents, demandes).",
    ]),
    ("3. Du modèle à l'implémentation", [
        "La conception détaillée traduit le modèle de classes en schéma de base de données : chaque classe persistante devient une table, les associations deviennent des clés étrangères ou des tables d'association selon la cardinalité.",
        "Les contraintes métier identifiées à l'analyse (unicité, domaines de valeurs, règles de gestion) doivent être implémentées au niveau du serveur pour garantir l'intégrité, quel que soit le canal d'accès aux données.",
        "Les tests unitaires vérifient chaque classe et chaque règle de gestion isolément ; les tests d'intégration vérifient la coopération des composants ; la recette fonctionnelle valide le système complet du point de vue de l'utilisateur.",
    ]),
    ("4. Méthodes agiles et qualité", [
        "Les méthodes agiles organisent le développement en itérations courtes avec des livraisons fréquentes et un retour continu des utilisateurs. Le backlog priorisé remplace la spécification exhaustive initiale.",
        "L'intégration continue consiste à compiler et tester le logiciel à chaque modification du code source : elle détecte précocement les régressions et maintient le logiciel en état livrable permanent.",
    ]),
])
print("3 supports générés dans docs/supports_cours/")
