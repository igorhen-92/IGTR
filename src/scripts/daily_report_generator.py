"""
IGTR Daily Swing Trade Report Generator (Wave 1.9)
Gera relatorio diario institucional D+1 com:
- Selecao de melhores setups por ativo
- Construcao de carteira (R$ 15.000)
- Plano completo de execucao
- Zonas de decisao
- Playbook comportamental
- Analise macro/setorial
- Validacao posterior D+1
"""
import json
import h5py
import os
import requests
import numpy as np
from datetime import datetime, timedelta
from collections import defaultdict
from dotenv import load_dotenv

# Carregar variaveis de ambiente do local institucional
ENV_PATH = "infra/Config/.env"
load_dotenv(dotenv_path=ENV_PATH)

# Paths institucionais
HDF5_PATH = "src/dashboard/data/hml/market_ticks_base_2Y.hdf5"
SETUPS_PATH = "src/dashboard/data/hml/setups_prod.json"
REPORT_DIR = "evidence/daily_reports"
VALIDATION_DIR = "evidence/daily_validation"
CAPITAL = 15000.0
MAX_RISK_PCT = 2.0  # 2% do capital por trade
MAX_POSITIONS = 8
TODAY = datetime.now().strftime("%Y-%m-%d")


def load_market_data():
    """Carrega ultimos candles dos ativos do HDF5."""
    prices = {}
    with h5py.File(HDF5_PATH, "r") as f:
        for ticker in f.keys():
            d = f[ticker][:]
            if len(d) < 20:
                continue
            last_20 = d[-20:]
            last = d[-1]
            prev = d[-2] if len(d) > 1 else d[-1]
            closes = [float(r["close"]) for r in last_20]
            volumes = [float(r["volume"]) for r in last_20]
            highs = [float(r["high"]) for r in last_20]
            lows = [float(r["low"]) for r in last_20]

            sma20 = np.mean(closes)
            volatility = np.std(closes) / sma20 if sma20 > 0 else 0
            avg_vol = np.mean(volumes)
            atr = np.mean([h - l for h, l in zip(highs, lows)])

            prices[ticker] = {
                "close": float(last["close"]),
                "high": float(last["high"]),
                "low": float(last["low"]),
                "volume": float(last["volume"]),
                "prev_close": float(prev["close"]),
                "sma20": round(sma20, 2),
                "volatility": round(volatility * 100, 2),
                "avg_volume": round(avg_vol, 0),
                "atr": round(atr, 2),
                "timestamp": datetime.fromtimestamp(last["timestamp"]).isoformat(),
                "change_pct": round((float(last["close"]) - float(prev["close"])) / float(prev["close"]) * 100, 2),
            }
    return prices


