# local-dev-environment Specification

## Purpose

Fournir un environnement local reproductible et une chaîne de build à vide permettant de construire l'image du composant de gestion des chaînes, d'exécuter les tests automatisés et de lancer la stack locale avec base de données via Docker Compose.

## Requirements

### Requirement: Stack locale Docker Compose prête à l'emploi
Le projet SHALL fournir une configuration Docker Compose permettant de démarrer localement le composant de gestion des chaînes connecté à une base de données PostgreSQL (dernière version majeure stable compatible) dotée d'une vérification de disponibilité avant le lancement de l'application.

#### Scenario: Démarrage local complet de la stack
- **WHEN** un développeur prépare son fichier `.env` depuis `.env.example` et lance la stack Docker Compose
- **THEN** le service de base de données démarre et passe sain, le composant applique ses migrations au démarrage et devient accessible localement sur le port HTTP exposé (`8000`)

#### Scenario: Reconstruction propre de l'environnement local
- **WHEN** un développeur exécute le script de reconstruction locale (`rebuild.sh`)
- **THEN** les conteneurs et volumes temporaires sont réinitialisés, l'image est reconstruite et la stack redémarre en arrière-plan

### Requirement: Build d'image conteneur reproductible avec dépendances centralisées
Le composant de gestion des chaînes SHALL définir un fichier de dépendances unique partagé entre la construction de l'image Docker, l'exécution locale et le pipeline d'intégration continue, permettant un build à vide reproductible.

#### Scenario: Construction de l'image Docker du composant
- **WHEN** le build de l'image Docker du composant est exécuté depuis le dépôt
- **THEN** les dépendances Python sont installées depuis la liste centralisée et l'image résultante démarre via son script d'entrée sans étape manuelle

### Requirement: Suite de smoke tests exécutable à vide
Le dépôt SHALL inclure une suite de tests automatisés de base vérifiant le chargement de la configuration de test, la disponibilité de la page d'accueil (`/`) et de l'endpoint de santé (`/health/`), ainsi que l'absence de migrations en attente.

#### Scenario: Exécution de la suite de tests à vide
- **WHEN** la commande de tests du composant est exécutée dans un environnement Python disposant des dépendances du projet
- **THEN** tous les tests passent au vert sans nécessiter de service externe

### Requirement: Pipeline CI/CD de build à vide et versionnement
Le projet SHALL disposer d'un fichier de version initial (`VERSION`) et d'une définition de pipeline Jenkins exécutant les tests à vide, la construction de l'image Docker, sa publication sur branche et la publication de release lors d'un merge vers `main`.

#### Scenario: Validation CI d'une branche de travail
- **WHEN** le pipeline CI/CD s'exécute sur une branche de développement
- **THEN** il lit la version courante, exécute la suite de tests automatisés avec les dépendances centralisées et construit l'image Docker taguée pour la branche
