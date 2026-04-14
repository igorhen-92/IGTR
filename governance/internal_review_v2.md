# Tabela de Aderência ao Blueprint Universal Expandido (Audit v2.0)

Este documento mapeia a infraestrutura atual do IGTR em relação às exigências do **Blueprint Universal Expandido** para a transição institucional da Wave 2.0.

## 1. Mapeamento de Bibliotecas

| Etapa | Biblioteca Blueprint | Componente Local | Status de Aderência | Gap Identificado | Ação Corretiva |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `SinaisPro` | `sinais_pro.py` | PARCIAL | Redundante com `entrada_pro_v2.py`. | Unificar em `sinais_pro.py` (v1.5.0). |
| 2 | `MacroContextoPro` | `macro_context_pro.py` | ADEQUADO | Falta integração com juros/stress. | Expandir leituras cross-asset. |
| 3 | `ContextoGrupoPro` | **FALTANDO** | **NÃO ADERENTE** | Ausência de análise setorial/cluster. | **CRIAR** `ContextoGrupoPro.py`. |
| 4 | `ContextoPro` | `contexto_pro_v2.py`| PARCIAL | Falta "FragilityState" e "RunnerPotential". | Sincronizar outputs oficiais (Blueprint 5.4). |
| 5 | `QualidadePro` | `qualidade_pro.py` | PARCIAL | Falta "Pacote de Manutenção". | Implementar `EdgeDecay` e `ScenarioFit`. |
| 6 | `AvaliacaoPro` | `avaliacao_pro.py` | PARCIAL | Falta "DecisionConflictScore". | Sincronizar outputs oficiais (Blueprint 5.6). |
| 7 | `PoliticaRiscoPro` | `politica_risco_pro.py`| **CRÍTICO** | Cap de R$ 100k (Deveria ser R$ 20k). | **REFORÇAR** Hard Cap de R$ 20.000. |
| 8 | `PoliticaParametrosPro`| **FALTANDO** | **NÃO ADERENTE** | Parâmetros ad-hoc no código. | **CRIAR** `PoliticaParametrosPro.py`. |
| 9 | `ExecucaoPro` | `execucao_pro.py` | ADEQUADO | Funcional básico. | Integrar com `RegistrosPro`. |
| 10 | `SaidasPro` | `saidas_pro.py` | PARCIAL | Falta lógica de "Deterioração do Edge". | Conectar ao `QualidadePro-Manutenção`. |
| 11 | `RegistrosPro` | **FALTANDO** | **NÃO ADERENTE** | Memória volátil/logs simples. | **CRIAR** `RegistrosPro.py` para evidência física. |

## 2. Classificação de Gaps

### CRÍTICO
- **Ausência de RegistrosPro**: Impede o "Evidence Mapping" obrigatório.
- **Erro de Capital**: `PoliticaRiscoPro` permitindo 5x o capital autorizado (R$ 100k vs R$ 20k).
- **Pipeline Incompleto**: Setups não passam por Setor ou Parâmetros estruturados.

### MÉDIO
- **Redundância de Sinais**: Conflito entre `sinais_pro.py` e `entrada_pro_v2.py`.
- **Qualidade Estática**: Score de qualidade não é recalculado durante a vida do trade (Edge Decay).

### BAIXO
- **Versão de Libs**: Sincronização de metadados de versão (1.5.0).

---

## 3. Parecer Preliminar da Arquitetura
A arquitetura atual é uma **"Coleção de Scripts"** e não um **"Ecossistema de Bibliotecas"**.
**Recomendação**: Bloquear a evolução de setups até que o Core Institucional (11 Etapas) esteja íntegro.
