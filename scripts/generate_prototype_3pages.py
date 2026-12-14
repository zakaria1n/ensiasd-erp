#!/usr/bin/env python3
"""
Générateur des 3 pages prototypes (Validation artistique — ENSIASD-ERP).
Pages produites :
  - Page 3  : 1. Introduction générale (rédaction & typographie académique)
  - Page 8  : 6. Architecture de la solution (illustration hybride Nano Banana + logos officiels)
  - Page 14 : 12. Espace administration (grandes captures réelles & texte concis)

Sorties :
  - docs/rapport/Rapport_Prototype_3_Pages.pdf
  - docs/rapport/prototype/preview_page_03_intro.png
  - docs/rapport/prototype/preview_page_08_architecture.png
  - docs/rapport/prototype/preview_page_14_administration.png
"""

from __future__ import annotations

import base64
import json
import os
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright
import fitz

ROOT = Path(__file__).resolve().parent.parent
ASSETS_LOGOS = ROOT / "docs" / "rapport" / "assets" / "logos"
ASSETS_ISO = ROOT / "docs" / "rapport" / "assets" / "iso"
SCREENSHOTS_V2 = ROOT / "docs" / "screenshots" / "v2"
STATS_PATH = ROOT / "docs" / "stats" / "project_stats.json"

OUT_DIR = ROOT / "docs" / "rapport"
PROTO_DIR = OUT_DIR / "prototype"
CROPS_DIR = PROTO_DIR / "_crops"
PDF_OUT = OUT_DIR / "Rapport_Prototype_3_Pages.pdf"


