"""Integration boundary between Flask and the robot's Python components."""

import sys
from pathlib import Path


def rewind_memory(prompt):
    """Return a response from component 3 when its optional dependencies exist.

    The web app remains usable when audio/LLM dependencies are not installed.
    Replace this adapter with the team's production memory service when ready.
    """
    component_path = Path(__file__).resolve().parents[1] / "component3_rewind"
    try:
        if str(component_path) not in sys.path:
            sys.path.insert(0, str(component_path))
        from modules.llm import generate_response
        return generate_response(prompt)
    except (ImportError, ModuleNotFoundError, RuntimeError):
        return f'Memory request recorded: “{prompt}”. Connect the component 3 LLM service to generate a response.'

