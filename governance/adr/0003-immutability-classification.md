# ADR 003 — Classificação de Imutabilidade (Wave 1.5)

## Status
- **Status**: **ACEITA**
- **Data**: 2026-04-01
- **Solicitante**: Diretoria de Arquitetura e Governança

---

## 1. Contexto e Problema
Componentes críticos do IGTR (Ex: `sinais_pro`, `qualidade_pro`) estavam sendo alterados sem controle de impacto, gerando risco de instabilidade na base de 81 ativos. O Blueprint exige "Versionamento Completo" (Seção 1.11).

---

## 2. Decisão
Implementar um regime de imutabilidade baseado em tags nos arquivos:
- **LOCKED**: Proibida alteração sem Change Request formal. (Ex: `robustez_pro`, `sinais_pro`).
- **STABLE**: Alteração permitida com evidência de sucesso. (Ex: `avaliacao_pro`).
- **EXPERIMENTAL**: Desenvolvimento livre em sandbox.

---

## 3. Alternativas Consideradas
- **Branch Strategy (Git)**: Eficaz, mas não garante a governança em nível de componente lógico dentro do mesmo repositório.
- **Microservices**: Isolamento total, mas com custo sistêmico proibitivo para a fase atual.

---

## 4. Impacto
- **Positivo**: Proteção total das bibliotecas universais "coração" do sistema contra erros acidentais de codificação.
- **Negativo**: Maior burocracia para correções triviais em componentes LOCKED.

---

## 5. Relação com o Blueprint
- **Aderência**: 100% (Princípio de Versionamento e Evolução Controlada).

---

## 6. Rollback
- Remoção da tag `LOCKED` e retorno ao modo agnóstico de desenvolvimento, porém com alta fragilidade operacional.
