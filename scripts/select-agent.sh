#!/bin/bash
set -e

agents=($(ls -d test/*/  2>/dev/null | xargs -I{} basename {}))

if [ ${#agents[@]} -eq 0 ]; then
    echo "Nenhum agente encontrado em test/."
    exit 1
fi

echo "Selecione o agente para testar:"
PS3="> "
select choice in "${agents[@]}" "todos (paralelo)"; do
    if [ -n "$choice" ]; then
        if [ "$choice" = "todos (paralelo)" ]; then
            make test-all
        else
            set -a && source .env && set +a
            npx promptfoo@latest eval --config "test/$choice/promptfooconfig.yaml"
        fi
        break
    else
        echo "Opção inválida. Tente novamente."
    fi
done
