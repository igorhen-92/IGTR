# UI DESIGN SYSTEM CONTRACT V1 - IGTR S.A.

> [!WARNING]
> Este contrato define as diretrizes institucionais estritas para arquitetura de estilização. O desvio ou injeção de CSS em linha sem aprovação do comitê bloqueia automaticamente a mesclagem.

## 1. Topologia da Stack UI
O Frontend oficial do Dashboard Institucional V15+ não opera mais sobre folhas de CSS puras isoladas, mas sobre a fundação estrutural do **Tailwind CSS**. A camada de comportamento dinâmico UI (Modais, Tabs) deve utilizar classes padronizadas do Alpine.js se não houver backend reativo puro.

## 2. Padrões Estéticos Institucionais (Dark Mode Soberano)
A diretoria exige visual limpo, corporativo, voltado a "True Black" para não cansar as operações de HFT.
1. **Fundo Primário (Painéis):** Preto Abissal ou `bg-gray-900`.
2. **Cards e Wrappers:** Deve utilizar "Glassmorphism" sutil. (ex: `bg-opacity-20`, `backdrop-blur-sm`).
3. **Divisores (Borders):** Utilizar `border-subtle` ou `border-gray-800`.
4. **Fontes Transacionais:**
   - Para Textos Corridos Gerais: Usar família "Sans" limpa (Inter).
   - Para Nuvem de Variáveis de Precificação, Horários, e PnL BRL: Uso obrigatório da família `font-mono`.

## 3. Paleta Semântica Intransigível
Apenas estas cores expressam o status do dado físico:
- **Sucesso Absoluto (Emerald/Positive):** `text-emerald-500`, lucro de alto nível, vitórias de OOS.
- **Atenção/Risco Físico (Rose/Red):** `text-rose-500`, slippage crítico, overfitting confirmado, crashs.
- **Análise Neutra (Purple/Cyan):** Para métricas acadêmicas de Contexto, como PBO puro sem quebra de teto.

## 4. Política de Rollout
Não refatorar a Dashboard por inteiro. O refactoring Tailwind é **MODULAR**. O módulo `Setup Viewer V15` será o laboratório primário para o rollout deste Contract V1, enquanto o Baseline Ativa do `Cockpit` atual continuará sustentando as CSS tradicionais até que o Setup Viewer obtenha a qualificação transicional.

**Regra de Queda:** Em caso de quebra visual, o botão *Force Fallback* do Release Center reverte a aba instanciada aos moldes da CSS legada.
