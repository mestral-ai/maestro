![Maestro — Torne-se o Maestro da Sua Orquestra de IAs](assets/maestro-banner.png)

# Maestro — Torne-se o Maestro da Sua Orquestra de IAs

> *"Como é que dez vezes por dia eu leio que Steve Jobs é um gênio? O que você faz?"*
> — *"Eu toco a orquestra. E você é um bom músico. Você senta ali, é o melhor da sua fileira."*
>
> *(Cena dramatizada do filme **Steve Jobs** (2015), roteiro de Aaron Sorkin, inspirado na biografia de Walter Isaacson — atribuída corretamente como dramatização cinematográfica.)*

Você não precisa ser o melhor "músico" em cada tarefa isolada para construir coisas extraordinárias com Inteligência Artificial. **Você precisa ser o maestro.**

O **Maestro** é o primeiro projeto **código aberto da Mestral**: um método simples, auditável e sem servidor em nuvem para **planejar, decidir e orquestrar agentes de IA com automações reais** usando apenas **arquivos Markdown legíveis** na pasta do seu projeto — funcionando com **Antigravity, Codex, Claude Code, Cursor, Gemini CLI ou qualquer outra IA**.

---

## Por que este modelo existe?

A maioria das frustrações com IA acontece por três erros:

1. **Pular do desejo para a execução (*vibe prompting*):** você manda pedidos soltos um atrás do outro e acaba corrigindo a IA em círculos.
2. **Confiar só na memória do chat (*Context Rot*):** conversas longas ficam lentas, caras e fazem a IA esquecer decisões do começo.
3. **Misturar autonomia com risco:** deixar uma IA rodar sozinha algo irreversível (deploy, DNS, pagamento, exclusão de banco) sem trava humana.

O **Maestro** resolve os três com **constituição + 3 arquivos em disco + travas determinísticas no código**.

---

## Os arquivos da sua orquestra

Cada projeto guarda apenas **arquivos legíveis** na própria raiz:

| Arquivo | Papel | O que fica nele |
| --- | --- | --- |
| **`AGENTS.md`** | **Constituição** | Regras lidas automaticamente por Codex, Claude Code (`CLAUDE.md` aponta para ele), Antigravity, Cursor e outros agentes. |
| **`PLANO.md`** | **Contrato** | Objetivo, critério de pronto, **o que fica fora**, revisão *"Meu Desenvolvedor"*, `Status: rascunho \| aprovado`, `Modo contínuo` e `Limite seguido`. |
| **`ESTADO.md`** | **Memória ativa** | Onde paramos, decisões vigentes, bloqueios que dependem de você e contador da rodada contínua. |
| **`FILA.md`** | **Partitura** | Lista curta de tarefas marcadas por quem executa: `[AUTO]`, `[REVISAO]`, `[NAVEGADOR]` ou `[HUMANO]` (com `[L1]` para ações irreversíveis). |
| **`FILA-HISTORICO.md`** | **Arquivo morto** | Criado ao compactar tarefas `[x]` antigas (`> 20`), preservando **100% da história** fora da janela ativa da IA. |

👉 **Veja um exemplo real preenchido:** [`examples/exemplo-completo/`](examples/exemplo-completo/) (*Site da Clínica Aurora* — com plano aprovado, bloqueio humano, QA de navegador encontrando erro real e tarefa de correção pronta).

---

## A doutrina: Planejar → Decidir → Orquestrar

```mermaid
flowchart LR
    M["Maestro (Você)\nL1 / L2"] -->|"/orquestrar plano"| P["PLANO.md\n(descobrir → desenhar → fatiar)"]
    P -->|"Revisão 'Meu Desenvolvedor'\n+ Aprovação humana"| OK["Status: aprovado"]
    OK --> F["FILA.md + ESTADO.md"]
    AG["AGENTS.md\n(Constituição)"] -.->|"lido por todos"| C
    F --> C["Kernel determinístico\n(trava 45 min, limite, 2 falhas)"]
    C -->|"[AUTO] · L4"| A1["Agente Executor\n(código + testes reais)"]
    C -->|"[REVISAO] · L3"| A2["Segunda IA\n(revisão independente)"]
    C -->|"[NAVEGADOR] · L3"| A3["Agente de Navegador\n(pedido → retorno JSON)"]
    C -->|"[HUMANO] · L1/L2"| M
    A1 -->|"prova real → [x]"| F
    A3 -->|"retorno-*.json"| F
    F -->|"compactar > 20 [x]"| H["FILA-HISTORICO.md"]
```

