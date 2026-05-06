# Pine v5 Resource Budget

TradingView constraints to respect:

- Pine Script v5 scripts can use up to 40 unique `request.*()` calls.
- Combined tuple elements from all `request.*()` calls are limited to 127; use UDTs if needed.
- Compiled IL tokens are limited per script/library; imported libraries add to the total budget.
- Compilation request size is limited; unused imports still increase request size.
- Collections can contain up to 100,000 elements.
- Loops are limited by runtime; avoid heavy loops on every bar.

Project budget:

- GPTrader main script hard cap: 2,000 lines.
- Target main script: 1,800 lines or fewer.
- Main script responsibilities: imports, inputs, external requests, live state, Strategy Tester mirror telemetry, order execution, dashboard, and orchestration.
- Libraries: pure calculations and return structs.
- Keep `request.security` in the main script unless governance approves an exception.
