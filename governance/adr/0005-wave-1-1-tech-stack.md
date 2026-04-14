# ADR 0005: Wave 1.1 - Initial Tech Stack and Data Sovereignty

## Contexto
O projeto IGTR necessita de uma base tecnológica de alta performance para lidar com dados de ticks e execução massiva de backtests, sem dependência de serviços de nuvem proprietários de terceiros para o armazenamento de dados sensíveis.

## Decisão
Adotamos o seguinte stack inicial:
- **Linguagem**: Python 3.11+ para processamento quantitativo.
- **Data Persistence**: **HDF5** (h5py) para armazenamento de séries temporais de alta densidade (ticks e candles), garantindo acesso aleatório rápido e compressão eficiente.
- **Contratos de Dados**: **Pydantic** para validação rigorosa de inputs/outputs entre bibliotecas.
- **Interface**: **Streamlit** para o Dashboard V14 inicial.
- **Arquitetura**: Sinais Universais (EntradaPro) isolados da lógica de execução.

## Status
**RETROATIVO / ACEITO**

## Consequências
- **Positivas**: Soberania total sobre os dados; baixo custo de infraestrutura local; tipagem forte reduzindo bugs de runtime.
- **Negativas**: Curva de aprendizado inicial para manipulação de HDF5 em comparação com SQL tradicional.
