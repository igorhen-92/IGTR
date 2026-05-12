import os
from dotenv import load_dotenv
load_dotenv('C:/Projetos/IGTR/.env')
import sys
sys.path.append('.')

from src.scripts.wave1_p10_soak import run_p10_soak_test
run_p10_soak_test()
