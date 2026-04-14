#!/bin/bash
# Ação Remota de Downgrade/Rollback
echo "Executing Remote Rollback V8 (Golden Recovery)..."
# Pulls golden snapshot state back to Dashboard Data
cp tests/v8_3_golden_baseline.json src/dashboard/data/runtime_config_override.json
echo "Config Override Applied."
# Flushes quarantine memory cache
echo "[]" > src/dashboard/data/validation_trace.json
echo "Memory Cache Flushed."

echo "✅ Rollback Success: Versão Anterior Restabelecida."
