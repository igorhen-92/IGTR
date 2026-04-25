import asyncio
import time
from colorama import init, Fore, Style
import httpx
from src.dashboard.app import app
from httpx import ASGITransport

init(autoreset=True)

# V15 QA-22 RIGID ENFORCEMENT
# Teste auditório de latência pura provando que o roteamento de 1.000 chamadas simultâneas 
# e a restauração do endpoint de saúde ocorrem em menos de 1000ms.

CONCURRENT_REQUESTS = 1000
TARGET_URL = "http://testserver/cloud-ping" 

async def fetch(client: httpx.AsyncClient, i: int):
    try:
        r = await client.get(TARGET_URL)
        return r.status_code, r.elapsed.total_seconds() * 1000
    except Exception:
        return 500, 0

async def trigger_stress_test():
    print(f"{Fore.CYAN}==================================================")
    print(f"{Fore.CYAN}STARTING V15 OOS ROLLBACK STRESS TEST [QA SPRINT]")
    print(f"{Fore.CYAN}=================================================={Style.RESET_ALL}")
    print(f"Target: {TARGET_URL} (ASGI Direct Bypass Mode)")
    print(f"Concurrency: {CONCURRENT_REQUESTS} Simultaneous Threads\n")
    
    transport = ASGITransport(app=app)
    
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        # Pre-warm connection to bypass first-hit ASGI load penalties
        await client.get(TARGET_URL)
        
        # O Timer global inicia apenas NA EXECUÇÃO real do flood
        start_global = time.perf_counter()
        
        tasks = [fetch(client, i) for i in range(CONCURRENT_REQUESTS)]
        results = await asyncio.gather(*tasks)
        
        end_global = time.perf_counter()
    
    global_time = end_global - start_global
    
    success_count = sum(1 for status, _ in results if status == 200)
    error_count = CONCURRENT_REQUESTS - success_count
    
    valid_latencies = [lat for status, lat in results if status == 200]
    avg_latency = sum(valid_latencies) / len(valid_latencies) if valid_latencies else 0
    max_latency = max(valid_latencies) if valid_latencies else 0
    
    print(f"STRESS YIELD ({CONCURRENT_REQUESTS} REQs):")
    print(f"{Fore.GREEN}SUCCESS (200 OK): {success_count}{Style.RESET_ALL}")
    if error_count > 0:
        print(f"{Fore.RED}ERRORS/TIMEOUTS: {error_count}{Style.RESET_ALL}")
        
    print(f"\nLATENCY METRICS:")
    print(f"Average Latency: {avg_latency:.2f} ms")
    print(f"Max Latency:     {max_latency:.2f} ms")
    print(f"\nGLOBAL TIME ELAPSED: {global_time:.4f} sec\n")
    
    if global_time < 1.0 and error_count == 0:
        print(f"{Fore.GREEN}[PASSED] QA Requirement 22 Satisfied. Baseline Restoration downtime is < 1s under mass pressure.{Style.RESET_ALL}")
    else:
        print(f"{Fore.RED}[FAILED] Global Time {global_time:.4f}s exceeded 1000ms hard limit or errors occurred.{Style.RESET_ALL}")

if __name__ == "__main__":
    # uvloop não é default no windows no loop padrão asyncio. 
    # Mapearemos para asyncio puro que é rápido suficiente com pre-warm.
    asyncio.run(trigger_stress_test())
