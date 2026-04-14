from abc import ABC, abstractmethod
from typing import TypeVar, Generic, Any, Type, Optional
from pydantic import BaseModel
from src.core.contracts_v2 import SystemMetadata
from src.core.audit_logger import AuditLogger
import uuid

# Tipos Genéricos para Input e Output
TInput = TypeVar("TInput", bound=BaseModel)
TOutput = TypeVar("TOutput", bound=BaseModel)

class BasePro(ABC, Generic[TInput, TOutput]):
    """
    Classe base universal para as bibliotecas *Pro (V12).
    Enforça contratos, auditoria e governança institucional.
    """

    def __init__(self, owner: str, environment: str = "hml"):
        self.owner = owner
        self.environment = environment
        self.library_name = self.__class__.__name__

    def _generate_metadata(self, audit_id: Optional[str] = None) -> SystemMetadata:
        """Gera metadados institucionais para a execução."""
        return SystemMetadata(
            audit_id=audit_id or f"audit-{uuid.uuid4().hex[:8]}",
            owner=self.owner,
            environment=self.environment
        )

    def run(self, input_data: TInput, audit_id: Optional[str] = None) -> TOutput:
        """
        Entry point principal com logging de auditoria automático.
        """
        metadata = self._generate_metadata(audit_id)
        
        # Log de Início de Execução (Blueprint Fase 5)
        AuditLogger.log_command(
            user=self.owner,
            role="System",
            command=f"{self.library_name}.execute",
            args={"input": input_data.dict(), "audit_id": metadata.audit_id},
            status="STARTED"
        )

        try:
            # Execução da lógica da biblioteca
            output = self.execute(input_data, metadata)
            
            # Log de Sucesso
            AuditLogger.log_command(
                user=self.owner,
                role="System",
                command=f"{self.library_name}.execute",
                args={"audit_id": metadata.audit_id},
                status="SUCCESS"
            )
            return output

        except Exception as e:
            # Log de Falha
            AuditLogger.log_command(
                user=self.owner,
                role="System",
                command=f"{self.library_name}.execute",
                args={"error": str(e), "audit_id": metadata.audit_id},
                status="FAILED"
            )
            raise e

    @abstractmethod
    def execute(self, input_data: TInput, metadata: SystemMetadata) -> TOutput:
        """
        Implementação obrigatória da lógica da biblioteca.
        """
        pass
