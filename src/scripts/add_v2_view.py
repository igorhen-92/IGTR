import os

app_py_path = os.path.join("src", "dashboard", "app.py")

view_code = """
@app.get("/v2/cockpit")
async def render_cockpit_v2(request: Request):
    \"\"\"
    Novo Dashboard V2 (Parallel Route).
    \"\"\"
    return templates.TemplateResponse("cockpit_v2.html", {"request": request})
"""

with open(app_py_path, "a", encoding="utf-8") as f:
    f.write("\n" + view_code)

print("Cockpit V2 view route appended successfully.")
