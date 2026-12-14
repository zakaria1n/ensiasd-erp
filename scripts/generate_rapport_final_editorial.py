#!/usr/bin/env python3
"""
Générateur du rapport académique final ENSIASD-ERP (23 pages).
Direction artistique universitaire validée :
  - Page 1 conservée à l'identique depuis docs/rapport/Rapport_Final_ERP_ENSIASD_Logo.pdf
  - Pages 2 à 23 composées en HTML/CSS (Playwright Chromium -> A4 PDF)
  - Palette issue de la couverture : bleu marine #173B58, accent sarcelle #168779, fond blanc #FFFFFF
  - Illustrations hybrides (Nano Banana + logos SVG officiels + tracés vectoriels)
  - Diagrammes UML vectoriels lisibles et grandes captures réelles V2

Sorties :
  - docs/rapport/Rapport_Final_ERP_ENSIASD.pdf (23 pages)
  - docs/rapport/final_previews/page_XX.png (aperçus de contrôle visuel)
"""

from __future__ import annotations

import base64
import json
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright
import fitz

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "docs" / "rapport"
COVER_PDF = OUT_DIR / "Rapport_Final_ERP_ENSIASD_Logo.pdf"
FINAL_PDF = OUT_DIR / "Rapport_Final_ERP_ENSIASD.pdf"

ASSETS_LOGOS = OUT_DIR / "assets" / "logos"
ASSETS_ISO = OUT_DIR / "assets" / "iso"
SCREENSHOTS_V2 = ROOT / "docs" / "screenshots" / "v2"
STATS_PATH = ROOT / "docs" / "stats" / "project_stats.json"

BUILD_DIR = OUT_DIR / "_build_final"
CROPS_DIR = BUILD_DIR / "_crops"
PREVIEWS_DIR = OUT_DIR / "final_previews"


def load_stats() -> dict:
    return json.loads(STATS_PATH.read_text(encoding="utf-8"))


def to_data_uri(path: Path) -> str:
    raw = path.read_bytes()
    ext = path.suffix.lower()
    mime = {
        ".svg": "image/svg+xml",
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
    }[ext]
    return f"data:{mime};base64,{base64.b64encode(raw).decode('ascii')}"


def crop_screenshot(src_name: str, box: tuple[float, float, float, float], tag: str) -> str:
    CROPS_DIR.mkdir(parents=True, exist_ok=True)
    im = Image.open(SCREENSHOTS_V2 / src_name)
    w, h = im.size
    x0, y0, x1, y1 = int(w * box[0]), int(h * box[1]), int(w * box[2]), int(h * box[3])
    out = CROPS_DIR / f"{Path(src_name).stem}_{tag}.png"
    im.crop((x0, y0, x1, y1)).save(out, optimize=True)
    return to_data_uri(out)


def page_chrome(page_num: int, total: int, inner: str) -> str:
    return f"""
    <section class="a4-page" data-page="{page_num}">
      <header class="running-header">
        <span>ENSIASD Taroudant — Projet de fin de module ERP</span>
        <span>Filière MGSI &bull; 2026–2027</span>
      </header>
      <main class="page-body">
        {inner}
      </main>
      <footer class="running-footer">
        <span>BELLAOUI BRAHIM &bull; DAHKOUNE ZAKARIA &bull; SANBOULI MOUNIR</span>
        <span>Page {page_num} / {total}</span>
      </footer>
    </section>
    """


def chap_header(num_label: str, title: str) -> str:
    return f"""
    <div class="chapter-kicker">{num_label}</div>
    <h1 class="chapter-title">{title}</h1>
    <div class="accent-rule"></div>
    """


# ==============================================================================
# PAGE 2 — SOMMAIRE
# ==============================================================================
def build_page_2() -> str:
    entries = [
        ("1.", "Introduction générale", 3, False),
        ("1.1", "Constat initial : limites des fichiers Excel dispersés", 3, True),
        ("1.2", "Apport de l’intégration ERP et démarche adoptée", 3, True),
        ("1.3", "Assistance pédagogique par intelligence artificielle", 3, True),
        ("1.4", "Cadre expérimental et garantie d’isolement", 3, True),
        ("2.", "Cadrage du projet", 4, False),
        ("2.1", "Objectifs métier et périmètre fonctionnel", 4, True),
        ("2.2", "Contraintes d’intégration, livrables et critères de réussite", 4, True),
        ("2.3", "Risques identifiés et organisation prévisionnelle (15 jours)", 4, True),
        ("3.", "Acteurs et analyse des besoins", 5, False),
        ("3.1", "Responsabilités des acteurs et besoins fonctionnels", 5, True),
        ("3.2", "Exigences non fonctionnelles", 5, True),
        ("4.", "Analyse du système existant (AS-IS)", 6, False),
        ("5.", "Solution cible (TO-BE) et Gap Analysis", 7, False),
        ("6.", "Architecture de la solution", 8, False),
        ("7.", "Diagramme de cas d’utilisation", 9, False),
        ("8.", "Modèle de données", 10, False),
        ("9.", "Règles de gestion et sécurité", 11, False),
        ("10.", "Paramétrage des modules standard Odoo", 12, False),
        ("11.", "Développement du module personnalisé", 13, False),
        ("12.", "Espace administration", 14, False),
        ("13.", "Espace professeur", 15, False),
        ("14.", "Espace étudiant (Portail natif /my)", 16, False),
        ("15.", "Architecture et fonctionnement de l’intelligence artificielle", 17, False),
        ("16.", "Résultats et évaluation de l’intelligence artificielle", 18, False),
        ("17.", "Migration : préparation et nettoyage des données", 19, False),
        ("18.", "Migration : importation et résultats", 20, False),
        ("19.", "Tests et recette", 21, False),
        ("20.", "Déploiement, formation et conduite du changement", 22, False),
        ("21.", "Conclusion, répartition et code source", 23, False),
    ]
    rows_html = []
    for code, label, pg, sub in entries:
        cls = "toc-sub" if sub else "toc-chap"
        rows_html.append(
            f'<div class="{cls}">'
            f'<span class="toc-code">{code}</span>'
            f'<span class="toc-label">{label}</span>'
            f'<span class="toc-dots"></span>'
            f'<span class="toc-page">{pg}</span>'
            f'</div>'
        )
    inner = (
        chap_header("Table des matières", "Sommaire")
        + '<div class="toc-list">'
        + "\n".join(rows_html)
        + "</div>"
    )
    return page_chrome(2, 23, inner)


# ==============================================================================
# PAGE 3 — INTRODUCTION GÉNÉRALE (VALIDATED PROTOTYPE)
# ==============================================================================
def build_page_3(stats: dict) -> str:
    etudiants = stats.get("etudiants", 40)
    professeurs = stats.get("professeurs", 10)
    modules = stats.get("modules", 12)
    notes_total = stats.get("notes_total_base", 635)

    inner = f"""
    {chap_header("Chapitre 1", "Introduction générale")}
    <p class="lead-paragraph">
      Dans le cadre de l’étude de cas simulée retenue pour l’année universitaire <strong>2026–2027</strong>,
      la direction de l’École Nationale Supérieure de l’Intelligence Artificielle et Sciences des Données
      (<strong>ENSIASD Taroudant</strong>, Université Ibn Zohr) entreprend la modernisation de sa gestion
      académique sous <strong>Odoo 20 Community</strong>. L’ensemble du périmètre modélisé — deux filières
      d’ingénieurs (<em>MGSI</em>, Management et Gouvernance des Systèmes d’Information, et <em>SDBDIA</em>,
      Systèmes Distribués, Big Data et Intelligence Artificielle), {etudiants} étudiants,
      {professeurs} professeurs, {modules} modules et {notes_total} enregistrements de notes — repose sur
      un jeu de données fictif conçu pour reproduire fidèlement les contraintes d’un établissement réel.
    </p>

    <h2 class="section-title">1.1 Constat initial : limites des fichiers Excel dispersés</h2>
    <p>
      Dans le fonctionnement initial simulé, la scolarité et les enseignants gèrent leurs activités au moyen de
      sept classeurs Excel indépendants couvrant les étudiants, les professeurs, les modules et filières, les
      horaires d’enseignement, les calendriers de contrôles et d’examens, ainsi que les feuilles de notes. En
      l’absence d’identifiants relationnels contrôlés et de synchronisation, cette organisation cloisonnée
      engendre des saisies redondantes, des formats hétérogènes sur les dates et numéros de téléphone, et des
      doublons de matricules difficiles à détecter.
    </p>
    <p>
      Sur le plan opérationnel, la planification manuelle ne prévient pas les chevauchements de salles,
      d’enseignants ou de surveillants lors de la programmation des cours et des examens. Par ailleurs, la
      circulation bureautique des relevés de notes expose les résultats à des erreurs de formule lors du calcul
      des moyennes et fragilise la confidentialité entre profils.
    </p>

    <h2 class="section-title">1.2 Apport de l’intégration ERP et démarche adoptée</h2>
    <p>
      L’adoption d’Odoo 20 substitue à ces échanges fragmentés un référentiel transactionnel unique adossé à
      PostgreSQL 16, dans lequel les règles métier s’appliquent dès la saisie. La démarche associe le
      paramétrage de quatre modules standard — <em>Contacts</em>, <em>Calendrier</em>, <em>Employés</em> et
      <em>Portail</em> — au développement du module dédié <code>ensiasd_school</code>, articulé autour de trois
      espaces cloisonnés : back-office complet pour l’administration, vue ciblée par module pour les professeurs
      et portail web en lecture seule pour les étudiants.
    </p>
    <p>
      Le projet couvre l’ensemble du cycle ERP : cadrage des besoins, étude AS-IS / TO-BE et analyse des écarts
      (<em>Gap Analysis</em>), conception UML et relationnelle, nettoyage et reprise traçable des sept classeurs
      Excel, ainsi que la validation par 38 tests automatisés et une recette interactive multi-profils.
    </p>

    <h2 class="section-title">1.3 Assistance pédagogique par intelligence artificielle</h2>
    <p>
      En complément de la gestion administrative, le système intègre une chaîne de synthèse automatique des
      supports de cours PDF reposant sur Google Gemini. Lorsqu’un professeur dépose un polycopié au format PDF
      et déclenche la génération, le traitement s’exécute en arrière-plan pour produire un résumé structuré
      en cinq rubriques pédagogiques. Une étape explicite de relecture et de validation par l’enseignant reste
      obligatoire avant toute mise à disposition sur le portail étudiant de la filière concernée.
    </p>

    <h2 class="section-title">1.4 Cadre expérimental et garantie d’isolement</h2>
    <div class="editorial-note">
      Le système est exécuté localement sur poste Windows via une instance Odoo 20 dédiée sur le port
      <strong>8070</strong>, reliée exclusivement à la base <code>ensiasd_erp</code> (complétée par la base
      de tests <code>ensiasd_erp_test</code>). Ce cloisonnement garantit la préservation intégrale du service
      Odoo préexistant sur le port 8069 et des bases historiques (<code>TP_zakaria</code>, <code>ensiasdt1</code>),
      sans aucun déploiement sur l’infrastructure réelle de l’ENSIASD.
    </div>
    """
    return page_chrome(3, 23, inner)


# ==============================================================================
# PAGE 4 — CADRAGE DU PROJET
# ==============================================================================
def build_page_4() -> str:
    inner = f"""
    {chap_header("Chapitre 2", "Cadrage du projet")}
    <p>
      Le cadrage fixe les objectifs opérationnels, les frontières fonctionnelles et les contraintes techniques
      à respecter sur l’environnement Windows existant. Il formalise également les livrables attendus et une
      organisation prévisionnelle indicative sur quinze jours.
    </p>

    <h2 class="section-title">2.1 Objectifs métier et périmètre fonctionnel</h2>
    <table class="acad-table compact-table">
      <thead>
        <tr>
          <th style="width:24%;">Dimension</th>
          <th>Contenu retenu pour la simulation 2026–2027</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><strong>Objectifs métier</strong></td>
          <td>Centraliser le référentiel académique ; prévenir les doublons de matricules et les conflits
          d’horaires ou de surveillances ; automatiser le calcul pondéré des notes finales (40 % contrôle +
          60 % examen, paramétrable) ; distinguer l’absence (<code>AB</code>) d’un zéro ; assister
          l’apprentissage par des résumés IA relus par les enseignants.</td>
        </tr>
        <tr>
          <td><strong>Périmètre inclus</strong></td>
          <td>2 filières (MGSI, SDBDIA), 12 modules, 40 étudiants, 10 professeurs, 12 séances datées,
          11 contrôles, 11 examens, 42 surveillances, 635 notes en base, supports PDF et 3 résumés IA
          publiés, 3 espaces utilisateurs distincts, reprise complète des 7 classeurs Excel et 38 tests
          automatisés.</td>
        </tr>
        <tr>
          <td><strong>Exclusions assumées</strong></td>
          <td>Aucune préinscription en ligne publique, ni gestion comptable ou des bourses, ni reconnaissance
          optique (OCR) sur PDF scannés, ni déploiement sur les serveurs réels de l’ENSIASD, ni comparatif
          payant multi-fournisseurs.</td>
        </tr>
      </tbody>
    </table>

    <h2 class="section-title">2.2 Contraintes d’intégration, livrables et critères de réussite</h2>
    <p>
      L’intégration respecte quatre contraintes impératives : conservation d’Odoo 20 natif sous Windows sans
      conteneurisation, interdiction de modifier le code cœur d’Odoo ou les bases préexistantes, figement en
      lecture seule des sept fichiers Excel bruts, et gestion des secrets exclusivement par variables
      d’environnement hors dépôt Git. L’interface complète est délivrée en langue française.
    </p>
    <p>
      Les livrables regroupent le module personnalisé <code>ensiasd_school</code>, les scripts de profilage,
      nettoyage et importation ORM accompagnés de leurs journaux de réconciliation, la suite de 38 tests
      automatisés, les guides utilisateurs par profil ainsi que le présent rapport académique. Le succès est
      validé par le fonctionnement bout en bout des trois profils, le respect des 20 règles métier, la
      réconciliation chiffrée exacte de la migration et la consultation sur le portail des trois résumés
      générés sous Google Gemini.
    </p>

    <h2 class="section-title">2.3 Risques identifiés et organisation prévisionnelle (15 jours)</h2>
    <table class="acad-table compact-table">
      <thead>
        <tr>
          <th style="width:16%;">Phase</th>
          <th style="width:11%;">Horizon</th>
          <th>Activités prévues et parades associées aux risques majeurs</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><strong>1. Cadrage</strong></td>
          <td>J1 – J3</td>
          <td>Analyse du cahier des charges, isolation stricte sur port 8070 (<code>dbfilter</code> dédié)
          et paramétrage initial des briques Contacts, Calendrier, Employés et Portail.</td>
        </tr>
        <tr>
          <td><strong>2. Réalisation</strong></td>
          <td>J4 – J8</td>
          <td>Modélisation métier, contrôle unifié des conflits horaires/surveillances, calcul pondéré 40/60,
          tableaux de bord et cloisonnement du portail étudiant <code>/my</code>.</td>
        </tr>
        <tr>
          <td><strong>3. Migration &amp; IA</strong></td>
          <td>J9 – J11</td>
          <td>Profilage et nettoyage traçable des 7 fichiers Excel (rejets motivés), import ORM idempotent,
          bascule Google Gemini et gestion des erreurs réseau transitoires.</td>
        </tr>
        <tr>
          <td><strong>4. Recette</strong></td>
          <td>J12 – J15</td>
          <td>Exécution des 38 tests sur base séparée, recette interactive multi-profils, vérification
          d’absence de secrets et finalisation du dossier documentaire.</td>
        </tr>
      </tbody>
    </table>
    <p class="table-footnote">
      Note : ce calendrier présente la structuration prévisionnelle du projet sur quinze jours et ne constitue
      pas un relevé horodaté du temps effectif passé par chaque étudiant.
    </p>
    """
    return page_chrome(4, 23, inner)


