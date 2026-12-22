# Design

## Context

Le dépôt `ytnp` est un projet greenfield ne contenant pour l'instant que le cadrage d'intention (`README.md` et `openspec/config.yaml`). Voir `proposal.md` pour la motivation.

Ce design pose une stack Python / Django / PostgreSQL à jour, utilisant les dernières versions stables officiellement compatibles entre elles : Python 3.14 (`python:3.14-slim-trixie`), Django 6.1, PostgreSQL 19 avec l'adaptateur `psycopg` 3 (`psycopg[binary]`), `django-environ` 0.14 et `django-debug-toolbar` 9. Il intègre dès le départ une centralisation des dépendances, un `healthcheck` PostgreSQL dans Docker Compose, un typage strict des variables d'environnement (`DEBUG` booléen, `.env.example` séparé de `.env`) et une arborescence préparée pour l'ajout ultérieur d'un service back de téléchargement découplé.

## Goals / Non-Goals

**Goals:**
- Fournir une enveloppe exécutable, testable et conteneurisée du composant de gestion des chaînes (`channel_manager/`).
- Assurer un démarrage local en une commande via `docker-compose.yml` (ou `./rebuild.sh`) avec PostgreSQL 19 prêt avant l'application.
- Permettre l'exécution rapide et isolée des tests automatisés sans PostgreSQL (`python channel_manager/manage.py test`).
- Préparer une arborescence Clean Architecture dès le départ pour accueillir proprement les futures capacités métier.
- Mettre en place le pipeline de build à vide (`Jenkinsfile` + `VERSION`).