### 1. Planejar (nunca executar sem plano aprovado)
- Trava obrigatória: **nenhuma automação executa** enquanto `PLANO.md` não tiver `Status: aprovado`.
- Antes de aprovar planos maiores, rode a revisão adversarial **"Meu Desenvolvedor"**: abra um contexto limpo e peça para criticar suposições escondidas, riscos irreversíveis (`L1`) e superengenharia.

### 2. Decidir (Escada de Autonomia por ação)
A autonomia pertence a **cada ação**, não à IA inteira:

| Nível | Quem age | Exemplos | Trava |
| --- | --- | --- | --- |
| **`L1`** | **Você** (irreversível) | Deploy, DNS, pagamento, contrato, exclusão de banco, `git push` | Nunca automático. |
| **`L2`** | **Você / Revisão** | Aprovar plano, validar visual, publicar conteúdo | Confirmação humana. |
| **`L3`** | **Agente sob política** | QA no navegador, segunda opinião de código | Para em login, OTP, pagamento ou CAPTCHA. |
| **`L4`** | **Agente supervisionado** | Implementar código, rodar testes, atualizar docs | Trava de `45 min`, `Limite seguido`, parada após `2 falhas` e prova real. |

### 3. Orquestrar (automações seguras no código, não só no prompt)
Veja o guia completo em [docs/ORQUESTRACAO.md](docs/ORQUESTRACAO.md):
- **Automação periódica (ex.: cron a cada 10 min):** varre seus projetos aprovados, checa retornos JSON, respeita a trava anti-reinício de `45 min` e executa sem repetir tarefas já iniciadas.
- **Ponte assíncrona entre agentes (`pedido → retorno`):** veja exemplos reais em [`templates/pedido-exemplo.json`](templates/pedido-exemplo.json) e [`templates/retorno-exemplo.json`](templates/retorno-exemplo.json).
- **Compactação contra *Context Rot*:** quando `FILA.md` passa de `20` concluídas ou `ESTADO.md` passa de `15 KB`, arquive sem perder nenhuma linha.

---

## Passo 1 — Instalar o Maestro

Use Python 3.10 ou superior. O instalador roda localmente, sem privilégios de administrador ou dependências externas.

```bash
git clone https://github.com/mestral-ai/maestro.git
cd maestro
python3 instalar.py
```

Selecione uma ou mais IAs por nome ou número. Por exemplo, `1,2,3,4` escolhe GPT / Codex, Claude, Antigravity e Muse. Também há Gemini, Cursor, Copilot e Ollama. A seleção define a equipe em `AGENTS.md` nos novos projetos. O instalador não pede chaves, instala aplicativos de terceiros, conecta contas ou ativa automações.

No macOS e Linux, use o caminho abaixo ou apenas `maestro` se `~/.local/bin` estiver no PATH. No Windows, use `py instalar.py` e execute `py "$HOME/.local/bin/maestro.pyz" init .` na pasta do projeto pelo PowerShell.

```bash
cd /caminho/do/seu-projeto
~/.local/bin/maestro init .
~/.local/bin/maestro status .
~/.local/bin/maestro gate .
~/.local/bin/maestro compactar . --manter 10
```

O comando `init` preserva arquivos existentes. Revise o plano antes de aprová-lo. Para configurar outra equipe, rode o instalador de novo. Em projetos existentes, ajuste a equipe diretamente no AGENTS.md.

Para instalar sem perguntas, rode `python3 instalar.py --ias gpt,claude,antigravity,muse`. O argumento `--bin` seleciona outra pasta de instalação. A CLI original continua disponível em `python3 scripts/maestro.py init /caminho/do/projeto` a partir do repositório.

---

## Passo 2 — Como começar com sua IA favorita

### Com **Antigravity**
Ele lê `AGENTS.md` automaticamente. Se você usar o plugin de comandos `/`:
- **`/orquestrar plano`** — cria, faz revisão *"Meu Desenvolvedor"* e aprova o `PLANO.md`
- **`/orquestrar inicio`** — executa respeitando `Modo contínuo` (`1` tarefa por padrão)
- **`/orquestrar auto`** — encadeia até **`5`** tarefas `[AUTO]` seguidas
- **`/orquestrar auto N`** — encadeia até **`N`** tarefas `[AUTO]` seguidas (`1` a `20`)
- **`/fila`** — consulta, prioriza, ajusta e sincroniza retornos

