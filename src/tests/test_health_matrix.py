import os
import sys
import unittest
import requests
from sqlalchemy import text
from src.core.database_manager import SovereignDatabaseManager

class TestInstitutionReadiness(unittest.TestCase):
    
    @classmethod
    def setUpClass(cls):
        """Prepare Database connection"""
        print("[*] Conectando ao Sovereign DB...")
        cls.db = SovereignDatabaseManager()
        # Verify if FastAPI is mock running or local
        cls.API_BASE = "http://localhost:8000"
        
    def test_database_locks(self):
        """1. Test Database connections and exact Institutional Schemas (quant, ops, ai)"""
        with self.db.get_session() as session:
            res = session.execute(text("SELECT schema_name FROM information_schema.schemata")).fetchall()
            schemas = [r[0] for r in res]
            self.assertIn("quant", schemas, "FALHA: Schema QUANT não está provisionado!")
            self.assertIn("ops", schemas, "FALHA: Schema OPS não está provisionado!")
            self.assertIn("ai", schemas, "FALHA: Schema AI não está provisionado!")
            print("[✓] SSOT PostgreSQL Schemas validados.")
            
    def test_products_endpoint(self):
        """2. Test the API Endpoints for Products"""
        try:
            req = requests.get(f"{self.API_BASE}/api/v4/products")
            self.assertEqual(req.status_code, 200, "Endpoint /api/v4/products inativo!")
            data = req.json()
            self.assertEqual(data.get("status"), "OK")
            print("[✓] FastAPI Product Registry ativo.")
        except requests.exceptions.ConnectionError:
            self.skipTest("FastAPI não está ativo em localhost:8000. Start o uvicorn para testar!")
            
    def test_evolution_hypotheses_endpoint(self):
        """3. Test Trilha de Auditoria (Hypotheses)"""
        try:
            req = requests.get(f"{self.API_BASE}/api/v4/evolution/hypotheses")
            self.assertEqual(req.status_code, 200, "Endpoint evolution/hypotheses inativo!")
            print("[✓] FastAPI AI Hypotheses Tracer ativo.")
        except requests.exceptions.ConnectionError:
            self.skipTest("FastAPI não está ativo em localhost:8000.")
            
    def test_dplus_integration(self):
        """4. Prova de que a tabela D+1 Realidade existe e pode ser lida para slipagges"""
        with self.db.get_session() as session:
            res = session.execute(text("SELECT count(*) FROM ops.execution_reality_vs_signal")).scalar()
            print(f"[✓] D+1 Reality Tabela Conectada - Registros Atuais: {res}")
            self.assertIsNotNone(res)

if __name__ == '__main__':
    print("="*60)
    print("RUNNING INSTITUTIONAL BURN-IN TESTS (V15.5 GOLD)")
    print("="*60)
    unittest.main()
