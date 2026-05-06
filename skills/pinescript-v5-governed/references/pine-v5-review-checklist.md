# Pine v5 Review Checklist

Before approving a file, verify:

- Uses `//@version=5`.
- Library files use `library()` and main file uses `strategy()`.
- No `strategy.*` calls inside libraries.
- No `alert()` outside ExecManagerPro.
- No TelemetriaPro or ManutencaoPro imports.
- No secret values or `.env` contents.
- No hidden `request.security` inside multiple libraries.
- No fake risk normalization such as converting invalid R to 1.0 without blocking.
- stop0 remains immutable per leg.
- MFE/MAE are calculated from initial leg risk.
- Soft filters do not hard-block.
- Gates do not soft-penalize as a substitute for blocks.
- Premium candidates never bypass CRIT gates.
- Main script remains below 2,000 lines.
- Dashboard has only Mirror-15 metrics.
- JSON payload follows schema v2.
- `strategy.* comment` follows signalCompact.
