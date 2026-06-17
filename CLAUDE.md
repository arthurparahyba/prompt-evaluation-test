# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A multi-agent platform where each agent receives a natural-language input and generates a file output via a LangChain ReAct loop. Currently two agents:

- **pom-generator** — gera `pom.xml` para projetos Java 21 a partir de uma descrição de dependências
- **diet-advisor** — gera um plano alimentar diário (`diet_plan_<hash>.md`) a partir do perfil do usuário

## Setup

**Linux / Mac:**
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # definir ANTHROPIC_API_KEY
```

**Windows:**
```powershell
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env   # definir ANTHROPIC_API_KEY
```

## Rodando um agente

```bash
python src/pom-generator/agent.py "spring boot web, lombok e junit 5"
python src/diet-advisor/agent.py "mulher, 25 anos, 60kg, ativa, sem restrições"
```

Os arquivos gerados são gravados em `output/`.

## Testes

PromptFoo — não precisa instalar, roda via `npx`. **Sempre rode da raiz do projeto.**

```bash
python scripts/run_tests.py                        # menu interativo para selecionar agente
python scripts/run_tests.py --agent pom-generator  # agente específico sem menu
python scripts/run_tests.py --all                  # todos os agentes em paralelo
python scripts/run_tests.py --ui                   # abre UI com histórico de resultados
```

PromptFoo já roda os cenários de cada agente em paralelo (`--max-concurrency 4` por padrão).

**Estrutura por agente:**
- `test/<agente>/promptfooconfig.yaml` — cenários, assertions e configuração do avaliador LLM
- `test/<agente>/provider.py` — invoca o `agent.py` como subprocesso e retorna o arquivo gerado

Cada cenário usa duas camadas de assertion:
1. `contains` / `icontains` / `javascript` — checks estruturais determinísticos
2. `llm-rubric` — avaliação qualitativa via `claude-haiku-4-5-20251001` com score 0–1

## Arquitetura

Cada agente segue o mesmo padrão em `src/<agente>/agent.py`:

- `MODEL` — `claude-haiku-4-5-20251001`. **Não passe `temperature` ou `top_p`** — retornam erro 400.
- `SYSTEM_PROMPT` — lido de `src/<agente>/system_prompt.txt`. É aqui que se itera para melhorar o agente; rode `python scripts/run_tests.py --agent <agente>` para medir o impacto.
- Tool `@tool` — única ferramenta do agente; grava o output em `output/`. No diet-advisor, o filename é controlado via `_output_filename` global para evitar colisão entre testes paralelos.
- `create_react_agent` (de `langgraph.prebuilt`) — loop ReAct; o modelo decide quando chamar a tool e encerra após a gravação.
- `PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent` — três níveis acima de `src/<agente>/`.

**Para criar um novo agente**, replicar a estrutura:
```
src/<nome>/agent.py
src/<nome>/system_prompt.txt
test/<nome>/promptfooconfig.yaml
test/<nome>/provider.py
```
O novo agente aparece automaticamente no menu de `run_tests.py` e no `--all`.

## Dependências notáveis

- `langchain` — necessário para `from langchain.agents import create_agent` (import alternativo ao `langgraph.prebuilt`)
- `langgraph.prebuilt.create_react_agent` — usado atualmente; imprime deprecation warning mas funciona
- `langchain-anthropic` — integração com a API Anthropic
