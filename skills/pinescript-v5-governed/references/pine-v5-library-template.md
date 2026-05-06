# Pine v5 Library Template

Use this pattern for new GPTrader libraries.

```pine
//@version=5
library("LibraryName", overlay=false)

// =========================================================
// LibraryName v2.0.0
// Responsibility: one clear responsibility only.
// Forbidden: strategy.*, alert(), secrets, live state ledger.
// =========================================================

export type ResultType
    bool ok
    string reason

f_safeDiv(float a, float b) => b == 0.0 ? 0.0 : a / b

export compute(...) =>
    ResultType out = ResultType.new(true, "OK")
    out
```

Rules:
- Export only stable contracts.
- Keep helper names local unless reused externally.
- Prefer explicit `if` blocks over nested ternaries.
- Keep enum strings standardized through CoreTypesPro when available.
```