Sem plugin? Basta colar o mesmo prompt universal abaixo.

### Com **Claude Code**
O `templates/CLAUDE.md` já aponta o Claude Code direto para `AGENTS.md`, `PLANO.md`, `ESTADO.md` e `FILA.md`. Abra o terminal na pasta do projeto e envie:

```text
Leia AGENTS.md, PLANO.md, ESTADO.md e FILA.md.
Se PLANO.md não estiver com "Status: aprovado", me faça até 5 perguntas objetivas,
revise riscos irreversíveis [L1] e aguarde minha aprovação antes de editar código.
Se já estiver aprovado, reserve o próximo item [AUTO] com [~] [EM_ANDAMENTO YYYY-MM-DD HH:MM],
execute, rode os testes reais, mova para [x] com a prova e atualize ESTADO.md.
```

### Com **Codex (OpenAI / ChatGPT)**
O Codex lê `AGENTS.md` na raiz do projeto automaticamente. Abra a sessão na pasta e envie:

```text
Siga as regras de AGENTS.md.
Para planejar: analise o repositório e atualize PLANO.md (Status: rascunho) com escopo,
não-objetivos e riscos [L1], depois pare para minha aprovação.
Para executar (somente com Status: aprovado): execute a próxima tarefa [AUTO] livre
da FILA.md, marque [~] [EM_ANDAMENTO YYYY-MM-DD HH:MM] antes, comprove com testes reais,
atualize ESTADO.md e pare antes de qualquer ação [HUMANO] / [L1].
```

*(Dica: mesmo em projetos liderados por outra IA, o Codex é excelente para itens **`[REVISAO]`** — abrir sessão limpa e fazer a revisão adversarial `"Meu Desenvolvedor"`.)*

### Com **Cursor, Windsurf, Gemini CLI ou qualquer outro agente**
Todos funcionam com o mesmo trio `PLANO.md` + `ESTADO.md` + `FILA.md` + `AGENTS.md`:

```text
Antes de fazer qualquer alteração, leia AGENTS.md, PLANO.md, ESTADO.md e FILA.md.
Respeite a trava de PLANO.md aprovado, a trava de 45 min para [~] [EM_ANDAMENTO ...],
comprove cada tarefa [AUTO] com testes/build reais e nunca execute itens [HUMANO]/[L1]
sem minha confirmação explícita.
```

---

## Estrutura do repositório

```text
maestro/
├── README.md
├── LICENSE                       # MIT
├── SECURITY.md                   # Nunca commitar segredos, tokens ou dados privados
├── assets/
│   └── maestro-banner.png        # Capa oficial do projeto
├── docs/
│   ├── ORQUESTRACAO.md           # Arquitetura completa com automações e travas
│   └── CONTRIBUINDO.md           # Como propor melhorias simples e verificáveis
├── templates/
│   ├── AGENTS.md                 # Constituição universal para qualquer IA
│   ├── CLAUDE.md                 # Atalho direto para Claude Code
│   ├── PLANO.md                  # Molde de contrato com Modo contínuo e Limite seguido
│   ├── ESTADO.md                 # Molde de memória ativa e bloqueios
│   ├── FILA.md                   # Molde de fila com tags e risco [L1]
│   ├── pedido-exemplo.json       # Exemplo de pedido para agente de navegador
│   └── retorno-exemplo.json      # Exemplo de retorno (status: concluido|erro|precisa_humano)
├── examples/
│   └── exemplo-completo/         # Projeto fictício preenchido (Clínica Aurora)
│       ├── PLANO.md
│       ├── ESTADO.md
│       └── FILA.md
└── scripts/
    └── maestro.py                # CLI stdlib puro (init, status, gate, compactar)
```

## Segurança e privacidade

Este repositório contém **apenas o método público e código genérico**. Nunca coloque senhas, chaves de API, OTPs, dados de clientes ou documentos internos de empresa em arquivos versionados publicamente. Consulte [SECURITY.md](SECURITY.md).

## Licença

MIT — criado e aberto pela **Mestral**.
