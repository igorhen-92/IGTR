import os
import httpx
from dotenv import load_dotenv

def test_render():
    env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "infra", "Config", ".env")
    if not os.path.exists(env_path):
        env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env")
        
    load_dotenv(env_path)
    
    api_key = os.getenv("RENDER_API_KEY")
    if not api_key:
        print("[FAIL] RENDER_API_KEY not found in environment")
        return
        
    # Render API base URL
    url = "https://api.render.com/v1/services" 
    
    headers = {
        "Accept": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    print("[INFO] Disparando handshake seguro (PING) com o endpoint Master do Render...")
    try:
        response = httpx.get(url, headers=headers, timeout=10)
        print(f"[RENDER DEVOPS] Status Code: {response.status_code}")
        
        if response.status_code == 200:
            print("[SUCCESS] Integracao DevOps Render API testada com sucesso! Infraestrutura detectada na nuvem.")
            services = response.json()
            print(f"[INFO] Payload de Servicos Mapeados: {len(services)} target(s) ativos encontrados sob as chaves institucionais.")
        else:
            print(f"[WARNING] A chave Render_API respondeu mas com erro HTTP: {response.text}")
    except Exception as e:
        print(f"[ERROR] Conexao com API Render falhou grosseiramente: {e}")

if __name__ == "__main__":
    test_render()
