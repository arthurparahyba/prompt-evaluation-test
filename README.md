# prompt-evaluation-test

Plataforma multi-agente onde cada agente recebe uma entrada em linguagem natural e gera um arquivo de saída via loop LangChain ReAct. Cada agente tem sua própria suíte de testes com [PromptFoo](https://promptfoo.dev/).

**Agentes disponíveis:**
- **pom-generator** — gera `pom.xml` para projetos Java 21 a partir de uma descrição de dependências
- **diet-advisor** — gera um plano alimentar diário a partir do perfil do usuário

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

Obtenha a chave em https://console.anthropic.com/settings/keys.

## Rodando um agente

```bash
python src/pom-generator/agent.py "spring boot web, lombok e junit 5"
python src/diet-advisor/agent.py "mulher, 25 anos, 60kg, ativa, sem restrições"
```

Os arquivos gerados são gravados em `output/`.

## Testes

PromptFoo nao precisa ser instalado — roda via `npx`. **Execute sempre da raiz do projeto.**

```bash
python scripts/run_tests.py                        # menu interativo
python scripts/run_tests.py --agent pom-generator  # agente especifico
python scripts/run_tests.py --all                  # todos em paralelo
python scripts/run_tests.py --ui                   # abre UI com historico
```

Cada agente tem dois tipos de assertion:
1. `contains` / `javascript` — checks estruturais deterministicos
2. `llm-rubric` — avaliacao qualitativa via `claude-haiku-4-5-20251001` com score 0-1
