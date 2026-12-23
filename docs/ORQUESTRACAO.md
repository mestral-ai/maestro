# Arquitetura de Orquestração com Automações (Método Maestro)

Este documento explica em detalhe o modelo real de orquestração que usamos em produção para coordenar **múltiplas IAs + automações periódicas + revisão humana** sem banco de dados complexo e sem perder controle.

---

## 1. Princípio central: Workflow determinístico + Agentes dinâmicos

- **Tudo que é regra rígida fica no código (determinístico):** parsing dos `.md`, trava anti-reinício de `45 min`, limite de tarefas seguidas, parada após `2` falhas consecutivas, arquivamento atômico e bloqueio de caminhos proibidos.
- **Tudo que exige raciocínio fica no agente (dinâmico):** planejar, escrever código, investigar bugs, rodar testes e revisar a entrega contra o critério de pronto.

---

## 2. Como as automações funcionam em ciclo

### Ciclo A — Varredor periódico (ex.: cron a cada 10 min)
1. Lista as pastas de projeto que contêm `FILA.md`.
2. **Trava de plano:** pula qualquer projeto sem `PLANO.md` com `Status: aprovado`.
3. **Sincroniza retornos externos:** lê `retorno-<ref>.json` na pasta compartilhada entre agentes e dá baixa no que já voltou (`concluido` → `[x]`, `erro` → abre correção `[AUTO]`, `precisa_humano` → destaca bloqueio).
4. **Trava anti-reinício (`45 min`):** antes de iniciar qualquer `[AUTO]`, grava imediatamente:
   ```markdown
   - [~] `[AUTO]` [EM_ANDAMENTO YYYY-MM-DD HH:MM] <tarefa>
   ```
   - Se já existe um `[~]` há **menos de 45 min**, o varredor **pula** aquele projeto (evita dois agentes refazendo a mesma tarefa).
   - Se passou de **45 min**, **não reinicia sozinho** — apenas alerta o humano que pode estar travada.
5. **Execução com prova real:** realiza a tarefa dentro da pasta do projeto, roda testes/typecheck/build e só move para `## Concluídas` (`- [x]`) com a prova objetiva (ex.: `31 passed`, `build OK`).
6. **Modo contínuo (opcional):**
   - Se `PLANO.md` tiver `Modo contínuo: sim` (ou o usuário rodar `/orquestrar auto` / `/orquestrar auto N`), ao terminar 1 tarefa com sucesso, consulta o **portão no código** (`scripts/maestro.py gate`).
   - Se liberado (`streak < limite` e `consecutive_failures < 2`), puxa imediatamente a próxima `- [ ] [AUTO]` sem esperar o próximo cron.
   - Padrão seguro se `Modo contínuo` estiver ausente: **1 tarefa por rodada**.

### Ciclo B — Ponte assíncrona com agente de navegador (`pedido → retorno`)
Quando uma tarefa exige navegador real autenticado (ex.: testar um site publicado em produção ou revisar uma conta web):

1. O agente principal grava **`pedido-<ref>.json`** em uma pasta compartilhada:
   ```json
   {
     "versao": 1,
     "ref": "meu-projeto-qa-home",
     "projeto": "Meu Projeto",
     "pedido": "Abrir a home e o formulário principal, testar envio e capturar erros exatos.",
     "arquivo_retorno": "retorno-meu-projeto-qa-home.json",
     "criado_em": "2026-12-23T18:00:00-03:00"
   }
   ```
2. Marca a tarefa na `FILA.md` como:
   ```markdown
   - [~] `[NAVEGADOR]` [AGUARDANDO_AGENTE meu-projeto-qa-home] Validar fluxo no navegador
   ```
3. O agente de navegador roda no seu próprio ciclo periódico, cria uma trava `em-andamento-<ref>.json`, executa respeitando paradas humanas (login novo, OTP, pagamento, CAPTCHA) e grava **`retorno-<ref>.json`**:
   ```json
   {
     "ref": "meu-projeto-qa-home",
     "status": "concluido | erro | precisa_humano",
     "resposta": "<resultado objetivo ou erro literal>",
     "pendencia_humana": "<vazio ou o que precisa do humano>",
     "atualizado_em": "2026-12-23T18:15:00-03:00"
   }
   ```
4. Na rodada seguinte, o orquestrador lê o retorno, atualiza `ESTADO.md` e fecha (ou abre correção automática se `status == "erro"`).

### Ciclo C — Segunda opinião independente (`"Meu Desenvolvedor"`)
Antes de aprovar um plano importante ou mergear uma mudança crítica:
- Abra uma sessão **limpa** (sem o histórico de quem escreveu o plano) e peça para criticar:
  1. Que suposições silenciosas podem quebrar em produção?
  2. Quais ações são irreversíveis (**`L1`**) e exigem confirmação humana?
  3. Existe superengenharia que pode ser cortada?

---

## 3. Higiene contra Context Rot

Conversas e arquivos grandes demais degradam a atenção dos LLMs (*Lost in the Middle* / *Context Rot*):
- Quando `FILA.md` passar de **`20`** itens `[x]` ou `ESTADO.md` passar de **`15 KB`**, rode:
  ```bash
  python3 scripts/maestro.py compactar /caminho/do/projeto --manter 10
  ```
- As tarefas concluídas antigas são movidas (append-only) para **`FILA-HISTORICO.md`** — **zero perda de histórico**, leitura muito mais barata e precisa para os agentes.

---

## 4. Limites de segurança obrigatórios (Agent OS)

- **Nunca** gravar senhas, tokens, API keys ou OTPs nos arquivos `.md` ou JSON.
- **Nunca** executar automaticamente ações `[L1]` / `[HUMANO]` (deploy definitivo, DNS, billing, exclusão de banco, mensagens externas, `git push`).
- **Nunca** confiar apenas em texto de prompt para travas críticas — mantenha `gate`, whitelist de arquivos, trava de `45 min` e permissões `0o600` no código.
