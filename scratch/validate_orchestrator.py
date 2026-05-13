import os
import sys
import json
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.core.skill_orchestrator import IGTRSkillOrchestrator, SkillValidationError

def run_tests():
    orchestrator = IGTRSkillOrchestrator()
    
    print("--- Test 1: PYTHON_DEV ---")
    try:
        orchestrator.validate_task_skills("PYTHON_DEV", {})
    except SkillValidationError as e:
        print(f"SUCCESS (Blocked): {str(e)}")

    print("\n--- Test 2: FASTAPI_ENDPOINT ---")
    try:
        orchestrator.validate_task_skills("FASTAPI_ENDPOINT", {})
    except SkillValidationError as e:
        print(f"SUCCESS (Blocked): {str(e)}")

    print("\n--- Test 3: BACKTEST_RUN_PYTHON ---")
    try:
        orchestrator.validate_task_skills("BACKTEST_RUN_PYTHON", {})
    except SkillValidationError as e:
        print(f"SUCCESS (Blocked): {str(e)} - Pinescript is NOT here!")

    print("\n--- Test 4: BACKTEST_RUN_PINE ---")
    try:
        orchestrator.validate_task_skills("BACKTEST_RUN_PINE", {})
    except SkillValidationError as e:
        print(f"SUCCESS (Blocked): {str(e)} - Pinescript IS here!")

    print("\n--- Test 5: PROMPT_CHANGE ---")
    try:
        orchestrator.validate_task_skills("PROMPT_CHANGE", {})
    except SkillValidationError as e:
        print(f"SUCCESS (Blocked): {str(e)}")

    print("\n--- Test 6: SETUP_EVOLUTION_RUN ---")
    try:
        orchestrator.validate_task_skills("SETUP_EVOLUTION_RUN", {})
    except SkillValidationError as e:
        print(f"SUCCESS (Blocked): {str(e)}")

    print("\n--- Test 7: DASHBOARD_UI ---")
    try:
        orchestrator.validate_task_skills("DASHBOARD_UI", {})
    except SkillValidationError as e:
        print(f"SUCCESS (Blocked): {str(e)}")

    print("\n--- Test 8: INDICATION_ENGINE ---")
    try:
        orchestrator.validate_task_skills("INDICATION_ENGINE", {})
    except SkillValidationError as e:
        print(f"SUCCESS (Blocked): {str(e)}")

    print("\n--- Test 9: DATABASE_MIGRATION ---")
    try:
        orchestrator.validate_task_skills("DATABASE_MIGRATION", {})
    except SkillValidationError as e:
        print(f"SUCCESS (Blocked): {str(e)}")

    print("\n--- Test 10: RENDER_DEPLOY ---")
    try:
        orchestrator.validate_task_skills("RENDER_DEPLOY", {})
    except SkillValidationError as e:
        print(f"SUCCESS (Blocked): {str(e)}")

if __name__ == "__main__":
    run_tests()
