import uuid
from abc import ABC, abstractmethod
from typing import Any

from sqlalchemy.orm import Session

from datetime import datetime
from src.utils.execution_context import clear_execution_context, set_execution_context
from src.utils.logger import base_logger as logger
from src.models.ops import PipelineRun


class BasePipeline(ABC):
    """
    Abstract Base Class for all IGTR Pipelines.
    Handles execution context (correlation_id) and session management hooks.
    """
    def __init__(self, name: str):
        self.name = name

    def run(self, session: Session, **kwargs) -> Any:
        """
        Main execution entry point for the pipeline.
        Ensures context is set and clean, and wraps implementation.
        """
        # 1. Setup execution identification
        correlation_id = kwargs.get("correlation_id", f"PL-{self.name.upper()}-{uuid.uuid4().hex[:8]}")
        set_execution_context(correlation_id=correlation_id)

        # 2. Persist PipelineRun Metadata
        run_record = PipelineRun(
            pipeline_name=self.name,
            correlation_id=correlation_id,
            status="running",
            started_at=datetime.utcnow()
        )
        session.add(run_record)
        session.flush() # Ensure we have an ID if needed elsewhere

        logger.info(f"Starting Pipeline: {self.name} (Run ID: {run_record.id})")

        try:
            result = self._execute(session, pipeline_run_id=run_record.id, **kwargs)
            
            # 3. Update Status on Success
            run_record.status = "success"
            run_record.finished_at = datetime.utcnow()
            
            logger.info(f"Pipeline {self.name} completed successfully.")
            return result
        except Exception as e:
            # 4. Update Status on Failure
            run_record.status = "failed"
            run_record.finished_at = datetime.utcnow()
            run_record.error_log = str(e)[:1000]
            
            logger.error(f"Pipeline {self.name} failed: {e}", exc_info=True)
            raise
        finally:
            clear_execution_context()

    @abstractmethod
    def _execute(self, session: Session, **kwargs) -> Any:
        """
        Concrete implementation of the pipeline logic.
        """
        pass
