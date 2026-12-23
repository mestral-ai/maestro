# AGENTS.md — Constituição do Projeto (Método Maestro)

Este arquivo é lido automaticamente por **qualquer agente de IA** (Antigravity, Codex, Claude Code, Cursor, Gemini CLI, etc.).

## Fonte única de verdade (3 arquivos na raiz)

1. **`PLANO.md`** — objetivo, escopo (**entra** vs **fica fora**), `Status: rascunho | aprovado`, `Modo contínuo: sim | nao`, `Limite seguido: 5`.
2. **`ESTADO.md`** — onde paramos, decisões vigentes, bloqueios que dependem do humano e contador da rodada contínua.
3. **`FILA.md`** — tarefas curtas com tags:
   - `[AUTO]` — o agente pode executar sozinho dentro da pasta, testar e comprovar.
   - `[REVISAO]` — segunda opinião independente por outra IA antes de avançar.
   - `[NAVEGADOR]` — QA ou ação em navegador real via `pedido-<ref>.json` → `retorno-<ref>.json`.
   - `[HUMANO]` — exige decisão ou ação humana (`[L1]` = irreversível: deploy, DNS, pagamento, exclusão de banco, `git push`).

## Regras obrigatórias

1. **Plano antes da ação (trava obrigatória):** NUNCA execute tarefas da `FILA.md` se `PLANO.md` não existir ou não contiver `Status: aprovado`. Se estiver em `rascunho`, revise o projeto, faça até 5 perguntas objetivas, sugira uma revisão adversarial (*"Meu Desenvolvedor"*) e aguarde aprovação explícita.
2. **Trava anti-reinício (45 min):** antes de começar um `- [ ] [AUTO]`, marque imediatamente na `FILA.md`:
   `- [~] [AUTO] [EM_ANDAMENTO YYYY-MM-DD HH:MM] <tarefa>`
   Nunca reinicie nem pegue outro item se já houver um `[~]` com menos de `45 min`. Se passar de `45 min`, não reinicie sozinho — avise o humano.
3. **Prova real antes de concluir:** só mova um item para `- [x]` em `## Concluídas` depois de validar com saída objetiva (testes, typecheck, build ou retorno de QA). Registre a prova inline (`— _prova: ..._`) e atualize `ESTADO.md`.
4. **Modo contínuo com portão no código:** se `PLANO.md` tiver `Modo contínuo: sim` (ou o humano pedir explicitamente `auto` / `auto N`), rode `python3 scripts/maestro.py gate .` antes de puxar a próxima tarefa `[AUTO]`. Pare imediatamente ao atingir o `Limite seguido` (padrão `5`), após `2` falhas seguidas ou se não houver mais `[AUTO]` livre.
5. **Higiene contra Context Rot:** quando `FILA.md` passar de `20` itens `[x]` ou `ESTADO.md` passar de `15 KB`, execute `python3 scripts/maestro.py compactar . --manter 10` (preserva 100% do histórico em `FILA-HISTORICO.md`).
6. **Segurança e ações `[HUMANO]` / `[L1]`:** NUNCA grave senhas, chaves de API, tokens ou OTPs em arquivos `.md` ou JSON. Nunca execute ações irreversíveis (deploy em produção, DNS, pagamentos, mensagens externas, exclusão de banco ou `git push`) sem confirmação explícita do humano.
