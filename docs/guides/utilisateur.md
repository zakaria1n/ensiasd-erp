# Guide utilisateur — ENSIASD-ERP

## Administration scolarité

**Tableaux de bord** : « Vue d'ensemble des filières » (kanban : effectifs, modules,
moyenne générale par filière) et « Statistiques des notes » (pivot/graph par module et type).

**Scolarité**
- *Étudiants* : créer un étudiant (matricule unique, filière obligatoire) ; bouton
  « Créer le compte utilisateur » pour donner accès à l'espace étudiant ; onglet Notes.
- *Professeurs* : fiche professeur (matricule unique), modules enseignés, compte
  utilisateur, fiche employé et contact créées automatiquement.
- *Filières / Modules* : rattachement modules ↔ filière, coefficients, volumes,
  professeurs affectés (le premier devient responsable par défaut).

**Pédagogie**
- *Emplois du temps* : séances par filière (vue calendrier semaine). Les conflits
  prof/salle/filière sont bloqués à la saisie (RG-09).
- *Contrôles / Examens* : calendrier mensuel, professeur responsable + surveillants ;
  un professeur ne peut pas surveiller deux évaluations simultanées (RG-10) ;
  un événement d'agenda est créé automatiquement pour les professeurs concernés.
- *Surveillances* : liste générée automatiquement depuis les évaluations.
- *Notes* : contrôles, examens et **notes finales** (bouton sur une note finale :
  « Recalculer les finales du module » ; formule 40 % contrôle + 60 % examen configurable
  dans Configuration → Paramètres).

**Contenus** : supports pédagogiques (PDF ≤ 10 Mo) et résumés IA (tous les profils).

**Configuration** : années universitaires, poids contrôle/examen, fournisseur IA.

## Professeur

- *Mon emploi du temps* : vos séances uniquement.
- *Saisie des notes* : uniquement les notes de vos modules affectés (lecture + écriture,
  pas de suppression) ; notes bornées 0–20 à la saisie.
- *Mes supports* : déposer un PDF de cours (brouillon → Publier), générer un résumé IA.
- *Résumés IA* : bouton **Générer le résumé** (état « En génération » → « À vérifier »),
  relire le contenu, **Marquer vérifié** puis **Publier aux étudiants**. En cas d'erreur
  (clé manquante, réseau, timeout) : état « Erreur » avec le motif, bouton « Retenter ».

## Étudiant

- *Mon emploi du temps* : les séances de votre filière (vue calendrier).
- *Mes contrôles / Mes examens* : calendriers de votre filière.
- *Mes notes* : **vos** notes uniquement (contrôle, examen, note finale, appréciation) ;
  lecture seule.
- *Supports de cours* : uniquement les supports publiés de votre filière.
- *Résumés IA* : uniquement les résumés publiés de votre filière (lecture seule).
