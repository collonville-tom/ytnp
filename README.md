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
- **Téléchargement découplé** : séparation entre la gestion des chaînes / détection des nouvelles vidéos (application Django) et le téléchargement effectif, confié à un service back dédié consommant une file d'attente (ex. RabbitMQ ou Kafka) et notifiant l'application principale pour acter les téléchargements effectués.

## Statut

Projet en phase d'initialisation : l'intention globale et l'architecture macro sont posées. Les choix techniques détaillés (broker de messages, base de données, détection des vidéos, outil de téléchargement, visionnage) seront raffinés progressivement via OpenSpec.
