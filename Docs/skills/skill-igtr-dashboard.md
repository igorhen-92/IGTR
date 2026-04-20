# Skill: IGTR Dashboard Architecture & Resiliency

## 1. Arquitetura Front-End
O Dashboard institucional do IGTR opera com uma arquitetura leve, isolada e determinística:
- **Client-Side**: Vanilla JavaScript (`app_v7.js`), eliminando dependências de frameworks massivos (como React/Vue) em favor de velocidade de carregamento e governança explícita.
- **Estruturação**: HTML estático (`app_v7.html`) servido nativamente, atuando como um esqueleto rígido.
- **Back-End (Data Provider)**: API FastAPI isolada, operando via rotas assíncronas dedicadas que puxam a verdade de um banco de dados unificado (PostgreSQL).

## 2. Graceful Degradation (Tolerância a Falsos Nulos)
Na extração de dados sintéticos ou quantitativos instáveis da API, a camada de UI deve assumir o papel de _escudo_. Regras de Graceful Degradation implementadas:
- Atributos não-críticos (`profit_factor`, `net_profit`) se ausentes, não quebram o iterador (`map`/`forEach`). Eles adotam formatações fallbacks. Exemplos:
  - `let pf = s.profit_factor !== null && s.profit_factor !== undefined ? Number(s.profit_factor).toFixed(2) : '--'`
  - `let parecer = s.parecer_gpt || 'Aguardando Parecer'`
- Métodos de string (como `.split('_')`) jamais podem assumir tipo. Testa-se com `typeof vName === 'string'` antes.

## 3. Loud Failures (Fim do Silêncio Visual)
O Dashboard é proibido de encobrir falhas atrás de `console.error()`. Se a ferramenta não puder apresentar seus dados, ela deve gritar.
- **Independência de Blocos**: Múltiplos fetches (`job_status`, `incidents`, `mesa`) NUNCA podem dividir o mesmo bloco `try/catch`. A falaha em um não derruba o outro.
- **Injeção de Erro Visível**: Todo catch de network ou parse deve injetar uma template row indicando erro em **<span class="text-negative">LETRAS VERMELHAS</span>** dentro da tabela/DOM alvo.
  - Exemplo para API Errors: `tbMesa.innerHTML = '<tr><td colspan="5" class="text-negative">API ERROR: ' + errText + '</td></tr>';`
  - Exemplo para Parsing Crash: `tbMesa.innerHTML = '<tr><td colspan="5" class="text-negative">JS CRASH: ' + e.message + '</td></tr>';`
Assim, o Board expõe instantaneamente ao operador ou Diretoria o motivo raiz da falha em Produção.
