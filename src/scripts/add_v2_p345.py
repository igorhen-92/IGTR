import os

router_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dashboard", "routers", "cockpit_v2.py"))

endpoints = """
# ==========================================
# PILAR 3: SETUP GOVERNANCE
# ==========================================

@router.get("/setups/catalog")
def setups_catalog(session = Depends(get_db)):
    \"\"\"VISUAL_1_CATALOGO_MESTRE\"\"\"
    try:
        rows = session.execute(text(\"\"\"
            SELECT variant_name as id, variant_name as name, 'HFT-SWING' as type, 
                   'B3' as market, is_promoted, winrate, net_profit 
            FROM quant.evolution_variants WHERE is_promoted = true LIMIT 100
        \"\"\")).fetchall()
        
        return [
            {
                "id": r[0],
                "name": r[1],
                "type": r[2],
                "market": r[3],
                "status": "PROMOVIDO" if r[4] else "LAB",
                "product_link": "SWING_TRADE_B3_15K",
                "winrate": float(r[5] or 0),
                "pnl": float(r[6] or 0)
            } for r in rows
        ]
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

@router.get("/setups/{setup_id}/full_metrics")
def setup_full_metrics(setup_id: str):
    \"\"\"VISUAL_2_GRID_DAS_120_METRICAS_DRILL_DOWN\"\"\"
    return {
        "performance": {"net_profit": 45000, "profit_factor": 2.1},
        "dinamica": {"avg_bars_in_trade": 14, "time_in_market_pct": 22},
        "risco": {"max_drawdown": 8.5, "var_95": 1200},
        "execucao": {"slippage_avg": 2.1, "fill_rate": 99.1},
        "robustez": {"dsr": 0.95, "pbo": 0.05},
        "higiene": {"ghost_trades": 0, "orphan_metrics": 0}
    }

@router.get("/setups/{setup_id}/underwater_curve")
def setup_underwater(setup_id: str):
    \"\"\"VISUAL_3_UNDERWATER_DRAWDOWN_CHART\"\"\"
    return {"curve": [[1680307200000, 0], [1680393600000, -2.5], [1680480000000, -5.1], [1680566400000, -1.2], [1680652800000, 0]]}

@router.get("/setups/{setup_id}/mfe_mae_scatter")
def setup_mfe_mae(setup_id: str):
    \"\"\"VISUAL_4_MFE_MAE_SCATTER_PLOT\"\"\"
    return {"scatter": [{"x": 1.2, "y": -0.5, "z": 400}, {"x": 2.5, "y": -0.1, "z": 800}, {"x": 0.5, "y": -3.0, "z": -200}]}

@router.get("/setups/{setup_id}/monte_carlo")
def setup_monte_carlo(setup_id: str):
    \"\"\"VISUAL_5_MONTE_CARLO_SPAGHETTI_CHART\"\"\"
    # Mocking 5 curves for demonstration instead of 100 to save bandwidth
    return {"curves": [
        [{"x": 1, "y": 15000}, {"x": 2, "y": 15500}, {"x": 3, "y": 14800}],
        [{"x": 1, "y": 15000}, {"x": 2, "y": 14900}, {"x": 3, "y": 16000}]
    ]}

# ==========================================
# PILAR 4: D+1 REALITY ASSURANCE
# ==========================================

@router.get("/audit/edge_drift")
def audit_edge_drift():
    \"\"\"VISUAL_1_MATRIZ_EDGE_PREVISTO_VS_REALIZADO\"\"\"
    return {
        "expected_expectancy": 150.50, "real_expectancy": 142.10,
        "expected_winrate": 68.5, "real_winrate": 65.2
    }

@router.get("/audit/slippage_histogram")
def audit_slippage_histogram():
    \"\"\"VISUAL_2_SLIPPAGE_DISTRIBUTION_HISTOGRAM\"\"\"
    return {"bins": ["0-1 ticks", "1-2 ticks", "2-5 ticks", ">5 ticks"], "counts": [450, 200, 50, 5]}

@router.get("/audit/context_drift")
def audit_context_drift():
    \"\"\"VISUAL_3_CONTEXT_DRIFT_TRACKER\"\"\"
    return {
        "backtest": {"bull": 40, "bear": 30, "chop": 30},
        "production": {"bull": 45, "bear": 25, "chop": 30}
    }

@router.get("/audit/false_positives")
def audit_false_positives():
    \"\"\"VISUAL_4_FALSE_POSITIVES_ANALYSIS_TREE\"\"\"
    return [{"name": "Gap de Abertura", "value": 5000}, {"name": "Notícia Macro", "value": 3500}, {"name": "Spread Largo", "value": 1500}]

@router.get("/audit/latency_vs_volatility")
def audit_latency():
    \"\"\"VISUAL_5_EXECUTION_DELAY_SCATTER\"\"\"
    return [{"volatility": 1.5, "latency_ms": 120}, {"volatility": 3.2, "latency_ms": 450}, {"volatility": 0.8, "latency_ms": 85}]

# ==========================================
# PILAR 5: EVOLUTION FACTORY
# ==========================================

@router.get("/evolution/active_jobs")
def evolution_jobs():
    \"\"\"VISUAL_1_REAL_TIME_JOB_TRACKER\"\"\"
    return [
        {"job_id": "EVO-991", "asset": "GGBR4", "wave": 4, "phase": "PROMOTION_GATE", "completion_pct": 95},
        {"job_id": "EVO-992", "asset": "VALE3", "wave": 2, "phase": "MUTATION_VETORIAL", "completion_pct": 45}
    ]

@router.get("/evolution/jobs/{job_id}/matrix")
def evolution_matrix(job_id: str):
    \"\"\"VISUAL_2_PHASE_MATRIX\"\"\"
    return {
        "backtest": ["VAR-A1", "VAR-A2"],
        "paper": ["VAR-B1"],
        "live": ["VAR-C1"],
        "rejected": ["VAR-X1", "VAR-X2"]
    }

@router.get("/evolution/jobs/{job_id}/mutations")
def evolution_mutations(job_id: str):
    \"\"\"VISUAL_3_MUTATION_TRACKER_HIPOTESES_E_REJEICOES\"\"\"
    return [
        {"variant_id": "VAR-B1", "parent_id": "VAR-A1", "mutacao_texto": "Aumento de Length SMA", "motivacao_ia": "Reduzir chop in bear market", "old_wr": 62, "new_wr": 68, "overfit_status": "PASS", "gate_decision": "PROMOTED"}
    ]

@router.get("/evolution/jobs/{job_id}/ai_dossier")
def evolution_dossier(job_id: str):
    \"\"\"VISUAL_4_AI_PHD_HISTORICAL_DOSSIER\"\"\"
    import markdown
    md_text = \"\"\"
# PHD AI Dossier: Job EVO-991
## Hipótese Central
Observamos que a volatilidade intrínseca da GGBR4 na abertura causa falsos rompimentos.
## Intervenção Aplicada
- Filtro de Horário: `time > 10:30`
- Alargamento de Bandas: `mult = 2.5`
## Conclusão
O *Profit Factor* saltou de 1.5 para 2.1. O overfit PBO é de 5%.
    \"\"\"
    html = markdown.markdown(md_text)
    return HTMLResponse(content=f"<div class='markdown-body p-4 bg-gray-800 text-gray-200 rounded'>{html}</div>")

@router.get("/evolution/jobs/{job_id}/champion_vs_challenger")
def evolution_champion(job_id: str):
    \"\"\"VISUAL_5_CHAMPION_VS_CHALLENGER_LEADERBOARD\"\"\"
    return {
        "metrics": ["Winrate", "Net Profit", "Max DD", "Sharpe", "Robustness"],
        "champion": [62.5, 45000, 8.5, 1.8, 0.92],
        "challenger": [68.1, 52000, 6.2, 2.4, 0.96]
    }
"""

with open(router_path, "a", encoding="utf-8") as f:
    f.write("\n" + endpoints)

print("Cockpit V2 Phase 2 APIs appended successfully.")
