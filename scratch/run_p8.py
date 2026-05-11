import os
from dotenv import load_dotenv
load_dotenv('C:/Projetos/IGTR/.env')
import sys
sys.path.append('.')

from src.scripts.wave1_p8_pilot import run_p8_pilot
run_p8_pilot()
