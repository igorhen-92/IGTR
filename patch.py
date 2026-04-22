with open("src/scripts/real_hpc_evolution.py", "r", encoding="utf-8") as f:
    content = f.read()

import re
# Regex is safer.
content = re.sub(
r"try:\s*# \[PHASE 3\].*?continue\s*if len\(trades\) < 10:\s*continue\s*try:\s*metrics = TradeMetricsCompiler\.compile_from_trades\(trades\)\s*except Exception as e:.*?continue",
r"""                # Fallbacks
                trades = []
                metrics = {}
                rejection_reason = None
                promoted = False
                robustness = 0.0

                try:
                    # [PHASE 3] LABORATÓRIO
                    trades = generate_trades(asset, hdf5_file, logic, chunk_size=seed_chunk)
                except Exception as e:
                    rejection_reason = f"Gen Error: {e}"

                if len(trades) < 10:
                    rejection_reason = "Trades < 10 (Compounding Failsafe)"
                else:
                    try:
                        metrics = TradeMetricsCompiler.compile_from_trades(trades)
                    except Exception as e:
                        rejection_reason = f"Compiler Fault: {e}" """,
content, flags=re.DOTALL
)

content = content.replace(
"rejection_reason = None\n                if net_profit < bench_profit:",
"if not rejection_reason and net_profit < bench_profit:"
)

with open("src/scripts/real_hpc_evolution.py", "w", encoding="utf-8") as f:
    f.write(content)
print("File patched!")
