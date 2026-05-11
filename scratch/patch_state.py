import re
app_path = r'C:\Projetos\IGTR\src\dashboard\app.py'
with open(app_path, 'r', encoding='utf-8') as f:
    content = f.read()

content = re.sub(r'APP_STATE\s*=\s*\{[^}]+\}', '', content)
content = re.sub(r'def _strip_trades.*?return stripped', '', content, flags=re.DOTALL)

imports = 'from src.dashboard.state import APP_STATE\nfrom src.dashboard.utils import _strip_trades\n'
if 'from src.dashboard.state import APP_STATE' not in content:
    content = imports + content

with open(app_path, 'w', encoding='utf-8') as f:
    f.write(content)
print("State patched")
