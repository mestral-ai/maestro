# Maestro — Torne-se o Maestro da Sua Orquestra de IAs

> *"Como é que dez vezes por dia eu leio que Steve Jobs é um gênio? O que você faz?"*
> — *"Eu toco a orquestra. E você é um bom músico. Você senta ali, é o melhor da sua fileira."*
>
> *(Cena dramatizada do filme **Steve Jobs** (2015), roteiro de Aaron Sorkin, inspirado na biografia de Walter Isaacson — atribuída corretamente como dramatização cinematográfica.)*

Você não precisa ser o melhor "músico" em cada tarefa isolada para construir coisas extraordinárias com Inteligência Artificial. **Você precisa ser o maestro.**

O **Maestro** é o primeiro projeto **código aberto da Mestral**: um método simples, auditável e sem servidor em nuvem para **planejar, decidir e orquestrar agentes de IA com automações reais** usando apenas **3 arquivos Markdown** na pasta do seu projeto.

---

## Por que este modelo existe?

A maioria das frustrações com IA acontece por três erros:

1. **Pular do desejo para a execução (*vibe prompting*):** você manda pedidos soltos um atrás do outro e acaba corrigindo a IA em círculos.
2. **Confiar só na memória do chat (*Context Rot*):** conversas longas ficam lentas, caras e fazem a IA esquecer decisões do começo.
3. **Misturar autonomia com risco:** deixar uma IA rodar sozinha algo irreversível (deploy, DNS, pagamento, exclusão de banco) sem trava humana.

O **Maestro** resolve os três com **3 arquivos em disco + travas determinísticas no código**.

---

## Os 3 arquivos da sua orquestra

Cada projeto guarda apenas **3 arquivos legíveis** na própria raiz:

| Arquivo | Papel | O que fica nele |
| --- | --- | --- |
| **`PLANO.md`** | **Contrato** | Objetivo, critério de pronto, **o que fica fora**, riscos, `Status: rascunho \| aprovado`, `Modo contínuo` e `Limite seguido`. |
| **`ESTADO.md`** | **Memória ativa** | Onde paramos, decisões vigentes, bloqueios que dependem de você e contador da rodada contínua. |
| **`FILA.md`** | **Partitura** | Lista curta de tarefas marcadas por quem executa: `[AUTO]`, `[REVISAO]`, `[NAVEGADOR]` ou `[HUMANO]` (com `[L1]` para ações irreversíveis). |

Quando a `FILA.md` acumula muitas tarefas concluídas (`> 20`), o compactador arquiva as antigas em **`FILA-HISTORICO.md`** — preservando **100% da história** sem poluir a memória ativa da IA.

---

## A doutrina: Planejar → Decidir → Orquestrar

```mermaid
flowchart LR
    M["Maestro (Você)\nL1 / L2"] -->|"/orquestrar plano"| P["PLANO.md\n(descobrir → desenhar → fatiar)"]
    P -->|"Revisão 'Meu Desenvolvedor'\n+ Aprovação humana"| OK["Status: aprovado"]
    OK --> F["FILA.md + ESTADO.md"]
    F --> C["Kernel determinístico\n(trava 45 min, limite, 2 falhas)"]
    C -->|"[AUTO] · L4"| A1["Agente Executor\n(código + testes reais)"]
    C -->|"[REVISAO] · L3"| A2["Segunda IA\n(revisão independente)"]
    C -->|"[NAVEGADOR] · L3"| A3["Agente de Navegador\n(JSON pedido → retorno)"]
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
- **Comandos unificados:**
  - `/orquestrar plano` — cria, revisa e aprova o `PLANO.md`
  - `/orquestrar inicio` — executa respeitando o `Modo contínuo` do projeto (`1` tarefa por padrão)
  - `/orquestrar auto` — encadeia até **`5`** tarefas `[AUTO]` seguidas
  - `/orquestrar auto N` — encadeia até **`N`** tarefas `[AUTO]` seguidas (`1` a `20`)
  - `/fila` — consulta, prioriza, ajusta e sincroniza retornos
- **Automação periódica (ex.: cron a cada 10 min):** varre seus projetos aprovados, checa retornos JSON, respeita a trava anti-reinício de `45 min` e executa sem repetir tarefas já iniciadas.
- **Ponte assíncrona entre agentes (zero acoplamento):** um agente escreve `pedido-<ref>.json` numa pasta compartilhada; o agente de navegador coleta, executa (respeitando paradas humanas) e grava `retorno-<ref>.json`.

---

## Como começar em 1 minuto

Requisitos: **Python 3.10+** (zero dependências externas, 100% stdlib).

```bash
# 1. Inicialize os 3 arquivos na pasta do seu projeto
python3 scripts/maestro.py init /caminho/do/seu-projeto

# 2. Veja o status da orquestra (plano, travas, riscos L1 e tamanho dos .md)
python3 scripts/maestro.py status /caminho/do/seu-projeto

# 3. Cheque o portão de segurança antes de encadear outra tarefa [AUTO]
python3 scripts/maestro.py gate /caminho/do/seu-projeto

# 4. Arquive tarefas concluídas antigas sem perder nenhuma linha
python3 scripts/maestro.py compactar /caminho/do/seu-projeto --manter 10
```

## Estrutura do repositório

```text
maestro/
├── README.md
├── LICENSE                  # MIT
├── SECURITY.md              # Nunca commitar segredos, tokens ou dados privados
├── docs/
│   ├── ORQUESTRACAO.md      # Arquitetura completa com automações e travas
│   └── CONTRIBUINDO.md      # Como propor melhorias simples e verificáveis
├── templates/
│   ├── PLANO.md             # Molde de contrato com Modo contínuo e Limite seguido
│   ├── ESTADO.md            # Molde de memória ativa e bloqueios
│   └── FILA.md              # Molde de fila com tags e risco [L1]
└── scripts/
    └── maestro.py           # CLI stdlib puro (init, status, gate, compactar)
```

## Segurança e privacidade

Este repositório contém **apenas o método público e código genérico**. Nunca coloque senhas, chaves de API, OTPs, dados de clientes ou documentos internos de empresa em arquivos versionados publicamente. Consulte [SECURITY.md](SECURITY.md).

## Licença

MIT — criado e aberto pela **Mestral**.