# ==============================================================================
# PAGE 5 — ACTEURS ET ANALYSE DES BESOINS
# ==============================================================================
def build_page_5() -> str:
    inner = f"""
    {chap_header("Chapitre 3", "Acteurs et analyse des besoins")}
    <p>
      L’expression des besoins distingue trois profils utilisateurs opérationnels dans Odoo, complétés par
      le rôle de l’équipe d’intégration chargée de la reprise initiale des données et de la recette du système.
    </p>

    <h2 class="section-title">3.1 Responsabilités et besoins fonctionnels par acteur</h2>
    <table class="acad-table">
      <thead>
        <tr>
          <th style="width:20%;">Acteur</th>
          <th style="width:36%;">Rôle organisationnel</th>
          <th style="width:44%;">Besoins fonctionnels prioritaires</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><strong>Administration scolarité</strong></td>
          <td>Pilote le référentiel académique (années, filières, modules, inscriptions), l’organisation des
          emplois du temps et examens, ainsi que la validation finale des résultats.</td>
          <td>Créer et importer étudiants et professeurs sans doublon ; planifier séances, contrôles, examens
          et surveillances sans chevauchement ; lancer le calcul 40/60 et suivre les indicateurs par filière.</td>
        </tr>
        <tr>
          <td><strong>Professeur</strong></td>
          <td>Assure ses séances d’enseignement et ses surveillances, évalue les étudiants de ses modules
          et met à disposition des supports synthétisés.</td>
          <td>Consulter son planning et ses modules affectés ; saisir et corriger les notes de contrôle et
          d’examen ; déposer des supports PDF, déclencher l’IA, relire et publier les résumés.</td>
        </tr>
        <tr>
          <td><strong>Étudiant</strong><br/><span class="muted">(Portail /my)</span></td>
          <td>Consulte en autonomie son organisation hebdomadaire, ses notes individuelles et les ressources
          pédagogiques de sa filière sans accéder au back-office Odoo.</td>
          <td>Visualiser son emploi du temps daté et les évaluations de sa filière ; consulter ses notes,
          appréciations et moyenne en lecture seule ; télécharger les PDF et lire les résumés IA publiés.</td>
        </tr>
        <tr>
          <td><strong>Équipe d’intégration</strong><br/><span class="muted">(Trinôme)</span></td>
          <td>Réalise le cadrage, l’analyse des écarts, la configuration standard, le module spécifique, la
          migration des 7 classeurs et les tests.</td>
          <td>Disposer de scripts Python/ORM reproductibles et idempotents, d’une traçabilité exhaustive des
          anomalies nettoyées/rejetées et d’une batterie de tests automatisés.</td>
        </tr>
      </tbody>
    </table>

    <h2 class="section-title">3.2 Exigences non fonctionnelles</h2>
    <table class="acad-table">
      <thead>
        <tr>
          <th style="width:25%;">Exigence</th>
          <th>Traduction fonctionnelle et niveau de vérification retenu</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><strong>Sécurité &amp; cloisonnement</strong></td>
          <td>Droits d’accès et domaines appliqués côté serveur (groupes, règles d’accès et gardes métier),
          complétés par un portail étudiant isolé ; vérifiés par 13 tests de sécurité automatisés et une recette
          multi-comptes.</td>
        </tr>
        <tr>
          <td><strong>Fiabilité &amp; intégrité</strong></td>
          <td>Unicité des matricules et des notes par contrainte relationnelle, contrôle des bornes [0, 20],
          blocage automatique des conflits horaires et rejet explicite des notes sur évaluations absentes (RG-18).</td>
        </tr>
        <tr>
          <td><strong>Ergonomie &amp; langue</strong></td>
          <td>Interface entièrement francisée, tableaux de bord dédiés Administration et Professeur, et vues
          adaptées (liste, calendrier, kanban, pivot et graphique).</td>
        </tr>
        <tr>
          <td><strong>Confidentialité IA</strong></td>
          <td>Aucune donnée personnelle d’étudiant transmise au fournisseur IA externe ; clé API stockée hors
          Git dans <code>.env</code> et utilisée uniquement pour l’authentification HTTPS.</td>
        </tr>
        <tr>
          <td><strong>Maintenabilité</strong></td>
          <td>Organisation modulaire claire par entité métier, fournisseur IA interchangeable par contrat dédié
          et documentation alignée sur l’état final livré.</td>
        </tr>
      </tbody>
    </table>
    """
    return page_chrome(5, 23, inner)


# ==============================================================================
# PAGE 6 — ANALYSE AS-IS (HYBRID NANO BANANA + EXCEL LOGO)
# ==============================================================================
def build_page_6() -> str:
    img_asis = to_data_uri(ASSETS_ISO / "asis_dispersed.png")
    logo_excel = to_data_uri(ASSETS_LOGOS / "excel_logo.svg")

    asis_svg = f"""
    <svg viewBox="0 0 1044 430" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg"
         style="display:block; background:#FFFFFF;">
      <image href="{img_asis}" x="252" y="20" width="540" height="191" preserveAspectRatio="xMidYMid meet"/>

      <!-- Authentic Microsoft Excel logo + centered role summary cleanly separated from desks -->
      <image href="{logo_excel}" x="344" y="236" width="38" height="38" preserveAspectRatio="xMidYMid meet"/>
      <text x="392" y="253" font-family="Segoe UI, sans-serif" font-size="13" font-weight="700" fill="#173B58">
        7 classeurs Excel dispersés
      </text>
      <text x="392" y="270" font-family="Segoe UI, sans-serif" font-size="11" fill="#536B7B">
        586 lignes brutes sans synchronisation automatique
      </text>

      <!-- Left actor callout (strictly left of desk scene x < 245) -->
      <text x="22" y="68" font-family="Segoe UI, sans-serif" font-size="13" font-weight="700" fill="#173B58">
        Administration scolarité
      </text>
      <text x="22" y="86" font-family="Segoe UI, sans-serif" font-size="11" fill="#465866">
        Saisies répétées sur classeurs séparés
      </text>
      <text x="22" y="102" font-family="Segoe UI, sans-serif" font-size="11" fill="#465866">
        Aucun blocage des conflits horaires
      </text>
      <line x1="210" y1="112" x2="254" y2="122" stroke="#AFC2CF" stroke-width="1" stroke-dasharray="3,3"/>

      <!-- Right actors callout (right-aligned strictly right of desk scene x > 798) -->
      <text x="1022" y="68" text-anchor="end" font-family="Segoe UI, sans-serif" font-size="13" font-weight="700" fill="#173B58">
        Enseignants &amp; Étudiants
      </text>
      <text x="1022" y="86" text-anchor="end" font-family="Segoe UI, sans-serif" font-size="11" fill="#465866">
        Échanges manuels de feuilles de notes
      </text>
      <text x="1022" y="102" text-anchor="end" font-family="Segoe UI, sans-serif" font-size="11" fill="#465866">
        Diffusion de supports sans synthèse
      </text>
      <line x1="834" y1="112" x2="790" y2="122" stroke="#AFC2CF" stroke-width="1" stroke-dasharray="3,3"/>

      <!-- Bottom key pathologies bar (clean typographic markers, zero cards) -->
      <line x1="28" y1="316" x2="1016" y2="316" stroke="#E4ECF1" stroke-width="1"/>
      <circle cx="44" cy="346" r="4" fill="#C85A53"/>
      <text x="58" y="344" font-family="Segoe UI, sans-serif" font-size="12" font-weight="700" fill="#173B58">
        Doublons &amp; hétérogénéité
      </text>
      <text x="58" y="361" font-family="Segoe UI, sans-serif" font-size="10.8" fill="#465866">
        Matricules dupliqués, dates et indicatifs mixtes, codes filières erronés.
      </text>

      <circle cx="386" cy="346" r="4" fill="#C85A53"/>
      <text x="400" y="344" font-family="Segoe UI, sans-serif" font-size="12" font-weight="700" fill="#173B58">
        Conflits non contrôlés
      </text>
      <text x="400" y="361" font-family="Segoe UI, sans-serif" font-size="10.8" fill="#465866">
        Chevauchements de salles et de surveillances invisibles avant saisie.
      </text>

      <circle cx="722" cy="346" r="4" fill="#C85A53"/>
      <text x="736" y="344" font-family="Segoe UI, sans-serif" font-size="12" font-weight="700" fill="#173B58">
        Notes fragiles &amp; non isolées
      </text>
      <text x="736" y="361" font-family="Segoe UI, sans-serif" font-size="10.8" fill="#465866">
        Valeurs hors bornes, absences non typées et absence d’historique.
      </text>

      <text x="522" y="405" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="10.8"
            font-style="italic" fill="#536B7B">
        Étude de cas simulée : chaque classeur évolue isolément sans garantie d’intégrité référentielle.
      </text>
    </svg>
    """

    inner = f"""
    {chap_header("Chapitre 4", "Analyse du système existant (AS-IS)")}
    <p>
      Dans cette étude de cas simulée, le fonctionnement initial de l’ENSIASD Taroudant repose sur sept
      classeurs Excel autonomes. La figure ci-dessous illustre l’absence de référentiel centralisé et les
      ruptures de synchronisation entre la scolarité, les enseignants et les étudiants.
    </p>

    <figure class="diagram-figure compact-fig">
      <div class="diagram-canvas" style="height:74mm;">
        {asis_svg}
      </div>
      <figcaption class="figure-caption">
        <strong>Figure 1 —</strong> Situation initiale (AS-IS) : dispersion des sept classeurs Excel, échanges
        manuels et défauts de synchronisation entre acteurs.
      </figcaption>
    </figure>

    <h2 class="section-title">4.1 Inventaire des sept classeurs et anomalies réelles relevées</h2>
    <table class="acad-table compact-table">
      <thead>
        <tr>
          <th style="width:27%;">Classeur Excel (data/v2)</th>
          <th style="width:9%;">Lignes</th>
          <th style="width:64%;">Anomalies représentatives identifiées avant migration</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><code>Etudiants.xlsx</code></td>
          <td>41</td>
          <td>Doublon sur <code>E2026005</code>, courriel absent (L28), filière erronée « MGSI-II » (L36),
          format téléphonique <code>+212</code> et date pointée <code>30.06.2005</code>.</td>
        </tr>
        <tr>
          <td><code>Professeurs.xlsx</code></td>
          <td>11</td>
          <td>Doublon sur <code>P002</code> (L3 &amp; L12), ancien code module inconnu « GI-101 » (L4) et
          casse hétérogène des adresses électroniques.</td>
        </tr>
        <tr>
          <td><code>Modules_Filieres.xlsx</code></td>
          <td>13</td>
          <td>Module orphelin <code>MGS-999</code> affecté à une filière inconnue <code>XX9</code>,
          coefficient manquant et année au format <code>2026/2027</code>.</td>
        </tr>
        <tr>
          <td><code>Horaires_Enseignement.xlsx</code></td>
          <td>15</td>
          <td>Conflit horaire pour <code>P001</code> le lundi matin, horaire inversé (<code>19:00→18:00</code>)
          et enseignant inexistant <code>P099</code>.</td>
        </tr>
        <tr>
          <td><code>Calendrier_Controles.xlsx</code></td>
          <td>13</td>
          <td>Évaluation sur module inconnu <code>MGS-999</code>, surveillant inexistant <code>P099</code>
          et référence <code>CT-MGS-102</code> dupliquée.</td>
        </tr>
        <tr>
          <td><code>Calendrier_Examens.xlsx</code></td>
          <td>13</td>
          <td>Professeur responsable manquant sur <code>EX-SDB-203</code> et conflit de surveillance simultané
          pour <code>P007</code> (RG-10).</td>
        </tr>
        <tr>
          <td><code>Notes.xlsx</code></td>
          <td>480</td>
          <td>Notes hors bornes (<code>25</code> et <code>-3</code>), cellule vide, absence notée « AB » (L100),
          étudiant inconnu et incohérence de filière (<code>E2026020</code> en MGSI sur module SDBDIA).</td>
        </tr>
      </tbody>
    </table>
    """
    return page_chrome(6, 23, inner)


# ==============================================================================
# PAGE 7 — SOLUTION TO-BE ET GAP ANALYSIS (HYBRID NANO BANANA + ODOO LOGO)
# ==============================================================================
def build_page_7() -> str:
    img_tobe = to_data_uri(ASSETS_ISO / "tobe_centralized.png")
    logo_odoo = to_data_uri(ASSETS_LOGOS / "odoo_logo.svg")

    tobe_svg = f"""
    <svg viewBox="0 0 1044 430" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg"
         style="display:block; background:#FFFFFF;">
      <!-- Central unified TO-BE isometric visual -->
      <image href="{img_tobe}" x="304" y="10" width="436" height="395" preserveAspectRatio="xMidYMid meet"/>

      <!-- Authentic Odoo logo placed right inside the blank white central circular pedestal -->
      <image href="{logo_odoo}" x="466" y="160" width="112" height="36" preserveAspectRatio="xMidYMid meet"/>
      <text x="522" y="206" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="10.2"
            font-weight="700" fill="#173B58">Référentiel unique</text>

      <!-- Clean role callouts positioned beside each converging workstation -->
      <text x="292" y="68" text-anchor="end" font-family="Segoe UI, sans-serif" font-size="13" font-weight="700" fill="#173B58">
        Administration scolarité
      </text>
      <text x="292" y="86" text-anchor="end" font-family="Segoe UI, sans-serif" font-size="11" fill="#465866">
        Référentiel central, plannings
      </text>
      <text x="292" y="102" text-anchor="end" font-family="Segoe UI, sans-serif" font-size="11" fill="#465866">
        sans conflit et calcul 40/60
      </text>

      <text x="752" y="68" text-anchor="start" font-family="Segoe UI, sans-serif" font-size="13" font-weight="700" fill="#168779">
        Professeur
      </text>
      <text x="752" y="86" text-anchor="start" font-family="Segoe UI, sans-serif" font-size="11" fill="#465866">
        Saisie des notes de ses modules,
      </text>
      <text x="752" y="102" text-anchor="start" font-family="Segoe UI, sans-serif" font-size="11" fill="#465866">
        dépôt PDF, relecture et publication IA
      </text>

      <text x="688" y="346" text-anchor="start" font-family="Segoe UI, sans-serif" font-size="13" font-weight="700" fill="#245C80">
        Étudiant (Portail /my)
      </text>
      <text x="688" y="364" text-anchor="start" font-family="Segoe UI, sans-serif" font-size="11" fill="#465866">
        Consultation en lecture seule : emploi du temps,
      </text>
      <text x="688" y="380" text-anchor="start" font-family="Segoe UI, sans-serif" font-size="11" fill="#465866">
        relevé de notes, supports et résumés publiés
      </text>
    </svg>
    """

    inner = f"""
    {chap_header("Chapitre 5", "Solution cible (TO-BE) et Gap Analysis")}
    <p>
      La solution cible unifie l’ensemble des données scolaires dans Odoo 20 autour d’une base unique. Chaque
      acteur interagit avec le même référentiel à travers des droits différenciés garantissant l’intégrité des
      plannings, la fiabilité des notes et la confidentialité des résultats.
    </p>

    <figure class="diagram-figure compact-fig">
      <div class="diagram-canvas" style="height:71mm;">
        {tobe_svg}
      </div>
      <figcaption class="figure-caption">
        <strong>Figure 2 —</strong> Solution cible (TO-BE) : convergence des trois profils vers un noyau Odoo 20
        centralisé à droits différenciés.
      </figcaption>
    </figure>

    <h2 class="section-title">5.1 Gap Analysis : couverture standard Odoo et développements retenus</h2>
    <table class="acad-table compact-table">
      <thead>
        <tr>
          <th style="width:19%;">Besoin métier</th>
          <th style="width:24%;">Standard Odoo 20</th>
          <th style="width:26%;">Écart constaté (Gap)</th>
          <th style="width:31%;">Solution retenue</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><strong>Annuaire étudiants &amp; professeurs</strong></td>
          <td>Contacts (<code>res.partner</code>) et Employés (<code>hr.employee</code>).</td>
          <td>Absence d’attributs académiques (matricule, filière, groupe, grade).</td>
          <td>Paramétrage Contacts/RH synchronisé avec les fiches scolaires.</td>
        </tr>
        <tr>
          <td><strong>Filières &amp; modules</strong></td>
          <td>Aucun objet LMD ou cycle d’ingénieur natif adapté.</td>
          <td>Absence de structure année, filière, module et coefficients.</td>
          <td>Modèles spécifiques dédiés au référentiel ENSIASD.</td>
        </tr>
        <tr>
          <td><strong>Emplois du temps &amp; surveillances</strong></td>
          <td>Calendrier générique (<code>calendar.event</code>).</td>
          <td>Aucun blocage des conflits salle, professeur ou filière.</td>
          <td>Synchronisation Calendrier + moteur unifié de contrôle horaire.</td>
        </tr>
        <tr>
          <td><strong>Contrôles, examens &amp; notes</strong></td>
          <td>Aucune gestion académique native des épreuves et notes.</td>
          <td>Écart complet sur bornes [0, 20], absences AB et verrou 40/60.</td>
          <td>Développement dédié des évaluations, notes et calcul protégé.</td>
        </tr>
        <tr>
          <td><strong>Espace étudiant</strong></td>
          <td>Portail web natif (<code>/my</code>) extensible.</td>
          <td>Pas de pages académiques pour notes, EDT et ressources.</td>
          <td>Paramétrage Portail + vues dédiées en lecture seule par filière.</td>
        </tr>
        <tr>
          <td><strong>Synthèse IA des supports PDF</strong></td>
          <td>Pièces jointes et messagerie interne.</td>
          <td>Extraction PDF, file asynchrone IA et circuit de relecture absents.</td>
          <td>Gestion des supports, service Gemini pluggable et validation prof.</td>
        </tr>
      </tbody>
    </table>
    <p class="table-footnote">
      Justification : Odoo couvrant déjà annuaire, agenda partagé, dossiers RH et portail web, ces briques ont été
      paramétrées plutôt que recréées ; l’effort spécifique s’est concentré sur la logique scolaire et la chaîne IA.
    </p>
    """
    return page_chrome(7, 23, inner)


