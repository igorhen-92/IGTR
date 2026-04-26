import os
import re

router_v2_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dashboard", "routers", "cockpit_v2.py"))
html_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dashboard", "templates", "cockpit_v2.html"))
js_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dashboard", "static", "js", "cockpit_v2.js"))

# 1. Update Backend (cockpit_v2.py)
with open(router_v2_path, "r", encoding="utf-8") as f:
    router_v2 = f.read()

new_endpoint = """
import subprocess
from pydantic import BaseModel

class EvolutionRequest(BaseModel):
    product: str
    bias: str
    min_promoted: int

@router.post("/evolution/start")
def start_evolution(req: EvolutionRequest):
    # Fire and forget the background process
    script_path = os.path.join(os.path.dirname(__file__), "..", "..", "scripts", "run_v2_hpc_evolution.py")
    subprocess.Popen(["python", script_path])
    return {"status": "started", "message": "Motor HPC engatilhado. Acompanhe a telemetria."}
"""

if "/evolution/start" not in router_v2:
    router_v2 += new_endpoint

with open(router_v2_path, "w", encoding="utf-8") as f:
    f.write(router_v2)


# 2. Update HTML to remove inline onsubmit alert
with open(html_path, "r", encoding="utf-8") as f:
    html = f.read()

old_form = """<form class="space-y-4 relative z-10" onsubmit="event.preventDefault(); alert('Solicitação de Evolução Registrada no Blueprint Unificado. IA PHD notificada na fila.');">"""
new_form = """<form id="evo-start-form" class="space-y-4 relative z-10">"""

if "id=\"evo-start-form\"" not in html:
    html = html.replace(old_form, new_form)
    
    # Add id to the inputs so JS can read them
    html = html.replace("""<select class="w-full bg-gray-900 border border-gray-700 rounded px-3 py-2 text-gray-200 focus:border-blue-500">
                                <option>Swing Trade B3 15K (Core)</option>""", 
                        """<select id="evo-req-product" class="w-full bg-gray-900 border border-gray-700 rounded px-3 py-2 text-gray-200 focus:border-blue-500">
                                <option>Swing Trade B3 15K (Core)</option>""")
                                
    html = html.replace("""<select class="w-full bg-gray-900 border border-gray-700 rounded px-3 py-2 text-gray-200">
                                <option>Mistos""",
                        """<select id="evo-req-bias" class="w-full bg-gray-900 border border-gray-700 rounded px-3 py-2 text-gray-200">
                                <option>Mistos""")
                                
    html = html.replace("""<input type="number" value="100" class="w-full bg-gray-900 border border-gray-700 rounded px-3 py-2 text-gray-200">""",
                        """<input id="evo-req-min" type="number" value="5" class="w-full bg-gray-900 border border-gray-700 rounded px-3 py-2 text-gray-200">""")

with open(html_path, "w", encoding="utf-8") as f:
    f.write(html)


# 3. Update JS to bind the form and send POST request
with open(js_path, "r", encoding="utf-8") as f:
    js = f.read()

js_hook = """
// Evolution Start Hook
document.addEventListener('DOMContentLoaded', () => {
    const evoForm = document.getElementById('evo-start-form');
    if(evoForm) {
        evoForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const payload = {
                product: document.getElementById('evo-req-product').value,
                bias: document.getElementById('evo-req-bias').value,
                min_promoted: parseInt(document.getElementById('evo-req-min').value)
            };
            
            try {
                const r = await fetch('/api/v2/evolution/start', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify(payload)
                });
                if(r.ok) {
                    // Switch view to Pilar 5 to watch it live
                    switchView('pilar5');
                }
            } catch(e) {
                console.error(e);
            }
        });
    }
});
"""

if "evo-start-form" not in js:
    js += js_hook

with open(js_path, "w", encoding="utf-8") as f:
    f.write(js)

print("Wiring complete. Evolution ignition connected.")
