import os
from dotenv import load_dotenv
load_dotenv('C:/Projetos/IGTR/.env')
from src.core.database_manager import SovereignDatabaseManager
from src.models.wave1 import SetupMutationJob, SetupExperiment, SetupEvidenceRegistry, SetupLLMInferenceLog

db = SovereignDatabaseManager()
with db.get_session() as session:
    session.query(SetupEvidenceRegistry).delete()
    session.query(SetupExperiment).delete()
    session.query(SetupMutationJob).delete()
    session.query(SetupLLMInferenceLog).delete()
    session.commit()
    print("DB Cleared.")