# ==============================================================================
# PAGE 8 — ARCHITECTURE DE LA SOLUTION (VALIDATED PROTOTYPE)
# ==============================================================================
def build_page_8(stats: dict) -> str:
    img_users = to_data_uri(ASSETS_ISO / "users_workstations.png")
    img_erp = to_data_uri(ASSETS_ISO / "erp_core.png")
    img_storage = to_data_uri(ASSETS_ISO / "storage_db_pdf.png")

    logo_odoo = to_data_uri(ASSETS_LOGOS / "odoo_logo.svg")
    logo_pg = to_data_uri(ASSETS_LOGOS / "postgresql_logo.svg")
    logo_gemini = to_data_uri(ASSETS_LOGOS / "gemini_logo.svg")
    icon_gemini = to_data_uri(ASSETS_LOGOS / "gemini_icon.svg")

    arch_svg = f"""
    <svg viewBox="0 0 1044 760" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg"
         style="display:block; background:#FFFFFF;">
      <defs>
        <marker id="arrow-navy" viewBox="0 0 10 10" refX="8.5" refY="5"
                markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
          <path d="M 0 1.2 L 9 5 L 0 8.8 z" fill="#173B58"/>
        </marker>
        <marker id="arrow-teal" viewBox="0 0 10 10" refX="8.5" refY="5"
                markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
          <path d="M 0 1.2 L 9 5 L 0 8.8 z" fill="#168779"/>
        </marker>
      </defs>

      <line x1="18" y1="24" x2="1026" y2="24" stroke="#E4ECF1" stroke-width="1"/>
      <text x="20" y="16" font-family="Segoe UI, sans-serif" font-size="11" font-weight="700"
            letter-spacing="1.4" fill="#536B7B">1. UTILISATEURS &amp; NAVIGATEURS WEB</text>
      <text x="1024" y="16" text-anchor="end" font-family="Segoe UI, sans-serif" font-size="10.5"
            fill="#536B7B">Accès HTTP local — 127.0.0.1:8070</text>

      <image href="{img_users}" x="24" y="30" width="318" height="248" preserveAspectRatio="xMidYMid meet"/>

      <line x1="146" y1="66" x2="395" y2="66" stroke="#AFC2CF" stroke-width="1" stroke-dasharray="3,3"/>
      <circle cx="395" cy="66" r="2.8" fill="#173B58"/>
      <text x="408" y="63" font-family="Segoe UI, sans-serif" font-size="13.5" font-weight="700" fill="#173B58">
        Administration scolarité
      </text>
      <text x="408" y="81" font-family="Segoe UI, sans-serif" font-size="11.5" fill="#465866">
        Back-office complet : référentiels, emplois du temps, évaluations, calcul 40/60 et KPI.
      </text>

      <line x1="240" y1="136" x2="395" y2="136" stroke="#AFC2CF" stroke-width="1" stroke-dasharray="3,3"/>
      <circle cx="395" cy="136" r="2.8" fill="#168779"/>
      <text x="408" y="133" font-family="Segoe UI, sans-serif" font-size="13.5" font-weight="700" fill="#173B58">
        Professeur
      </text>
      <text x="408" y="151" font-family="Segoe UI, sans-serif" font-size="11.5" fill="#465866">
        Espace ciblé sur ses modules : saisie des notes, dépôt PDF, lancement, relecture et publication IA.
      </text>

      <line x1="330" y1="208" x2="395" y2="208" stroke="#AFC2CF" stroke-width="1" stroke-dasharray="3,3"/>
      <circle cx="395" cy="208" r="2.8" fill="#245C80"/>
      <text x="408" y="205" font-family="Segoe UI, sans-serif" font-size="13.5" font-weight="700" fill="#173B58">
        Étudiant (Portail web /my)
      </text>
      <text x="408" y="223" font-family="Segoe UI, sans-serif" font-size="11.5" fill="#465866">
        Consultation en lecture seule : emploi du temps daté, notes personnelles, supports et résumés publiés.
      </text>

      <line x1="18" y1="292" x2="670" y2="292" stroke="#E4ECF1" stroke-width="1"/>
      <text x="330" y="284" font-family="Segoe UI, sans-serif" font-size="11" font-weight="700"
            letter-spacing="1.4" fill="#536B7B">2. SERVEUR APPLICATIF LOCAL (WINDOWS NATIF)</text>

      <line x1="142" y1="264" x2="142" y2="352" stroke="#173B58" stroke-width="1.8"
            marker-end="url(#arrow-navy)" marker-start="url(#arrow-navy)"/>
      <rect x="150" y="298" width="165" height="20" fill="#FFFFFF"/>
      <text x="154" y="313" font-family="Segoe UI, sans-serif" font-size="11" font-weight="600" fill="#173B58">
        Requêtes HTTP / Portail /my
      </text>

      <image href="{logo_odoo}" x="20" y="302" width="92" height="28" preserveAspectRatio="xMinYMid meet"/>
      <text x="20" y="341" font-family="Segoe UI, sans-serif" font-size="10.2" font-weight="600" fill="#536B7B">
        Odoo 20 Community
      </text>
      <text x="20" y="355" font-family="Segoe UI, sans-serif" font-size="9.8" fill="#536B7B">
        Port local 8070 (isolé)
      </text>

      <image href="{img_erp}" x="32" y="364" width="228" height="194" preserveAspectRatio="xMidYMid meet"/>

      <line x1="226" y1="414" x2="278" y2="390" stroke="#AFC2CF" stroke-width="1"/>
      <text x="286" y="388" font-family="Segoe UI, sans-serif" font-size="12.8" font-weight="700" fill="#173B58">
        Modules standard paramétrés
      </text>
      <text x="286" y="405" font-family="Segoe UI, sans-serif" font-size="11" fill="#465866">
        Contacts, Calendrier (évaluations), Employés (RH), Portail.
      </text>

      <line x1="258" y1="448" x2="278" y2="448" stroke="#168779" stroke-width="1.3"/>
      <text x="286" y="445" font-family="Segoe UI, sans-serif" font-size="12.8" font-weight="700" fill="#168779">
        Module personnalisé ensiasd_school
      </text>
      <text x="286" y="462" font-family="Segoe UI, sans-serif" font-size="11" fill="#465866">
        20 règles métier, conflits datés, calcul 40/60, sécurité par rôle.
      </text>

      <line x1="226" y1="486" x2="278" y2="508" stroke="#AFC2CF" stroke-width="1"/>
      <text x="286" y="505" font-family="Segoe UI, sans-serif" font-size="12.8" font-weight="700" fill="#173B58">
        Service de synthèse IA asynchrone
      </text>
      <text x="286" y="522" font-family="Segoe UI, sans-serif" font-size="11" fill="#465866">
        Extraction PDF, file d’attente en arrière-plan, relecture.
      </text>

      <line x1="696" y1="286" x2="696" y2="742" stroke="#CBD8E0" stroke-width="1.2" stroke-dasharray="6,4"/>
      <text x="712" y="284" font-family="Segoe UI, sans-serif" font-size="11" font-weight="700"
            letter-spacing="1.4" fill="#536B7B">4. SERVICE IA EXTERNE (HTTPS)</text>
      <line x1="712" y1="292" x2="1026" y2="292" stroke="#E4ECF1" stroke-width="1"/>

      <line x1="595" y1="510" x2="732" y2="510" stroke="#168779" stroke-width="1.8" stroke-dasharray="5,3"
            marker-start="url(#arrow-teal)" marker-end="url(#arrow-teal)"/>
      <rect x="615" y="482" width="102" height="22" fill="#FFFFFF"/>
      <text x="666" y="497" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="10.5"
            font-weight="700" fill="#168779">API HTTPS</text>
      <text x="666" y="527" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="9.8"
            fill="#536B7B">Clé .env hors Git</text>

      <image href="{icon_gemini}" x="742" y="346" width="44" height="44" preserveAspectRatio="xMidYMid meet"/>
      <image href="{logo_gemini}" x="796" y="342" width="160" height="52" preserveAspectRatio="xMinYMid meet"/>

      <text x="742" y="422" font-family="Segoe UI, sans-serif" font-size="13.5" font-weight="700" fill="#173B58">
        Google Gemini
      </text>
      <text x="742" y="440" font-family="Segoe UI, sans-serif" font-size="11.5" fill="#465866">
        Modèle : gemini-3.5-flash-lite
      </text>
      <text x="742" y="476" font-family="Segoe UI, sans-serif" font-size="11.3" fill="#465866">
        &bull; Reçoit uniquement le texte extrait du cours
      </text>
      <text x="742" y="495" font-family="Segoe UI, sans-serif" font-size="11.3" fill="#465866">
        &bull; Aucune donnée personnelle d’étudiant transmise
      </text>
      <text x="742" y="514" font-family="Segoe UI, sans-serif" font-size="11.3" fill="#465866">
        &bull; Retourne un résumé structuré en 5 rubriques
      </text>
      <text x="742" y="533" font-family="Segoe UI, sans-serif" font-size="11.3" fill="#465866">
        &bull; Publication conditionnée à l’accord du professeur
      </text>

      <line x1="18" y1="576" x2="670" y2="576" stroke="#E4ECF1" stroke-width="1"/>
      <text x="330" y="568" font-family="Segoe UI, sans-serif" font-size="11" font-weight="700"
            letter-spacing="1.4" fill="#536B7B">3. PERSISTANCE LOCALE &amp; STOCKAGE PDF</text>

      <line x1="142" y1="556" x2="142" y2="606" stroke="#173B58" stroke-width="1.8"
            marker-start="url(#arrow-navy)" marker-end="url(#arrow-navy)"/>
      <rect x="150" y="576" width="144" height="18" fill="#FFFFFF"/>
      <text x="154" y="589" font-family="Segoe UI, sans-serif" font-size="10.8" font-weight="600" fill="#173B58">
        ORM Odoo &amp; Fichiers PDF
      </text>

      <image href="{img_storage}" x="38" y="604" width="212" height="152" preserveAspectRatio="xMidYMid meet"/>

      <image href="{logo_pg}" x="280" y="608" width="44" height="44" preserveAspectRatio="xMidYMid meet"/>
      <text x="336" y="624" font-family="Segoe UI, sans-serif" font-size="13" font-weight="700" fill="#173B58">
        PostgreSQL 16 — Base isolée ensiasd_erp
      </text>
      <text x="336" y="641" font-family="Segoe UI, sans-serif" font-size="10.8" fill="#465866">
        Tables académiques, notes et comptes (base test séparée).
      </text>

      <text x="282" y="692" font-family="Segoe UI, sans-serif" font-size="13" font-weight="700" fill="#173B58">
        Filestore local dédié (supports PDF)
      </text>
      <text x="282" y="710" font-family="Segoe UI, sans-serif" font-size="11.3" fill="#465866">
        Conservation des documents de cours déposés par les enseignants (&le; 10 Mo par fichier).
      </text>

      <text x="282" y="739" font-family="Segoe UI, sans-serif" font-size="11" font-style="italic" fill="#536B7B">
        Isolement strict : aucune interaction avec le service port 8069 ni avec les bases historiques.
      </text>
    </svg>
    """

    inner = f"""
    {chap_header("Chapitre 6", "Architecture de la solution")}
    <p>
      L’architecture retenue privilégie une intégration directe et maîtrisée sur poste Windows natif, sans
      multiplication de services tiers. Les utilisateurs accèdent à l’ERP via un navigateur web sur le port
      dédié <strong>8070</strong>, tandis que la persistance relationnelle, le stockage documentaire des
      supports PDF et les appels externes vers Google Gemini demeurent strictement séparés selon leurs rôles
      respectifs.
    </p>

    <figure class="diagram-figure">
      <div class="diagram-canvas" style="height:126mm;">
        {arch_svg}
      </div>
      <figcaption class="figure-caption">
        <strong>Figure 3 —</strong> Architecture technique d’ENSIASD-ERP : séparation des trois profils d’accès,
        moteur Odoo 20, stockage PostgreSQL/PDF et liaison sécurisée vers Google Gemini.
      </figcaption>
    </figure>

    <h2 class="section-title">6.1 Rôle des couches et isolement de l’environnement</h2>
    <div class="two-col-editorial">
      <div>
        <p>
          <strong>Couche applicative Odoo 20 :</strong> l’instance locale héberge les interfaces d’administration
          et d’enseignement ainsi que le portail étudiant <code>/my</code>. Les quatre modules standard paramétrés
          prennent en charge l’annuaire, l’agenda partagé, les fiches enseignants et l’authentification web,
          tandis que le module personnalisé <code>ensiasd_school</code> applique les règles métier et le calcul
          automatisé des moyennes.
        </p>
      </div>
      <div>
        <p>
          <strong>Persistance et service IA externe :</strong> toutes les données académiques résident dans la base
          PostgreSQL dédiée <code>ensiasd_erp</code> (filtrée par <code>^ensiasd_erp$</code>, sélecteur de base
          désactivé). La synthèse documentaire sollicite Google Gemini en HTTPS via une clé stockée hors code
          source et ne transmet que le texte pédagogique extrait des supports, sans aucune information nominative
          d’étudiant.
        </p>
      </div>
    </div>
    """
    return page_chrome(8, 23, inner)


# ==============================================================================
# PAGE 9 — DIAGRAMME DE CAS D'UTILISATION UML (VECTORIEL ÉPURÉ & LISIBLE)
# ==============================================================================
def build_page_9() -> str:
    usecase_svg = """
    <svg viewBox="0 0 1044 690" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg"
         style="display:block; background:#FFFFFF;">
      <!-- System boundary -->
      <rect x="235" y="18" width="574" height="654" rx="4" fill="#FFFFFF" stroke="#173B58" stroke-width="1.8"/>
      <text x="522" y="46" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="14" font-weight="700"
            letter-spacing="0.6" fill="#173B58">SYSTÈME ENSIASD-ERP (Odoo 20 &amp; Portail /my)</text>
      <line x1="255" y1="58" x2="789" y2="58" stroke="#E4ECF1" stroke-width="1"/>

      <!-- Use cases: Administration (top) -->
      <g fill="#FFFFFF" stroke="#173B58" stroke-width="1.5">
        <ellipse cx="522" cy="100" rx="220" ry="25"/>
        <ellipse cx="522" cy="164" rx="220" ry="25"/>
        <ellipse cx="522" cy="228" rx="220" ry="25"/>
        <ellipse cx="522" cy="292" rx="220" ry="25"/>
      </g>
      <g text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="13" font-weight="600" fill="#173B58">
        <text x="522" y="105">Gérer années, filières, modules, étudiants et professeurs</text>
        <text x="522" y="169">Planifier séances, contrôles, examens et surveillances</text>
        <text x="522" y="233">Consulter toutes les notes et calculer les finales (40/60)</text>
        <text x="522" y="297">Piloter le tableau de bord administratif (KPI &amp; file IA)</text>
      </g>

      <!-- Use cases: Professeur (middle) -->
      <g fill="#FFFFFF" stroke="#168779" stroke-width="1.5">
        <ellipse cx="522" cy="368" rx="220" ry="25"/>
        <ellipse cx="522" cy="432" rx="220" ry="25"/>
        <ellipse cx="522" cy="496" rx="220" ry="25"/>
      </g>
      <g text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="13" font-weight="600" fill="#173B58">
        <text x="522" y="373">Consulter ses séances, surveillances et espace « Ma journée »</text>
        <text x="522" y="437">Saisir et modifier les notes de contrôle/examen de ses modules</text>
        <text x="522" y="501">Déposer un support PDF, lancer l’IA, vérifier et publier</text>
      </g>

      <!-- Use cases: Étudiant (bottom) -->
      <g fill="#FFFFFF" stroke="#245C80" stroke-width="1.5">
        <ellipse cx="522" cy="570" rx="220" ry="25"/>
        <ellipse cx="522" cy="634" rx="220" ry="25"/>
      </g>
      <g text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="13" font-weight="600" fill="#173B58">
        <text x="522" y="575">Consulter son emploi du temps daté et ses notes individuelles</text>
        <text x="522" y="639">Télécharger les PDF et lire les résumés IA publiés (sa filière)</text>
      </g>

      <!-- UML Actor: Administration (left top) -->
      <g stroke="#173B58" stroke-width="2" fill="none">
        <circle cx="96" cy="145" r="16" fill="#FFFFFF"/>
        <line x1="96" y1="161" x2="96" y2="208"/>
        <line x1="70" y1="176" x2="122" y2="176"/>
        <line x1="96" y1="208" x2="76" y2="240"/>
        <line x1="96" y1="208" x2="116" y2="240"/>
      </g>
      <text x="96" y="264" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="13.5" font-weight="700" fill="#173B58">
        Administration
      </text>
      <text x="96" y="281" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="11" fill="#536B7B">
        (Scolarité)
      </text>

      <!-- Association lines Administration -->
      <g stroke="#6C8292" stroke-width="1.3">
        <line x1="126" y1="178" x2="302" y2="100"/>
        <line x1="126" y1="184" x2="302" y2="164"/>
        <line x1="126" y1="192" x2="302" y2="228"/>
        <line x1="126" y1="200" x2="302" y2="292"/>
      </g>

      <!-- UML Actor: Professeur (left bottom) -->
      <g stroke="#168779" stroke-width="2" fill="none">
        <circle cx="96" cy="395" r="16" fill="#FFFFFF"/>
        <line x1="96" y1="411" x2="96" y2="458"/>
        <line x1="70" y1="426" x2="122" y2="426"/>
        <line x1="96" y1="458" x2="76" y2="490"/>
        <line x1="96" y1="458" x2="116" y2="490"/>
      </g>
      <text x="96" y="514" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="13.5" font-weight="700" fill="#168779">
        Professeur
      </text>
      <text x="96" y="531" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="11" fill="#536B7B">
        (Périmètre modules)
      </text>

      <!-- Association lines Professeur -->
      <g stroke="#168779" stroke-width="1.3">
        <line x1="126" y1="426" x2="302" y2="368"/>
        <line x1="126" y1="432" x2="302" y2="432"/>
        <line x1="126" y1="440" x2="302" y2="496"/>
      </g>

      <!-- UML Actor: Étudiant (right) -->
      <g stroke="#245C80" stroke-width="2" fill="none">
        <circle cx="946" cy="542" r="16" fill="#FFFFFF"/>
        <line x1="946" y1="558" x2="946" y2="605"/>
        <line x1="920" y1="573" x2="972" y2="573"/>
        <line x1="946" y1="605" x2="926" y2="637"/>
        <line x1="946" y1="605" x2="966" y2="637"/>
      </g>
      <text x="946" y="661" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="13.5" font-weight="700" fill="#245C80">
        Étudiant
      </text>
      <text x="946" y="677" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="11" fill="#536B7B">
        (Portail web /my)
      </text>

      <!-- Association lines Étudiant -->
      <g stroke="#245C80" stroke-width="1.3">
        <line x1="916" y1="574" x2="742" y2="570"/>
        <line x1="916" y1="584" x2="742" y2="634"/>
      </g>
    </svg>
    """

    inner = f"""
    {chap_header("Chapitre 7", "Diagramme de cas d’utilisation")}
    <p>
      Le diagramme UML de la figure 4 synthétise les cas d’utilisation réellement implémentés et vérifiés dans
      Odoo pour chacun des trois acteurs métier. Les droits d’accès sont strictement appliqués côté serveur.
    </p>

    <figure class="diagram-figure">
      <div class="diagram-canvas" style="height:128mm;">
        {usecase_svg}
      </div>
      <figcaption class="figure-caption">
        <strong>Figure 4 —</strong> Diagramme de cas d’utilisation UML : séparation stricte entre back-office
        administratif, périmètre modulaire professeur et portail étudiant.
      </figcaption>
    </figure>

    <h2 class="section-title">7.1 Périmètre fonctionnel détaillé des trois profils</h2>
    <div class="two-col-editorial">
      <div>
        <p>
          <strong>Administration &amp; Professeurs :</strong> l’administration gère les référentiels, planifie
          séances et évaluations sans conflit, consulte toutes les notes et déclenche le calcul pondéré des
          moyennes. Le professeur accède uniquement à ses séances, ses surveillances, la saisie des notes de
          ses propres modules (sans édition des notes finales) et le cycle de dépôt et publication des
          résumés IA.
        </p>
      </div>
      <div>
        <p>
          <strong>Portail étudiant (<code>/my</code>) :</strong> l’étudiant consulte exclusivement ses données
          personnelles et les ressources publiées pour sa filière : emploi du temps hebdomadaire, relevé de
          notes individuel en lecture seule, téléchargement des supports PDF et lecture des résumés validés par
          ses enseignants.
        </p>
      </div>
    </div>
    """
    return page_chrome(9, 23, inner)


