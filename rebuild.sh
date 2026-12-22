#!/bin/sh
set -eu

docker compose --env-file .env.docker -f docker-compose.yml down -v
docker compose --env-file .env.docker -f docker-compose.yml build
docker compose --env-file .env.docker -f docker-compose.yml up -d
