"""
Example of usage for the IGTR Foundation Layer (Logging & Config).
This shows how to use the structured logger and execution context.
"""
from src.core.config import get_config
from src.utils.execution_context import clear_execution_context, set_execution_context
from src.utils.logger import logger


def main():
    # 1. Load Configuration
    config = get_config()
    print(f"--- IGTR Configuration (Env: {config.ENV}) ---")
    print(f"DB URL: {config.DATABASE_URL}")
    print(f"Redis URL: {config.REDIS_URL}")
    print(f"Market Provider: {config.MARKET_DATA_PROVIDER}")
    print("-" * 40)

    # 2. Simple Logging
    logger.info("IGTR Foundation started.")

    # 3. Logging with Execution Context (Correlation and Run IDs)
    print("\n--- Logging with Context ---")
    set_execution_context(correlation_id="app-start-123", pipeline_run_id=50)

    logger.info("Pipeline execution manual trigger.")

    # 4. Logging with Extra Fields
    logger.info(
        "Processing ticker",
        extra={"extra_fields": {"ticker": "PETR4", "action": "ingest"}}
    )

    # 5. Exception Logging
    try:
        1 / 0
    except ZeroDivisionError:
        logger.error("A math error occurred!", exc_info=True)

    # 6. Cleanup Context
    clear_execution_context()
    logger.info("IGTR Foundation finished.")

if __name__ == "__main__":
    main()