# ==============================================================================
# PAGE 10 — MODÈLE DE DONNÉES (DIAGRAMME DE CLASSES / ENTITÉS UML)
# ==============================================================================
def build_page_10() -> str:
    mcd_svg = """
    <svg viewBox="0 0 1044 720" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg"
         style="display:block; background:#FFFFFF;">
      <defs>
        <marker id="arr-rel" viewBox="0 0 10 10" refX="8" refY="5"
                markerWidth="5.5" markerHeight="5.5" orient="auto-start-reverse">
          <path d="M 0 1.5 L 8.5 5 L 0 8.5 z" fill="#536B7B"/>
        </marker>
      </defs>

      <!-- Row 1: Année, Filière, Module, Professeur -->
      <!-- Année universitaire -->
      <rect x="20" y="24" width="206" height="122" fill="#FFFFFF" stroke="#173B58" stroke-width="1.5"/>
      <rect x="20" y="24" width="206" height="30" fill="#173B58"/>
      <text x="123" y="44" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="12.5" font-weight="700" fill="#FFFFFF">Année universitaire</text>
      <text x="32" y="75" font-family="Segoe UI, sans-serif" font-size="11.2" fill="#232E38">• Libellé (2026–2027)</text>
      <text x="32" y="96" font-family="Segoe UI, sans-serif" font-size="11.2" fill="#232E38">• Date début / Date fin</text>
      <text x="32" y="117" font-family="Segoe UI, sans-serif" font-size="11.2" fill="#232E38">• Année courante (booléen)</text>

      <!-- Filière -->
      <rect x="282" y="24" width="210" height="122" fill="#FFFFFF" stroke="#173B58" stroke-width="1.5"/>
      <rect x="282" y="24" width="210" height="30" fill="#173B58"/>
      <text x="387" y="44" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="12.5" font-weight="700" fill="#FFFFFF">Filière</text>
      <text x="294" y="75" font-family="Segoe UI, sans-serif" font-size="11.2" fill="#232E38">• Code (MGSI, SDBDIA)</text>
      <text x="294" y="96" font-family="Segoe UI, sans-serif" font-size="11.2" fill="#232E38">• Intitulé, Niveau</text>
      <text x="294" y="117" font-family="Segoe UI, sans-serif" font-size="11.2" fill="#232E38">• Moyenne &amp; taux de réussite</text>

      <!-- Module -->
      <rect x="548" y="24" width="212" height="122" fill="#FFFFFF" stroke="#173B58" stroke-width="1.5"/>
      <rect x="548" y="24" width="212" height="30" fill="#173B58"/>
      <text x="654" y="44" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="12.5" font-weight="700" fill="#FFFFFF">Module scolaire</text>
      <text x="560" y="75" font-family="Segoe UI, sans-serif" font-size="11.2" fill="#232E38">• Code (MGS-101, SDB-201…)</text>
      <text x="560" y="96" font-family="Segoe UI, sans-serif" font-size="11.2" fill="#232E38">• Intitulé, Coefficient</text>
      <text x="560" y="117" font-family="Segoe UI, sans-serif" font-size="11.2" fill="#232E38">• Volume horaire, Période</text>

      <!-- Professeur -->
      <rect x="816" y="24" width="208" height="122" fill="#FFFFFF" stroke="#168779" stroke-width="1.5"/>
      <rect x="816" y="24" width="208" height="30" fill="#168779"/>
      <text x="920" y="44" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="12.5" font-weight="700" fill="#FFFFFF">Professeur</text>
      <text x="828" y="75" font-family="Segoe UI, sans-serif" font-size="11.2" fill="#232E38">• Identifiant unique (P001…)</text>
      <text x="828" y="96" font-family="Segoe UI, sans-serif" font-size="11.2" fill="#232E38">• Nom, Prénom, Grade</text>
      <text x="828" y="117" font-family="Segoe UI, sans-serif" font-size="11.2" fill="#232E38">• Email, Téléphone, Contact/RH</text>

      <!-- Row 1 Horizontal Links -->
      <line x1="226" y1="85" x2="282" y2="85" stroke="#536B7B" stroke-width="1.3"/>
      <text x="254" y="77" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="11" font-weight="700" fill="#173B58">1 .. 0..*</text>

      <line x1="492" y1="85" x2="548" y2="85" stroke="#536B7B" stroke-width="1.3"/>
      <text x="520" y="77" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="11" font-weight="700" fill="#173B58">1 .. 0..*</text>

      <line x1="760" y1="85" x2="816" y2="85" stroke="#536B7B" stroke-width="1.3"/>
      <text x="788" y="77" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="11" font-weight="700" fill="#173B58">* .. *</text>

      <!-- Row 2: Étudiant, Note, Séance -->
      <!-- Étudiant -->
      <rect x="282" y="242" width="210" height="134" fill="#FFFFFF" stroke="#173B58" stroke-width="1.5"/>
      <rect x="282" y="242" width="210" height="30" fill="#245C80"/>
      <text x="387" y="262" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="12.5" font-weight="700" fill="#FFFFFF">Étudiant</text>
      <text x="294" y="293" font-family="Segoe UI, sans-serif" font-size="11.2" fill="#232E38">• Matricule unique (E2026001…)</text>
      <text x="294" y="314" font-family="Segoe UI, sans-serif" font-size="11.2" fill="#232E38">• Nom, Prénom, Naissance, Ville</text>
      <text x="294" y="335" font-family="Segoe UI, sans-serif" font-size="11.2" fill="#232E38">• Email, Groupe, Compte portail</text>
      <text x="294" y="356" font-family="Segoe UI, sans-serif" font-size="11.2" fill="#232E38">• Moyenne générale pondérée</text>

      <!-- Note -->
      <rect x="548" y="242" width="212" height="134" fill="#FFFFFF" stroke="#173B58" stroke-width="1.5"/>
      <rect x="548" y="242" width="212" height="30" fill="#245C80"/>
      <text x="654" y="262" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="12.5" font-weight="700" fill="#FFFFFF">Note</text>
      <text x="560" y="293" font-family="Segoe UI, sans-serif" font-size="11.2" fill="#232E38">• Type (Contrôle / Examen / Finale)</text>
      <text x="560" y="314" font-family="Segoe UI, sans-serif" font-size="11.2" fill="#232E38">• Session (Normale / Rattrapage)</text>
      <text x="560" y="335" font-family="Segoe UI, sans-serif" font-size="11.2" fill="#232E38">• Valeur ([0, 20]), Absence (AB)</text>
      <text x="560" y="356" font-family="Segoe UI, sans-serif" font-size="11.2" fill="#232E38">• Appréciation (verrou RG-19)</text>

      <!-- Séance -->
      <rect x="816" y="242" width="208" height="134" fill="#FFFFFF" stroke="#168779" stroke-width="1.5"/>
      <rect x="816" y="242" width="208" height="30" fill="#245C80"/>
      <text x="920" y="262" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="12.5" font-weight="700" fill="#FFFFFF">Séance</text>
      <text x="828" y="293" font-family="Segoe UI, sans-serif" font-size="11.2" fill="#232E38">• Date, Heure début / fin</text>
      <text x="828" y="314" font-family="Segoe UI, sans-serif" font-size="11.2" fill="#232E38">• Salle, Type (Cours / TD / TP)</text>
      <text x="828" y="335" font-family="Segoe UI, sans-serif" font-size="11.2" fill="#232E38">• Contrôle conflits (RG-09/20)</text>
      <text x="828" y="356" font-family="Segoe UI, sans-serif" font-size="11.2" fill="#232E38">• Professeur affecté</text>

      <!-- Row 1 -> Row 2 vertical links (clean non-overlapping paths) -->
      <!-- Filière -> Étudiant -->
      <line x1="387" y1="146" x2="387" y2="242" stroke="#536B7B" stroke-width="1.3"/>
      <text x="395" y="198" font-family="Segoe UI, sans-serif" font-size="11" font-weight="700" fill="#173B58">1 .. 0..*</text>

      <!-- Année -> Étudiant -->
      <path d="M 123 146 L 123 308 L 282 308" fill="none" stroke="#536B7B" stroke-width="1.2"/>
      <text x="195" y="300" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="11" font-weight="700" fill="#173B58">1 .. 0..*</text>

      <!-- Module -> Note -->
      <line x1="654" y1="146" x2="654" y2="242" stroke="#536B7B" stroke-width="1.3"/>
      <text x="662" y="198" font-family="Segoe UI, sans-serif" font-size="11" font-weight="700" fill="#173B58">1 .. 0..*</text>

      <!-- Étudiant -> Note -->
      <line x1="492" y1="308" x2="548" y2="308" stroke="#536B7B" stroke-width="1.3"/>
      <text x="520" y="300" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="11" font-weight="700" fill="#173B58">1 .. 0..*</text>

      <!-- Professeur -> Séance -->
      <line x1="920" y1="146" x2="920" y2="242" stroke="#536B7B" stroke-width="1.3"/>
      <text x="928" y="198" font-family="Segoe UI, sans-serif" font-size="11" font-weight="700" fill="#173B58">1 .. 0..*</text>

      <!-- Module -> Séance (clean stepped route above Row 2) -->
      <path d="M 720 146 L 720 198 L 870 198 L 870 242" fill="none" stroke="#536B7B" stroke-width="1.2"/>
      <text x="795" y="191" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="11" font-weight="700" fill="#173B58">1 .. 0..*</text>

      <!-- Row 3: Support PDF, Résumé IA, Évaluation (Contrôle / Examen), Surveillance -->
      <!-- Support de cours -->
      <rect x="20" y="458" width="212" height="124" fill="#FFFFFF" stroke="#168779" stroke-width="1.5"/>
      <rect x="20" y="458" width="212" height="30" fill="#168779"/>
      <text x="126" y="478" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="12.5" font-weight="700" fill="#FFFFFF">Support de cours</text>
      <text x="32" y="509" font-family="Segoe UI, sans-serif" font-size="11.2" fill="#232E38">• Titre, Fichier PDF (&le; 10 Mo)</text>
      <text x="32" y="530" font-family="Segoe UI, sans-serif" font-size="11.2" fill="#232E38">• État (Brouillon / Publié)</text>
      <text x="32" y="551" font-family="Segoe UI, sans-serif" font-size="11.2" fill="#232E38">• Dépôt par professeur (RG-12)</text>

      <!-- Résumé IA -->
      <rect x="282" y="458" width="210" height="124" fill="#FFFFFF" stroke="#168779" stroke-width="1.5"/>
      <rect x="282" y="458" width="210" height="30" fill="#168779"/>
      <text x="387" y="478" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="12.5" font-weight="700" fill="#FFFFFF">Résumé IA</text>
      <text x="294" y="509" font-family="Segoe UI, sans-serif" font-size="11.2" fill="#232E38">• Contenu structuré HTML</text>
      <text x="294" y="530" font-family="Segoe UI, sans-serif" font-size="11.2" fill="#232E38">• État (5 étapes), Modèle, Durée</text>
      <text x="294" y="551" font-family="Segoe UI, sans-serif" font-size="11.2" fill="#232E38">• Vérifié par (Prof.) &amp; publié</text>

      <!-- Évaluation -->
      <rect x="548" y="458" width="212" height="124" fill="#FFFFFF" stroke="#173B58" stroke-width="1.5"/>
      <rect x="548" y="458" width="212" height="30" fill="#173B58"/>
      <text x="654" y="478" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="12.5" font-weight="700" fill="#FFFFFF">Évaluation (CT / EX)</text>
      <text x="560" y="509" font-family="Segoe UI, sans-serif" font-size="11.2" fill="#232E38">• Référence (CT-* / EX-*), Session</text>
      <text x="560" y="530" font-family="Segoe UI, sans-serif" font-size="11.2" fill="#232E38">• Date, Début, Durée, Salle</text>
      <text x="560" y="551" font-family="Segoe UI, sans-serif" font-size="11.2" fill="#232E38">• État (Planifié / Annulé)</text>

      <!-- Surveillance -->
      <rect x="816" y="458" width="208" height="124" fill="#FFFFFF" stroke="#173B58" stroke-width="1.5"/>
      <rect x="816" y="458" width="208" height="30" fill="#173B58"/>
      <text x="920" y="478" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="12.5" font-weight="700" fill="#FFFFFF">Surveillance</text>
      <text x="828" y="509" font-family="Segoe UI, sans-serif" font-size="11.2" fill="#232E38">• Professeur surveillant</text>
      <text x="828" y="530" font-family="Segoe UI, sans-serif" font-size="11.2" fill="#232E38">• Type d’évaluation</text>
      <text x="828" y="551" font-family="Segoe UI, sans-serif" font-size="11.2" fill="#232E38">• Créneau sans conflit (RG-10)</text>

      <!-- Module -> Support de cours (clean left outer corridor) -->
      <path d="M 592 146 L 592 174 L 58 174 L 58 458" fill="none" stroke="#168779" stroke-width="1.2"/>
      <text x="66" y="388" font-family="Segoe UI, sans-serif" font-size="11" font-weight="700" fill="#168779">1 .. 0..*</text>

      <!-- Support -> Résumé IA (cascade) -->
      <line x1="232" y1="520" x2="282" y2="520" stroke="#168779" stroke-width="1.4"/>
      <text x="257" y="512" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="10.8" font-weight="700" fill="#168779">1 .. 0..*</text>

      <!-- Note <-> Évaluation -->
      <line x1="654" y1="376" x2="654" y2="458" stroke="#536B7B" stroke-width="1.3"/>
      <text x="664" y="422" font-family="Segoe UI, sans-serif" font-size="11" font-weight="700" fill="#173B58">0..* .. 0..1</text>

      <!-- Évaluation -> Surveillance -->
      <line x1="760" y1="520" x2="816" y2="520" stroke="#536B7B" stroke-width="1.3"/>
      <text x="788" y="512" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="10.8" font-weight="700" fill="#173B58">1 .. 0..*</text>

      <!-- Clean footer legend on Odoo standard bridges (unboxed typographic rule) -->
      <line x1="20" y1="612" x2="1024" y2="612" stroke="#173B58" stroke-width="1.2"/>
      <text x="20" y="636" font-family="Segoe UI, sans-serif" font-size="12" font-weight="700" fill="#173B58">
        Intégration directe avec les modèles standard d’Odoo 20 :
      </text>
      <text x="20" y="660" font-family="Segoe UI, sans-serif" font-size="11.3" fill="#465866">
        &bull; Contacts (res.partner) : 1 fiche contact partagée par étudiant et professeur
        &nbsp;&nbsp;&bull;&nbsp;&nbsp;Employés (hr.employee) : 1 fiche RH + département par professeur
      </text>
      <text x="20" y="682" font-family="Segoe UI, sans-serif" font-size="11.3" fill="#465866">
        &bull; Calendrier (calendar.event) : 1 événement d’agenda partagé par contrôle ou examen
        &nbsp;&nbsp;&bull;&nbsp;&nbsp;Portail (portal) : compte web /my associé à chaque étudiant
      </text>
    </svg>
    """

    inner = f"""
    {chap_header("Chapitre 8", "Modèle de données")}
    <p>
      Le modèle conceptuel présenté à la figure 5 reflète exactement les entités et cardinalités implémentées
      dans le module <code>ensiasd_school</code> ainsi que leurs passerelles natives avec Odoo 20.
    </p>

    <figure class="diagram-figure">
      <div class="diagram-canvas" style="height:132mm;">
        {mcd_svg}
      </div>
      <figcaption class="figure-caption">
        <strong>Figure 5 —</strong> Modèle conceptuel des données et cardinalités UML vérifiées sur les
        modèles métier d’Odoo.
      </figcaption>
    </figure>

    <h2 class="section-title">8.1 Cohérence relationnelle des entités</h2>
    <div class="two-col-editorial">
      <div>
        <p>
          <strong>Structure académique &amp; activités :</strong> une année universitaire référence plusieurs
          filières (<code>1 → 0..*</code>), qui regroupent leurs étudiants et leurs modules
          (<code>1 → 0..*</code>). Modules et professeurs entretiennent une relation plusieurs-à-plusieurs
          (<code>* ↔ *</code>), tandis que chaque séance, contrôle ou examen génère ses lignes de surveillance et
          synchronise un événement d’agenda.
        </p>
      </div>
      <div>
        <p>
          <strong>Évaluations, notes &amp; ressources :</strong> chaque note lie de façon unique un étudiant, un
          module, un type et une session ; les notes de contrôle et d’examen s’attachent à l’évaluation
          correspondante (<code>0..* ↔ 0..1</code>), contrairement aux notes finales calculées. Chaque support
          PDF porte ses résumés IA supprimés en cascade (<code>1 → 0..*</code>).
        </p>
      </div>
    </div>
    """
    return page_chrome(10, 23, inner)


