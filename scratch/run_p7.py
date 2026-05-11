import os
from dotenv import load_dotenv
load_dotenv('C:/Projetos/IGTR/.env')
import sys
sys.path.append('.')

print("GEMINI KEY:", os.getenv("GEMINI_API_KEY") is not None)
from src.scripts.wave1_p7_pilot import run_p7_pilot
run_p7_pilot()