**Non-Goals:**
- Définir les modèles de données métier (utilisateurs OIDC, chaînes, vidéos, tâches de téléchargement).
- Choisir ou provisionner le broker de messages (RabbitMQ/Kafka) ou le service de téléchargement dans `docker-compose.yml`.
- Mettre en place un serveur WSGI de production (ex. Gunicorn) ou des manifestes Kubernetes (qui feront l'objet de changements dédiés).

## Decisions

### 1. Isolation du composant Django dans `channel_manager/`
- **Choix** : placer le projet Django (`manage.py`, `ytnp_proj/`, `channels_app/`, `requirements.txt`, `Dockerfile`, `entrypoint.sh`) dans un sous-répertoire dédié `channel_manager/`, et conserver à la racine du dépôt l'orchestration et les fichiers transverses (`docker-compose.yml`, `rebuild.sh`, `.env.example`, `test.env`, `.gitignore`, `VERSION`, `Jenkinsfile`, `README.md`).
- **Justification** : l'architecture cible de `ytnp` sépare la gestion des chaînes du futur service back de téléchargement. Isoler dès maintenant le premier composant évite un déplacement massif de fichiers lors de l'ajout du second service, tout en gardant un pilotage racine simple (`docker compose up`).
- **Alternative écartée** : placer `manage.py` et `Dockerfile` directement à la racine du dépôt (adapté à un monolithe unique, moins adapté à un dépôt multi-composants).

### 2. Stack à jour et dépendances Python centralisées dans `channel_manager/requirements.txt`
- **Choix** : retenir les dernières versions stables officiellement compatibles entre elles et les centraliser dans un unique fichier `channel_manager/requirements.txt` consommé à la fois par `channel_manager/Dockerfile`, le `Jenkinsfile` et l'environnement de développement local :
  - Image Python : `python:3.14-slim-trixie` (dernière branche Python supportée conjointement par Django 6.1, `psycopg` 3, `django-environ` 0.14 et `django-debug-toolbar` 9).
  - Dépendances Python : `Django>=6.1,<6.2`, `psycopg[binary]>=3.3,<4.0` (adaptateur PostgreSQL 3 recommandé par Django), `django-environ>=0.14,<1.0`, `django-debug-toolbar>=9.0,<10.0`.
- **Justification** : évite de démarrer un nouveau projet avec de la dette de versions ou un driver en voie d'obsolescence (`psycopg2`), tout en éliminant toute dérive entre `Dockerfile` et `Jenkinsfile`.
- **Alternative écartée** : `pip install` inline dupliqué (fragile), `psycopg2-binary` (ancien driver), Python 3.15 (support `django-environ` pas encore aligné) ou introduction d'un gestionnaire tiers (Poetry/`uv`, écartée pour conserver un outillage `pip` minimal).

### 3. Configuration par environnement (`django-environ`) et bascule SQLite en test
- **Choix** :
  - Charger `.env` (à la racine du dépôt, ou variables d'environnement injectées par Docker/K8s) en exécution normale, et `test.env` (à la racine du dépôt) automatiquement lorsque `'test' in sys.argv`.
  - Versionner `.env.example` et `test.env` (sans secrets réels), ignorer `.env` dans `.gitignore`.
  - Utiliser `env.bool("DEBUG", default=False)`, `env.list("ALLOWED_HOSTS", default=["localhost", "127.0.0.1"])`, `env.list("CSRF_TRUSTED_ORIGINS", default=[])` et `SECRET_KEY = env("SECRET_KEY")` (obligatoire, sans valeur par défaut en dur).
  - Configurer `DATABASES['default']` sur PostgreSQL (`DB_NAME`, `DB_USER`, `DB_PWD`, `DB_HOST`, `DB_PORT` par défaut `5432`) et basculer sur SQLite (`BASE_DIR / 'db.sqlite3'` ou base mémoire pour les tests Django) lorsque `'test' in sys.argv`.
  - Activer `debug_toolbar` uniquement lorsque `DEBUG` est vrai et hors exécution de tests (`'test' not in sys.argv`).
- **Justification** : conserve la rapidité de `manage.py test` hors Docker/CI tout en assurant un typage booléen strict de `DEBUG` et l'isolation des secrets.
- **Alternative écartée** : imposer un conteneur PostgreSQL pour les tests unitaires (ralentit la boucle de feedback et complexifie le stage `Test` Jenkins).

### 4. Orchestration Docker Compose avec PostgreSQL 19, healthcheck et entrypoint sans `makemigrations`
- **Choix** :
  - `docker-compose.yml` définit `db` (`postgres:19` avec `healthcheck` basé sur `pg_isready` et point de montage de données commenté adapté à PostgreSQL >= 18 : `/var/lib/postgresql`) et `channel_manager` (`build: ./channel_manager`, `env_file: .env`, port `8000:8000`, `depends_on: db: condition: service_healthy`).
  - `channel_manager/entrypoint.sh` exécute `python manage.py migrate --noinput` puis `python manage.py runserver 0.0.0.0:8000`.
  - `rebuild.sh` utilise `docker compose` (V2) pour `down -v`, `build` et `up -d`.
- **Justification** : le healthcheck supprime les erreurs de démarrage lorsque Django démarre avant PostgreSQL ; ne pas lancer `makemigrations` dans le conteneur garantit que toutes les migrations restent explicitement versionnées dans Git.
- **Alternative écartée** : `makemigrations` automatique dans le script d'entrée (risque de migrations implicites ou interactives).

### 5. Pipeline Jenkins à vide
- **Choix** : définir un `Jenkinsfile` multi-stages (`Initialize`, `Test`, `Build Image`, `Push Branch Image`, `Release` sur `main` après merge depuis `develop`) utilisant des images récentes (`python:3.14-slim-trixie` et `docker:29-dind`), `IMAGE_NAME = "ytnp-channel-manager"`, installation via `pip install -r channel_manager/requirements.txt`, exécution de `python channel_manager/manage.py test`, et `docker build -t ... ./channel_manager`.
- **Justification** : permet de valider dès le premier changement l'intégration continue de bout en bout (tests à vide + build d'image) avec une parité complète de versions entre CI, Docker et développement local.

### Clean Code & Clean Architecture

- **Organisation cible des fichiers et regroupement fonctionnel** :
  ```text
  ytnp/
  ├── channel_manager/
  │   ├── Dockerfile
  │   ├── entrypoint.sh
  │   ├── manage.py
  │   ├── requirements.txt
  │   ├── ytnp_proj/
  │   │   ├── __init__.py
  │   │   ├── asgi.py
  │   │   ├── settings.py
  │   │   ├── urls.py
  │   │   └── wsgi.py
  │   └── channels_app/
  │       ├── __init__.py
  │       ├── admin.py
  │       ├── apps.py
  │       ├── migrations/
  │       │   └── __init__.py
  │       ├── models.py
  │       ├── services/
  │       │   ├── __init__.py
  │       │   └── health.py
  │       ├── static/channels_app/css/
  │       │   └── style.css
  │       ├── templates/channels_app/
  │       │   ├── base.html
  │       │   └── home.html
  │       ├── tests/
  │       │   ├── __init__.py
  │       │   ├── test_health.py
  │       │   └── test_runtime.py
  │       ├── urls.py
  │       └── views/
  │           ├── __init__.py
  │           ├── health.py
  │           └── home.py
  ├── docker-compose.yml
  ├── Jenkinsfile
  ├── README.md
  ├── rebuild.sh
  ├── test.env
  ├── VERSION
  ├── .env.example
  └── .gitignore
  ```
- **Frontières entre couches** :
  - *Configuration / Infrastructure* (`ytnp_proj/`): chargement d'environnement, routage racine, middlewares et configuration BDD. Aucune logique métier.
  - *Domaine / Services* (`channels_app/services/`): logique applicative pure et réutilisable (ex. `services/health.py` pour construire l'état de santé du service, extensible ensuite vers une vérification BDD si souhaité).
  - *Accès aux données* (`channels_app/models.py`): réservé aux modèles ORM (vide à ce stade).
  - *Points d'entrée HTTP / Vues* (`channels_app/views/`): vues très fines qui délèguent aux services et rendent un template ou une réponse JSON (`views/home.py`, `views/health.py`).
  - *Présentation* (`templates/channels_app/`, `static/channels_app/`): template de base (`base.html`) séparé du contenu (`home.html`) et feuille de style externe (aucun style/script inline massif).
- **Seuils de granularité** :
  - Fonctions et vues applicatives strictement inférieures à **25 lignes**, à responsabilité unique et faible imbrication.
  - Fichiers courts regroupés par domaine (`views/home.py`, `views/health.py`, `tests/test_health.py`, `tests/test_runtime.py`).
- **Tests de caractérisation & filet de sécurité** :
  - Projet greenfield sans code existant à caractériser. Dès la mise en place de l'enveloppe, une suite de smoke tests (`channels_app/tests/`) sécurise le chargement de `test.env` / SQLite, les réponses HTTP `GET /` et `GET /health/`, et l'absence de migrations non générées (`makemigrations --check`).

## Risks / Trade-offs

- **[Divergence SQLite (tests) vs PostgreSQL (Docker/prod)]** → Limiter les requêtes aux fonctionnalités ORM standards compatibles avec les deux moteurs et vérifier systématiquement le démarrage sur PostgreSQL via `docker compose up`.
- **[Chemin `.env` / `test.env` avec `channel_manager/` en sous-répertoire]** → `settings.py` résout explicitement `REPO_ROOT = BASE_DIR.parent` (avec fallback sur `BASE_DIR`) afin que `.env` et `test.env` soient trouvés aussi bien en exécution locale depuis la racine qu'à l'intérieur du conteneur Docker (où les variables sont injectées via `env_file` dans `docker-compose.yml`).
- **[Utilisation de `runserver` dans `entrypoint.sh`]** → Acceptable pour cette enveloppe de développement et tests locaux ; un serveur WSGI dédié (ex. Gunicorn) devra être introduit avant un déploiement Kubernetes de production.
- **[Changement de chemin `PGDATA` sur PostgreSQL 18+]** → Ne pas monter de volume directement sur l'ancien chemin `/var/lib/postgresql/data` ; documenter le point de montage parent `/var/lib/postgresql` dans `docker-compose.yml` pour rester compatible avec PostgreSQL 19.
- **[Paramètres du registre Jenkins]** → Centraliser `IMAGE_NAME`, `DOCKER_REGISTRY` et `REGISTRY_CREDENTIALS_ID` en tête du `Jenkinsfile` pour faciliter leur configuration selon l'environnement cible.
