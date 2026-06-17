"""
PromptFoo provider que executa o agente diet-advisor e retorna o plano alimentar gerado.
"""

import hashlib
import subprocess
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


def generate_diet(prompt: str, options: dict, context: dict) -> dict:
    # Usa um filename único por prompt para evitar colisão em execuções paralelas
    slug = hashlib.md5(prompt.encode()).hexdigest()[:8]
    filename = f"diet_plan_{slug}.md"

    result = subprocess.run(
        [
            str(PROJECT_ROOT / ".venv" / "bin" / "python"),
            str(PROJECT_ROOT / "src" / "diet-advisor" / "agent.py"),
            prompt,
            filename,
        ],
        capture_output=True,
        text=True,
        cwd=str(PROJECT_ROOT),
    )

    diet_path = PROJECT_ROOT / "output" / filename
    if diet_path.exists():
        return {"output": diet_path.read_text(encoding="utf-8")}

    error_detail = result.stderr or result.stdout or "sem saída"
    return {"output": "", "error": f"{filename} não foi gerado. Detalhe: {error_detail}"}
