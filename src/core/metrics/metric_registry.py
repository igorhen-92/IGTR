from typing import Dict, Any

# IGTR Institutional Metric Registry (B2.1)
# Total: 34 metrics for Hardened Governance

METRIC_REGISTRY = {
    "SHARPE_RATIO": {
        "id": "SHARPE_RATIO",
        "owner": "Risk Director",
        "threshold_warning": 1.2,
        "threshold_critical": 0.8,
        "source": "TradeMetricsCompiler",
        "category": "Performance"
    },
    "SORTINO_RATIO": {
        "id": "SORTINO_RATIO",
        "owner": "Risk Director",
        "threshold_warning": 1.5,
        "threshold_critical": 1.0,
        "source": "TradeMetricsCompiler",
        "category": "Risk-Adjusted"
    },
    "EXPECTANCY": {
        "id": "EXPECTANCY",
        "owner": "Quant Director",
        "threshold_warning": 0.2,
        "threshold_critical": 0.05,
        "source": "TradeMetricsCompiler",
        "category": "Statistical Edge"
    },
    "MAX_DRAWDOWN_REL": {
        "id": "MAX_DRAWDOWN_REL",
        "owner": "Risk Director",
        "threshold_warning": 15.0,
        "threshold_critical": 25.0,
        "source": "TradeMetricsCompiler",
        "category": "Risk"
    },
    "CAGR_EST": {
        "id": "CAGR_EST",
        "owner": "Strategy Director",
        "threshold_warning": 20.0,
        "threshold_critical": 10.0,
        "source": "TradeMetricsCompiler",
        "category": "Performance"
    },
    "WIN_RATE": {
        "id": "WIN_RATE",
        "owner": "Quant Director",
        "threshold_warning": 45.0,
        "threshold_critical": 35.0,
        "source": "TradeMetricsCompiler",
        "category": "Probability"
    },
    "PROFIT_FACTOR": {
        "id": "PROFIT_FACTOR",
        "owner": "Quant Director",
        "threshold_warning": 1.6,
        "threshold_critical": 1.2,
        "source": "TradeMetricsCompiler",
        "category": "Efficiency"
    },
    "TRADES_COUNT": {
        "id": "TRADES_COUNT",
        "owner": "QA Director",
        "threshold_warning": 100,
        "threshold_critical": 20,
        "source": "TradeMetricsCompiler",
        "category": "Sample Size"
    },
    # Novos Campos de Governança Wave 4.1
    "REGIME_ADHERENCE": {
        "id": "REGIME_ADHERENCE",
        "owner": "Quant Director",
        "threshold_warning": 0.7,
        "threshold_critical": 0.5,
        "category": "Intelligence"
    },
    "DRIFT_SCORE": {
        "id": "DRIFT_SCORE",
        "owner": "Data Director",
        "threshold_warning": 0.3,
        "threshold_critical": 0.5,
        "category": "Stability"
    }
}
