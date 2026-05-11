# Matriz de Orquestração de Skills (Oficial)

| Skill | Categoria | Obrigatória Sempre? | Gatilhos Ativação | Gatilhos NÃO Ativação | Saída Esperada | Risco Conflito | Resolução | Precedência |
|---|---|---|---|---|---|---|---|---|
| governanca-maestro | A (Obrig) | SIM | Todo prompt | Nenhum | Ordem do pipeline e bloqueios | Sobrescrita de regras locais | Maestro dita a regra final | 5 |
| governanca-de-artefatos | A (Obrig) | SIM | Todo prompt | Nenhum | Atualização de Arquivos Vivos | Perda de pendências | Impedir global replace | 6 |
| livro-de-requisitos | A (Obrig) | SIM | Todo prompt | Nenhum | Lista de REQ-IDs preenchida | Requisição fantasma | Bloquear dev se sem REQ-ID | 7 |
| construtor-de-prompt | A (Obrig) | SIM | Todo prompt | Nenhum | Plano fechado | Escopo aberto | Auditoria barra | 8 |
| auditoria-de-prompt | A (Obrig) | SIM | Todo prompt | Nenhum | APPROVED/BLOCKED | Falso DONE | Bloqueio sumário | 9 |
| auditoria-de-entrega | A (Obrig) | SIM | Todo prompt | Nenhum | Verificação de diff/grep | Evidência narrativa | Reprovação | 11 |
| engenharia-de-qualidade | A (Obrig) | SIM | Todo prompt | Nenhum | Parecer de QA | Edge case ignorado | Refatoração de testes | 12 |
| pinescript-governado | B (Tema) | NÃO — TEMÁTICA | Código Pine `.txt` | Prompt sem código Pine | Compliance TV e sintaxe v5 | `alert()` solto | Veto na compilação | 8 |
| trading-institucional | B (Tema) | NÃO — TEMÁTICA | Lógicas de Mercado | Alterações cosméticas ou UI | Validação de edge/risk | Overfit | Bloqueio quant | 9 |
| revisao-de-arquitetura | B (Tema) | NÃO — TEMÁTICA | Modularização | Fix de sintaxe simples | Parecer DAG | Ciclo recursivo | Veto no import | 12 |
| caca-regressao | B (Tema) | NÃO — TEMÁTICA | Alteração sobre requisito velho | Criação do zero | Delta e alerta | Falso positivo | Baseline humana | 12 |
| analise-de-causa-raiz | B (Tema) | NÃO — TEMÁTICA | Erro contínuo / loop | Debug pontual | Parecer de causa | Falsa raiz | Correção processual | 12 |
| revisao-de-codigo-senior| B (Tema) | NÃO — TEMÁTICA | Código vital / Avaliador | Ajustes periféricos | Sugestão técnica | Conflito c/ GPTrader | GPTrader vence | 12 |
| documentacao-tecnica-viva| B (Tema)| NÃO — TEMÁTICA| BASE_CONHECIMENTO | Código puro | `.md` atualizado | Desacordo c/ código | Código é a verdade | 12 |
| seguranca-de-execucao | B (Tema) | NÃO — TEMÁTICA | JSON, `.env`, Tokens | Lógica matemática | Logs censurados | Vazamento acidental | Censura pesada | 12 |
| raciocinio-tecnico-simples| C (Opc) | NÃO — OPCIONAL | Excesso de abstração | Releases e Fluxos | Refatoração atômica | Interrupção do fluxo | Fica subordinado | 13 |
