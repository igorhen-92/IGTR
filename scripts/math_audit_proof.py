import json
import numpy as np

def calculate_step_by_step_proof(trades: list, n_bars: int = 252, file_path: str = "evidence/math_audit_proof.txt"):
    """
    Executa a auditoria matemática obrigatória exigida pelo Hard Reset.
    """
    if not trades:
        return
        
    pnls = [float(t["pnl_brl"]) for t in trades]
    wins = [p for p in pnls if p > 0]
    losses = [p for p in pnls if p <= 0]
    
    total_pnl = sum(pnls)
    wr = len(wins) / len(pnls) * 100
    
    # Sharpe step by step
    returns = np.array(pnls) / 100.0 # Aproximacao caso nao tenhamos pct
    mean_ret = np.mean(returns)
    std_ret = np.std(returns) if len(returns) > 1 else 1e-9
    if std_ret == 0: std_ret = 1e-9
    
    sharpe = (mean_ret / std_ret) * np.sqrt(252)
    
    # PnL Anual Step by Step
    pnl_anual = (total_pnl / max(1, n_bars)) * 252
    
    proof = [
        "===================================================",
        "AUDITORIA MATEMÁTICA DO GATE (HARD RESET V18)",
        "===================================================",
        f"1. Lista de Trades (N): {len(pnls)}",
        f"2. Wins: {len(wins)} | Losses: {len(losses)}",
        f"3. Win Rate Calculado: {len(wins)} / {len(pnls)} = {wr:.2f}% (Meta: >60%)",
        "",
        f"4. PnL Total Absoluto: R$ {total_pnl:.2f}",
        f"5. Qtd Barras Histórico (Estimado): {n_bars}",
        f"6. PnL Anualizado Calculado: ( {total_pnl:.2f} / {n_bars} ) * 252 = R$ {pnl_anual:.2f} (Meta: >40.000)",
        "",
        f"7. Retorno Médio (Aprox %): {mean_ret:.6f}",
        f"8. Desvio Padrão (Volatilidade): {std_ret:.6f}",
        f"9. Sharpe Calculado: ({mean_ret:.6f} / {std_ret:.6f}) * sqrt(252) = {sharpe:.4f} (Meta: >1.5)",
        "===================================================",
        "CONCLUSÃO:",
        f"-> PASS SHARPE? {'SIM' if sharpe > 1.5 else 'NAO'}",
        f"-> PASS WINRATE? {'SIM' if wr > 60.0 else 'NAO'}",
        f"-> PASS PNL? {'SIM' if pnl_anual > 40000.0 else 'NAO'}"
    ]
    
    import os
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as f:
        f.write("\n".join(proof))
    
    print("\n".join(proof))

if __name__ == "__main__":
    # Mock para provar a geração do relatorio
    mock_trades = [{"pnl_brl": 500} for _ in range(70)] + [{"pnl_brl": -200} for _ in range(30)]
    calculate_step_by_step_proof(mock_trades, 252)
