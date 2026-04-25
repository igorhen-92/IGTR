#!/bin/bash
# Hook de Pre-Commit IGTR: Higienizacao Obrigatoria
# Impede o commit de arquivos sujos (mocks falhos, resolved)

echo "[PRE-COMMIT] Executando Repo Cleaner (Higiene Zero-Residuos)..."
python scripts/repo_cleaner.py

# Se o script falhar, aborta o commit
if [ $? -ne 0 ]; then
  echo "[PRE-COMMIT FALHA] O higienizador reportou erro ou encontrou lixo indevido intransponivel. Commit abortado."
  exit 1
fi

echo "[PRE-COMMIT OK] Repositorio limpo."
exit 0
