import ast
import os
import re

app_path = r'C:\Projetos\IGTR\src\dashboard\app.py'
routers_dir = r'C:\Projetos\IGTR\src\dashboard\routers'

with open(app_path, 'r', encoding='utf-8') as f:
    source = f.read()
lines = source.splitlines()

tree = ast.parse(source)

groups = {
    'evolution': [],
    'health': [],
    'market_data': []
}

# Collect endpoints
to_remove_lines = set()

for node in tree.body:
    if isinstance(node, (ast.AsyncFunctionDef, ast.FunctionDef)):
        group = None
        for decorator in node.decorator_list:
            if isinstance(decorator, ast.Call) and isinstance(decorator.func, ast.Attribute):
                if decorator.func.attr in ('get', 'post', 'put', 'delete'):
                    if decorator.args and isinstance(decorator.args[0], ast.Constant):
                        path = decorator.args[0].value
                        if 'evolution' in path:
                            group = 'evolution'
                        elif 'health' in path or 'cloud-ping' in path:
                            group = 'health'
                        elif 'market_data' in path or 'products' in path:
                            group = 'market_data'
        
        if group:
            start_lineno = node.lineno
            if node.decorator_list:
                start_lineno = node.decorator_list[0].lineno
            end_lineno = node.end_lineno
            
            func_source = '\n'.join(lines[start_lineno-1:end_lineno])
            # Replace @app. with @router.
            func_source = re.sub(r'@app\.', '@router.', func_source)
            
            groups[group].append(func_source)
            
            for i in range(start_lineno-1, end_lineno):
                to_remove_lines.add(i)

# Create routers
router_imports = '''from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
import os
import json
from datetime import datetime

router = APIRouter()

'''

for group_name, funcs in groups.items():
    if funcs:
        router_path = os.path.join(routers_dir, f'{group_name}.py')
        with open(router_path, 'w', encoding='utf-8') as f:
            f.write(router_imports)
            f.write('\n\n'.join(funcs))
            f.write('\n')

# Rewrite app.py without these lines
new_lines = []
for i, line in enumerate(lines):
    if i not in to_remove_lines:
        new_lines.append(line)

new_source = '\n'.join(new_lines)

# Inject routers
injection = '''
from src.dashboard.routers.evolution import router as evolution_router
from src.dashboard.routers.health import router as health_router
from src.dashboard.routers.market_data import router as market_data_router

app.include_router(evolution_router)
app.include_router(health_router)
app.include_router(market_data_router)
'''

# Find a place to inject. Let's find: pp.include_router(cockpit_v2_router)
if 'app.include_router(cockpit_v2_router)' in new_source:
    new_source = new_source.replace('app.include_router(cockpit_v2_router)', 'app.include_router(cockpit_v2_router)\n' + injection)
else:
    # Just put it after pp = FastAPI(...)
    new_source = re.sub(r'(app\s*=\s*FastAPI\([^)]*\))', r'\1\n' + injection, new_source)

with open(app_path, 'w', encoding='utf-8') as f:
    f.write(new_source)

print("Refactor completed successfully.")
