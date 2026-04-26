import os
import re

app_py_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dashboard", "app.py"))
router_v2_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dashboard", "routers", "cockpit_v2.py"))

# 1. Update app.py to redirect / to /v2/cockpit
with open(app_py_path, "r", encoding="utf-8") as f:
    app_py = f.read()

# Instead of rendering index.html on root, redirect to V2
redirect_import = "from fastapi.responses import RedirectResponse"
if redirect_import not in app_py:
    app_py = app_py.replace("from fastapi.responses import HTMLResponse", "from fastapi.responses import HTMLResponse, RedirectResponse")

# Find the root route
root_route_pattern = r"@app\.get\(\"/\", response_class=HTMLResponse\)[\s\S]*?def home\(request: Request\):[\s\S]*?return templates\.TemplateResponse\([^)]+\)"
new_root_route = """@app.get("/", response_class=RedirectResponse)
def home(request: Request):
    return RedirectResponse(url="/v2/cockpit")"""

if "@app.get(\"/\", response_class=HTMLResponse)" in app_py:
    app_py = re.sub(root_route_pattern, new_root_route, app_py)
else:
    # Just in case the signature was different
    app_py = re.sub(r"@app\.get\(\"\/\"\)[\s\S]*?def home[^\n]*\n(?:[ \t]+.*\n)*", new_root_route + "\n", app_py)

with open(app_py_path, "w", encoding="utf-8") as f:
    f.write(app_py)


# 2. Update cockpit_v2.py to add evolution status endpoint
with open(router_v2_path, "r", encoding="utf-8") as f:
    router_v2 = f.read()

new_endpoint = """
import os
import json

@router.get("/evolution/status")
def evolution_status():
    status_file = os.path.join(os.path.dirname(__file__), "..", "..", "scripts", "evolution_status.json")
    if os.path.exists(status_file):
        try:
            with open(status_file, "r") as f:
                return json.load(f)
        except:
            pass
    return {"status": "idle", "progress": 0, "generated": 0, "promoted": 0, "log": "Aguardando nova requisição HPC..."}
"""

if "/evolution/status" not in router_v2:
    router_v2 += new_endpoint

with open(router_v2_path, "w", encoding="utf-8") as f:
    f.write(router_v2)

print("Backend refactored for V2 primary switch and Evolution Endpoint.")
