#!/usr/bin/env python3
import argparse
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
NPX = "npx.cmd" if sys.platform == "win32" else "npx"


def get_agents():
    return sorted(
        p.name for p in (PROJECT_ROOT / "test").iterdir()
        if p.is_dir() and not p.name.startswith(("_", "."))
    )


def run_agent(agent_name):
    config = PROJECT_ROOT / "test" / agent_name / "promptfooconfig.yaml"
    return subprocess.run(
        [NPX, "promptfoo@latest", "eval", "--config", str(config)],
        cwd=str(PROJECT_ROOT),
    ).returncode


def _stream_prefixed(agent_name, results):
    config = PROJECT_ROOT / "test" / agent_name / "promptfooconfig.yaml"
    out_file = Path(tempfile.mktemp(suffix=f"-{agent_name}.json"))
    proc = subprocess.Popen(
        [NPX, "promptfoo@latest", "eval", "--config", str(config), "--output", str(out_file)],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        cwd=str(PROJECT_ROOT),
    )
    for line in proc.stdout:
        print(f"[{agent_name}] {line}", end="", flush=True)
    proc.wait()
    results[agent_name] = proc.returncode


def run_all_parallel():
    agents = get_agents()
    print(f"Iniciando {len(agents)} agentes em paralelo: {', '.join(agents)}\n")
    results = {}
    threads = [threading.Thread(target=_stream_prefixed, args=(a, results)) for a in agents]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    failed = [a for a, rc in results.items() if rc != 0]
    if failed:
        print(f"\nFalhou: {', '.join(failed)}")
        return 1
    print("\nTodos os agentes passaram.")
    return 0


def interactive_menu():
    agents = get_agents()
    if not agents:
        print("Nenhum agente encontrado em test/.")
        sys.exit(1)
    options = agents + ["todos (paralelo)"]
    print("Selecione o agente para testar:")
    for i, opt in enumerate(options, 1):
        print(f"  {i}) {opt}")
    while True:
        try:
            idx = int(input("> ")) - 1
            if 0 <= idx < len(options):
                break
        except (ValueError, EOFError):
            pass
        print("Opcao invalida.")
    selected = options[idx]
    sys.exit(run_all_parallel() if selected == "todos (paralelo)" else run_agent(selected))


def main():
    load_dotenv(PROJECT_ROOT / ".env")
    parser = argparse.ArgumentParser()
    g = parser.add_mutually_exclusive_group()
    g.add_argument("--agent", help="Nome do agente a testar")
    g.add_argument("--all", action="store_true", help="Rodar todos em paralelo")
    g.add_argument("--ui", action="store_true", help="Abrir UI do PromptFoo")
    args = parser.parse_args()

    if args.ui:
        sys.exit(subprocess.run([NPX, "promptfoo@latest", "view"], cwd=str(PROJECT_ROOT)).returncode)
    elif args.all:
        sys.exit(run_all_parallel())
    elif args.agent:
        sys.exit(run_agent(args.agent))
    else:
        interactive_menu()


if __name__ == "__main__":
    main()