def load_setups():
    """Carrega setups aprovados."""
    with open(SETUPS_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    return [s for s in data if s.get("status") == "APPROVED"]


def rank_setups(setups):
    """Rankeia setups com score composto institucional."""
    for s in setups:
        pf = s.get("profit_factor", 1.0)
        wr = s.get("winrate_pct", 50.0) / 100
        rob = s.get("robustness_score", 0.5)
        temp = s.get("temporal_stability_score", 0.5)
        sharpe = max(s.get("sharpe_ratio", 0), 0)
        rf = max(s.get("recovery_factor", 0), 0)
        tc = s.get("trade_count", 0)

        # Score composto institucional
        stat_weight = min(tc / 100, 1.0)  # Penaliza poucos trades
        composite = (
            pf * 0.20
            + wr * 0.15
            + rob * 0.20
            + temp * 0.15
            + sharpe * 0.10
            + rf * 0.10
            + stat_weight * 0.10
        )
        s["_composite_score"] = round(composite, 4)

    return sorted(setups, key=lambda x: x["_composite_score"], reverse=True)


def select_best_per_asset(ranked_setups):
    """Seleciona o melhor setup por ativo (evita duplicatas)."""
    best = {}
    for s in ranked_setups:
        asset = s["asset"]
        if asset not in best:
            best[asset] = s
    return best


def build_portfolio(best_setups, prices):
    """Constroi carteira com alocacao equalizada por posicao."""
    candidates = []
    alloc_per_position = CAPITAL / MAX_POSITIONS  # R$1875 por posicao

    for asset, setup in best_setups.items():
        if asset not in prices:
            continue
        p = prices[asset]
        entry = p["close"]
        stop_pct = setup.get("stop_loss_pct", 2.0) / 100
        target_pct = setup.get("take_profit_pct", 3.0) / 100
        atr = p["atr"]

        is_short = setup.get("operation_type") == "SHORT"
        stop_price = entry * (1 + stop_pct) if is_short else entry * (1 - stop_pct)
        target_price = entry * (1 - target_pct) if is_short else entry * (1 + target_pct)

        risk_per_share = abs(entry - stop_price)
        if risk_per_share <= 0:
            continue

        # Position sizing: menor entre (alocacao / preco) e (risco_max / risco_por_acao)
        max_risk_brl = CAPITAL * (MAX_RISK_PCT / 100)
        qty_by_alloc = int(alloc_per_position / entry)
        qty_by_risk = int(max_risk_brl / risk_per_share)
        qty = max(min(qty_by_alloc, qty_by_risk), 1)  # Minimo 1 acao
        position_size = qty * entry

        candidates.append({
            "asset": asset,
            "setup_id": setup["id"],
            "setup_name": setup.get("name", ""),
            "direction": setup.get("operation_type", "LONG"),
            "signals": setup.get("signals", []),
            "entry": round(entry, 2),
            "stop": round(stop_price, 2),
            "target": round(target_price, 2),
            "stop_pct": setup.get("stop_loss_pct", 2.0),
            "target_pct": setup.get("take_profit_pct", 3.0),
            "qty": qty,
            "position_brl": round(position_size, 2),
            "risk_brl": round(qty * risk_per_share, 2),
            "rr_ratio": round(target_pct / stop_pct, 2) if stop_pct > 0 else 0,
            "winrate": setup.get("winrate_pct", 0),
            "profit_factor": setup.get("profit_factor", 0),
            "sharpe": setup.get("sharpe_ratio", 0),
            "robustness": setup.get("robustness_score", 0),
            "composite_score": setup.get("_composite_score", 0),
            "trade_count": setup.get("trade_count", 0),
            "atr": atr,
            "volatility_pct": p["volatility"],
            "change_d1": p["change_pct"],
            "volume": p["volume"],
            "avg_volume": p["avg_volume"],
            "entry_zone": {
                "min": round(entry - atr * 0.3, 2),
                "max": round(entry + atr * 0.3, 2),
            },
            "confirmation_zone": round(entry + (atr * 0.5 if not is_short else -atr * 0.5), 2),
            "invalidation_zone": round(stop_price, 2),
        })

    # Ordenar por composite score e pegar os melhores
    candidates.sort(key=lambda x: x["composite_score"], reverse=True)
    return candidates[:MAX_POSITIONS]


def generate_market_context(prices):
    """Gera contexto macro e setorial."""
    sectors = {
        "Financeiro": ["BBAS3", "BBDC3", "BBDC4", "ITUB4", "BPAC11", "BBSE3", "B3SA3"],
        "Commodities": ["VALE3", "PETR4", "BRAP4", "BRKM5"],
        "Consumo": ["ABEV3", "MGLU3", "CEAB3", "BRFS3"],
        "Industrial": ["WEGE3", "CCRO3", "RENT3"],
        "Educacao": ["YDUQ3"],
    }
    sector_data = {}
    for sector, tickers in sectors.items():
        changes = []
        for t in tickers:
            if t in prices:
                changes.append(prices[t]["change_pct"])
        if changes:
            sector_data[sector] = {
                "avg_change": round(np.mean(changes), 2),
                "tickers_positive": sum(1 for c in changes if c > 0),
                "tickers_negative": sum(1 for c in changes if c < 0),
                "strength": "FORTE" if np.mean(changes) > 0.5 else "FRACO" if np.mean(changes) < -0.5 else "NEUTRO",
            }

    # Ambiente geral
    all_changes = [p["change_pct"] for p in prices.values()]
    avg_change = np.mean(all_changes) if all_changes else 0
    environment = "RISK-ON" if avg_change > 0.3 else "RISK-OFF" if avg_change < -0.3 else "NEUTRO"

    return {
        "date": TODAY,
        "environment": environment,
        "avg_market_change": round(avg_change, 2),
        "sectors": sector_data,
    }


def generate_playbook(trade):
    """Gera playbook comportamental para cada trade."""
    direction = trade["direction"]
    is_long = direction != "SHORT"
    entry = trade["entry"]
    stop = trade["stop"]
    target = trade["target"]
    atr = trade["atr"]

    return {
        "if_winning": {
            "hold": f"Manter enquanto preço acima de {round(entry + atr * 0.3, 2) if is_long else entry - atr * 0.3}" ,
            "reduce_25pct": f"Realizar 25% ao atingir {round(entry + (target - entry) * 0.5, 2)}",
            "reduce_50pct": f"Realizar 50% ao atingir {round(entry + (target - entry) * 0.75, 2)}",
            "trailing_stop": f"Ativar trailing stop de {round(atr * 0.7, 2)} apos confirmacao de zona",
            "full_exit": f"Saida total no target: {target}",
        },
        "if_losing": {
            "reduce": f"Reduzir 50% se perder {round(entry - atr * 0.5, 2) if is_long else entry + atr * 0.5}",
            "full_exit": f"Stopar 100% em {stop}",
            "never": "NAO fazer preco medio. NAO remover stop.",
        },
        "timing": {
            "best_entry_window": "10:30-11:30 ou 14:00-15:30",
            "avoid": "Primeiros 15min e ultimos 15min do pregao",
            "gap_risk": "Se gap > 2%, avaliar cancellation da ordem",
        },
        "scenarios": {
            "positivo": f"Preco rompe confirmacao em {trade['confirmation_zone']}, segue para target {target}. Retorno: +{trade['target_pct']}%",
            "neutro": f"Preco oscila entre {trade['entry_zone']['min']} e {trade['entry_zone']['max']}. Sem confirmacao. Manter stop e aguardar.",
            "negativo": f"Preco perde {stop}. Saida imediata. Perda maxima: R$ {trade['risk_brl']:.2f}",
        },
    }


def send_to_telegram_make(report):
    """Efetua o envio real para o Telegram via Make.com (webhook)."""
    m = report["portfolio_metrics"]
    ctx = report["market_context"]
    
    webhook_url = os.getenv("MAKE_WEBHOOK_URL")
    webhook_key = os.getenv("MAKE_WEBHOOK_APIKEY")
    
    # Formatar URL se for apenas o ID do Make
    if webhook_url and "https" not in webhook_url:
        webhook_url = f"https://hook.us1.make.com/{webhook_url}"

    msg = [
        f"🏛 *DASHBOARD IGTR - CARTEIRA DO DIA* ({report['meta']['date']})",
        f"🎯 *Ambiente:* {ctx['environment']} (Market: {ctx['avg_market_change']}%)",
        "",
        "*TOP TRADES:*",
    ]
    
    for t in report["trades"][:3]:  # Top 3
        side = "🟢 BUY" if t["direction"] != "SHORT" else "🔴 SELL"
        msg.append(f"{side} {t['asset']} @ {t['entry']} | T: {t['target']} | S: {t['stop']} (R:R {t['rr_ratio']})")
    
    msg.extend([
        "",
        f"📊 *RISCO TOTAL:* R$ {m['total_risk_brl']:,.2f} ({m['total_risk_pct']}%)",
        f"💰 *EXPOSICAO:* R$ {m['total_exposure_brl']:,.2f} ({m['exposure_pct']}%)",
        f"📈 *EXPECTATIVA:* {m['avg_winrate']}% WR | {m['avg_rr_ratio']} R:R",
        "",
        "🔗 _Relatorio completo gerado em evidence/daily_reports/_"
    ])
    
    telegram_payload = "\n".join(msg)
    
    # 📡 ENVIO REAL
    delivery_status = "NOT_SENT"
    response_log = "N/A"
    
    if webhook_url:
        try:
            print(f"[IGTR] Enviando payload para Webhook: {webhook_url[:30]}...")
            
            # Formatar payload como JSON completo para o Make.com processar campos estruturados
            # OBRIGATÓRIO: timeout=30 para evitar bloqueio de thread conforme ADR 0010
            resp = requests.post(
                webhook_url, 
                json=report, 
                headers={"Content-Type": "application/json"},
                timeout=30
            )
            
            delivery_status = "DELIVERED" if resp.status_code in [200, 206] else f"FAILED_{resp.status_code}"
            response_log = resp.text
            print(f"[OK] Webhook disparado. Status: {delivery_status} (Response: {response_log[:50]})")
        except Exception as e:
            delivery_status = f"ERROR: {str(e)}"
            print(f"[ERRO] Falha no Webhook: {e}")
    else:
        print("[AVISO] MAKE_WEBHOOK_URL nao encontrada no .env. Ignorando envio real.")

    # Salvar log de entrega para evidencia de Wave 2.0
    log_data = {
        "timestamp": datetime.now().isoformat(),
        "status": delivery_status,
        "webhook_url": webhook_url[:15] + "..." if webhook_url else None,
        "response": response_log,
        "payload": telegram_payload
    }
    
    log_path = os.path.join(REPORT_DIR, f"{report['meta']['date']}_delivery_log.json")
    with open(log_path, "w", encoding="utf-8") as f:
        json.dump(log_data, f, indent=4, ensure_ascii=False)
    
    # Salvar payload original para compatibilidade
    payload_txt_path = os.path.join(REPORT_DIR, f"{report['meta']['date']}_telegram_payload.txt")
    with open(payload_txt_path, "w", encoding="utf-8") as f:
        f.write(telegram_payload)
    
    return delivery_status


def generate_report():
    """Funcao principal de geracao do relatorio diario."""
    print(f"[IGTR] Gerando Relatorio Diario de Swing Trade - {TODAY}")
    print("=" * 60)

    # 1. Carregar dados
    prices = load_market_data()
    setups = load_setups()
    print(f"[OK] {len(prices)} ativos com preco | {len(setups)} setups aprovados")

    # 2. Rankear e selecionar
    ranked = rank_setups(setups)
    best = select_best_per_asset(ranked)
    print(f"[OK] {len(best)} ativos com melhor setup selecionado")

    # 3. Construir carteira
    portfolio = build_portfolio(best, prices)
    print(f"[OK] Carteira construida: {len(portfolio)} posicoes")

    # 4. Contexto de mercado
    context = generate_market_context(prices)
    print(f"[OK] Contexto de mercado: {context['environment']}")

    # 5. Gerar playbooks
    for trade in portfolio:
        trade["playbook"] = generate_playbook(trade)

    # 6. Calcular metricas de carteira
    if not portfolio:
        print("[ERRO] Carteira vazia. Verifique liquidez e setups.")
        return None
        
    total_risk = sum(t["risk_brl"] for t in portfolio)
    total_exposure = sum(t["position_brl"] for t in portfolio)
    avg_rr = np.mean([t["rr_ratio"] for t in portfolio])
    avg_wr = np.mean([t["winrate"] for t in portfolio])

    portfolio_metrics = {
        "capital": CAPITAL,
        "total_positions": len(portfolio),
        "total_exposure_brl": round(total_exposure, 2),
        "exposure_pct": round(total_exposure / CAPITAL * 100, 2),
        "total_risk_brl": round(total_risk, 2),
        "total_risk_pct": round(total_risk / CAPITAL * 100, 2),
        "avg_rr_ratio": round(avg_rr, 2),
        "avg_winrate": round(avg_wr, 1),
        "max_single_risk_brl": round(max(t["risk_brl"] for t in portfolio), 2),
    }

    # 7. Montar relatorio
    report = {
        "meta": {
            "report_type": "DAILY_SWING_TRADE",
            "date": TODAY,
            "generated_at": datetime.now().isoformat(),
            "capital": CAPITAL,
            "version": "IGTR v1.9",
            "engine": "Sovereign Decision Engine",
        },
        "market_context": context,
        "portfolio_metrics": portfolio_metrics,
        "trades": portfolio,
        "operational_notes": {
            "gap_risk": "Verificar gap na abertura. Se > 2% contra a posicao, reavaliar entrada.",
            "overtrading": "Maximo de 8 posicoes simultaneas. NAO adicionar mais mesmo se aparecerem oportunidades.",
            "zone_discipline": "Entrar APENAS dentro da zona de entrada definida. Fora da zona = NAO operar.",
            "timing": "Evitar entradas nos primeiros 15min (volatilidade espuria) e ultimos 15min (posicoes de fechamento).",
            "position_sizing": f"Risco maximo por trade: {MAX_RISK_PCT}% do capital (R$ {CAPITAL * MAX_RISK_PCT / 100:.2f})",
        },
        "validation_d1": {
            "status": "PENDENTE",
            "note": "Sera preenchido no proximo pregao com resultado real vs previsto.",
        },
    }

    # 8. Salvar evidencia
    os.makedirs(REPORT_DIR, exist_ok=True)
    os.makedirs(VALIDATION_DIR, exist_ok=True)
    report_path = os.path.join(REPORT_DIR, f"{TODAY}.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False, default=str)
    print(f"[OK] Relatorio salvo: {report_path}")

    # 9. Gerar template de validacao D+1
    validation_template = {
        "date": TODAY,
        "validation_date": (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d"),
        "status": "PENDENTE",
        "trades": [
            {
                "asset": t["asset"],
                "setup_id": t["setup_id"],
                "direction": t["direction"],
                "entry_planned": t["entry"],
                "stop_planned": t["stop"],
                "target_planned": t["target"],
                "result": None,
                "exit_price": None,
                "pnl_brl": None,
                "accuracy": None,
            }
            for t in portfolio
        ],
    }
    val_path = os.path.join(VALIDATION_DIR, f"{TODAY}.json")
    with open(val_path, "w", encoding="utf-8") as f:
        json.dump(validation_template, f, indent=2, ensure_ascii=False)
    print(f"[OK] Template de validacao D+1 salvo: {val_path}")

    # 10. Telegram (Make.com)
    send_to_telegram_make(report)

    # 11. Print resumo executivo no console
    print("\n" + "=" * 60)
    print(f"  RELATORIO DIARIO IGTR - {TODAY}")
    print("=" * 60)
    print(f"\n  CONTEXTO: {context['environment']}")
    print(f"  Capital: R$ {CAPITAL:,.2f}")
    print(f"  Posicoes: {len(portfolio)}")
    print(f"  Exposicao: R$ {portfolio_metrics['total_exposure_brl']:,.2f} ({portfolio_metrics['exposure_pct']}%)")
    print(f"  Risco Total: R$ {portfolio_metrics['total_risk_brl']:,.2f} ({portfolio_metrics['total_risk_pct']}%)")
    print(f"  R:R medio: {portfolio_metrics['avg_rr_ratio']}")
    print(f"  WinRate medio: {portfolio_metrics['avg_winrate']}%")
    print()
    print("  CARTEIRA DO DIA:")
    print("  " + "-" * 56)
    for t in portfolio:
        print(f"  {t['asset']:8s} {t['direction']:5s}  E:{t['entry']:8.2f}  S:{t['stop']:8.2f}  T:{t['target']:8.2f}  R:R {t['rr_ratio']:.1f}  Score:{t['composite_score']:.3f}")
    print("  " + "-" * 56)
    print()

    return report


if __name__ == "__main__":
    generate_report()
