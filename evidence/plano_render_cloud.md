# IGTR - Render Cloud Deployment Plan (Market Data Migration)

Este plano instrui como espelhar o sucesso da operação local diretamente no ambiente Cloud do **Render**. A meta é libertar o Render das amarras do HDF5 e solucionar as falhas crônicas da biblioteca `yfinance` que causam timeouts silenciosos no ambiente de produção.

## 0. O Blocker de Nuvem (O que estava acontecendo)
O seu Worker e as Cron Jobs ("igtr-price-sync") no Render estavam rodando silenciosamente, contudo ativavam o `ingestion_manager.py`. Ele tentava baixar via `Yfinance`, sofria recusa (o IP Cloud estava bloqueado pelo erro `Expecting value char 0`). E resultava em timeouts marcando `success=False` e gravando zero dados novos.
*   **Motivo Raiz**: Versão obsoleta do yfinance (`0.2.37`) incompatível com novas exigências de Cookies do Yahoo.
*   **Abordagem Original (Falha)**: Tentativa de persistir em HDF5 antes do Postgres leva a lentidão absurda, lock no file-system efêmero do Render e nunca escreve no banco real com velocidade.

---

## Passo 1: Atualizar Dependências (Crucial)
Garanta que as máquinas que sobem no Render tenham a versão destravada do `yfinance`. 

1. Acesse seu repositório local e abra o arquivo `requirements.txt`.
2. Delete qualquer referência de trava `<=0.2.37` se houver em relação ao `yfinance`.
3. Adicione ou sobrescreva a linha para:
   ```text
   yfinance>=1.2.2
   ```
*(O Render sempre rodará `pip install -r requirements.txt` num novo Deploy, e imediatamente injetará a biblioteca consertada contra banimentos no Ingester Cloud)*.

---

## Passo 2: Commit do Extrator (O Salva-Vidas)
Nossa base de dados agora possui +245 mil linhas históricas que coletamos localmente, mas para garantir o **Sincronismo Contínuo**, você deve enviar o script matador que nós criamos:

1. Certifique-se de realizar o commit (via Git) de arquivo `src/scripts/force_postgres_backfill.py` para a `main`.

---

## Passo 3: Alterações no Painel do Render (render.yaml)
1. **Desativar a estratégia "Híbrida" antiga (se houver var de ambiente).** O Render precisa saber que seu DB principal é o Postgres.
2. **Alterar as CRON de Sincronia de Preços**:
   Recomendamos, provisoriamente ou definitivamente, alterar o seu `render.yaml` na seção dos seus jobs de ingestão (ex: `igtr-price-sync-22h`). 
   Em vez de acionar a macro-orquestração antiga com HDF5 (`python src/scripts/seed_production_proof.py`), substitua o `startCommand`:
   ```yaml
   startCommand: python src/scripts/force_postgres_backfill.py
   ```
   **Por que fazer isso?** Porque esse script limpa lixo (`< D-730`), garante `ON CONFLICT` (não quebra chave primária) e faz **apenas o que importa**: joga dados válidos de `1h` de volta na Soberania do Postgres sem envolver HDF5 na memória limitada das instâncias do Render.

## Resumo Executivo para Cloud
Se você sincronizar essas três coisas:
- O novo `requirements.txt`.
- O script `force_postgres_backfill.py`.
- O `yaml` reconfigurado para usar o novo script.

Seu Render instantaneamente reiniciará as tarefas autônomas à noite, conseguirá furar o bloqueio da Yahoo devido a atualização e atualizará seus ativos magicamente de forma delta todos os dias!
