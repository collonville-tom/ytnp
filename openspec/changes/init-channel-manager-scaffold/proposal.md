# Proposal

## Why

Le dépôt `ytnp` ne contient actuellement que son cadrage initial (`README.md` et `openspec/config.yaml`) sans aucun socle applicatif, moyen de build ou environnement d'exécution local. Avant d'implémenter les fonctionnalités métier (authentification, synchronisation YouTube, téléchargement), il est nécessaire de poser l'enveloppe technique du composant de gestion des chaînes ainsi que les moyens de build à vide et de test local (notamment Docker Compose) sur une stack Python / Django / PostgreSQL à jour.

## What Changes

- Initialisation de l'enveloppe du composant de gestion des chaînes (`channel_manager/`) sous Python 3.14 et Django 6.1, avec séparation Clean Architecture prête dès l'origine (`views/`, `services/`, `templates/`, `static/`, `tests/`).
- Mise en place d'une configuration par variables d'environnement (`django-environ`) distinguant le runtime local/Docker (`.env`, non versionné, documenté par `.env.example`) et les tests automatisés (`test.env`), avec PostgreSQL 19 (via `psycopg` 3) en exécution et bascule automatique sur SQLite pour `manage.py test`.
- Ajout d'une page d'accueil minimale (`/`) et d'un endpoint de santé (`/health/`) permettant de vérifier le bon démarrage de l'enveloppe applicative, accompagnés d'une suite de smoke tests exécutable à vide.
- Mise en place des artefacts de conteneurisation et d'exécution locale : `channel_manager/Dockerfile`, `channel_manager/entrypoint.sh`, `channel_manager/requirements.txt`, `docker-compose.yml` (service `channel_manager` + PostgreSQL 19 avec healthcheck) et `rebuild.sh`.
- Initialisation des fichiers de projet et de build à vide : `.gitignore`, `VERSION` (`0.1.0`), `Jenkinsfile` (stages Initialize, Test, Build Image, Push Branch Image, Release pour `ytnp`) et mise à jour de `README.md` avec les commandes de démarrage et de test local.

### Hors périmètre (Out of Scope)

- Toute logique métier : modèles de chaînes/abonnements/vidéos, synchronisation YouTube, détection de nouvelles vidéos.
- Authentification applicative (Keycloak / HTTP-OIDC) et autorisation OAuth2 Google.
- Service back de téléchargement, file d'attente / broker de messages (RabbitMQ/Kafka) et gestion du stockage vidéo par utilisateur.
- Manifestes de déploiement Kubernetes.

## Capabilities

### New Capabilities
- `channel-manager-runtime`: Enveloppe exécutable du composant Django de gestion des chaînes (configuration par environnement, double moteur PostgreSQL/SQLite en test, page d'accueil minimale, endpoint `/health/` et vérifications de démarrage).
- `local-dev-environment`: Environnement de développement local, de build à vide et de test automatisé (Docker Compose avec PostgreSQL 19, image Docker reproductible, script de reconstruction locale, smoke tests à vide et pipeline CI/CD Jenkins).

### Modified Capabilities
<!-- Aucune capacité existante n'est modifiée. -->

## Impact

- **Structure du dépôt** : création du répertoire `channel_manager/` (projet Django `ytnp_proj` et application `channels_app`) ainsi que des fichiers racine (`docker-compose.yml`, `rebuild.sh`, `.env.example`, `test.env`, `.gitignore`, `VERSION`, `Jenkinsfile`).
- **Dépendances Python** : centralisées dans `channel_manager/requirements.txt` (`Django`, `psycopg[binary]`, `django-environ`, `django-debug-toolbar`).
- **Documentation** : enrichissement de `README.md` avec la procédure d'exécution locale (Docker Compose et tests).
- **CI/CD** : ajout d'un `Jenkinsfile` permettant dès maintenant de valider le build à vide et les tests sur les branches.
