"""Extract all route definitions from IGTR dashboard."""
import re, os

files = [
    'src/dashboard/app.py',
    'src/dashboard/routers/cockpit_v2.py',
    'src/dashboard/routers/evolution.py',
    'src/dashboard/routers/health.py',
    'src/dashboard/routers/market_data.py',
    'src/dashboard/routers/sovereign.py',
]

for f in files:
    path = os.path.join('C:/Projetos/IGTR', f)
    if not os.path.exists(path):
        continue
    with open(path, 'r', encoding='utf-8') as fh:
        content = fh.read()
    routes = re.findall(r'@(?:app|router)\.(get|post|put|delete|patch)\(["\']([^"\']*)["\']', content)
    print(os.path.basename(f) + ':')
    for method, path_r in routes:
        print('  ' + method.upper() + ' ' + path_r)
    print()