# ==============================================================================
# PAGE 11 — RÈGLES DE GESTION ET SÉCURITÉ (RG-01..RG-20 COMPLET + RG-08)
# ==============================================================================
def build_page_11() -> str:
    rules = [
        ("RG-01", "Matricule étudiant unique dans toute la base.", "Contrainte SQL UNIQUE"),
        ("RG-02", "Identifiant professeur unique dans toute la base.", "Contrainte SQL UNIQUE"),
        ("RG-03", "Note comprise entre 0 et 20 ; absence (AB) distincte du zéro.", "Contrainte SQL CHECK + validation"),
        ("RG-04", "Cohérence filière : note autorisée uniquement sur un module de la filière de l’étudiant.", "Contrôle serveur"),
        ("RG-05", "Professeur limité à la saisie des notes des modules qui lui sont affectés.", "Domaine + garde serveur"),
        ("RG-06", "Accès étudiant strictement en lecture seule sur les notes.", "Droits ir.access"),
        ("RG-07", "Chaque étudiant ne consulte que ses propres notes.", "Domaine d’enregistrement"),
        ("RG-08", "Intégrité référentielle entre filières, modules, personnes, évaluations et notes.", "Champs requis & cascade/restrict"),
        ("RG-09", "Emploi du temps sans chevauchement de professeur, de salle ou de filière.", "Contrôle créneau daté"),
        ("RG-10", "Un professeur n’est jamais affecté à deux activités simultanées (cours ou surveillance).", "Contrôle unifié activités"),
        ("RG-11", "Heure de fin strictement postérieure à l’heure de début.", "Validation horaire & durée"),
        ("RG-12", "Support PDF rattaché uniquement à un module enseigné par son déposant.", "Domaine & contrôle serveur"),
        ("RG-13", "Tout résumé IA demeure obligatoirement lié à son support document source.", "Relation obligatoire (cascade)"),
        ("RG-14", "Étudiant limité aux supports et résumés publiés de sa seule filière.", "Domaines support & résumé"),
        ("RG-15", "Unicité de la note par couple (étudiant, module, type, session).", "Contrainte SQL UNIQUE"),
        ("RG-16", "Séance ou évaluation confiée uniquement à un professeur affecté au module.", "Contrôle serveur"),
        ("RG-17", "Dates des séances et évaluations bornées dans la période académique active.", "Contrôle de période"),
        ("RG-18", "Note saisie uniquement pour une évaluation passée et non annulée du module.", "Rattachement obligatoire"),
        ("RG-19", "Note finale calculée par le système (40/60) et non modifiable manuellement.", "Verrou création / écriture"),
        ("RG-20", "Aucune salle ni filière concernée par deux activités simultanées (séance/épreuve).", "Contrôle unifié salle & filière"),
    ]
    rg_rows = "\n".join(
        f"<tr><td><strong>{c}</strong></td><td>{d}</td><td class='muted'>{m}</td></tr>"
        for c, d, m in rules
    )

    inner = f"""
    {chap_header("Chapitre 9", "Règles de gestion et sécurité")}
    <h2 class="section-title" style="margin-top:0;">9.1 Référentiel des 20 règles métier vérifiées</h2>
    <table class="acad-table ultra-compact">
      <thead>
        <tr>
          <th style="width:9%;">Code</th>
          <th style="width:65%;">Règle métier appliquée par l’ERP</th>
          <th style="width:26%;">Mécanisme serveur</th>
        </tr>
      </thead>
      <tbody>
        {rg_rows}
      </tbody>
    </table>

    <h2 class="section-title">9.2 Matrice des droits d’accès et exemples concrets</h2>
    <table class="acad-table ultra-compact">
      <thead>
        <tr>
          <th style="width:26%;">Ressource</th>
          <th style="width:22%;">Administration</th>
          <th style="width:28%;">Professeur</th>
          <th style="width:24%;">Étudiant (Portail /my)</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><strong>Filières, modules, années</strong></td>
          <td>CRUD complet</td>
          <td>Lecture seule</td>
          <td>Lecture (sa filière)</td>
        </tr>
        <tr>
          <td><strong>Étudiants &amp; Professeurs</strong></td>
          <td>CRUD complet</td>
          <td>Lecture (filières enseignées)</td>
          <td>Sa fiche / Aucun accès profs</td>
        </tr>
        <tr>
          <td><strong>Séances &amp; Évaluations</strong></td>
          <td>CRUD complet</td>
          <td>Lecture (ses créneaux/surveillances)</td>
          <td>Lecture datée (sa filière)</td>
        </tr>
        <tr>
          <td><strong>Notes (CT, EX, Finale)</strong></td>
          <td>CRUD + calcul 40/60</td>
          <td>C+L+E ses modules (finale verrouillée RG-19)</td>
          <td>Lecture seule (ses notes)</td>
        </tr>
        <tr>
          <td><strong>Supports PDF &amp; Résumés IA</strong></td>
          <td>CRUD complet</td>
          <td>C+L+E ses supports, Vérifier/Publier</td>
          <td>Lecture seule (publiés, filière)</td>
        </tr>
      </tbody>
    </table>
    <p class="table-footnote">
      <strong>Exemples vérifiés par tests :</strong> (1) <em>Conflits</em> — blocage croisé séance/évaluation
      pour un même professeur (RG-10), salle ou filière (RG-09/20), tout en acceptant deux créneaux contigus ;
      (2) <em>Filière</em> — rejet immédiat d’une note entre un étudiant MGSI et un module SDBDIA (RG-04) ;
      (3) <em>Verrou finale &amp; portail</em> — le professeur saisit CT/EX sur ses modules (<code>cru</code>)
      sans pouvoir modifier une finale (RG-19), et chaque étudiant ne lit que ses notes et les ressources de sa filière.
    </p>
    """
    return page_chrome(11, 23, inner)


# ==============================================================================
# PAGE 12 — PARAMÉTRAGE DES MODULES STANDARD ODOO (GRANDES CAPTURES)
# ==============================================================================
def build_page_12(stats: dict) -> str:
    cal_uri = crop_screenshot("22_std_calendar.png", (0.0, 0.0, 1.0, 0.96), "p12")
    hr_uri = crop_screenshot("23_std_hr_employes.png", (0.0, 0.0, 1.0, 0.77), "p12")

    inner = f"""
    {chap_header("Chapitre 10", "Paramétrage des modules standard Odoo")}
    <p>
      Conformément au cahier des charges exigeant l’exploitation d’au moins trois modules standard d’Odoo dans
      les processus métier, quatre briques natives ont été paramétrées et alimentées automatiquement dans
      <code>ensiasd_erp</code>. Le module <em>e-Learning</em> (<code>website_slides</code>) a été écarté afin
      d’éviter toute redondance avec notre gestion dédiée des supports PDF et résumés IA.
    </p>

    <table class="acad-table compact-table">
      <thead>
        <tr>
          <th style="width:17%;">Module natif</th>
          <th style="width:24%;">Fonctionnalité exploitée</th>
          <th style="width:35%;">Intégration dans le processus scolaire</th>
          <th style="width:24%;">Preuve en base</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><strong>Contacts</strong></td>
          <td>Annuaire unifié (<code>res.partner</code>) et messagerie.</td>
          <td>Création et mise à jour automatiques d’une fiche contact par étudiant et enseignant.</td>
          <td>{stats.get('contacts_scolaires', 50)} contacts synchronisés (40 étudiants + 10 profs).</td>
        </tr>
        <tr>
          <td><strong>Calendrier</strong></td>
          <td>Agenda partagé daté avec participants.</td>
          <td>Génération automatique d’un événement d’agenda lors de chaque contrôle ou examen (nettoyé si annulé).</td>
          <td>{stats.get('evenements_agenda', 22)} événements créés (11 contrôles + 11 examens).</td>
        </tr>
        <tr>
          <td><strong>Employés (RH)</strong></td>
          <td>Fiches RH et départements disciplinaires.</td>
          <td>Chaque enseignant est rattaché à son département d’enseignement (MGSI ou SDBDIA).</td>
          <td>{stats.get('employes', 10)} fiches employés dans 2 départements.</td>
        </tr>
        <tr>
          <td><strong>Portail (/my)</strong></td>
          <td>Espace web authentifié hors back-office.</td>
          <td>Accès étudiant en lecture seule aux notes, emploi du temps, supports et résumés publiés.</td>
          <td>40 comptes portail actifs et 4 pages dédiées.</td>
        </tr>
      </tbody>
    </table>

    <div class="side-by-side-captures" style="margin-top:4mm;">
      <figure class="capture-figure-half">
        <div class="capture-frame-full">
          <img src="{cal_uri}" alt="Calendrier standard Odoo novembre 2026"/>
        </div>
        <figcaption class="figure-caption">
          <strong>Figure 6 —</strong> Calendrier standard Odoo (nov. 2026) : contrôles et examens MGS-*
          synchronisés sur l’agenda du professeur P001.
        </figcaption>
      </figure>
      <figure class="capture-figure-half">
        <div class="capture-frame-full">
          <img src="{hr_uri}" alt="Module Employés Odoo par département"/>
        </div>
        <figcaption class="figure-caption">
          <strong>Figure 7 —</strong> Annuaire Employés (RH) : les 10 professeurs classés par département
          disciplinaire (MGSI : 7, SDBDIA : 3).
        </figcaption>
      </figure>
    </div>
    <div class="editorial-note" style="margin-top:4mm;">
      <strong>Bénéfice de cette intégration native :</strong> chaque création, modification ou annulation dans le
      référentiel académique met immédiatement à jour l’annuaire Contacts, les fiches Employés et le Calendrier
      Odoo sans double saisie ni rupture de cohérence.
    </div>
    """
    return page_chrome(12, 23, inner)


# ==============================================================================
# PAGE 13 — MODULE PERSONNALISÉ (SOBRE, ORIENTÉ MÉTIER SANS DUMP DE CODE)
# ==============================================================================
def build_page_13() -> str:
    logo_odoo_icon = to_data_uri(ASSETS_LOGOS / "odoo-icon.svg")
    logo_python = to_data_uri(ASSETS_LOGOS / "python_logo.svg")

    inner = f"""
    {chap_header("Chapitre 11", "Développement du module personnalisé")}
    <div style="display:flex; align-items:flex-start; justify-content:space-between; gap:6mm; margin-bottom:2mm;">
      <p style="margin-bottom:0; flex:1;">
        Le module <code>ensiasd_school</code> (version <code>20.0.1.0.0</code>, licence LGPL-3) encapsule
        l’ensemble du domaine métier ENSIASD. Lors de la finalisation, l’arborescence des fichiers Python et XML
        a été simplifiée pour gagner en lisibilité tout en préservant strictement les identifiants techniques des
        modèles Odoo et des données existantes.
      </p>
      <div style="display:flex; align-items:center; gap:3mm; padding-top:1mm; flex-shrink:0;">
        <img src="{logo_odoo_icon}" style="height:9.5mm; width:auto;" alt="Odoo"/>
        <img src="{logo_python}" style="height:9.5mm; width:auto;" alt="Python"/>
      </div>
    </div>

    <h2 class="section-title">11.1 Structuration fonctionnelle du module <code>ensiasd_school</code></h2>
    <table class="acad-table compact-table">
      <thead>
        <tr>
          <th style="width:25%;">Composant / Dossier</th>
          <th style="width:75%;">Responsabilité dans l’architecture applicative</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><strong>Manifeste &amp; Paramètres</strong><br/><span class="muted">__manifest__.py, data/</span></td>
          <td>Déclaration des dépendances (Contacts, Calendrier, Employés, Portail), année courante 2026–2027,
          pondération par défaut (40 % contrôle / 60 % examen) et tâche planifiée de secours IA.</td>
        </tr>
        <tr>
          <td><strong>Référentiels &amp; Personnes</strong><br/><span class="muted">annee, filiere, module, etudiant, professeur</span></td>
          <td>Modèles du référentiel scolaire adossés à un socle commun gérant la synchronisation automatique
          avec les fiches Contacts, Employés et comptes Portail.</td>
        </tr>
        <tr>
          <td><strong>Planification unifiée</strong><br/><span class="muted">activite, seance, evaluation, surveillance</span></td>
          <td>Socle partagé de validation des créneaux horaires (06h–22h, année active), contrôle des conflits
          croisés et synchronisation d’agenda sur les contrôles et examens.</td>
        </tr>
        <tr>
          <td><strong>Évaluations &amp; Notes</strong><br/><span class="muted">note, regles</span></td>
          <td>Saisie bornée sur [0, 20], distinction explicite des absences (<code>AB</code>), calcul groupé des
          notes finales protégé contre la saisie directe et référentiel des 20 règles métier.</td>
        </tr>
        <tr>
          <td><strong>Supports &amp; IA</strong><br/><span class="muted">support, resume, services/</span></td>
          <td>Dépôt de documents PDF (≤ 10 Mo), extraction textuelle, appel HTTPS au fournisseur Gemini via
          contrat interchangeable et circuit complet de validation par l’enseignant.</td>
        </tr>
        <tr>
          <td><strong>Sécurité, Vues &amp; Portail</strong><br/><span class="muted">security/, views/, controllers/, static/</span></td>
          <td>Groupes et domaines serveur, interfaces adaptées aux trois rôles, tableaux de bord interactifs
          (Administration et Professeur) et routes web du portail étudiant <code>/my</code>.</td>
        </tr>
        <tr>
          <td><strong>Tests automatisés</strong><br/><span class="muted">tests/ (3 suites)</span></td>
          <td>38 cas automatisés couvrant les règles métier, le cloisonnement multi-profils et le cycle d’états
          de la génération IA.</td>
        </tr>
      </tbody>
    </table>

    <h2 class="section-title">11.2 Principes de conception retenus</h2>
    <div class="two-col-editorial">
      <div>
        <p>
          <strong>Mutualisation des contrôles :</strong> la logique horaire et la détection de chevauchements sont
          portées par un comportement commun partagé entre séances et évaluations, évitant toute divergence
          entre l’emploi du temps hebdomadaire et le calendrier des examens.
        </p>
      </div>
      <div>
        <p>
          <strong>Verrouillage côté serveur :</strong> les restrictions métier (filière, module enseigné,
          inaltérabilité des finales, visibilité portail) s’appliquent directement au niveau des droits et de
          l’ORM Odoo, indépendamment des menus ou de l’interface graphique utilisée.
        </p>
      </div>
    </div>
    """
    return page_chrome(13, 23, inner)


# ==============================================================================
# PAGE 14 — ESPACE ADMINISTRATION (VALIDATED PROTOTYPE)
# ==============================================================================
def build_page_14(stats: dict) -> str:
    dash_uri = crop_screenshot("02_admin_dashboard.png", (0.0, 0.0, 1.0, 0.87), "p14")
    edt_uri = crop_screenshot("06_admin_emploi_du_temps.png", (0.0, 0.0, 1.0, 0.96), "p14")

    inner = f"""
    {chap_header("Chapitre 12", "Espace administration")}
    <p>
      Connectée sous le profil <code>admin.ensiasd</code>, la scolarité dispose d’un accès complet à l’ensemble
      des référentiels académiques (filières, modules, étudiants, professeurs) ainsi qu’aux opérations de
      planification et d’évaluation. Le tableau de bord synthétise en temps réel les effectifs, la file de
      traitement des résumés IA et la comparaison des performances entre les filières MGSI et SDBDIA.
    </p>

    <figure class="capture-figure">
      <div class="capture-frame">
        <img src="{dash_uri}" alt="Tableau de bord administratif ENSIASD"/>
      </div>
      <figcaption class="figure-caption">
        <strong>Figure 8 —</strong> Tableau de bord administratif : suivi global des effectifs (40 étudiants,
        10 professeurs, 12 modules), état de la file IA et comparaison des moyennes par filière.
      </figcaption>
    </figure>

    <figure class="capture-figure">
      <div class="capture-frame">
        <img src="{edt_uri}" alt="Emploi du temps hebdomadaire administration"/>
      </div>
      <figcaption class="figure-caption">
        <strong>Figure 9 —</strong> Emploi du temps hebdomadaire (semaine 51, décembre 2026) : planification des
        12 séances sans chevauchement de salle, d’enseignant ni de filière.
      </figcaption>
    </figure>

    <p class="closing-note">
      En complément de ces deux vues principales, l’espace administration intègre la gestion groupée des
      étudiants et enseignants, la programmation des contrôles, examens et surveillances, ainsi que l’analyse
      consolidée des 635 notes en vues liste, pivot et graphique (détaillée au chapitre 18).
    </p>
    """
    return page_chrome(14, 23, inner)


# ==============================================================================
# PAGE 15 — ESPACE PROFESSEUR (2 GRANDES CAPTURES RÉELLES)
# ==============================================================================
def build_page_15() -> str:
    prof_dash_uri = crop_screenshot("10_prof_dashboard.png", (0.0, 0.0, 1.0, 0.72), "p15")
    prof_notes_uri = crop_screenshot("11_prof_notes.png", (0.0, 0.0, 1.0, 0.75), "p15")

    inner = f"""
    {chap_header("Chapitre 13", "Espace professeur")}
    <p>
      Le professeur dispose d’un parcours épuré articulé autour de son tableau de bord <em>« Ma journée »</em> :
      consultation de ses modules et séances planifiées, saisie des notes de contrôle et d’examen, puis dépôt
      et synthèse IA de ses supports PDF. Connecté sous le profil <strong>P001</strong> (El Mansouri Ahmed,
      modules <code>MGS-101</code> et <code>MGS-103</code>), son accès est automatiquement restreint à 22
      étudiants, 2 séances hebdomadaires et 122 lignes de notes.
    </p>

    <figure class="capture-figure">
      <div class="capture-frame" style="width:146mm;">
        <img src="{prof_dash_uri}" alt="Dashboard Ma journée professeur P001"/>
      </div>
      <figcaption class="figure-caption">
        <strong>Figure 10 —</strong> Tableau de bord professeur (P001) : vue synthétique limitée à ses deux
        modules (MGS-101, MGS-103), prochaines séances et statut du résumé IA publié.
      </figcaption>
    </figure>

    <figure class="capture-figure">
      <div class="capture-frame" style="width:146mm;">
        <img src="{prof_notes_uri}" alt="Liste des notes filtrée sur les modules de P001"/>
      </div>
      <figcaption class="figure-caption">
        <strong>Figure 11 —</strong> Saisie des notes filtrée sur MGS-101 et MGS-103 (122 enregistrements) :
        saisie directe des contrôles et examens ; notes finales verrouillées par RG-19.
      </figcaption>
    </figure>

    <p class="closing-note">
      Les domaines serveur empêchent un enseignant de consulter ou modifier une note d’un autre module (RG-05)
      comme de déposer un support au nom d’un collègue (RG-12), tandis que la fiche support et la validation du
      résumé IA suivent le circuit présenté au chapitre 16.
    </p>
    """
    return page_chrome(15, 23, inner)


