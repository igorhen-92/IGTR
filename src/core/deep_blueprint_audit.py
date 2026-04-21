import os
import ast

class DeepBlueprintAuditor(ast.NodeVisitor):
    def __init__(self):
        self.violations = []
        self.current_file = ""

    def visit_FunctionDef(self, node):
        # Rule 1: No Iterrows parsing in specific files
        if "sinais_pro" in self.current_file:
            for child in ast.walk(node):
                if isinstance(child, ast.Attribute) and child.attr == "iterrows":
                    self.violations.append(f"[{self.current_file}] Blueprint Arch 3 Violation: Found 'iterrows' at line {child.lineno}. Use vectorized operations (Gold Standard Pandas Arrays) instead.")
        self.generic_visit(node)

def run_deep_audit():
    """
    IGTR ARCH 3.0: Static Code Auditor.
    Valida se as bibliotecas satélites perderam o "Gold Standard" e regrediram para mocks limitados.
    """
    core_path = "C:/Projetos/IGTR/src/core/vcore"
    if not os.path.exists(core_path):
        return
        
    auditor = DeepBlueprintAuditor()
    check_slippage = False
    check_sharpe = False
    check_breakeven = False
    
    for filename in os.listdir(core_path):
        if not filename.endswith(".py"): continue
        filepath = os.path.join(core_path, filename)
        
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
            
        auditor.current_file = filename
        tree = ast.parse(content)
        auditor.visit(tree)
        
        # Rule 2: Slippage enforcement
        if "execucao_pro.py" in filename and "calculate_slippage_penalty" in content:
            check_slippage = True
            
        # Rule 3: OOS Evaluation Enforcement
        if "avaliacao_pro.py" in filename and "calculate_oos_fitness_score" in content:
            check_sharpe = True
            
        # Rule 4: Zero Capital Risk Limit
        if "saidas_pro.py" in filename and "calculate_breakeven_trigger" in content:
            check_breakeven = True
            
    # Compile constraints
    if not check_slippage: auditor.violations.append("[execucao_pro.py] Missing mandatory 'calculate_slippage_penalty'. Slippage model cannot be mocked.")
    if not check_sharpe: auditor.violations.append("[avaliacao_pro.py] Missing mandatory 'calculate_oos_fitness_score'. OOS Calibration requires Sharpe calculation.")
    if not check_breakeven: auditor.violations.append("[saidas_pro.py] Missing mandatory 'calculate_breakeven_trigger'. Capital Preservation zero-risk limit breached.")

    if auditor.violations:
        print("======== [BLOCKED] BLUEPRINT ARCH 3.0 HARD-TRUTH AUDIT FAILED ========")
        for v in auditor.violations:
            print(f"-> {v}")
        raise AssertionError("Codebase violates Institutional Level 3 Architecture.")
    else:
        print("======== [SUCCESS] BLUEPRINT ARCH 3.0 HARD-TRUTH AUDIT PASSED ========")
        print("Engine maintains 'Gold Standard' parity.")

if __name__ == "__main__":
    run_deep_audit()
