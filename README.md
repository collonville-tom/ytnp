# ytnp

Application de gestion vidéo offline à partir des abonnements YouTube.

## Intention

`ytnp` a pour vocation de permettre à chaque utilisateur authentifié d'identifier l'ensemble de ses chaînes et abonnements YouTube (via Google OAuth2) et de consolider localement cette liste ainsi que les nouvelles vidéos publiées, afin d'en orchestrer le téléchargement, la sauvegarde et le visionnage ultérieur hors-ligne.

## Architecture globale

```text
                         Keycloak + HTTP-OIDC
                                  |
                                  v
+---------------+       +----------------------------------+       OAuth2 Google
|  Utilisateur  | <---> |  ytnp - App Web Django           | <---> (YouTube :
|  (navigateur) |       |  - Multi-utilisateurs            |        abonnements)
+---------------+       |  - Consolidation chaines (BDD)   |
                        |  - Detection nouvelles videos    |
                        |  - IHM web basique               |
                        +--------+----------------+--------+
                                 |                ^
               Demande de        |                | Notification
               telechargement    v                | (download acte)
                        +----------------------------------+
                        |  File d'attente / Messagerie     |
                        |  (ex. RabbitMQ / Kafka - a fix.) |
                        +----------------+-----------------+
                                         |
                                         v
                        +----------------------------------+
                        |  Service Back Telechargement     |
                        |  (worker asynchrone dedie)       |
                        +----------------+-----------------+
                                         |
                                         v
                        +----------------------------------+
                        |  Repertoire / espace par user    |
                        |  (sauvegarde & visionnage)       |
                        +----------------------------------+
```

### Principes clés

- **Application principale simple (Python / Django)** : IHM web basique et base de données consolidant les chaînes suivies, les nouvelles vidéos publiées et l'état des téléchargements.
- **Multi-utilisateurs** : séparation des listes de chaînes, des vidéos détectées et des espaces de téléchargement par utilisateur.
- **Déploiement & sécurité** : déploiement dans **Kubernetes** sécurisé en amont par **Keycloak + HTTP-OIDC** pour l'authentification applicative, couplé à **OAuth2 Google** par utilisateur pour l'accès aux abonnements YouTube.
- **Téléchargement découplé** : séparation entre la gestion des chaînes / détection des nouvelles vidéos (application Django) et le téléchargement effectif, confié à un service back dédié (piste envisagée : `yt-dlp`) consommant une file d'attente (ex. RabbitMQ ou Kafka) et notifiant l'application principale pour acter les téléchargements effectués.

## Démarrage local & tests

### Prérequis
- Docker et Docker Compose (pour la stack complète avec PostgreSQL 19)
- Ou Python 3.14+ avec un environnement virtuel (pour exécuter les tests localement)

### Lancer l'environnement local (Docker Compose)

Docker Compose utilise `.env.docker` (non versionné, à initialiser depuis `.env.example`) :

```bash
cp .env.example .env.docker
docker compose --env-file .env.docker up --build
```

Ou pour réinitialiser et reconstruire proprement les conteneurs :

```bash
./rebuild.sh
```

L'enveloppe du composant de gestion des chaînes est alors accessible sur :
- Page d'accueil : `http://localhost:8000/`
- Sonde de santé : `http://localhost:8000/health/`

### Exécuter les tests automatisés (sans PostgreSQL)

Les tests basculent automatiquement sur `test.env` et SQLite :

```bash
pip install -r channel_manager/requirements.txt
python channel_manager/manage.py test
```

## Statut

L'enveloppe initiale du composant `channel_manager` (Python 3.14, Django 6.1, PostgreSQL 19 / SQLite en test, Docker Compose, smoke tests et `Jenkinsfile`) est en place. Les fonctionnalités métier (authentification Keycloak/HTTP-OIDC, OAuth2 Google, synchronisation des chaînes/vidéos et service de téléchargement découplé) seront ajoutées par itérations via OpenSpec.
