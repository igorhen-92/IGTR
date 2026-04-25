# REPO HYGIENE AND DOCUMENTATION FRESHNESS CONTRACT V1

**Objetivo:** Extinguir a morte silenciosa da base documental de código no IGTR. Arquivos ".resolved", backups obsoletos e Mocks comentados se proliferam e quebram a coesão.

## 1. O Agente e Sua Automação
A higienização não é ato humano. Deverá haver um Agent (via Cron / Powershell Bot):
- Detecção de arquivos órfãos sem referências (via varredura DAG de imports).
- Quarentena T-5 Dias antes da deleção de Mocks.

## 2. A Atualização de Freshness (D+0)
Sempre que uma feature muda (ex: Gate Shape), a regra `DOCUMENTATION_DRIFT` é acionada:
- É OBRIGATÓRIO modificar a matriz mestre (`PROJECT_TO_MASTER_DOC_ADHERENCE_MATRIX`).
- O `task_principal.txt` DEVE expurgar checkpoints velhos e refletir os novos gargalos abertos via bot ou via `[x] checked` manual.
- Qualquer plano sem atualização contígua à ação no codebase configura "Código Sem SSOT", marcando o status como `NÃO COMPROVADO`.

## 3. Escopo de Higiene Constante
Pastas observadas sob limitação:
- `\scratch` -> Limpeza diária Opcional.
- `\evidence\*.json` -> Limite de Peso e retenção de Fases não aceitas a longo prazo.
- `\impl*.md.resolved` -> Remoção sumária detectada via Hook Pre-Commit ou varredura de CI.
- `*.mock` / `# mock` in functions -> Auditoria via Bot para rejeitar Push.
