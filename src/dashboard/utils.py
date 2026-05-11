def _strip_trades(data_list):
    """Etapa B1: Fragmentacao Controlada - Remove a array colossal do payload inicial."""
    stripped = []
    for s in data_list:
        obj = s.copy()
        trades = obj.pop("trades_list", [])
        obj["has_trades_physical"] = True if len(trades) > 0 else False
        if obj["has_trades_physical"] and not obj.get("trade_count"):
            obj["trade_count"] = len(trades)
        stripped.append(obj)
    return stripped
