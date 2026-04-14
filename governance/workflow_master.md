# IGTR — WORKFLOW MESTRE (Wave 1.6+)

Este é o documento-mãe de fluxos de trabalho do IGTR. Todos os procedimentos de desenvolvimento, teste e promoção devem seguir rigorosamente estes fluxos.

---

## 🏛️ Fluxo A — Desenvolvimento de Nova Feature / Sinal

1.  **Solicitação**: O sinal ou feature deve estar previsto no Blueprint ou aprovado pela Diretoria Quant.
2.  **Implementation Plan**: Atualizar o `implementation_plan_master.md` com o design do componente.
3.  **Contrato**: Definir ou adequar o schema em `src/core/contracts.py`.
4.  **Codificação**: Implementar o componente em `src/services/universal/`.
5.  **Teste Unitário**: Criar teste isolado para o novo cálculo.
6.  **Gate de Homologação**: Executar `src/scripts/institutional_e2e_gate.py` para garantir que o novo componente não quebra os contratos das camadas subsequentes.
7.  **Evidência**: Persistir o log de sucesso em `/evidence/`.

---

## 🏛️ Fluxo B — Homologação e Promoção (Readiness)

1.  **Auditoria**: Executar `src/scripts/verify_integrity.py` para garantir conformidade de arquivos.
2.  **E2E Gate**: Execução obrigatória do Gate Institucional com dados reais (`Docs/evidence/real_market_sample.json`).
3.  **Parecer da Diretoria**: Atualizar o `DIRECTORATE_REVIEW_REPORT.md` com a validação do novo estado do sistema.
4.  **Versionamento**: Gerar Tag/Release no GitHub (vX.Y.Z).
5.  **Snapshots**: Gerar snapshot de referência da base de dados e de configurações.

---

## 🏛️ Fluxo C — Change Request (Componentes LOCKED / STABLE)

1.  **Trigger**: Necessidade de alteração em componente já bloqueado pela governança.
2.  **CR Form**: Preencher `Docs/governance/cr_template.md`.
3.  **Impacto**: Avaliar regressão e impacto no Score/Ranking.
4.  **Rollback**: Definir plano claro de reversão em caso de falha.
5.  **Aprovação**: Submeter à Diretoria de Segurança e Governança.

---

## 🏛️ Fluxo D — Auditoria Contínua (Wave 1.6+)

1.  **Blueprint Audit**: Revisão periódica de aderência ao Blueprint v5.
2.  **ADR Hygiene**: Garantir que toda decisão técnica relevante possua um registro em `/governance/adr/`.
3.  **Shadow Data Audit**: Limpeza regular de dados orfãos ou não normalizados no sistema.