# ==============================================================================
# PAGE 16 — ESPACE ÉTUDIANT (PORTAIL NATIF /my — 2 GRANDES CAPTURES RÉELLES)
# ==============================================================================
def build_page_16() -> str:
    edt_uri = crop_screenshot("16_etudiant_emploi_du_temps.png", (0.04, 0.06, 0.96, 0.87), "p16")
    notes_uri = crop_screenshot("17_etudiant_notes.png", (0.04, 0.06, 0.96, 0.86), "p16")

    inner = f"""
    {chap_header("Chapitre 14", "Espace étudiant (Portail natif /my)")}
    <p>
      Le choix d’un <strong>portail web natif (<code>/my</code>)</strong> en lecture seule offre aux étudiants
      une ergonomie claire sans exposer les menus techniques du back-office Odoo. Depuis l’accueil personnel
      (affichant moyenne pondérée, nombre de modules validés et accès rapides), l’étudiant accède à son
      emploi du temps hebdomadaire, à son relevé de notes individuel et aux ressources de sa filière.
    </p>

    <figure class="capture-figure">
      <div class="capture-frame" style="width:136mm;">
        <img src="{edt_uri}" alt="Emploi du temps étudiant MGSI /my/emploi-du-temps"/>
      </div>
      <figcaption class="figure-caption">
        <strong>Figure 12 —</strong> Route <code>/my/emploi-du-temps</code> (Alaoui Mohamed, MGSI) : séances
        hebdomadaires datées filtrées automatiquement sur sa filière.
      </figcaption>
    </figure>

    <figure class="capture-figure">
      <div class="capture-frame" style="width:136mm;">
        <img src="{notes_uri}" alt="Relevé de notes personnel /my/notes"/>
      </div>
      <figcaption class="figure-caption">
        <strong>Figure 13 —</strong> Route <code>/my/notes</code> : relevé individuel en lecture seule
        (13,07 / 20 de moyenne générale, 4 modules validés, détail contrôle/examen/finale).
      </figcaption>
    </figure>

    <p class="closing-note">
      Le cloisonnement strict interdit à tout étudiant la consultation des notes d’un pair (RG-07) ainsi que
      l’accès aux supports ou résumés IA d’une autre filière (RG-14), comme illustré aux chapitres 16 et 19.
    </p>
    """
    return page_chrome(16, 23, inner)


# ==============================================================================
# PAGE 17 — ARCHITECTURE ET FONCTIONNEMENT DE L'IA (SÉQUENCE UML VECTORIELLE)
# ==============================================================================
def build_page_17() -> str:
    logo_gemini = to_data_uri(ASSETS_LOGOS / "gemini_logo.svg")

    seq_svg = f"""
    <svg viewBox="0 0 1044 520" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg"
         style="display:block; background:#FFFFFF;">
      <defs>
        <marker id="seq-arr" viewBox="0 0 10 10" refX="8.5" refY="5"
                markerWidth="6.5" markerHeight="6.5" orient="auto">
          <path d="M 0 1.2 L 9 5 L 0 8.8 z" fill="#173B58"/>
        </marker>
        <marker id="seq-ret" viewBox="0 0 10 10" refX="8.5" refY="5"
                markerWidth="6.5" markerHeight="6.5" orient="auto">
          <path d="M 0 1.2 L 9 5 L 0 8.8 z" fill="#168779"/>
        </marker>
      </defs>

      <!-- Lifelines participants -->
      <g font-family="Segoe UI, sans-serif" font-size="12.5" font-weight="700" text-anchor="middle">
        <rect x="30" y="18" width="160" height="40" rx="3" fill="#173B58"/>
        <text x="110" y="43" fill="#FFFFFF">Professeur</text>

        <rect x="235" y="18" width="180" height="40" rx="3" fill="#173B58"/>
        <text x="325" y="43" fill="#FFFFFF">Odoo (Support &amp; Résumé)</text>

        <rect x="460" y="18" width="175" height="40" rx="3" fill="#245C80"/>
        <text x="547" y="43" fill="#FFFFFF">Tâche arrière-plan</text>

        <rect x="680" y="18" width="165" height="40" rx="3" fill="#FFFFFF" stroke="#168779" stroke-width="1.6"/>
        <image href="{logo_gemini}" x="706" y="22" width="113" height="32" preserveAspectRatio="xMidYMid meet"/>

        <rect x="884" y="18" width="138" height="40" rx="3" fill="#168779"/>
        <text x="953" y="43" fill="#FFFFFF">Étudiant (/my)</text>
      </g>

      <!-- Dashed vertical lifelines -->
      <g stroke="#B8C8D4" stroke-width="1.4" stroke-dasharray="5,4">
        <line x1="110" y1="58" x2="110" y2="500"/>
        <line x1="325" y1="58" x2="325" y2="500"/>
        <line x1="547" y1="58" x2="547" y2="500"/>
        <line x1="762" y1="58" x2="762" y2="500"/>
        <line x1="953" y1="58" x2="953" y2="500"/>
      </g>

      <!-- Sequence Messages (1..9 crisp and spaced) -->
      <g font-family="Segoe UI, sans-serif" font-size="11.8" fill="#232E38">
        <!-- 1 -->
        <line x1="110" y1="98" x2="325" y2="98" stroke="#173B58" stroke-width="1.6" marker-end="url(#seq-arr)"/>
        <text x="217" y="90" text-anchor="middle" font-weight="600">1. Dépose le PDF (&le; 10 Mo) et le publie</text>

        <!-- 2 -->
        <line x1="110" y1="142" x2="325" y2="142" stroke="#173B58" stroke-width="1.6" marker-end="url(#seq-arr)"/>
        <text x="217" y="134" text-anchor="middle" font-weight="600">2. Lance « Générer un résumé IA »</text>

        <!-- 3 -->
        <line x1="325" y1="184" x2="110" y2="184" stroke="#168779" stroke-width="1.5" stroke-dasharray="4,3" marker-end="url(#seq-ret)"/>
        <text x="217" y="176" text-anchor="middle" fill="#168779">3. Enregistre la demande (« En attente » — interface libre)</text>

        <!-- 4 -->
        <line x1="325" y1="228" x2="547" y2="228" stroke="#173B58" stroke-width="1.6" marker-end="url(#seq-arr)"/>
        <text x="436" y="220" text-anchor="middle" font-weight="600">4. Déclenche le traitement asynchrone</text>

        <!-- 5 -->
        <line x1="547" y1="274" x2="762" y2="274" stroke="#173B58" stroke-width="1.6" marker-end="url(#seq-arr)"/>
        <text x="654" y="266" text-anchor="middle" font-weight="600">5. Envoie le texte extrait (aucune donnée perso.)</text>

        <!-- 6 -->
        <line x1="762" y1="322" x2="547" y2="322" stroke="#168779" stroke-width="1.6" stroke-dasharray="4,3" marker-end="url(#seq-ret)"/>
        <text x="654" y="314" text-anchor="middle" fill="#168779">6. Retourne le résumé structuré en 5 rubriques</text>

        <!-- 7 -->
        <line x1="547" y1="366" x2="325" y2="366" stroke="#168779" stroke-width="1.5" stroke-dasharray="4,3" marker-end="url(#seq-ret)"/>
        <text x="436" y="358" text-anchor="middle" fill="#168779">7. Sauvegarde durée &amp; modèle &rarr; état « À vérifier »</text>

        <!-- 8 -->
        <line x1="110" y1="414" x2="325" y2="414" stroke="#173B58" stroke-width="1.6" marker-end="url(#seq-arr)"/>
        <text x="217" y="406" text-anchor="middle" font-weight="600">8. Relit, valide (Vérifié par) et publie</text>

        <!-- 9 -->
        <line x1="953" y1="464" x2="325" y2="464" stroke="#245C80" stroke-width="1.6" marker-end="url(#seq-arr)"/>
        <text x="639" y="456" text-anchor="middle" font-weight="600">9. Consulte le résumé IA publié pour sa filière sur /my</text>
      </g>
    </svg>
    """

    inner = f"""
    {chap_header("Chapitre 15", "Architecture et fonctionnement de l’IA")}
    <p>
      Le connecteur IA repose sur une interface interchangeable permettant de solliciter tout fournisseur
      compatible avec le format OpenAI via variables d’environnement, sans modifier le module Odoo. Lors de la
      première phase, le modèle Mistral sur NVIDIA NIM présentait des délais élevés (101 à 146 s), qui ont
      dépassé 240 s lors des essais suivants. Le basculement par configuration vers <strong>Google Gemini</strong>
      (<code>gemini-3.5-flash-lite</code>, clé gratuite Google AI Studio) a ramené les générations entre
      <strong>2,55 s et 12,88 s</strong>.
    </p>

    <figure class="diagram-figure">
      <div class="diagram-canvas" style="height:98mm;">
        {seq_svg}
      </div>
      <figcaption class="figure-caption">
        <strong>Figure 14 —</strong> Diagramme de séquence UML du traitement asynchrone et de la validation
        pédagogique des résumés IA.
      </figcaption>
    </figure>

    <h2 class="section-title">15.1 Chaîne complète du dépôt PDF à la consultation étudiante</h2>
    <div class="two-col-editorial">
      <div>
        <p>
          <strong>Extraction et génération en arrière-plan :</strong> lorsqu’un enseignant dépose un support PDF
          textuel (≤ 10 Mo) et lance la synthèse, l’ERP extrait le texte natif et rejette les documents scannés
          sans texte. La génération s’exécute ensuite en arrière-plan, permettant au professeur de poursuivre son
          travail sans blocage d’interface. En cas d’indisponibilité réseau, l’état passe en erreur contrôlée avec
          relance manuelle possible.
        </p>
      </div>
      <div>
        <p>
          <strong>Confidentialité et validation humaine :</strong> seul le contenu pédagogique extrait est transmis
          en HTTPS à Google Gemini (avec authentification par clé stockée dans <code>.env</code> hors Git), sans
          jamais exposer de nom ou de note d’étudiant. Le résumé obtenu en cinq rubriques demeure masqué aux
          étudiants tant que l’enseignant ne l’a pas marqué vérifié puis explicitement publié.
        </p>
      </div>
    </div>
    """
    return page_chrome(17, 23, inner)


# ==============================================================================
# PAGE 18 — RÉSULTATS ET ÉVALUATION IA (3 GÉNÉRATIONS + PREUVES CÔTE À CÔTE)
# ==============================================================================
def build_page_18() -> str:
    prof_pub_uri = crop_screenshot("14_prof_resume_publie.png", (0.0, 0.0, 1.0, 0.94), "p18")
    stu_res_uri = crop_screenshot("19_etudiant_resume_ia.png", (0.0, 0.0, 1.0, 0.94), "p18")

    inner = f"""
    {chap_header("Chapitre 16", "Résultats et évaluation de l’IA")}
    <p>
      Trois supports de cours distincts ont fait l’objet d’une génération réelle avec
      <code>gemini-3.5-flash-lite</code> sur la base migrée <code>ensiasd_erp</code>. Les tableaux suivants
      distinguent les mesures et scores issus de l’évaluation automatisée de la relecture et de la vérification
      humaine effectuées par les membres du trinôme sur les trois résumés produits.
    </p>

    <table class="acad-table ultra-compact">
      <thead>
        <tr>
          <th style="width:44%;">Support pédagogique PDF</th>
          <th style="width:12%;">Module</th>
          <th style="width:11%;">Durée</th>
          <th style="width:17%;">Source / Résumé</th>
          <th style="width:16%;">État en base</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td>Génie logiciel : modélisation UML et cycle de développement</td>
          <td><code>MGS-103</code></td>
          <td>2,55 s</td>
          <td>2 646 / 2 991 car.</td>
          <td>Vérifié &amp; Publié</td>
        </tr>
        <tr>
          <td>Administration de bases de données : sauvegarde, sécurité, perf.</td>
          <td><code>SDB-202</code></td>
          <td>2,62 s</td>
          <td>2 546 / 3 091 car.</td>
          <td>Vérifié &amp; Publié</td>
        </tr>
        <tr>
          <td>Intégration d’un ERP : méthodologie et bonnes pratiques</td>
          <td><code>SDB-203</code></td>
          <td>12,88 s</td>
          <td>3 545 / 2 955 car.</td>
          <td>Vérifié &amp; Publié</td>
        </tr>
      </tbody>
    </table>

    <table class="acad-table ultra-compact" style="margin-top:2.5mm;">
      <thead>
        <tr>
          <th style="width:30%;">Critère d’évaluation (/5)</th>
          <th style="width:12%;">MGS-103</th>
          <th style="width:12%;">SDB-202</th>
          <th style="width:12%;">SDB-203</th>
          <th style="width:15%;">Moy. automatisée</th>
          <th style="width:19%;">Vérification du trinôme</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><strong>Fidélité au document source</strong></td>
          <td>5,0</td><td>5,0</td><td>5,0</td><td><strong>5,0 / 5</strong></td><td>Vérifié</td>
        </tr>
        <tr>
          <td><strong>Couverture des concepts</strong></td>
          <td>4,5</td><td>4,5</td><td>5,0</td><td><strong>4,7 / 5</strong></td><td>Vérifié</td>
        </tr>
        <tr>
          <td><strong>Clarté et structuration (5 rubriques)</strong></td>
          <td>5,0</td><td>5,0</td><td>5,0</td><td><strong>5,0 / 5</strong></td><td>Vérifié</td>
        </tr>
        <tr>
          <td><strong>Concision (sans invention)</strong></td>
          <td>4,0</td><td>4,0</td><td>4,5</td><td><strong>4,2 / 5</strong></td><td>Vérifié</td>
        </tr>
      </tbody>
    </table>

    <p style="font-size:9.1pt; line-height:1.4; margin-top:2mm; margin-bottom:2.5mm;">
      <strong>Évaluation automatisée et vérification humaine du trinôme :</strong> les notes numériques ci-dessus
      proviennent exclusivement de la grille d’évaluation automatisée ; les trois résumés générés par Gemini ont
      par ailleurs été relus et vérifiés par les membres du trinôme, tandis que les captures ci-dessous démontrent
      le circuit technique complet sous le compte de démonstration <code>P001</code> (sans validation directe de
      l’enseignante). <em>Limites observées :</em> absence d’OCR sur PDF scannés, indisponibilité ponctuelle du
      palier gratuit (un code <code>503</code> sur SDB-203 relancé avec succès) et résumés parfois aussi développés
      que des supports courts.
    </p>

    <div class="side-by-side-captures">
      <figure class="capture-figure-half">
        <div class="capture-frame-full">
          <img src="{prof_pub_uri}" alt="Validation et publication professeur P001"/>
        </div>
        <figcaption class="figure-caption">
          <strong>Figure 15 —</strong> Compte professeur P001 : résumé Gemini généré en 2,55 s, marqué vérifié
          et publié.
        </figcaption>
      </figure>
      <figure class="capture-figure-half">
        <div class="capture-frame-full">
          <img src="{stu_res_uri}" alt="Consultation étudiant portail /my/resume/5"/>
        </div>
        <figcaption class="figure-caption">
          <strong>Figure 16 —</strong> Portail étudiant (<code>/my/resume/5</code>) : consultation réelle du
          résumé publié en lecture seule.
        </figcaption>
      </figure>
    </div>
    """
    return page_chrome(18, 23, inner)


