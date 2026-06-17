"""
Agente LangChain que gera um pom.xml para um projeto Java 21.

Você descreve as dependências que quer em linguagem natural e o agente:
  1. resolve as coordenadas Maven (groupId / artifactId) e a versão estável,
  2. monta um pom.xml válido com Java 21,
  3. grava o arquivo em disco via a tool `write_pom_xml`.

Modelo: Claude (Anthropic) através da integração langchain-anthropic.
"""

from __future__ import annotations

import sys
from pathlib import Path

from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain_core.tools import tool

# O construtor de agente migrou de pacote a partir do LangGraph v1.0.
# Tenta o novo local primeiro e cai no antigo para versões anteriores.
from langgraph.prebuilt import create_react_agent

load_dotenv()

# Opus 4.8 é o modelo mais capaz da Anthropic. NÃO defina temperature/top_p
# nesse modelo — esses parâmetros foram removidos e retornam erro 400.
MODEL = "claude-haiku-4-5-20251001"

# Raiz do projeto (dois níveis acima de src/pom-generator/)
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
OUTPUT_DIR = PROJECT_ROOT / "output"


@tool
def write_pom_xml(content: str, filename: str = "pom.xml") -> str:
    """Grava o conteúdo de um pom.xml em disco, dentro da pasta output/ do projeto.

    Use esta ferramenta DEPOIS de montar o XML completo e válido do Maven.

    Args:
        content: O conteúdo completo do arquivo pom.xml, como string XML.
        filename: Nome do arquivo de saída (padrão: pom.xml).
    """
    path = OUTPUT_DIR / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return f"Arquivo gravado em {path} ({len(content)} bytes)."


SYSTEM_PROMPT = (Path(__file__).parent / "system_prompt.txt").read_text(encoding="utf-8")


def main() -> None:
    # O pedido de dependências pode vir como argumento de linha de comando
    # ou ser digitado interativamente.
    if len(sys.argv) > 1:
        user_request = " ".join(sys.argv[1:])
    else:
        print("Quais dependências você quer no pom.xml? (ex: 'spring boot web, "
              "lombok e junit 5')")
        user_request = input("> ").strip()

    if not user_request:
        print("Nenhuma dependência informada. Saindo.")
        return

    model = ChatAnthropic(model=MODEL, max_tokens=8000)
    agent = create_react_agent(model, tools=[write_pom_xml])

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
