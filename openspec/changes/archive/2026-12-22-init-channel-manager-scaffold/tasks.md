# Tasks

## 1. Socle projet, configuration et gestion des dépendances

- [x] 1.1 Créer les fichiers racine d'hygiène et de configuration : `.gitignore` (excluant `.env`, `.venv/`, `__pycache__/`, `db.sqlite3`, `postgres_data/`), `VERSION` (`0.1.0`), `.env.example` et `test.env` ; vérifier qu'aucun secret réel n'est présent et que `.env` est bien ignoré par Git (`git check-ignore .env`).
- [x] 1.2 Créer `channel_manager/requirements.txt` centralisant les dernières dépendances Python compatibles (`Django>=6.1,<6.2`, `psycopg[binary]>=3.3,<4.0`, `django-environ>=0.14,<1.0`, `django-debug-toolbar>=9.0,<10.0`) ainsi que `channel_manager/manage.py` ; vérifier la validité du fichier de dépendances et l'importabilité de `manage.py`.
- [x] 1.3 Créer le projet Django `channel_manager/ytnp_proj/` (`__init__.py`, `asgi.py`, `wsgi.py`, `urls.py`, `settings.py`) avec chargement `django-environ` (`.env` en runtime, `test.env` + SQLite automatique quand `'test' in sys.argv`), `DEBUG` booléen, `LANGUAGE_CODE = 'fr'`, `TIME_ZONE = 'Europe/Paris'`, `ALLOWED_HOSTS` et `CSRF_TRUSTED_ORIGINS` par environnement ; vérifier via `python channel_manager/manage.py check` que la configuration passe sans erreur.

## 2. Enveloppe Clean Architecture de `channels_app` et smoke tests

- [x] 2.1 Initialiser l'application `channel_manager/channels_app/` (`__init__.py`, `apps.py`, `admin.py`, `models.py`, `urls.py`, `migrations/__init__.py`) et la brancher dans `INSTALLED_APPS` et `ytnp_proj/urls.py` ; vérifier que `python channel_manager/manage.py makemigrations --check --dry-run` confirme l'absence de migrations manquantes.
- [x] 2.2 Créer le service `channels_app/services/health.py`, les vues fines `channels_app/views/health.py` (`GET /health/` retournant `{"status": "ok"}`) et `channels_app/views/home.py` (`GET /`), ainsi que les templates `templates/channels_app/base.html`, `home.html` et la feuille de style `static/channels_app/css/style.css` ; vérifier que les routes `/` et `/health/` sont résolues correctement.
- [x] 2.3 Ajouter la suite de smoke tests dans `channels_app/tests/test_runtime.py` et `channels_app/tests/test_health.py` couvrant le chargement de `test.env`/SQLite, le statut HTTP `200` et le contenu de `GET /`, le JSON `{"status": "ok"}` de `GET /health/` et la détection de `SECRET_KEY` manquante ; vérifier que `python channel_manager/manage.py test` passe à 100 % sans PostgreSQL.

## 3. Conteneurisation, Docker Compose local et CI/CD à vide

- [x] 3.1 Créer `channel_manager/Dockerfile` (basé sur `python:3.14-slim-trixie`, installation via `requirements.txt`) et `channel_manager/entrypoint.sh` exécutable (`migrate --noinput` puis `runserver 0.0.0.0:8000`) ; vérifier que la syntaxe shell (`sh -n channel_manager/entrypoint.sh`) et le build d'image Docker (`docker build -t ytnp-channel-manager:local ./channel_manager`) réussissent (ou documenter la limite si le daemon Docker est indisponible dans l'environnement d'exécution).
- [x] 3.2 Créer `docker-compose.yml` à la racine (services `db` `postgres:19` avec `healthcheck` `pg_isready` et point de montage compatible PG 18+ `/var/lib/postgresql`, et `channel_manager` avec `depends_on: condition: service_healthy`, port `8000:8000`, `env_file: .env`) ainsi que le script exécutable `rebuild.sh` ; valider la syntaxe via `docker compose config` (avec `.env.example` si `.env` absent) et `sh -n rebuild.sh`.
- [x] 3.3 Créer le `Jenkinsfile` de build à vide (stages `Initialize`, `Test` sur `python:3.14-slim-trixie` via `channel_manager/requirements.txt` et `python channel_manager/manage.py test`, `Build Image` sur `./channel_manager` avec `docker:29-dind`, `Push Branch Image`, `Release`) et mettre à jour `README.md` avec les commandes de démarrage local (`cp .env.example .env`, `docker compose up --build`, `./rebuild.sh`) et de test (`python channel_manager/manage.py test`) ; vérifier la cohérence des chemins et commandes documentées.

## 4. Passe Clean Code & Clean Architecture

- [x] 4.1 Passer en revue l'ensemble du diff et des fichiers créés : contrôler via inspection/script AST que chaque fonction applicative reste sous 25 lignes, vérifier la séparation stricte entre `ytnp_proj/`, `channels_app/services/`, `channels_app/views/`, `templates/` et `static/`, éliminer toute duplication ou configuration codée en dur, puis ré-exécuter `python channel_manager/manage.py check`, `python channel_manager/manage.py makemigrations --check --dry-run` et `python channel_manager/manage.py test` pour confirmer zéro régression.

## 5. Vérification finale d'intégration

- [x] 5.1 Vérifier l'ensemble de l'enveloppe de bout en bout : exécution verte de la suite de tests à vide (`python channel_manager/manage.py test`), validation de la configuration Docker Compose et, si Docker est disponible localement, démarrage de la stack et contrôle HTTP `200` sur `http://localhost:8000/` et `http://localhost:8000/health/`.
