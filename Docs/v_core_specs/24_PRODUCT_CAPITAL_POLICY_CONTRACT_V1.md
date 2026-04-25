# PRODUCT CAPITAL POLICY CONTRACT V1

**Objetivo:** Determinar a correlação imperativa entre um "Setup Type" e seus limites financeiros no mundo exterior ("O Produto"). Mudar a matemática de evolução para que não simule posições ilimitadas se no mundo real a restrição de portfólio abortar os sinais do Setup.

## 1. Capital Rule Base (Swing Trade D Padrão)
Todos os testes e rotinas do IGTR devem estar estritamente vinculados a regras pré-fornecidas. O limite basal imposto para todos os Backtests de Swing B3 será Emulado ao invés de livre:
- **Capital Global Teto:** R$ 15.000,00 
- **Alavancagem Máxima:** 1.0x (Não usar Margem sem spec explícita).

## 2. Bloqueios de Exposição (Saturação)
A engine HPC deve computar falhas onde trades seriam suprimidos pela capital rule:
- **Teto Simultâneo:** Se 1 ativo trancar R$ 7.500, no máximo 2 posições sobrevivem. O Trade List Simulator deve registrar "CAPITAL_MISSED_TRADE" se um 3º sinal ocorrer, punindo a taxa_de_acerto simulada na DSR.
- **Sizing de Reinvestimento:** Net Profit deve embutir Juros Compostos limitados ao Teto (Quando > 15K, varre o excedente). 
- **Exposição por Correlação (Setor):** Bloquear Overweight de trades em PETR4 e PRIO3 abertos na mesma janela simultânea caso a exposição global do Capital Setorial seja > 60%.

## 3. Comportamento das 120 métricas
Os grupos de Métricas do "Robustness Lab" e "Reality" passam a ser forçados a cuspir:
1. Tempo Máximo em Exposição.
2. Custo do Dinheiro (Overnights em D+X deduzindo Capital Cost).
3. Max Drawdown % baseado estritamente na carteira alocada + não-alocada de 15k e nunca num valor estático (infinito).
