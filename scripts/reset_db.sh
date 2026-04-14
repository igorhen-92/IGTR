#!/bin/bash
set -e

echo -e "\e[31m============================\e[0m"
echo -e "\e[33m RESETANDO BANCO DE DADOS IGTR \e[0m"
echo -e "\e[31m============================\e[0m"

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
cd "$SCRIPT_DIR/../infra"

echo -e "\n\e[36m[1/4] Derrubando containers e zerando volume de dados...\e[0m"
docker compose down -v

echo -e "\n\e[36m[2/4] Subindo infraestrutura limpa...\e[0m"
cd ..
bash scripts/start_env.sh

echo -e "\n\e[36m[3/4] Acionando Migrations do Zero absoluto...\e[0m"
export DATABASE_URL="postgresql+psycopg://igtr_user:igtr_password@localhost:5432/igtr_db"
if [ -f "./.venv/bin/activate" ]; then
    source ./.venv/bin/activate
fi
alembic upgrade head

echo -e "\n\e[36m[4/4] Executando validacao agressiva de banco...\e[0m"
python scripts/validate_db.py

echo -e "\n\e[32m✔ Operação Idempotente Conluida: O IGTR sobreviveu ao teste do Zero-State!\e[0m"
