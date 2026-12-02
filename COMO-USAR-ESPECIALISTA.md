# AccountingAgent 0.4: guia técnico

## Rodar e testar

    uv sync
    cp .env.example .env                                   # OPENAI_API_KEY, ACCOUNTING_MODEL, ACCOUNTING_MAX_ITERACOES
    uv run accounting-agent '...' --simular-falha consultar_plano_de_contas:1
    uv run pytest
    uv run python avaliacao/rodar.py 3                     # 14 casos contra gabarito (usa o modelo)
    uv run python scripts/experimentos.py                  # experimentos da Aula 1

## Arquitetura

| Parte | Arquivo | Quem decide |
|---|---|---|
| Plano | `agents/planejador.py` | LLM, saída estruturada |
| Acompanhamento do plano | `agents/andamento.py` | código |
| Loop | `agents/executor.py` | LLM escolhe a ferramenta; código limita e encerra |
| Plano de contas | `tools/plano_contas.py` | código, só por ferramenta |
| Validação | `tools/validacao.py` | código |
| Gravação | `tools/caixa.py` | código, só com as mesmas partidas validadas |

Encerramento: registrado e resposta sem ferramenta; pedido de encerramento; 3 falhas seguidas (replanejar não zera); 12 iterações.

## Resultado

42 de 42 no gabarito próprio (14 casos, 3 repetições), incluindo falhas simuladas. Relatório em `docs/relatorio.md`, evidências em `docs/evidencias/`.

## Checklist antes de entregar

- E-mail de inscrição no relatório.
- Repositório liberado ao instrutor.
- Tag `v0.4` no commit entregue.