# ==============================================================================
# PAGE 19 — MIGRATION : PRÉPARATION ET NETTOYAGE (HYBRID PIPELINE + EXTRAITS)
# ==============================================================================
def build_page_19() -> str:
    img_funnel = to_data_uri(ASSETS_ISO / "migration_funnel.png")
    logo_excel = to_data_uri(ASSETS_LOGOS / "excel_logo.svg")
    logo_python = to_data_uri(ASSETS_LOGOS / "python_logo.svg")
    logo_odoo = to_data_uri(ASSETS_LOGOS / "odoo_logo.svg")
    logo_pg = to_data_uri(ASSETS_LOGOS / "postgresql_logo.svg")

    pipe_svg = f"""
    <svg viewBox="0 0 1044 375" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg"
         style="display:block; background:#FFFFFF;">
      <defs>
        <marker id="m-arr" viewBox="0 0 10 10" refX="8.5" refY="5"
                markerWidth="6" markerHeight="6" orient="auto">
          <path d="M 0 1.2 L 9 5 L 0 8.8 z" fill="#173B58"/>
        </marker>
        <marker id="m-rej" viewBox="0 0 10 10" refX="8.5" refY="5"
                markerWidth="5.5" markerHeight="5.5" orient="auto">
          <path d="M 0 1.2 L 9 5 L 0 8.8 z" fill="#C85A53"/>
        </marker>
      </defs>

      <!-- Step 1: 7 Excel Workbooks -->
      <image href="{logo_excel}" x="62" y="42" width="44" height="44" preserveAspectRatio="xMidYMid meet"/>
      <text x="84" y="108" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="13.5" font-weight="700" fill="#173B58">
        1. Sources Excel
      </text>
      <text x="84" y="128" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="12" font-weight="700" fill="#168779">
        7 fichiers • 586 lignes
      </text>
      <text x="84" y="146" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="10.8" fill="#465866">
        39 anomalies réalistes
      </text>

      <!-- Arrow 1 -> 2 -->
      <line x1="158" y1="88" x2="218" y2="88" stroke="#173B58" stroke-width="1.8" marker-end="url(#m-arr)"/>

      <!-- Step 2: Isometric Funnel + Python -->
      <image href="{img_funnel}" x="226" y="12" width="230" height="145" preserveAspectRatio="xMidYMid meet"/>
      <image href="{logo_python}" x="236" y="12" width="26" height="26" preserveAspectRatio="xMidYMid meet"/>
      <text x="342" y="174" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="13.5" font-weight="700" fill="#173B58">
        2. Profilage &amp; Nettoyage
      </text>
      <text x="342" y="193" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="12" font-weight="700" fill="#168779">
        570 lignes nettoyées
      </text>
      <text x="342" y="210" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="10.5" fill="#465866">
        62 décisions tracées (46 corrigées / 16 rejetées)
      </text>

      <!-- Cleaning reject branch -->
      <line x1="342" y1="218" x2="342" y2="256" stroke="#C85A53" stroke-width="1.5" stroke-dasharray="4,3" marker-end="url(#m-rej)"/>
      <text x="342" y="275" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="11.5" font-weight="700" fill="#C85A53">
        − 16 lignes rejetées
      </text>
      <text x="342" y="291" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="10.2" fill="#536B7B">
        (doublons, hors bornes, conflits)
      </text>

      <!-- Arrow 2 -> 3 -->
      <line x1="466" y1="88" x2="532" y2="88" stroke="#173B58" stroke-width="1.8" marker-end="url(#m-arr)"/>

      <!-- Step 3: Odoo ORM Validation -->
      <image href="{logo_odoo}" x="568" y="48" width="110" height="34" preserveAspectRatio="xMidYMid meet"/>
      <text x="623" y="108" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="13.5" font-weight="700" fill="#173B58">
        3. Import ORM idempotent
      </text>
      <text x="623" y="128" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="12" font-weight="700" fill="#168779">
        534 lignes sources importées
      </text>
      <text x="623" y="146" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="10.8" fill="#465866">
        Ordre référentiel strict • 0 doublon
      </text>

      <!-- RG-18 refusal branch -->
      <line x1="623" y1="158" x2="623" y2="256" stroke="#C85A53" stroke-width="1.5" stroke-dasharray="4,3" marker-end="url(#m-rej)"/>
      <text x="623" y="275" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="11.5" font-weight="700" fill="#C85A53">
        − 36 refus RG-18 à l’import
      </text>
      <text x="623" y="291" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="10.2" fill="#536B7B">
        (18 SDB-205 + 18 SDB-203 sans épreuve)
      </text>

      <!-- Arrow 3 -> 4 -->
      <line x1="726" y1="88" x2="788" y2="88" stroke="#173B58" stroke-width="1.8" marker-end="url(#m-arr)"/>

      <!-- Step 4: PostgreSQL Final DB + Grade Synthesis -->
      <image href="{logo_pg}" x="874" y="34" width="52" height="52" preserveAspectRatio="xMidYMid meet"/>
      <text x="900" y="108" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="13.5" font-weight="700" fill="#173B58">
        4. Base Odoo &amp; Calcul
      </text>
      <text x="900" y="128" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="12" font-weight="700" fill="#168779">
        438 notes + 197 finales
      </text>
      <text x="900" y="148" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="12.5" font-weight="700" fill="#173B58">
        = 635 notes en base
      </text>
      <text x="900" y="168" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="10.5" fill="#465866">
        40 étudiants, 10 profs, 12 modules,
      </text>
      <text x="900" y="183" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="10.5" fill="#465866">
        22 épreuves, 12 séances, 22 agendas
      </text>

      <!-- Bottom clean summary rule -->
      <line x1="28" y1="322" x2="1016" y2="322" stroke="#173B58" stroke-width="1.2"/>
      <text x="522" y="346" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="11.8" font-weight="700" fill="#173B58">
        Bilan arithmétique : 586 brutes &minus; 16 rejets = 570 nettoyées &minus; 36 refus RG-18 = 534 lignes sources importées (438 notes + 197 finales = 635).
      </text>
    </svg>
    """

    inner = f"""
    {chap_header("Chapitre 17", "Migration : préparation et nettoyage")}
    <p>
      Les sept classeurs sources regroupent <strong>586 lignes brutes</strong> dans lesquelles <strong>39 anomalies
      réalistes</strong> ont été introduites. Le traitement préalable sépare rigoureusement les données
      normalisées des lignes douteuses rejetées avant toute insertion dans Odoo.
    </p>

    <figure class="diagram-figure compact-fig">
      <div class="diagram-canvas" style="height:68mm;">
        {pipe_svg}
      </div>
      <figcaption class="figure-caption">
        <strong>Figure 17 —</strong> Parcours des données : des sept classeurs Excel bruts vers l’importation ORM
        et la base PostgreSQL finale.
      </figcaption>
    </figure>

    <h2 class="section-title">17.1 Extraits réels avant/après nettoyage et correspondance métier</h2>
    <table class="acad-table ultra-compact">
      <thead>
        <tr>
          <th style="width:50%;">Extrait réel brut (<code>data/v2/*.xlsx</code>)</th>
          <th style="width:50%;">Résultat réel (<code>cleaned_v2/</code> ou <code>rejected_v2/</code>)</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><code>L24 Etudiants.xlsx : E2026023 | Sabri Aya | aya.sabri@etu.ensiasd.ac.ma | 30.06.2005</code></td>
          <td><code>cleaned/etudiants : aya.sabri@etu.ensiasd.uiz.ac.ma | naiss=2005-06-30</code></td>
        </tr>
        <tr>
          <td><code>L36 Etudiants.xlsx : E2026035 | Cherkaoui | Filiere='MGSI-II' | Groupe='S-G1'</code></td>
          <td><code>cleaned/etudiants : filiere='SDBDIA' (résolue par groupe S-G1)</code></td>
        </tr>
        <tr>
          <td><code>L42 Etudiants.xlsx : E2026005 (doublon L6) | +212 674 73 12 62</code></td>
          <td><code>rejected/etudiants : ligne 41, doublon de matricule E2026005</code></td>
        </tr>
        <tr>
          <td><code>L18 &amp; L100 Notes.xlsx : E2026002 Note=25 | E2026009 Note='AB'</code></td>
          <td><code>rejected/notes : note hors bornes (25.0) | cleaned : absent=1</code></td>
        </tr>
      </tbody>
    </table>

    <table class="acad-table ultra-compact" style="margin-top:2.5mm;">
      <thead>
        <tr>
          <th style="width:32%;">Fichier Excel source</th>
          <th style="width:36%;">Objet(s) Odoo alimenté(s)</th>
          <th style="width:32%;">Clé métier d’idempotence</th>
        </tr>
      </thead>
      <tbody>
        <tr><td><code>Etudiants / Professeurs.xlsx</code></td><td>Étudiant, Professeur (+ Contact, Employé, Utilisateur)</td><td>Matricule unique</td></tr>
        <tr><td><code>Modules_Filieres.xlsx</code></td><td>Filière, Module scolaire</td><td>Code filière, code module</td></tr>
        <tr><td><code>Horaires_Enseignement.xlsx</code></td><td>Séance d’enseignement datée</td><td>Module, jour, heure de début</td></tr>
        <tr><td><code>Calendrier_Controles / Examens</code></td><td>Contrôle, Examen, Surveillance, Agenda</td><td>Référence (<code>CT-*</code> / <code>EX-*</code>)</td></tr>
        <tr><td><code>Notes.xlsx</code></td><td>Note (contrôle, examen, puis finale 40/60)</td><td>Étudiant, module, type, session</td></tr>
      </tbody>
    </table>
    <p class="table-footnote">
      Une <em>normalisation</em> uniformise les formats (dates, téléphones, casse, domaine courriel) ; une
      <em>correction documentée</em> résout une incohérence sans ambiguïté ; un <em>rejet</em> écarte toute
      donnée invalide sans altération silencieuse.
    </p>
    """
    return page_chrome(19, 23, inner)


# ==============================================================================
# PAGE 20 — MIGRATION : IMPORTATION, RÉCONCILIATION EXACTE & PREUVE ODOO
# ==============================================================================
def build_page_20() -> str:
    notes_uri = crop_screenshot("09_admin_notes.png", (0.0, 0.0, 1.0, 0.72), "p20")

    inner = f"""
    {chap_header("Chapitre 18", "Migration : importation et résultats")}
    <p>
      L’importation dans <code>ensiasd_erp</code> s’effectue exclusivement par l’ORM Odoo selon l’ordre
      référentiel strict : <em>année → filières → modules → professeurs → étudiants → contrôles/examens →
      séances → notes → calcul groupé des finales</em>. La recherche préalable par clé métier garantit une
      <strong>idempotence complète</strong> (zéro doublon lors d’une réexécution).
    </p>

    <table class="acad-table ultra-compact">
      <thead>
        <tr>
          <th style="width:23%;">Fichier source</th>
          <th style="width:8%;">Brutes</th>
          <th style="width:8%;">Rejets</th>
          <th style="width:9%;">Nettoy.</th>
          <th style="width:8%;">RG-18</th>
          <th style="width:9%;">Import</th>
          <th style="width:35%;">Enregistrements créés en base</th>
        </tr>
      </thead>
      <tbody>
        <tr><td><code>Etudiants.xlsx</code></td><td>41</td><td>1</td><td>40</td><td>0</td><td>40</td><td>40 étudiants + 40 contacts + 40 portail</td></tr>
        <tr><td><code>Professeurs.xlsx</code></td><td>11</td><td>1</td><td>10</td><td>0</td><td>10</td><td>10 profs + 10 contacts + 10 RH</td></tr>
        <tr><td><code>Modules_Filieres.xlsx</code></td><td>13</td><td>1</td><td>12</td><td>0</td><td>12</td><td>12 modules + 2 filières (MGSI, SDBDIA)</td></tr>
        <tr><td><code>Horaires_Enseignement</code></td><td>15</td><td>3</td><td>12</td><td>0</td><td>12</td><td>12 séances datées sans conflit</td></tr>
        <tr><td><code>Calendrier_Controles</code></td><td>13</td><td>2</td><td>11</td><td>0</td><td>11</td><td>11 contrôles + agenda + surveillances</td></tr>
        <tr><td><code>Calendrier_Examens</code></td><td>13</td><td>2</td><td>11</td><td>0</td><td>11</td><td>11 examens + agenda (42 surveillances)</td></tr>
        <tr><td><code>Notes.xlsx</code></td><td>480</td><td>6</td><td>474</td><td>36</td><td>438</td><td>438 (218 CT + 220 EX) + 197 finales = 635</td></tr>
        <tr class="row-total">
          <td><strong>TOTAL</strong></td><td><strong>586</strong></td><td><strong>16</strong></td><td><strong>570</strong></td>
          <td><strong>36</strong></td><td><strong>534</strong></td><td><strong>534 sources + objets dérivés</strong></td>
        </tr>
      </tbody>
    </table>

    <div class="editorial-note" style="margin-top:2.5mm; font-size:9pt; line-height:1.42;">
      <strong>Réconciliation complète des comptages :</strong>
      <strong>(1) 39 anomalies vs 62 décisions :</strong> le registre trace 46 arbitrages <em>CORRIGE</em>
      (39 migrations de domaine vers <code>@etu.ensiasd.uiz.ac.ma</code> + 6 corrections de cellules +
      1 absence <code>AB</code> conservée) et 16 <em>REJETE</em>.
      <strong>(2) 36 refus RG-18 :</strong> 18 notes sur <code>CT-SDB-205</code> et 18 notes sur
      <code>EX-SDB-203</code>, dont les évaluations invalides avaient été rejetées au nettoyage.
      <strong>(3) 23 cas ignorés vs 43 couples sans finale :</strong> sur 240 couples étudiant-module
      attendus, 220 notes d’examen ont été importées (20 couples sans examen : 18 <code>SDB-203</code> et
      2 rejets au nettoyage). Le calcul itère sur ces 220 examens : il crée <strong>197 finales</strong> et
      ignore <strong>23 cas</strong> (22 sans contrôle valide dont 18 <code>SDB-205</code> + 1 absence
      <code>AB</code>), soit 20 + 23 = <strong>43 couples</strong> sans note finale.
    </div>

    <div class="migration-proof-row" style="margin-top:3mm;">
      <figure style="flex:1.45; margin:0;">
        <div class="capture-frame-full">
          <img src="{notes_uri}" alt="Registre consolidé des 635 notes dans Odoo"/>
        </div>
        <figcaption class="figure-caption">
          <strong>Figure 18 —</strong> Registre des 635 notes dans Odoo (438 importées + 197 finales calculées).
        </figcaption>
      </figure>
      <div class="json-excerpt-col">
        <div class="json-caption">Extrait de <code>import_report_v2.json</code></div>
        <pre class="json-code">{{
  "created": {{
    "filieres": 2, "modules": 12,
    "professeurs": 10, "etudiants": 40,
    "ensiasd.controle": 11,
    "ensiasd.examen": 11,
    "seances": 12, "notes": 438
  }},
  "erreurs": [ /* 36 refus RG-18 */ ],
  "notes_finales": {{
    "created": 197, "updated": 0,
    "skipped": 23
  }},
  "notes_total": 635,
  "evenements_agenda": 22
}}</pre>
      </div>
    </div>
    """
    return page_chrome(20, 23, inner)


# ==============================================================================
# PAGE 21 — TESTS ET RECETTE (MATRICE + PREUVE VISUELLE D'ISOLATION RG-14)
# ==============================================================================
def build_page_21() -> str:
    iso_uri = crop_screenshot("20_etudiant_sdbdia_isolation.png", (0.04, 0.06, 0.96, 0.45), "p21")

    inner = f"""
    {chap_header("Chapitre 19", "Tests et recette")}
    <p>
      La validation combine une suite automatisée exécutée sur la base isolée <code>ensiasd_erp_test</code>
      et une recette interactive multi-profils sur l’instance principale (port 8070). D’après le journal réel
      <code>logs/tests_20261213_205154.log</code>, les trois suites totalisent exactement <strong>38 tests</strong> :
      règles métier (<strong>18 tests</strong>), sécurité des profils (<strong>13 tests</strong>) et file IA
      (<strong>7 tests</strong>), avec <strong>0 échec et 0 erreur</strong>.
    </p>
    <p style="font-size:9.3pt;">
      <em>Périmètre de simulation :</em> les 7 tests unitaires de la file IA utilisent un fournisseur simulé
      (<code>MockAiProvider</code>) pour éprouver les transitions d’états sans dépendance réseau ; ils ne
      remplacent pas les 3 générations réelles sous Google Gemini documentées au chapitre 16.
    </p>

    <h2 class="section-title">19.1 Matrice synthétique des scénarios de recette</h2>
    <table class="acad-table compact-table">
      <thead>
        <tr>
          <th style="width:28%;">Scénario / Suite vérifiée</th>
          <th style="width:31%;">Comportement attendu</th>
          <th style="width:31%;">Preuve constatée</th>
          <th style="width:10%;">Statut</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><strong>Règles métier (18 tests)</strong><br/><span class="muted">Conflits, bornes, calcul 40/60</span></td>
          <td>Rejet de toute violation RG ; acceptation des créneaux contigus et calcul protégé.</td>
          <td>18/18 tests réussis et vérifiés sur la base migrée de 635 notes.</td>
          <td><strong>PASS</strong></td>
        </tr>
        <tr>
          <td><strong>Sécurité des profils (13 tests)</strong><br/><span class="muted">Admin / Professeur / Étudiant</span></td>
          <td>Lecture seule étudiant (RG-06/07), filtrage par module (RG-05) et par filière (RG-14).</td>
          <td>13/13 tests réussis + contrôle navigateur sur 4 comptes réels distincts.</td>
          <td><strong>PASS</strong></td>
        </tr>
        <tr>
          <td><strong>File IA asynchrone (7 tests)</strong><br/><span class="muted">États &amp; reprises (mocké)</span></td>
          <td>Enchaînement attente &rarr; vérification &rarr; publication et traçabilité du validateur.</td>
          <td>7/7 tests unitaires réussis ; cycle réel validé séparément sous Gemini.</td>
          <td><strong>PASS</strong></td>
        </tr>
        <tr>
          <td><strong>Recette navigateur &amp; secrets</strong><br/><span class="muted">Instance port 8070</span></td>
          <td>Tableaux de bord opérationnels, portail isolé et absence de clé API dans le dépôt.</td>
          <td>3 profils validés (figures 6 à 16 et 18) ; <code>check_secrets.py</code> : 0 secret dans Git.</td>
          <td><strong>PASS</strong></td>
        </tr>
      </tbody>
    </table>

    <figure class="capture-figure" style="margin-top:3.5mm;">
      <div class="capture-frame" style="width:146mm;">
        <img src="{iso_uri}" alt="Preuve visuelle d'isolation par filière SDBDIA sur /my/supports"/>
      </div>
      <figcaption class="figure-caption">
        <strong>Figure 19 —</strong> Preuve d’isolation sur le portail étudiant (<code>Sabri Aya</code>, filière
        SDBDIA) : seuls les supports <code>SDB-202</code> et <code>SDB-203</code> sont visibles (aucun accès aux
        contenus MGSI, conformément à RG-14).
      </figcaption>
    </figure>
    """
    return page_chrome(21, 23, inner)


