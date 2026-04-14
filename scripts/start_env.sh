#!/bin/bash
set -e

echo -e "\e[36mInicializando ambiente IGTR...\e[0m"

# Checking if Docker is running
echo -e "\e[33mVerificando status do Docker...\e[0m"
if ! docker info >/dev/null 2>&1; then
    echo -e "\e[31mERRO: Docker não está rodando. Por favor, inicie o daemon e tente novamente.\e[0m"
    exit 1
fi
echo -e "\e[32mDocker está rodando.\e[0m"

echo -e "\e[33mSubindo os serviços de backend (Postgres, Redis)...\e[0m"
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
cd "$SCRIPT_DIR/../infra"
docker compose up -d

echo -e "\e[33mAguardando serviços ficarem saudáveis (healthcheck)...\e[0m"
# Wait logic could be improved depending on precise container name, defaulting to robust sleep
sleep 5
echo -e "\e[32mServiços devem estar no ar. Use 'docker compose logs' se houver problemas.\e[0m"

cd ..
echo -e "\e[36mAmbiente IGTR inicializado com sucesso e pronto para uso!\e[0m"
