import json
import os

PINE_OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "exports", "tradingview")

class PineScriptTranspiler:
    """Epic 9: Tradutor Visual C-Level para Prova Quantitativa Secundária"""
    
    @staticmethod
    def generate_pine(setup_blob):
        os.makedirs(PINE_OUT_DIR, exist_ok=True)
        
        gid = setup_blob.get("id", "UNKNOWN")
        asset = setup_blob.get("asset", "N/A")
        tf = setup_blob.get("timeframe", "N/A")
        flags = setup_blob.get("flags", {})
        
        tight_stop = flags.get("tight_stop", False)
        dyn_size = flags.get("dynamic_sizing", False)
        vol_filt = flags.get("volatility_filter", False)
        
        status = setup_blob.get("status", "APPROVED")
        is_vetoed = "REJECTED" in status
        
        pine = f"""//@version=5
indicator("IGTR V8.3 C-Level Audit - {gid}", overlay=true)

// [METADATA] Asset: {asset} | TF: {tf}
// [FLAGS] TightStop: {tight_stop} | DynSize: {dyn_size} | VolFilt: {vol_filt}
// [IGTR STATUS] : {'VETOED' if is_vetoed else 'APPROVED'}

// 1. Base Logic Mock (representing entry)
entrada = ta.crossover(ta.sma(close, 10), ta.sma(close, 20)) // Placeholder
if (entrada)
    label.new(bar_index, low, "{gid} ENTRY\\nIGTR V8.3", color=color.blue, textcolor=color.white, style=label.style_label_up)

// 2. Transpilação OOS (Epic 9.3)
is_oos = time > timestamp(2025, 1, 1, 0, 0)
bgcolor(is_oos ? color.new(color.blue, 90) : na, title="V8 OOS Zone")

// 3. Prova C-Level de Veto (Epic 9.2)
{'// IGTR aplicou VETO DE RISCO neste Asset. Sinal bloqueado visualmente.' if is_vetoed else '// Setup Aprovado. Exibindo sinais.'}
plotshape(entrada and {str(is_vetoed).lower()}, title="VETO IGTR", style=shape.xcross, location=location.belowbar, color=color.red, size=size.huge)
"""
        out_path = os.path.join(PINE_OUT_DIR, f"IGTR_V8_{gid}.pine")
        with open(out_path, "w") as f:
            f.write(pine)
        print(f"🌲 PINESCRIPT GERADO: {out_path}")
        return out_path

if __name__ == "__main__":
    mock_blob = {
        "id": "V8-777", "asset": "CEAB3", "timeframe": "15m",
        "flags": {"tight_stop": True, "volatility_filter": False},
        "status": "REJECTED/VETO_RISK"
    }
    PineScriptTranspiler.generate_pine(mock_blob)
