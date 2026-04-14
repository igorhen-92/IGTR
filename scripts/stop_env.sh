#!/bin/bash
set -e

echo -e "\e[33mDesligando ambiente IGTR...\e[0m"

cd infra
docker compose down

cd ..
echo -e "\e[32mAmbiente desligado com segurança.\e[0m"
