import json
import os

class SetupControlPlane:
    """
    IGTR Institutional Control Plane (B4.1).
    Gerencia o estado global de setups, módulos e regimes.
    """
    def __init__(self, config_path="src/dashboard/data/control_plane.json"):
        self.path = config_path
        self._ensure_storage()

    def _ensure_storage(self):
        if not os.path.exists(self.path):
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            with open(self.path, "w") as f:
                json.dump({"setups": {}, "modules": {"swing": "ON", "day": "OFF"}, "current_regime": "BULL_TREND"}, f)

    def get_state(self) -> dict:
        with open(self.path, "r") as f:
            return json.load(f)

    def get_all_controls(self) -> dict:
        # Retro-compatibilidade do orquestrador com a API antiga
        state = self.get_state()
        return {"setups": state.get("setups", {}), "modules": state.get("modules", {})}

    def is_active(self, setup_id: str) -> bool:
        state = self.get_state()
        setup = state.get("setups", {}).get(setup_id, {})
        return setup.get("status") == "ON"

    def update_regime(self, regime: str):
        state = self.get_state()
        state["current_regime"] = regime
        with open(self.path, "w") as f:
            json.dump(state, f, indent=4)
