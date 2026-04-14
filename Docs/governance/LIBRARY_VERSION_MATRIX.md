# Matriz Institucional: Setup × Biblioteca × Versão

Este documento mapeia as dependências técnicas e os contratos de dados do ecossistema IGTR.

---

## 🏗️ Matriz de Dependências (Bloco 4)

| Setup ID | Library Name | Version | Responsibility | Contract In | Contract Out | Source of Truth |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **IBREAK_V12** | `pandas` | 3.0.1 | OHLCV Handler | DF (20 periods) | Signal (Buy/Sell)| `igtr_sovereign.db` |
| **IBREAK_V12** | `numpy` | 2.4.3 | Vectorized Math| Array (High) | Keltner Cross | IGTR Quant |
| **NR7_EXP** | `pandas` | 3.0.1 | Range Analysis | DF (7 periods)  | Signal (NR7) | `igtr_sovereign.db` |
| **PULLBACK_V8** | `talib_mod` | 1.4.0 | Indicators    | DF (MA/EMA)    | Signal (Touch) | IGTR Quant |
| **TRIPLE_SCREEN** | `fractal_lib`| 2.1.0 | Fractal Sync | Multiple TF DF | Signal (Align) | IGTR Quant |

---

## 🛠️ Contratos de Dados Pro
- **Input Contract**: Todos os setups devem aceitar o objeto `StandardCandlePayload` (Pydantic validated).
- **Output Contract**: Todos os setups devem retornar a estrutura `InstitutionalSignalResponse` validada pelo `PublishingPro`.

---

## 🧱 Governança de Bibliotecas
- **Owner**: IGTR Directorate / Lead Quant Practitioner.
- **Update Policy**: Bibliotecas críticas não podem ser atualizadas sem passar pelo `SetupEvolutionEngine: Onda 3` (Robustez).
