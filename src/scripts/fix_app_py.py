import os
import re

def fix_app_py():
    target = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dashboard", "app.py"))
    
    with open(target, "r", encoding="utf-8") as f:
        content = f.read()
        
    # Fix 1: api_get_setup_detail_v7
    old_code_1 = """            if not v_data:
                return JSONResponse(status_code=404, content={"status": "NOT_FOUND", "message": "Setup Candidato Off-Grid."})
                
            p_json = v_data[0] or {}"""
            
    new_code_1 = """            if not v_data:
                return JSONResponse(status_code=404, content={"status": "NOT_FOUND", "message": "Setup Candidato Off-Grid."})
                
            p_raw = v_data[0] or {}
            import json
            if isinstance(p_raw, str):
                try: p_json = json.loads(p_raw)
                except: p_json = {}
            else:
                p_json = p_raw
                
            if isinstance(p_json, str):
                try: p_json = json.loads(p_json)
                except: p_json = {}"""
                
    content = content.replace(old_code_1, new_code_1)
    
    # Fix 2: get_setup_documentation
    old_code_2 = """            setup_dict = dict(setup._mapping)
            p_json_raw = setup_dict.get("parameters_json", {})
            p_json = json.dumps(p_json_raw, indent=4)"""
            
    new_code_2 = """            setup_dict = dict(setup._mapping)
            p_raw = setup_dict.get("parameters_json", {})
            import json
            if isinstance(p_raw, str):
                try: p_json_raw = json.loads(p_raw)
                except: p_json_raw = {}
            else:
                p_json_raw = p_raw
                
            if isinstance(p_json_raw, str):
                try: p_json_raw = json.loads(p_json_raw)
                except: p_json_raw = {}
                
            pine_code = p_json_raw.get("pine_script_orchestrator", "// No Pine Script Found")
            
            # Remove pine_script from raw json so it doesn't clutter
            clean_json = {k: v for k, v in p_json_raw.items() if k != "pine_script_orchestrator"}
            p_json = json.dumps(clean_json, indent=4)"""
            
    content = content.replace(old_code_2, new_code_2)
    
    # Fix 3: Highlight Pine Script in get_setup_documentation
    old_code_3 = """                <h2 style="color: #2c3e50; border-bottom: 2px solid #3498db; padding-bottom: 8px; margin-top: 30px;">4. Payload Genético Bruto</h2>
                <pre style="background: #272822; color: #f8f8f2; padding: 15px; border-radius: 6px; overflow-x: auto;"><code>{p_json}</code></pre>"""
                
    new_code_3 = """                <h2 style="color: #2c3e50; border-bottom: 2px solid #3498db; padding-bottom: 8px; margin-top: 30px;">4. Pine Script V5 (Orchestrator)</h2>
                <pre style="background: #1e1e1e; color: #d4d4d4; padding: 15px; border-radius: 6px; overflow-x: auto; border: 1px solid #333; font-size: 13px; font-family: 'JetBrains Mono', Consolas, monospace;"><code>{pine_code}</code></pre>
                
                <h2 style="color: #2c3e50; border-bottom: 2px solid #3498db; padding-bottom: 8px; margin-top: 30px;">5. Blueprint Contract Metadados</h2>
                <pre style="background: #272822; color: #f8f8f2; padding: 15px; border-radius: 6px; overflow-x: auto; font-size: 13px;"><code>{p_json}</code></pre>"""
                
    # Use generic replacement since encoding might mess up some characters
    if "4. Payload" in content:
        content = re.sub(r'<h2[^>]*>4\. Payload Gen.*?</h2>\s*<pre[^>]*><code>\{p_json\}</code></pre>', new_code_3, content, flags=re.DOTALL)
        
    with open(target, "w", encoding="utf-8") as f:
        f.write(content)
        
    print("app.py successfully robustified and HTML enhanced.")

if __name__ == "__main__":
    fix_app_py()
