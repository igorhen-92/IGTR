import os
from dotenv import load_dotenv
load_dotenv('C:/Projetos/IGTR/.env')
from src.core.database_manager import SovereignDatabaseManager
from src.models.wave1 import SystemHealthSnapshot, SetupCircuitBreakerEvent

db = SovereignDatabaseManager()
with db.get_session() as session:
    session.query(SystemHealthSnapshot).delete()
    session.query(SetupCircuitBreakerEvent).delete()
    session.commit()
    print("Health and Breakers reset.")
