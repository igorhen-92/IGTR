# ADR 0008: Wave 1.4 - Signal Engine Pro (19 Triggers)

## Contexto
O IGTR estava fragmentado em múltiplas versões de sinais, prejudicando a auditabilidade por conselheiros.

## Decisão
Implementamos a **Library EntradaPro**.
- **sinais_pro.py**: Centraliza os 19 sinais fundamentais aprovados pela Diretoria.
- **DNA Hash**: Cada sinal gera um hash único para rastrear a origem da entrada no Dashboard.
- **Universal Indicators**: Eliminação de códigos customizados em cada arquivo, forçando o uso de bibliotecas de indicadores testadas (`ta-lib` ou similar).

## Status
**RETROATIVO / ACEITO**

## Consequências
- **Positivas**: Padronização institucional total; facilidade de auditoria.
- **Negativas**: Rigidez na criação de novos sinais sem aprovação do conselho de arquitetura.
