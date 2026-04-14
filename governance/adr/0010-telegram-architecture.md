# ADR 0010: Wave 2.0 - Arquitetura de Integração Telegram (Bot API)

## Contexto
O sistema IGTR requer a entrega de relatórios e alertas em tempo real. Tentativas de integração via scraping, Telegram Web ou automação de navegador foram identificadas como riscos de instabilidade e segurança.

## Decisão
Adotamos uma arquitetura de **Bot API Única** via Webhook:
- **Fluxo**: IGTR (Python `requests.post`) -> Make.com (Custom Webhook) -> Telegram Bot API -> Usuário Final.
- **RESTRIÇÕES**:
    - PROIBIDO: Uso de Telegram Web ou sessões de usuário (`client` mode).
    - PROIBIDO: Automação via navegador ou scraping.
    - OBRIGATÓRIO: JSON Puro (Content-Type: application/json).
    - OBRIGATÓRIO: Timeout de 30 segundos para evitar bloqueio de thread.

## Status
**ACEITO / ATIVO**

## Consequências
- **Positivas**: Alta disponibilidade; conformidade com termos do Telegram; facilidade de auditoria via logs de resposta HTTP.
- **Negativas**: Dependência de serviços intermediários (Make.com); necessidade de Webhook exposto.
