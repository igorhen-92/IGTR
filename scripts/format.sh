#!/bin/bash
set -e

echo -e "\e[36mIniciando Formatação e Linting do IGTR...\e[0m"

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
cd "$SCRIPT_DIR/.."

echo -e "\n\e[33m[1/2] Rodando Ruff (Fix mode)...\e[0m"
ruff check --fix .

echo -e "\n\e[33m[2/2] Rodando Black (Auto-formatting)...\e[0m"
black .

echo -e "\n\e[32m✔ Código formatado e de acordo com as regras de qualidade!\e[0m"
