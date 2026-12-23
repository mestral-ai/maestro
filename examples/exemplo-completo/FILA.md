# Site da Clínica Aurora — Fila (Exemplo Real)

Tags:
- `[AUTO]` = agente executa sozinho na pasta, testa e comprova antes de `[x]`.
- `[REVISAO]` = segunda opinião independente por outra IA.
- `[NAVEGADOR]` = QA ou ação em navegador real via `pedido-<ref>.json` → `retorno-<ref>.json`.
- `[HUMANO]` = decisão ou ação humana (`[L1]` = irreversível).

## Próximas tarefas
- [ ] `[AUTO]` Normalizar campo opcional `email` (`null` → `""`) no formulário e adicionar teste de regressão.
- [ ] `[REVISAO]` Revisar segurança do formulário (rate limit e sanitização) em sessão limpa.
- [ ] `[NAVEGADOR]` Reexecutar QA em `/agendamento` após correção e gravar `retorno-clinica-qa-agendamento.json`.
- [ ] `[HUMANO]` `[L1]` Aprovar publicação final e apontamento DNS em produção.

## Concluídas
- [x] `[AUTO]` **Marco 1:** criar páginas base e schema de validação — _prova: `npm test` (12/12 passed) e `npm run build` OK em 2026-12-23_
- [x] `[NAVEGADOR]` QA inicial `/agendamento` detectou erro com `email` vazio — _prova: `retorno-clinica-qa-agendamento.json` (`status: erro`)_
- [x] `[HUMANO]` Aprovar `PLANO.md` — _prova: aprovado em 2026-12-23 14:00_
