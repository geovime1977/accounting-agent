# CLAUDE.md — accounting-agent

Desafio do Ciclo 1 do I2A2. Ver README.

## Governança e riscos

- **Dono do projeto:** Geovane Virmecati
- **Dados sensíveis que entram:** texto da operação contábil vai para a OpenAI; usar só dados do desafio
- **Indicador de sucesso:** acerto no gabarito em avaliacao/casos.json
- **Linha de base:** 30/30 em 2026-12-01
- **Riscos principais:** conta errada com lançamento balanceado; injeção no texto
- **HITL (revisão humana):** todo lançamento sai pendente de conferência
- **Próxima revisão:** 2027-01-06
- **Decisão de continuidade:** continuar
- **Segredos:** OPENAI_API_KEY no .env, fora do git
- **Última verificação:** 2026-12-01
