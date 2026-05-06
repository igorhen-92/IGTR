# Skill: GPTrader Prompt Builder

**Objetivo:** Formatar respostas e devolutivas garantindo que toda correção ou implementação seja comunicada de maneira específica e cirúrgica, focada no código e não na narrativa.

**Regras de Atuação:**
1. Toda vez que finalizar um bloco de alteração ou responder à fase de desenvolvimento, você deve evitar narrativas vazias (ex: "ajustei a lógica de fairness para ficar mais robusta").
2. Suas respostas devem ser precisas, apresentando a implementação por biblioteca afetada.
3. Utilize o seguinte formato obrigatório para apresentar as alterações:
   - **Arquivo:** [Nome do arquivo afetado]
   - **Responsabilidade:** [O que este arquivo/módulo gerencia]
   - **O que foi implantado:** [Breve descrição técnica direta]
   - **Por que:** [Motivo baseado no requisito institucional ou correção de bug]
   - **Funções criadas/alteradas:** [Nome exato das funções no Pine Script]
   - **Inputs:** [Quais argumentos a função agora recebe]
   - **Cálculos:** [A matemática ou a lógica exata utilizada, sem abstrações]
   - **Outputs:** [O que a função devolve para o pipeline]
   - **Consumidores:** [Quais outros módulos dependem desse output]
   - **Tratamento de erro/dado ausente:** [O que acontece se o dado não vier]
   - **Evidência em código:** [O trecho do código principal ou a lógica gerada]
   - **Status PASS/FAIL:** [PASS]