# ==============================================================================
# PAGE 22 — DÉPLOIEMENT, FORMATION ET CONDUITE DU CHANGEMENT
# ==============================================================================
def build_page_22() -> str:
    inner = f"""
    {chap_header("Chapitre 20", "Déploiement et conduite du changement")}
    <div class="editorial-note" style="margin-bottom:4mm;">
      <strong>Précision sur le cadre d’exécution :</strong> l’application est exécutée exclusivement en local
      sur poste Windows (port dédié 8070) à partir de données simulées ; elle n’est pas déployée sur
      l’infrastructure de production de l’ENSIASD. La démarche présentée ci-dessous formalise le plan théorique
      d’accompagnement en vue d’une mise en œuvre réelle.
    </div>

    <h2 class="section-title">20.1 Plan théorique de déploiement et maîtrise des risques</h2>
    <p>
      <strong>1. Préparation technique :</strong> installation d’Odoo 20 et PostgreSQL 16 sur un serveur dédié
      derrière un proxy inverse HTTPS, durcissement des paramètres (<code>list_db = False</code>), externalisation
      des clés d’API et mise en place de sauvegardes quotidiennes automatisées avant toute ouverture aux utilisateurs.
    </p>
    <p>
      <strong>2. Migration réelle &amp; déploiement pilote :</strong> profilage et arbitrage humain des fichiers
      administratifs réels, rejeu complet des 38 tests en préproduction, puis démarrage progressif sur un semestre
      pilote encadré par un enseignant référent par filière et un support à trois niveaux (scolarité,
      administrateur technique, équipe projet).
    </p>
    <p>
      <strong>3. Conduite du changement &amp; plan de retour arrière :</strong> suppression des doubles saisies et
      du calcul manuel des moyennes au profit de l’outil centralisé. Durant la période de bascule, les anciens
      classeurs restent archivés en lecture seule et une restauration immédiate de la sauvegarde J−1 reste
      prévue en cas d’anomalie bloquante.
    </p>

    <h2 class="section-title" style="margin-top:4.5mm;">20.2 Plan de formation par catégorie d’acteurs</h2>
    <table class="acad-table" style="margin-top:2mm;">
      <thead>
        <tr>
          <th style="width:23%;">Catégorie d’acteurs</th>
          <th style="width:17%;">Format</th>
          <th style="width:38%;">Objectifs opérationnels visés</th>
          <th style="width:22%;">Support remis</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><strong>Administration scolarité</strong></td>
          <td>2 &times; 2 h (atelier)</td>
          <td>Pilotage des référentiels, planification sans conflit, calcul groupé 40/60 et gestion des rejets.</td>
          <td>Guide complet administration</td>
        </tr>
        <tr>
          <td><strong>Professeurs</strong></td>
          <td>1 h + 30 min Q/R</td>
          <td>Usage de « Ma journée », saisie des notes, dépôt PDF, lancement, relecture et publication IA.</td>
          <td>Fiche synthétique &amp; démo</td>
        </tr>
        <tr>
          <td><strong>Étudiants</strong></td>
          <td>15 min (rentrée)</td>
          <td>Connexion au portail <code>/my</code>, lecture de l’emploi du temps, des notes et des résumés publiés.</td>
          <td>Guide étudiant portail</td>
        </tr>
        <tr>
          <td><strong>Administrateur technique</strong></td>
          <td>1 journée (transfert)</td>
          <td>Configuration des variables <code>.env</code>, sauvegardes, exécution des tests et contrôle des secrets.</td>
          <td>Guides installation &amp; lancement</td>
        </tr>
      </tbody>
    </table>
    <p class="table-footnote">
      Critères de suivi post-bascule : 100 % des notes saisies directement dans l’ERP, zéro écart de calcul sur
      échantillon vérifié et relecture humaine systématique avant diffusion des synthèses IA.
    </p>
    """
    return page_chrome(22, 23, inner)


# ==============================================================================
# PAGE 23 — CONCLUSION, RÉPARTITION DU TRAVAIL ET CODE SOURCE
# ==============================================================================
def build_page_23() -> str:
    inner = f"""
    {chap_header("Chapitre 21", "Conclusion, répartition et code source")}
    <h2 class="section-title" style="margin-top:0;">21.1 Bilan général, limites et perspectives</h2>
    <p>
      Le projet aboutit à un système de gestion académique intégré sous Odoo 20 répondant à l’ensemble des
      exigences du cahier des charges pour l’ENSIASD Taroudant : paramétrage de quatre modules standard, module
      spécifique <code>ensiasd_school</code> appliquant 20 règles métier, trois espaces utilisateurs distincts
      incluant un portail étudiant natif, migration réconciliée des sept classeurs Excel (586 lignes brutes
      vers 534 sources importées et 635 notes en base), trois résumés réellement générés avec Google Gemini et
      38 tests automatisés tous passants.
    </p>
    <p>
      Trois limites restent assumées dans ce cadre académique : le périmètre s’appuie sur un jeu de données
      fictives locales, l’extraction PDF exclut les documents scannés dépourvus de couche texte (absence d’OCR)
      et l’évaluation pédagogique réelle des résumés par les enseignants et étudiants reste à conduire en situation
      réelle. À moyen terme, l’architecture modulaire facilite l’extension vers de nouvelles filières, la gestion
      complète des sessions de rattrapage et l’ajout optionnel d’un module OCR.
    </p>

    <h2 class="section-title">21.2 Répartition du travail</h2>
    <table class="acad-table compact-table">
      <thead>
        <tr>
          <th style="width:27%;">Membre du trinôme</th>
          <th style="width:73%;">Lots et responsabilités</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><strong>BELLAOUI BRAHIM</strong></td>
          <td>Cadrage fonctionnel, modélisation des sept classeurs Excel bruités, pipeline de profilage et de
          nettoyage, registre de réconciliation et contrôle des comptages migrés.</td>
        </tr>
        <tr>
          <td><strong>DAHKOUNE ZAKARIA</strong></td>
          <td>Architecture isolée Odoo 20, conception et simplification du module <code>ensiasd_school</code>,
          intégration du service IA pluggable (bascule Google Gemini) et suivi des générations.</td>
        </tr>
        <tr>
          <td><strong>SANBOULI MOUNIR</strong></td>
          <td>Paramétrage des modules standard (Contacts, Calendrier, Employés, Portail), matrice de sécurité,
          tableaux de bord, exécution des 38 tests et conduite du changement.</td>
        </tr>
      </tbody>
    </table>

    <h2 class="section-title">21.3 Code source et lancement</h2>
    <div class="editorial-note" style="font-size:9.3pt; line-height:1.45;">
      <strong>Dépôt de code source :</strong> projet versionné localement sur la branche <code>v2</code> dans
      le dossier <code>D:\\Dev\\ERP_PROJET</code>. Lien GitHub distant :
      <a href="https://github.com/zakaria1n/ensiasd-erp" style="color:#168779; text-decoration:none; font-weight:600;">https://github.com/zakaria1n/ensiasd-erp</a>.<br/>
      <strong>Lancement &amp; vérifications locales :</strong> <code>.\\scripts\\start_instance.ps1</code> (port
      <code>8070</code>), <code>.\\scripts\\run_tests.ps1</code> (base test isolée) et
      <code>python -X utf8 scripts\\check_secrets.py</code> (contrôle d’absence de clés dans le dépôt).
    </div>
    """
    return page_chrome(23, 23, inner)


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8"/>
<style>
  @page { size: A4 portrait; margin: 0; }
  * { box-sizing: border-box; }
  html, body {
    margin: 0; padding: 0; background: #FFFFFF; color: #232E38;
    -webkit-print-color-adjust: exact; print-color-adjust: exact;
  }
  .a4-page {
    width: 210mm; height: 297mm;
    padding: 14.5mm 17.5mm 13.5mm 17.5mm;
    background: #FFFFFF;
    display: flex; flex-direction: column; justify-content: space-between;
    page-break-after: always; overflow: hidden;
  }
  .a4-page:last-child { page-break-after: auto; }

  .running-header {
    display: flex; justify-content: space-between; align-items: baseline;
    font-family: "Segoe UI", "Calibri", sans-serif; font-size: 8.1pt; color: #536B7B;
    border-bottom: 0.6pt solid #DAE6EC; padding-bottom: 2mm; margin-bottom: 4.5mm; flex-shrink: 0;
  }
  .running-footer {
    display: flex; justify-content: space-between; align-items: baseline;
    font-family: "Segoe UI", "Calibri", sans-serif; font-size: 8.1pt; color: #536B7B;
    border-top: 0.6pt solid #DAE6EC; padding-top: 2mm; margin-top: 3.5mm; flex-shrink: 0;
  }
  .page-body { flex: 1; display: flex; flex-direction: column; overflow: hidden; }

  /* Chapter & Section Headings */
  .chapter-kicker {
    font-family: "Segoe UI", "Calibri", sans-serif; font-size: 8.3pt; font-weight: 700;
    text-transform: uppercase; letter-spacing: 1.4pt; color: #168779; margin-bottom: 1mm;
  }
  .chapter-title {
    font-family: "Segoe UI", "Calibri", sans-serif; font-size: 18.2pt; font-weight: 700;
    color: #173B58; margin: 0 0 2mm 0; line-height: 1.15; letter-spacing: -0.2pt;
  }
  .accent-rule { width: 14mm; height: 0.9mm; background: #168779; margin-bottom: 3.6mm; }
  .section-title {
    font-family: "Segoe UI", "Calibri", sans-serif; font-size: 11.1pt; font-weight: 700;
    color: #173B58; margin: 3.4mm 0 1.5mm 0; line-height: 1.24;
  }

  /* Body Copy */
  p {
    font-family: "Georgia", "Cambria", serif; font-size: 9.5pt; line-height: 1.43;
    text-align: justify; color: #232E38; margin: 0 0 2.3mm 0; hyphens: auto;
  }
  .lead-paragraph { font-size: 9.85pt; line-height: 1.46; color: #1B2733; margin-bottom: 2.8mm; }
  code {
    font-family: "Consolas", "Courier New", monospace; font-size: 8.5pt;
    color: #173B58; background: #F4F7F9; padding: 0.15mm 0.9mm;
  }
  strong { color: #173B58; font-weight: 700; }
  .muted { color: #536B7B; font-size: 8.4pt; }

  .editorial-note {
    font-family: "Georgia", "Cambria", serif; font-size: 9.3pt; line-height: 1.44;
    text-align: justify; color: #2C3A47; border-left: 0.9mm solid #168779;
    padding: 0.4mm 0 0.4mm 3.6mm; margin-top: 1.2mm; background: #FFFFFF;
  }
  .table-footnote {
    font-family: "Segoe UI", "Calibri", sans-serif; font-size: 8.5pt; line-height: 1.38;
    color: #485C6B; text-align: justify; margin-top: 2mm; margin-bottom: 0;
  }

  /* Academic Tables (sober, thin hairlines, navy header rule) */
  .acad-table {
    width: 100%; border-collapse: collapse; margin: 1.2mm 0 2mm 0;
    font-family: "Segoe UI", "Calibri", sans-serif; font-size: 8.8pt; line-height: 1.34;
  }
  .acad-table thead th {
    background: #173B58; color: #FFFFFF; font-weight: 600; text-align: left;
    padding: 2.1mm 2.4mm; border: 0.5pt solid #173B58;
  }
  .acad-table thead th code {
    background: transparent; color: #E8F1F5; padding: 0; font-size: inherit;
  }
  .acad-table tbody td {
    padding: 1.9mm 2.4mm; vertical-align: top; color: #232E38;
    border-bottom: 0.5pt solid #DAE6EC; border-left: 0.4pt solid #EDF2F5; border-right: 0.4pt solid #EDF2F5;
  }
  .acad-table tbody tr:nth-child(even) td { background: #FAFBFD; }
  .acad-table.compact-table { font-size: 8.4pt; line-height: 1.30; }
  .acad-table.compact-table thead th { padding: 1.6mm 2mm; }
  .acad-table.compact-table tbody td { padding: 1.45mm 2mm; }
  .acad-table.ultra-compact { font-size: 8.0pt; line-height: 1.24; }
  .acad-table.ultra-compact thead th { padding: 1.2mm 1.8mm; }
  .acad-table.ultra-compact tbody td { padding: 0.95mm 1.8mm; }
  .acad-table .row-total td { background: #EEF4F7 !important; border-top: 0.9pt solid #173B58; }

  /* Two-Column Editorial Prose */
  .two-col-editorial { display: grid; grid-template-columns: 1fr 1fr; gap: 7mm; margin-top: 1mm; }
  .two-col-editorial p { font-size: 9.2pt; line-height: 1.42; margin-bottom: 0; }

  /* Figures & Captions */
  .diagram-figure { margin: 1.8mm 0 1.8mm 0; padding: 0; display: flex; flex-direction: column; }
  .diagram-figure.compact-fig { margin: 1mm 0 1.2mm 0; }
  .diagram-canvas { width: 100%; background: #FFFFFF; }
  .figure-caption {
    width: 100%; font-family: "Segoe UI", "Calibri", sans-serif; font-size: 8.4pt;
    line-height: 1.35; color: #485C6B; text-align: center; margin-top: 1.6mm;
  }
  .figure-caption strong { color: #173B58; }

  /* Captures */
  .capture-figure {
    margin: 1.4mm 0 2mm 0; padding: 0; display: flex; flex-direction: column; align-items: center;
  }
  .capture-frame {
    width: 138mm; border: 0.6pt solid #D4E0E7; background: #FFFFFF;
  }
  .capture-frame img, .capture-frame-full img { display: block; width: 100%; height: auto; }
  .capture-frame-full { width: 100%; border: 0.6pt solid #D4E0E7; background: #FFFFFF; }
  .side-by-side-captures { display: grid; grid-template-columns: 1fr 1fr; gap: 5mm; align-items: start; }
  .capture-figure-half { margin: 0; padding: 0; display: flex; flex-direction: column; }
  .closing-note { font-size: 9.25pt; line-height: 1.42; color: #364552; margin-top: 1.2mm; margin-bottom: 0; }

  /* Page 20 Migration Proof + JSON */
  .migration-proof-row { display: flex; gap: 4.5mm; align-items: stretch; }
  .json-excerpt-col {
    flex: 1; border-left: 0.9pt solid #168779; padding: 1.2mm 0 1.2mm 3mm;
    display: flex; flex-direction: column; justify-content: flex-start;
  }
  .json-caption {
    font-family: "Segoe UI", "Calibri", sans-serif; font-size: 8.4pt; font-weight: 700;
    color: #173B58; margin-bottom: 1.4mm;
  }
  .json-code {
    font-family: "Consolas", "Courier New", monospace; font-size: 7.4pt; line-height: 1.32;
    color: #232E38; background: #F7F9FB; padding: 2.2mm; margin: 0; border: 0.5pt solid #DAE6EC;
  }

  /* Sommaire */
  .toc-list { display: flex; flex-direction: column; gap: 1.65mm; margin-top: 1.5mm; }
  .toc-chap, .toc-sub {
    display: flex; align-items: baseline; font-family: "Segoe UI", "Calibri", sans-serif;
  }
  .toc-chap { font-size: 9.7pt; font-weight: 700; color: #173B58; margin-top: 1.1mm; }
  .toc-sub { font-size: 8.8pt; font-weight: 400; color: #465866; padding-left: 6mm; }
  .toc-code { width: 9mm; flex-shrink: 0; color: #168779; font-weight: 700; }
  .toc-sub .toc-code { color: #536B7B; font-weight: 600; width: 9.5mm; }
  .toc-label { flex-shrink: 0; }
  .toc-dots { flex: 1; border-bottom: 0.7pt dotted #B7C7D4; margin: 0 2.5mm; }
  .toc-page { flex-shrink: 0; font-weight: 700; color: #173B58; min-width: 5mm; text-align: right; }
</style>
</head>
<body>
__PAGES__
</body>
</html>
"""


def main():
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    PREVIEWS_DIR.mkdir(parents=True, exist_ok=True)
    stats = load_stats()

    pages_2_to_23 = [
        build_page_2(),
        build_page_3(stats),
        build_page_4(),
        build_page_5(),
        build_page_6(),
        build_page_7(),
        build_page_8(stats),
        build_page_9(),
        build_page_10(),
        build_page_11(),
        build_page_12(stats),
        build_page_13(),
        build_page_14(stats),
        build_page_15(),
        build_page_16(),
        build_page_17(),
        build_page_18(),
        build_page_19(),
        build_page_20(),
        build_page_21(),
        build_page_22(),
        build_page_23(),
    ]

    full_html = HTML_TEMPLATE.replace("__PAGES__", "\n".join(pages_2_to_23))
    html_file = BUILD_DIR / "rapport_pages_2_23.html"
    html_file.write_text(full_html, encoding="utf-8")

    body_pdf = BUILD_DIR / "body_2_23.pdf"

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(html_file.as_uri(), wait_until="networkidle")

        # Contrôle mathématique d'occupation et de débordement sur chaque page
        checks = page.evaluate("""() => {
            const pages = document.querySelectorAll('.a4-page');
            return Array.from(pages).map(sec => {
                const body = sec.querySelector('.page-body');
                return {
                    page: sec.getAttribute('data-page'),
                    scrollH: body.scrollHeight,
                    clientH: body.clientHeight,
                    overflow: body.scrollHeight > body.clientHeight + 1,
                    fillPct: Math.round((body.scrollHeight / body.clientHeight) * 100)
                };
            });
        }""")
        for c in checks:
            flag = "OVERFLOW!" if c["overflow"] else "OK"
            print(f"Page {c['page']:>2} : fill={c['fillPct']:>3}% ({c['scrollH']}/{c['clientH']}) [{flag}]")

        page.pdf(
            path=str(body_pdf),
            format="A4",
            print_background=True,
            margin={"top": "0mm", "right": "0mm", "bottom": "0mm", "left": "0mm"},
        )
        browser.close()

    # Assemblage final : Page 1 exacte de Rapport_Final_ERP_ENSIASD_Logo.pdf + Pages 2..23
    cover_doc = fitz.open(str(COVER_PDF))
    body_doc = fitz.open(str(body_pdf))
    out_doc = fitz.open()
    out_doc.insert_pdf(cover_doc, from_page=0, to_page=0)
    out_doc.insert_pdf(body_doc)
    out_doc.save(str(FINAL_PDF), garbage=3, deflate=True)

    # Aperçus PNG de contrôle visuel pour les 23 pages
    mat = fitz.Matrix(2.0, 2.0)
    for idx in range(len(out_doc)):
        pix = out_doc[idx].get_pixmap(matrix=mat, alpha=False)
        pix.save(str(PREVIEWS_DIR / f"page_{idx + 1:02d}.png"))

    print(f"Rapport final genere ({len(out_doc)} pages) : {FINAL_PDF}")


if __name__ == "__main__":
    main()
