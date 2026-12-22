# channel-manager-runtime Specification

## Purpose

Fournir l'enveloppe exécutable de base du composant de gestion des chaînes de `ytnp` afin de permettre son démarrage configuré par environnement, la vérification de son état de santé et son exécution isolée lors des tests automatisés.

## Requirements

### Requirement: Configuration par environnement avec séparation des secrets
Le composant de gestion des chaînes SHALL charger sa configuration d'exécution (clé secrète, mode debug, paramètres de base de données et origines de confiance) depuis les variables d'environnement ou un fichier `.env` local non versionné, tout en fournissant un modèle de configuration `.env.example` exempt de secrets.

#### Scenario: Démarrage avec variables d'environnement complètes
- **WHEN** le composant démarre avec les variables d'environnement requises renseignées
- **THEN** l'application s'initialise sans erreur de configuration avec la langue française et le fuseau horaire `Europe/Paris`

#### Scenario: Démarrage avec configuration manquante
- **WHEN** le composant démarre sans variable `SECRET_KEY` définie
- **THEN** le démarrage échoue explicitement avec une erreur de configuration plutôt que d'utiliser une clé codée en dur

### Requirement: Bascule automatique sur une base isolée pour les tests automatisés
Le composant de gestion des chaînes SHALL utiliser la base de données relationnelle configurée lors de son exécution normale et MUST basculer automatiquement sur une base locale légère et un fichier `test.env` dédié lors de l'exécution de la suite de tests automatisés.

#### Scenario: Exécution des tests sans base PostgreSQL disponible
- **WHEN** la suite de tests automatisés du composant est lancée sans instance PostgreSQL démarrée
- **THEN** la configuration de test est chargée depuis `test.env` et les tests s'exécutent intégralement avec succès sur la base locale embarquée

### Requirement: Page d'accueil minimale du composant
Le composant de gestion des chaînes SHALL exposer une page d'accueil HTML accessible à la racine (`/`) confirmant que l'enveloppe web du service est opérationnelle.

#### Scenario: Consultation de la page d'accueil
- **WHEN** un utilisateur ou un client HTTP effectue une requête `GET /`
- **THEN** le service répond avec un statut HTTP `200` et une page HTML en français identifiant le composant `ytnp`

### Requirement: Endpoint de vérification de santé
Le composant de gestion des chaînes SHALL exposer un endpoint de santé (`/health/`) retournant un statut opérationnel au format JSON afin de permettre les vérifications locales, Docker et ultérieurement Kubernetes.

#### Scenario: Vérification de l'état de santé du service
- **WHEN** une sonde ou un client effectue une requête `GET /health/`
- **THEN** le service répond avec un statut HTTP `200`, un type de contenu JSON et un corps indiquant `{"status": "ok"}`
