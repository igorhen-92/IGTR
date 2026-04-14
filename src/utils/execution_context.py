import contextvars
import uuid
from typing import Optional

# Context variables to store execution IDs across the call stack
correlation_id_ctx = contextvars.ContextVar("correlation_id", default=None)
pipeline_run_id_ctx = contextvars.ContextVar("pipeline_run_id", default=None)
decision_run_id_ctx = contextvars.ContextVar("decision_run_id", default=None)

def set_execution_context(
    correlation_id: Optional[str] = None,
    pipeline_run_id: Optional[int] = None,
    decision_run_id: Optional[int] = None
):
    """
    Sets the execution context IDs. Generates a correlation_id if none provided.
    """
    correlation_id_ctx.set(correlation_id or str(uuid.uuid4()))
    if pipeline_run_id:
        pipeline_run_id_ctx.set(pipeline_run_id)
    if decision_run_id:
        decision_run_id_ctx.set(decision_run_id)

def get_execution_context() -> dict:
    """
    Returns the current execution context as a dictionary.
    """
    return {
        "correlation_id": correlation_id_ctx.get(),
        "pipeline_run_id": pipeline_run_id_ctx.get(),
        "decision_run_id": decision_run_id_ctx.get()
    }

def clear_execution_context():
    """
    Clears the context variables.
    """
    correlation_id_ctx.set(None)
    pipeline_run_id_ctx.set(None)
    decision_run_id_ctx.set(None)
