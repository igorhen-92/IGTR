import ast
import os

app_path = r'C:\Projetos\IGTR\src\dashboard\app.py'
with open(app_path, 'r', encoding='utf-8') as f:
    source = f.read()

tree = ast.parse(source)

evolution_funcs = []
health_funcs = []
market_data_funcs = []

for node in tree.body:
    if isinstance(node, (ast.AsyncFunctionDef, ast.FunctionDef)):
        is_evolution = False
        is_health = False
        is_market_data = False
        
        for decorator in node.decorator_list:
            if isinstance(decorator, ast.Call) and isinstance(decorator.func, ast.Attribute):
                if decorator.func.attr in ('get', 'post', 'put', 'delete'):
                    if decorator.args and isinstance(decorator.args[0], ast.Constant):
                        path = decorator.args[0].value
                        if 'evolution' in path:
                            is_evolution = True
                        elif 'health' in path or 'cloud-ping' in path:
                            is_health = True
                        elif 'market_data' in path or 'products' in path:
                            is_market_data = True
        
        # We need the source lines
        if is_evolution or is_health or is_market_data:
            start_lineno = node.lineno
            end_lineno = node.end_lineno
            
            # include decorators
            if node.decorator_list:
                start_lineno = node.decorator_list[0].lineno
                
            lines = source.splitlines()
            # Need to capture full block including comments immediately above if possible, but AST loses comments.
            func_source = '\n'.join(lines[start_lineno-1:end_lineno])
            
            if is_evolution:
                evolution_funcs.append((start_lineno, end_lineno, func_source))
            elif is_health:
                health_funcs.append((start_lineno, end_lineno, func_source))
            elif is_market_data:
                market_data_funcs.append((start_lineno, end_lineno, func_source))

print(f"Found {len(evolution_funcs)} evolution endpoints")
print(f"Found {len(health_funcs)} health endpoints")
print(f"Found {len(market_data_funcs)} market data endpoints")
