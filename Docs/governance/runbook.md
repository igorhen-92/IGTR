# INCIDENT RUNBOOK V8.3

## ERR_MEM_01
**Description:** Memory Bypass registrou 0 atuações nos últimos 10 loops.
**Severity:** WARNING
**Resolution:** The genetic exploration became deterministic or the search space exhausted. Mutate `max_mutations_per_cycle` temporarily.

## ERR_MEM_00
**Description:** Traces ausentes ou corrompidos.
**Severity:** CRITICAL (Ignition Denied)
**Resolution:** Run `rollback_v8.sh` to purge corrupt memory and restore from latest healthy epoch log.

## ERR_DIR_01
**Description:** Directorate Vetando >85% dos setups.
**Severity:** WARNING
**Resolution:** The broader market regime might be in a macro drawdown affecting the Quant Engine yield. Do NOT change hyperparameters immediately. Wait 48 hours.

## ERR_PIPE_00 / ERR_PIPE_01
**Description:** Pipeline Log Missing or Stalled.
**Severity:** CRITICAL
**Resolution:** Check Python supervisor process or background orchestrator cron. Ensure cloud instances have I/O write access.
