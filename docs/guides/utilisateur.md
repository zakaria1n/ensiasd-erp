# Guide utilisateur — ENSIASD-ERP (V2)

## 1. Profil Administration scolarité

- **Tableau de bord Administration** : vue OWL temps réel (filières `MGSI` et `SDBDIA`, effectifs 22/18, moyennes générales 12,39 et 12,78 /20, taux de réussite, accès rapides) + « Vue d'ensemble des filières » (kanban) et « Statistiques des notes » (pivot/graph).
- **Scolarité** :
  - *Étudiants* : 40 fiches (`@etu.ensiasd.uiz.ac.ma`), création de compte portail, suivi des notes.
  - *Professeurs* : 10 fiches, liaison automatique `res.users`, `hr.employee` et `res.partner`.
  - *Filières / Modules* : rattachement des 12 modules (`MGS-101`..`106`, `SDB-201`..`206`), coefficients et enseignants.
- **Pédagogie** :
  - *Emplois du temps* : séances datées (`calendar`, vue semaine). Conflits enseignant/salle/filière bloqués côté serveur (RG-09).
  - *Contrôles & Examens* : calendrier mensuel + surveillants (`42` surveillances générées) + création automatique d'événements `calendar.event` (RG-10 bloque les doubles surveillances simultanées).
  - *Notes* : `218` notes de contrôle, `220` notes d'examen et `197` notes finales calculées (40 % contrôle + 60 % examen, configurable) = `635` notes. La note finale est en lecture seule (RG-19) et « AB » est tracé comme absence distincte de 0.
- **Contenus & Configuration** : supervision des supports PDF (≤ 10 Mo), des résumés IA, des années universitaires et des paramètres IA/poids.

## 2. Profil Professeur (Espace Professeur)

- **Ma journée (Dashboard Professeur)** : vue synthétique des prochaines séances, surveillances et résumés en attente de relecture.
- **Mes enseignements & Emploi du temps** : uniquement les modules et séances du professeur connecté.
- **Saisie des notes** : lecture/écriture restreinte à ses propres modules (RG-05), bornée sur `[0, 20]` (RG-03), interdiction d'éditer les notes finales calculées (RG-19).
- **Supports de cours & Résumés IA** :
  1. Déposer un support PDF (≤ 10 Mo) et le publier (`Action → Publier`).
  2. Cliquer sur **Générer le résumé IA** → un résumé passe en file d'attente (`En attente` → `En cours` → `À vérifier`) via un worker asynchrone non bloquant avec verrou SQL (`SKIP LOCKED`) et repli cron.
  3. Relire/éditer le texte généré, cliquer sur **Marquer vérifié** (traçabilité obligatoire du relecteur humain + horodatage, jamais OdooBot), puis **Publier aux étudiants**.
  4. En cas d'échec réseau/quota/API : état `Erreur` explicite avec motif et bouton **Relancer la génération**.

## 3. Profil Étudiant (Portail web `/my`)

L'étudiant se connecte sur le portail web natif d'Odoo (`/my`) et dispose de quatre tuiles dédiées :
- **Mon emploi du temps (`/my/emploi-du-temps`)** : séances datées et évaluations de sa filière uniquement.
- **Mes notes (`/my/notes`)** : uniquement ses propres notes (contrôle, examen, note finale calculée, mention/validation) en lecture seule (RG-07).
- **Supports de cours (`/my/supports`)** : supports publiés de sa filière avec téléchargement PDF et lien vers le résumé IA associé s'il est publié.
- **Consultation du résumé (`/my/resume/<id>`)** : lecture seule des résumés IA validés et publiés pour sa filière (RG-14 : cloisonnement strict entre `MGSI` et `SDBDIA`).
