# pom-generator-agent

Agente [LangChain](https://www.langchain.com/) que gera um `pom.xml` para um
projeto **Java 21** a partir de uma descrição em linguagem natural das
dependências. Usa o **Claude (Anthropic)** como modelo via `langchain-anthropic`.

## Como funciona

1. Você descreve as dependências (ex: *"spring boot web, lombok e junit 5"*).
2. O agente resolve as coordenadas Maven, escolhe versões estáveis e monta o XML.
3. Uma tool (`write_pom_xml`) grava o `pom.xml` em disco.

## Setup

```bash
cd pom-generator-agent
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# edite .env e coloque sua ANTHROPIC_API_KEY
```

Obtenha a chave em https://console.anthropic.com/settings/keys.

## Uso

Interativo:

```bash
python agent.py
```

Ou passando o pedido direto como argumento:

```bash
python agent.py "spring boot web, lombok e junit 5"
```

O `pom.xml` é gerado no diretório atual.

## Estrutura

- `agent.py` — o agente LangChain (modelo Claude + tool de escrita do arquivo).
- `requirements.txt` — dependências Python.
- `.env.example` — modelo do arquivo de variáveis de ambiente.

## Notas

- Modelo padrão: `claude-opus-4-8` (o mais capaz da Anthropic). Para reduzir
  custo/latência, troque a constante `MODEL` em `agent.py` por
  `claude-sonnet-4-6`.
- O loop do agente usa `create_react_agent` do `langgraph`: o modelo decide
  quando chamar a tool e encerra sozinho quando o `pom.xml` está gravado.
