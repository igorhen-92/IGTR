import os
import re

app_py_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dashboard", "app.py"))

with open(app_py_path, "r", encoding="utf-8") as f:
    app_py = f.read()

# Replace the redirect with the original HTML response for index.html
old_root_route = """@app.get("/", response_class=RedirectResponse)
def home(request: Request):
    return RedirectResponse(url="/v2/cockpit")"""

new_root_route = """@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})"""

if "response_class=RedirectResponse" in app_py:
    app_py = app_py.replace(old_root_route, new_root_route)

with open(app_py_path, "w", encoding="utf-8") as f:
    f.write(app_py)

print("V1 Lifecycle parallel route restored.")
