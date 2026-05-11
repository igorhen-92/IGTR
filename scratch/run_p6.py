import os
from dotenv import load_dotenv
load_dotenv('C:/Projetos/IGTR/.env')
import sys
sys.path.append('.')
from src.scripts.wave1_p6_pilot import run_p6_pilot
run_p6_pilot()
