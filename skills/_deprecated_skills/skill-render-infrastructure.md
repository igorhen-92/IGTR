## 7. Automação via Render API (Padrão Factory)

O provisionamento da infraestrutura evoluiu para um modelo "Factory" agnóstico. A orquestração não utiliza o painel web e também NÃO possui vínculos hardcoded com nomes de projetos específicos ("climb-db", "climb-api"). A ferramenta é 100% paramétrica e reutilizável por qualquer ativo da organização.

### Regra de Ouro da Injeção Ambiental
> O script orquestrador varrerá todas as variáveis de negócio do `.env` e as empurrará para o Render dinamicamente, sem necessitar de mapeamento manual no código Python. Variáveis restritas de infraestrutura local (ex: RENDER_API_KEY, PROJECT_PREFIX) são filtradas automaticamente.

### Protocolo de Automação Abstraída:
1. **Contexto Base:** O script adquire os perfis operacionais lendo as diretivas `PROJECT_PREFIX`, `TARGET_REGION`, `GITHUB_REPO` e `GITHUB_BRANCH` isolados nos blocos do `.env`.
2. **Setup do Owner e Banco de Dados:** 
   - A autencidade é outorgada unicamente pela `RENDER_API_KEY`.
   - É disparado o `POST /v1/postgres` instanciando o Storage Persistente nomeado dinamicamente via context (ex: `{PROJECT_PREFIX}-db`).
   - O Factory engata num _polling_ em laço aguardando o target evoluir ao status `available` para assim extrair as artérias de rede primária (_Internal Database URI_).
3. **Deploy Web e Mapeamento Dinâmico (Web Service):**
   - Transmissão do `POST /v1/services` parametrizando a VM do Render (usando `{PROJECT_PREFIX}-api` acoplada ao Git configurado).
   - O array de `envVars` é construído on-the-fly injetando de forma agnóstica __todas as variáveis de negócio válidas__ presentes no `.env`, conferindo independência perpétua para chaves IGTR, Tokens e eventuais plugins sem redigis de código novo.
