import pandas as pd
import numpy as np
from typing import Dict, Any, List
from src.core.contracts_v2 import ContextoGrupoProOutput, SystemMetadata

class ContextoGrupoPro:
    """
    IGTR Universal Library: ContextoGrupoPro.
    Role: Sector, Group, Cluster and Relative Strength Analysis.
    Blueprint: 5.3
    Governance: Wave 2.0+
    """

    def __init__(self, metadata: SystemMetadata, asset_ticker: str, group_tickers: List[str]):
        self.metadata = metadata
        self.asset_ticker = asset_ticker
        self.group_tickers = group_tickers
        self.version = "1.0.0"

    def execute(self, market_data: Dict[str, pd.DataFrame], idx_timestamp: int) -> Dict[str, Any]:
        """
        Calculates group-level momentum and relative strength for the asset.
        """
        # 1. Group Aggregation
        group_returns = []
        for ticker in self.group_tickers:
            if ticker in market_data:
                df = market_data[ticker]
                # Filter up to current timestamp
                curr_data = df[df['timestamp'] <= idx_timestamp].tail(20)
                if len(curr_data) >= 2:
                    ret = (curr_data.iloc[-1]['close'] / curr_data.iloc[0]['close']) - 1
                    group_returns.append(ret)
        
        if not group_returns:
            return self._neutral_pack()

        # 2. Metrics
        group_avg_ret = np.mean(group_returns)
        group_dispersion = np.std(group_returns)
        
        # 3. Asset Relative Performance
        asset_df = market_data.get(self.asset_ticker)
        asset_ret = 0.0
        if asset_df is not None:
            asset_curr = asset_df[asset_df['timestamp'] <= idx_timestamp].tail(20)
            if len(asset_curr) >= 2:
                asset_ret = (asset_curr.iloc[-1]['close'] / asset_curr.iloc[0]['close']) - 1

        asset_vs_group = asset_ret - group_avg_ret
        
        output = {
            "metadata": self.metadata,
            "groupStrength": 1.0 if group_avg_ret > 0.02 else -1.0 if group_avg_ret < -0.02 else 0.0,
            "groupMomentum": round(group_avg_ret, 4),
            "groupTrend": 1.0 if group_avg_ret > 0 else -1.0,
            "assetVsGroupStrength": round(asset_vs_group, 4),
            "assetLeaderState": "LEADER" if asset_vs_group > 0.01 else "LAGGER" if asset_vs_group < -0.01 else "SYNCHRONIZED",
            "assetGroupAlignment": 1.0 if (asset_ret * group_avg_ret) > 0 else 0.0
        }
        
        return ContextoGrupoProOutput(**output).model_dump()

    def _neutral_pack(self) -> Dict[str, Any]:
        return {
            "metadata": self.metadata,
            "groupStrength": 0.0,
            "groupMomentum": 0.0,
            "groupTrend": 0.0,
            "assetVsGroupStrength": 0.0,
            "assetLeaderState": "SYNCHRONIZED",
            "assetGroupAlignment": 1.0
        }
