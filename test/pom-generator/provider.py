"""
PromptFoo provider que executa o agente pom-generator e retorna o pom.xml gerado.
"""

import subprocess
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


def generate_pom(prompt: str, options: dict, context: dict) -> dict:
    result = subprocess.run(
        [
            str(PROJECT_ROOT / ".venv" / "bin" / "python"),
            str(PROJECT_ROOT / "src" / "pom-generator" / "agent.py"),
            prompt,
        ],
        capture_output=True,
        text=True,
        cwd=str(PROJECT_ROOT),
    )

    pom_path = PROJECT_ROOT / "output" / "pom.xml"
    if pom_path.exists():
        return {"output": pom_path.read_text(encoding="utf-8")}

    error_detail = result.stderr or result.stdout or "sem saída"
    return {"output": "", "error": f"pom.xml não foi gerado. Detalhe: {error_detail}"}
