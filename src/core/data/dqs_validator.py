import pandas as pd
import numpy as np
import logging

class DQSValidator:
    """
    Data Quality Score Validator (DQS).
    Impede que o Monte Carlo/Backtest alucine por conta de "Garbage-In".
    """
    def __init__(self):
        self.logger = logging.getLogger("DQSValidator")
        self.max_nan_threshold = 0.001  # 0.1% max
        self.max_gap_minutes = 15

    def validate_dataset(self, df: pd.DataFrame, ticker: str) -> dict:
        """
        Recebe OHLCV com DatetimeIndex local timezone.
        :return: dict com {'status': 'TRUSTED' | 'UNTRUSTED_DATA', 'reason': str}
        """
        if df.empty:
            return {"status": "UNTRUSTED_DATA", "reason": "DataFrame OHLCV completamente vazio."}

        # 1. Checagem rígida de NaNs
        total_rows = len(df)
        nan_counts = df.isna().sum().sum()
        nan_ratio = nan_counts / (total_rows * len(df.columns))

        if nan_ratio > self.max_nan_threshold:
            msg = f"DQS-Veto: Excesso de NaNs ({nan_ratio:.3%}) excede cota institucional de 0.1%."
            self.logger.error(f"[{ticker}] {msg}")
            return {"status": "UNTRUSTED_DATA", "reason": msg}

        # 2. Varredura Temporal (Time Gaps > 15m)
        if not isinstance(df.index, pd.DatetimeIndex):
            try:
                df.index = pd.to_datetime(df.index)
            except Exception as e:
                return {"status": "UNTRUSTED_DATA", "reason": f"Índice incompatível com Datetime. Erro: {e}"}

        df = df.sort_index()

        # Filtrar o pregão nominal B3 se necessário (Gaps overnight seriam falsos-positivos)
        # Vamos assumir que os deltas > 15m que ocorrem MESMO DIA contam como Gaps sujos
        # Porque a diferença entre dias consecutivos bate 14 horas de overnight natural
        
        # Cria coluna auxiliar de data pra verificar delta intradiário
        time_deltas = df.index.to_series().diff()
        
        # Filtra apenas deltas cujo dia anterior foi o mesmo dia (Intraday Gaps)
        intraday_mask = (df.index.date == pd.Series(df.index.date).shift().values)
        intraday_deltas = time_deltas[intraday_mask]
        
        if not intraday_deltas.empty:
            max_gap = intraday_deltas.max()
            if pd.notna(max_gap) and max_gap > pd.Timedelta(minutes=self.max_gap_minutes):
                msg = f"DQS-Veto: Gap Intradiário detectado ({max_gap}) > 15min permitidos. Substituição (SMA) é ilegal."
                self.logger.error(f"[{ticker}] {msg}")
                return {"status": "UNTRUSTED_DATA", "reason": msg}

        self.logger.info(f"[{ticker}] DQS Validator: Trust Rating 100%. OHLCV Higienizado.")
        return {"status": "TRUSTED", "reason": "Aprovado nas checagens de NaNs e Gaps Temporais."}