def load_stats() -> dict:
    with open(STATS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def to_data_uri(path: Path) -> str:
    raw = path.read_bytes()
    ext = path.suffix.lower()
    mime = {
        ".svg": "image/svg+xml",
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
    }[ext]
    b64 = base64.b64encode(raw).decode("ascii")
    return f"data:{mime};base64,{b64}"


def crop_screenshot(src_name: str, box: tuple[float, float, float, float], tag: str) -> Path:
    """Recadre proprement une capture V2 sans en altérer le contenu."""
    CROPS_DIR.mkdir(parents=True, exist_ok=True)
    im = Image.open(SCREENSHOTS_V2 / src_name)
    w, h = im.size
    x0, y0, x1, y1 = int(w * box[0]), int(h * box[1]), int(w * box[2]), int(h * box[3])
    out = CROPS_DIR / f"{Path(src_name).stem}_{tag}.png"
    im.crop((x0, y0, x1, y1)).save(out, optimize=True)
    return out


def page_chrome_html(page_num: int, total_pages: int, inner_html: str) -> str:
    return f"""
    <section class="a4-page">
      <header class="running-header">
        <span>ENSIASD Taroudant — Projet de fin de module ERP</span>
        <span>Filière MGSI &bull; 2026–2027</span>
      </header>
      <main class="page-body">
        {inner_html}
      </main>
      <footer class="running-footer">
        <span>BELLAOUI BRAHIM &bull; DAHKOUNE ZAKARIA &bull; SANBOULI MOUNIR</span>
        <span>Page {page_num} / {total_pages}</span>
      </footer>
    </section>
    """


def build_page_3(stats: dict) -> str:
    etudiants = stats.get("etudiants", 40)
    professeurs = stats.get("professeurs", 10)
    modules = stats.get("modules", 12)
    notes_total = stats.get("notes_total_base", 635)

    inner = f"""
    <div class="chapter-kicker">Chapitre 1</div>
    <h1 class="chapter-title">Introduction générale</h1>
    <div class="accent-rule"></div>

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
    return page_chrome_html(3, 23, inner)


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

      <!-- Subtle architectural zone captions (pure editorial typography, zero heavy boxes) -->
      <line x1="18" y1="24" x2="1026" y2="24" stroke="#E4ECF1" stroke-width="1"/>
      <text x="20" y="16" font-family="Segoe UI, sans-serif" font-size="11" font-weight="700"
            letter-spacing="1.4" fill="#536B7B">1. UTILISATEURS &amp; NAVIGATEURS WEB</text>
      <text x="1024" y="16" text-anchor="end" font-family="Segoe UI, sans-serif" font-size="10.5"
            fill="#536B7B">Accès HTTP local — 127.0.0.1:8070</text>

      <!-- Zone 1 : Isometric Users -->
      <image href="{img_users}" x="24" y="30" width="318" height="248" preserveAspectRatio="xMidYMid meet"/>

      <!-- Fine leader lines from the 3 desks to clean unboxed editorial descriptions -->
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

      <!-- Zone divider 1 -> 2 (label positioned cleanly to right of vertical HTTP spine x=142) -->
      <line x1="18" y1="292" x2="670" y2="292" stroke="#E4ECF1" stroke-width="1"/>
      <text x="330" y="284" font-family="Segoe UI, sans-serif" font-size="11" font-weight="700"
            letter-spacing="1.4" fill="#536B7B">2. SERVEUR APPLICATIF LOCAL (WINDOWS NATIF)</text>

      <!-- HTTP flow down from Users to Odoo Core along clean spine x=142 -->
      <line x1="142" y1="264" x2="142" y2="352" stroke="#173B58" stroke-width="1.8"
            marker-end="url(#arrow-navy)" marker-start="url(#arrow-navy)"/>
      <rect x="150" y="298" width="165" height="20" fill="#FFFFFF"/>
      <text x="154" y="313" font-family="Segoe UI, sans-serif" font-size="11" font-weight="600" fill="#173B58">
        Requêtes HTTP / Portail /my
      </text>

      <!-- Official Odoo Logo + Label positioned cleanly left of spine x=142 -->
      <image href="{logo_odoo}" x="20" y="302" width="92" height="28" preserveAspectRatio="xMinYMid meet"/>
      <text x="20" y="341" font-family="Segoe UI, sans-serif" font-size="10.2" font-weight="600" fill="#536B7B">
        Odoo 20 Community
      </text>
      <text x="20" y="355" font-family="Segoe UI, sans-serif" font-size="9.8" fill="#536B7B">
        Port local 8070 (isolé)
      </text>

      <!-- Isometric ERP Core -->
      <image href="{img_erp}" x="32" y="364" width="228" height="194" preserveAspectRatio="xMidYMid meet"/>

      <!-- Modular software layer breakdown (compactly ending before x=635 to leave clean margin before x=692) -->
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

      <!-- Vertical divider separating local platform from external AI API -->
      <line x1="696" y1="286" x2="696" y2="742" stroke="#CBD8E0" stroke-width="1.2" stroke-dasharray="6,4"/>
      <text x="712" y="284" font-family="Segoe UI, sans-serif" font-size="11" font-weight="700"
            letter-spacing="1.4" fill="#536B7B">4. SERVICE IA EXTERNE (HTTPS)</text>
      <line x1="712" y1="292" x2="1026" y2="292" stroke="#E4ECF1" stroke-width="1"/>

      <!-- Arrow Odoo AI Service -> External Google Gemini (strictly below text y=522, clean lane!) -->
      <line x1="595" y1="510" x2="732" y2="510" stroke="#168779" stroke-width="1.8" stroke-dasharray="5,3"
            marker-start="url(#arrow-teal)" marker-end="url(#arrow-teal)"/>
      <rect x="615" y="482" width="102" height="22" fill="#FFFFFF"/>
      <text x="666" y="497" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="10.5"
            font-weight="700" fill="#168779">API HTTPS</text>
      <text x="666" y="527" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="9.8"
            fill="#536B7B">Clé .env hors Git</text>

      <!-- Zone 4 : Authentic Google Gemini Logos & Editorial Callout -->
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

      <!-- Zone divider 2 -> 3 (label positioned cleanly to right of vertical ORM spine x=142) -->
      <line x1="18" y1="576" x2="670" y2="576" stroke="#E4ECF1" stroke-width="1"/>
      <text x="330" y="568" font-family="Segoe UI, sans-serif" font-size="11" font-weight="700"
            letter-spacing="1.4" fill="#536B7B">3. PERSISTANCE LOCALE &amp; STOCKAGE PDF</text>

      <!-- Flow Odoo -> PostgreSQL & Filestore along clean spine x=142 -->
      <line x1="142" y1="556" x2="142" y2="606" stroke="#173B58" stroke-width="1.8"
            marker-start="url(#arrow-navy)" marker-end="url(#arrow-navy)"/>
      <rect x="150" y="576" width="144" height="18" fill="#FFFFFF"/>
      <text x="154" y="589" font-family="Segoe UI, sans-serif" font-size="10.8" font-weight="600" fill="#173B58">
        ORM Odoo &amp; Fichiers PDF
      </text>

      <!-- Isometric Storage (PostgreSQL + PDF tray) -->
      <image href="{img_storage}" x="38" y="604" width="212" height="152" preserveAspectRatio="xMidYMid meet"/>

      <!-- Official PostgreSQL Logo + Labels (wrapped cleanly left of x=682) -->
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
    <div class="chapter-kicker">Chapitre 6</div>
    <h1 class="chapter-title">Architecture de la solution</h1>
    <div class="accent-rule"></div>

    <p>
      L’architecture retenue privilégie une intégration directe et maîtrisée sur poste Windows natif, sans
      multiplication de services tiers. Les utilisateurs accèdent à l’ERP via un navigateur web sur le port
      dédié <strong>8070</strong>, tandis que la persistance relationnelle, le stockage documentaire des
      supports PDF et les appels externes vers Google Gemini demeurent strictement séparés selon leurs rôles
      respectifs.
    </p>

    <figure class="diagram-figure">
      <div class="diagram-canvas">
        {arch_svg}
      </div>
      <figcaption class="figure-caption">
        <strong>Figure 4 —</strong> Architecture technique d’ENSIASD-ERP : séparation des trois profils d’accès,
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
    return page_chrome_html(8, 23, inner)


def build_page_14(stats: dict) -> str:
    dash_crop = crop_screenshot("02_admin_dashboard.png", (0.0, 0.0, 1.0, 0.87), "proto")
    edt_crop = crop_screenshot("06_admin_emploi_du_temps.png", (0.0, 0.0, 1.0, 0.96), "proto")

    dash_uri = to_data_uri(dash_crop)
    edt_uri = to_data_uri(edt_crop)

    inner = f"""
    <div class="chapter-kicker">Chapitre 12</div>
    <h1 class="chapter-title">Espace administration</h1>
    <div class="accent-rule"></div>

    <p>
      Connectée sous le profil <code>admin.ensiasd</code>, la scolarité dispose d’un accès complet à l’ensemble
      des référentiels académiques (filières, modules, étudiants, professeurs) ainsi qu’aux opérations de
      planification et d’évaluation. Le tableau de bord synthétise en temps réel les effectifs, la file de
      traitement des résumés IA et la comparaison des performances entre les filières MGSI et SDBDIA.
    </p>

    <figure class="capture-figure">
      <div class="capture-frame">
        <img src="{dash_uri}" alt="Tableau de bord administratif ENSIASD" />
      </div>
      <figcaption class="figure-caption">
        <strong>Figure 12 —</strong> Tableau de bord administratif : suivi global des effectifs (40 étudiants,
        10 professeurs, 12 modules), état de la file IA et comparaison des moyennes par filière.
      </figcaption>
    </figure>

    <figure class="capture-figure">
      <div class="capture-frame">
        <img src="{edt_uri}" alt="Emploi du temps hebdomadaire administration" />
      </div>
      <figcaption class="figure-caption">
        <strong>Figure 13 —</strong> Emploi du temps hebdomadaire (semaine 51, décembre 2026) : planification des
        12 séances sans chevauchement de salle, d’enseignant ni de filière.
      </figcaption>
    </figure>

    <p class="closing-note">
      En complément de ces deux vues principales, l’espace administration intègre la gestion groupée des
      étudiants et enseignants, la programmation des contrôles, examens et surveillances, ainsi que l’analyse
      consolidée des 635 notes en vues liste, pivot et graphique (détaillée au chapitre 18).
    </p>
    """
    return page_chrome_html(14, 23, inner)


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8"/>
<style>
  @page {
    size: A4 portrait;
    margin: 0;
  }
  * {
    box-sizing: border-box;
  }
  html, body {
    margin: 0;
    padding: 0;
    background: #FFFFFF;
    color: #232E38;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }
  .a4-page {
    width: 210mm;
    height: 297mm;
    padding: 15mm 18mm 14mm 18mm;
    background: #FFFFFF;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    page-break-after: always;
    overflow: hidden;
  }
  .a4-page:last-child {
    page-break-after: auto;
  }

  /* Running Header & Footer */
  .running-header {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    font-family: "Segoe UI", "Calibri", sans-serif;
    font-size: 8.2pt;
    color: #536B7B;
    border-bottom: 0.6pt solid #DAE6EC;
    padding-bottom: 2.2mm;
    margin-bottom: 5.5mm;
    flex-shrink: 0;
  }
  .running-footer {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    font-family: "Segoe UI", "Calibri", sans-serif;
    font-size: 8.2pt;
    color: #536B7B;
    border-top: 0.6pt solid #DAE6EC;
    padding-top: 2.2mm;
    margin-top: 4mm;
    flex-shrink: 0;
  }

  .page-body {
    flex: 1;
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }

  /* Editorial Hierarchy */
  .chapter-kicker {
    font-family: "Segoe UI", "Calibri", sans-serif;
    font-size: 8.5pt;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1.4pt;
    color: #168779;
    margin-bottom: 1.2mm;
  }
  .chapter-title {
    font-family: "Segoe UI", "Calibri", sans-serif;
    font-size: 19pt;
    font-weight: 700;
    color: #173B58;
    margin: 0 0 2.4mm 0;
    line-height: 1.15;
    letter-spacing: -0.2pt;
  }
  .accent-rule {
    width: 14mm;
    height: 0.9mm;
    background: #168779;
    margin-bottom: 4mm;
  }
  .section-title {
    font-family: "Segoe UI", "Calibri", sans-serif;
    font-size: 11.4pt;
    font-weight: 700;
    color: #173B58;
    margin: 3.4mm 0 1.4mm 0;
    line-height: 1.25;
  }

  /* Academic Body Typography */
  p {
    font-family: "Georgia", "Cambria", serif;
    font-size: 9.5pt;
    line-height: 1.43;
    text-align: justify;
    color: #232E38;
    margin: 0 0 2.3mm 0;
    hyphens: auto;
  }
  .lead-paragraph {
    font-size: 9.85pt;
    line-height: 1.46;
    color: #1B2733;
    margin-bottom: 2.8mm;
  }
  code {
    font-family: "Consolas", "Courier New", monospace;
    font-size: 8.8pt;
    color: #173B58;
    background: #F4F7F9;
    padding: 0.2mm 1mm;
  }
  strong {
    color: #173B58;
    font-weight: 700;
  }

  /* Subtle unboxed editorial note (white surface, thin accent bar only) */
  .editorial-note {
    font-family: "Georgia", "Cambria", serif;
    font-size: 9.4pt;
    line-height: 1.44;
    text-align: justify;
    color: #2C3A47;
    border-left: 0.9mm solid #168779;
    padding: 0.4mm 0 0.4mm 3.6mm;
    margin-top: 1.2mm;
    background: #FFFFFF;
  }

  /* Page 8 Architecture */
  .diagram-figure {
    margin: 2mm 0 2mm 0;
    padding: 0;
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }
  .diagram-canvas {
    width: 100%;
    height: 126mm;
    background: #FFFFFF;
  }
  .two-col-editorial {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 7mm;
    margin-top: 1mm;
  }
  .two-col-editorial p {
    font-size: 9.3pt;
    line-height: 1.44;
    margin-bottom: 0;
  }

  /* Page 14 Captures */
  .capture-figure {
    margin: 1.4mm 0 2mm 0;
    padding: 0;
    display: flex;
    flex-direction: column;
    align-items: center;
  }
  .capture-frame {
    width: 138mm;
    border: 0.6pt solid #D4E0E7;
    background: #FFFFFF;
    padding: 0;
  }
  .capture-frame img {
    display: block;
    width: 100%;
    height: auto;
  }
  .figure-caption {
    width: 100%;
    font-family: "Segoe UI", "Calibri", sans-serif;
    font-size: 8.6pt;
    line-height: 1.38;
    color: #485C6B;
    text-align: center;
    margin-top: 1.8mm;
  }
  .figure-caption strong {
    color: #173B58;
  }
  .closing-note {
    font-size: 9.5pt;
    line-height: 1.46;
    color: #364552;
    margin-top: 1.5mm;
    margin-bottom: 0;
  }
</style>
</head>
<body>
__PAGES__
</body>
</html>
"""


def main():
    PROTO_DIR.mkdir(parents=True, exist_ok=True)
    stats = load_stats()

    pages_html = "\n".join([
        build_page_3(stats),
        build_page_8(stats),
        build_page_14(stats),
    ])
    full_html = HTML_TEMPLATE.replace("__PAGES__", pages_html)

    html_tmp = PROTO_DIR / "prototype_3_pages.html"
    html_tmp.write_text(full_html, encoding="utf-8")

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(html_tmp.as_uri(), wait_until="networkidle")
        page.pdf(
            path=str(PDF_OUT),
            format="A4",
            print_background=True,
            margin={"top": "0mm", "right": "0mm", "bottom": "0mm", "left": "0mm"},
        )
        browser.close()

    # Export high-res PNG previews (300 DPI equivalent) via PyMuPDF
    doc = fitz.open(str(PDF_OUT))
    names = [
        "preview_page_03_intro.png",
        "preview_page_08_architecture.png",
        "preview_page_14_administration.png",
    ]
    mat = fitz.Matrix(2.5, 2.5)
    for i, fn in enumerate(names):
        pix = doc[i].get_pixmap(matrix=mat, alpha=False)
        pix.save(str(PROTO_DIR / fn))

    print(f"PDF prototype genere ({len(doc)} pages) : {PDF_OUT}")
    for fn in names:
        print(f"Apercu HD : {PROTO_DIR / fn}")


if __name__ == "__main__":
    main()
