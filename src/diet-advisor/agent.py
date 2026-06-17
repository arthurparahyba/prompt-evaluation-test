"""
Agente LangChain que gera uma recomendação de dieta balanceada.

O usuário informa: restrições alimentares, idade, peso, sexo e se pratica
exercício diário. O agente gera um plano alimentar completo e grava em disco.

Modelo: Claude (Anthropic) através da integração langchain-anthropic.
"""

from __future__ import annotations

import sys
from pathlib import Path

from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain_core.tools import tool

from langgraph.prebuilt import create_react_agent

load_dotenv()

MODEL = "claude-haiku-4-5-20251001"

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
OUTPUT_DIR = PROJECT_ROOT / "output"

# Preenchido por main() antes de criar o agente
_output_filename = "diet_plan.md"


@tool
def write_diet_plan(content: str) -> str:
    """Grava o plano alimentar gerado em disco, dentro da pasta output/ do projeto.

    Use esta ferramenta DEPOIS de montar o plano completo.

    Args:
        content: O conteúdo completo do plano alimentar, em Markdown.
    """
    path = OUTPUT_DIR / _output_filename
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return f"Plano alimentar gravado em {path} ({len(content)} bytes)."


SYSTEM_PROMPT = (Path(__file__).parent / "system_prompt.txt").read_text(encoding="utf-8")


def main() -> None:
    global _output_filename

    # argv[1] = perfil do usuário, argv[2] (opcional) = nome do arquivo de saída
    if len(sys.argv) > 2:
        user_request = sys.argv[1]
        _output_filename = sys.argv[2]
    elif len(sys.argv) == 2:
        user_request = sys.argv[1]
    else:
        print("Informe seu perfil para a dieta (restrições alimentares, idade, peso, "
              "sexo e se pratica exercício diário):")
        user_request = input("> ").strip()

    if not user_request:
        print("Nenhum perfil informado. Saindo.")
        return

    model = ChatAnthropic(model=MODEL, max_tokens=8000)
    agent = create_react_agent(model, tools=[write_diet_plan])

    result = agent.invoke(
        {
            "messages": [
                ("system", SYSTEM_PROMPT),
                ("user", user_request),
            ]
        }
    )

    final_message = result["messages"][-1]
    print("\n" + "=" * 60)
    print(final_message.content)


if __name__ == "__main__":
    main()
