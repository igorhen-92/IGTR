
import json
import pandas as pd
from datetime import datetime
from typing import List, Dict, Any
from sqlalchemy import text
from src.core.database_manager import SovereignDatabaseManager
from src.core.trade_metrics_compiler import TradeMetricsCompiler

class BacktestExecutionEngine:
    """
    IGTR Hard Reality Backtest Engine.
    Executes candle-by-candle logic using market_bars data.
    """
    
    def __init__(self, db: SovereignDatabaseManager = None):
        self.db = db or SovereignDatabaseManager()
        
    def run_backtest(self, setup_version: Dict[str, Any], instrument_ticker: str, timeframe: str = "D") -> Dict[str, Any]:
        """
        Executa o backtest real para um setup e ativo.
        """
        print(f"[BACKTEST] Executando Real Reality p/ {instrument_ticker}...")
        
        # 1. Fetch Data
        df = self._fetch_history(instrument_ticker, timeframe)
        if df.empty:
            return {"error": "Dados insuficientes para backtest real."}
            
        # 2. Split IS / OOS (80/20)
        split_idx = int(len(df) * 0.8)
        is_df = df.iloc[:split_idx]
        oos_df = df.iloc[split_idx:]
        
        # 3. Execute Real Pipeline
        rules = setup_version.get("rules_json", {})
        is_trades = self._execute_backtest_pipeline(is_df, rules)
        oos_trades = self._execute_backtest_pipeline(oos_df, rules)
        
        # 4. Compile Metrics
        results = TradeMetricsCompiler.compile_is_oos(is_trades, oos_trades)
        
        return {
            "instrument": instrument_ticker,
            "is_count": len(is_trades),
            "oos_count": len(oos_trades),
            "results": results,
            "period": f"{df['time'].min()} ate {df['time'].max()}"
        }

    def _fetch_history(self, ticker: str, timeframe: str) -> pd.DataFrame:
        session = self.db.get_session()
        query = text("""
            SELECT b.time, b.open, b.high, b.low, b.close, b.volume
            FROM market.market_bars b
            JOIN market.instruments i ON b.instrument_id = i.id
            WHERE i.ticker = :ticker AND b.timeframe = :tf
            ORDER BY b.time ASC
        """)
        try:
            result = session.execute(query, {"ticker": ticker, "tf": timeframe})
            df = pd.DataFrame(result.fetchall(), columns=["time", "open", "high", "low", "close", "volume"])
            for col in ["open", "high", "low", "close", "volume"]:
                df[col] = df[col].astype(float)
            return df
        finally:
            session.close()

    def _execute_backtest_pipeline(self, df: pd.DataFrame, rules: Dict) -> List[Dict]:
        """
        Execução de Backtest Institucional aderente ao Blueprint Modular.
        Processa as bibliotecas na ordem rigorosa definida no contrato.
        """
        if df.empty or len(df) < 50:
            return []
            
        import pandas_ta as ta
        import numpy as np
        
        df_calc = df.copy()
        
        # --- ETAPA 1: AdaptadorMercadoPro ---
        # Filtros e proxies do ativo sendo processado.
        adaptador = rules.get("AdaptadorMercadoPro", {})
        
        # --- ETAPA 2: PerfilEstrategiaPro ---
        # Lock de Timeframe e horizonte de avaliação.
        perfil = rules.get("PerfilEstrategiaPro", {})
        
        # --- ETAPA 3: SinaisPro (Gatilho Base) ---
        sinais = rules.get("SinaisPro", {})
        sma_fast_p = max(2, int(sinais.get("sma_fast", 9)))
        sma_slow_p = max(5, int(sinais.get("sma_slow", 21)))
        df_calc["sma_fast"] = df_calc.ta.sma(length=sma_fast_p)
        df_calc["sma_slow"] = df_calc.ta.sma(length=sma_slow_p)
        
        signal_base = np.where(df_calc["sma_fast"] > df_calc["sma_slow"], 1, -1)
        
        if "rsi_period" in sinais:
            rsi_p = int(sinais["rsi_period"])
            df_calc["rsi"] = df_calc.ta.rsi(length=rsi_p)
            signal_base = np.where((signal_base == 1) & (df_calc["rsi"] > 50), 1, -1)
            
        # --- ETAPA 4: MacroContextoPro ---
        macro_contexto = rules.get("MacroContextoPro", {})
        # Filtros amplos de regime podem ser acoplados aqui
        
        # --- ETAPA 5: ContextoGrupoPro ---
        grupo_contexto = rules.get("ContextoGrupoPro", {})
        # Filtros setorizados (passthrough na versão base do motor python)
        
        # --- ETAPA 6: ContextoPro (Filtros de Regime Local/Volatilidade) ---
        contexto = rules.get("ContextoPro", {})
        if "bollinger" in contexto:
            bb = df_calc.ta.bbands(length=20)
            if bb is not None and not bb.empty:
                df_calc = pd.concat([df_calc, bb], axis=1)
                bb_lower_col = [c for c in bb.columns if c.startswith('BBL')][0]
                bb_filter = np.where(df_calc["close"] > df_calc[bb_lower_col], 1, -1)
                signal_base = np.where((signal_base == 1) & (bb_filter == 1), 1, -1)

        # --- ETAPA 7: QualidadePro (Confirmação de Força) ---
        qualidade = rules.get("QualidadePro", {})
        if "min_volume_mult" in qualidade:
            vol_mult = float(qualidade["min_volume_mult"])
            df_calc["vol_sma"] = df_calc.ta.sma(close=df_calc["volume"], length=20)
            vol_filter = np.where(df_calc["volume"] > (df_calc["vol_sma"] * vol_mult), 1, -1)
            signal_base = np.where((signal_base == 1) & (vol_filter == 1), 1, -1)

        # --- ETAPA 8: AvaliacaoPro (Scoring Final do Sinal) ---
        avaliacao = rules.get("AvaliacaoPro", {})
        df_calc["signal"] = signal_base
        df_calc["signal_shift"] = df_calc["signal"].shift(1)
        df_calc["crossover"] = np.where((df_calc["signal"] == 1) & (df_calc["signal_shift"] == -1), 1, 0)
        
        # --- ETAPA 9: PoliticaRiscoPro (Alavancagem e Limites) ---
        risco = rules.get("PoliticaRiscoPro", {})
        initial_capital = float(risco.get("initial_capital", 15000.0))
        reinvestment_ceiling = float(risco.get("reinvestment_ceiling", 150000.0))
        leverage = float(risco.get("leverage", 1.0))
        current_capital = initial_capital
        
        # --- ETAPA 10: PoliticaParametrosPro ---
        parametros = rules.get("PoliticaParametrosPro", {})
        
        # --- ETAPA 11: ExecucaoPro (Mecânica Real de Boleta) ---
        execucao = rules.get("ExecucaoPro", {})
        slippage_bps = float(execucao.get("slippage_bps", 0.0003))
        
        # --- ETAPA 12: SaidasPro (TP, SL, Trailing) ---
        saida = rules.get("SaidasPro", {})
        tp_pct = float(saida.get("tp_pct", 0.05))
        sl_pct = float(saida.get("sl_pct", 0.03))
        
        # --- ETAPA 13: RegistrosPro (Auditoria do Trade) ---
        registros = rules.get("RegistrosPro", {})
        
        trades = []
        in_position = False
        entry_price = 0.0
        entry_time = None
        
        close_idx = df_calc.columns.get_loc("close") + 1
        cross_idx = df_calc.columns.get_loc("crossover") + 1
        time_idx = df_calc.columns.get_loc("time") + 1 if "time" in df_calc.columns else 0
        
        for row in df_calc.itertuples():
            close = float(row[close_idx])
            t_str = str(row[time_idx]) if time_idx > 0 else ""
            
            if not in_position:
                if row[cross_idx] == 1:
                    in_position = True
                    entry_price = close * (1 + slippage_bps)
                    entry_time = t_str
            else:
                effective_close = close * (1 - slippage_bps)
                pnl_pct = (effective_close - entry_price) / entry_price
                if pnl_pct >= tp_pct or pnl_pct <= -sl_pct:
                    allocated_capital = min(current_capital, reinvestment_ceiling)
                    leveraged_position = allocated_capital * leverage
                    
                    pnl_brl = leveraged_position * pnl_pct
                    current_capital += pnl_brl
                    
                    trades.append({
                        "pnl_brl": round(pnl_brl, 2),
                        "entry_time": entry_time,
                        "exit_time": t_str,
                        "pnl_pct": round(pnl_pct * 100 * leverage, 2),
                        "capital_after": round(current_capital, 2)
                    })
                    in_position = False
                    
        # ETAPA 14: Labs (Pós-processamento de métricas via compilador externo)
        # ETAPA 15: PublicacaoPro (Mapeada pelo Evolution Worker)
        
        return trades
