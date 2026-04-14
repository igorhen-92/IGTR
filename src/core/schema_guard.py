import json
import os
from pydantic import ValidationError
from src.core.contracts import SovereignSetupList

class SchemaGuard:
    """Institutional Guard to prevent data corruption in Production files."""
    
    @staticmethod
    def safe_save(data: list, target_path: str, backup: bool = True):
        """Validates data against SovereignSetupList before writing to disk."""
        try:
            # 1. Validate against Pydantic
            SovereignSetupList(setups=data)
            
            # 2. Create backup if requested
            if backup and os.path.exists(target_path):
                bak_path = target_path + ".bak"
                os.replace(target_path, bak_path)
            
            # 3. Save to target
            with open(target_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
            
            print(f"✅ SchemaGuard: Data successfully validated and saved to {target_path}")
            return True
            
        except ValidationError as e:
            print(f"❌ SchemaGuard Validation Failed: {e}")
            # In a real Fail-Closed scenario, we would alert the D-1 monitor here
            return False
        except Exception as e:
            print(f"❌ SchemaGuard Error: {e}")
            return False

if __name__ == "__main__":
    # Test with empty list (valid)
    SchemaGuard.safe_save([], "src/dashboard/data/test_guard.json")
