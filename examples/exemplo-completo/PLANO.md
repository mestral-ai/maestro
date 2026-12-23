# Site da Clínica Aurora — Plano (Exemplo Real)

- **Status:** aprovado
- **Aprovado em:** 2026-12-23 14:00
- **Modo contínuo:** sim
- **Limite seguido:** 3

## Objetivo e critério de pronto
Colocar no ar um site rápido de 3 páginas (Início, Serviços, Agendamento) que capta pedidos de consulta e envia para o banco sem erros.

**Pronto quando:** `npm test` e `npm run build` verdes, formulário testado no navegador real sem erro e publicação aprovada pelo responsável.

## Infraestrutura e acessos iniciais (sem senhas!)
- **Banco / Auth:** Postgres gerenciado (projeto novo dedicado)
- **Hospedagem:** deploy estático/SSR em nuvem (domínio final definido antes de `[L1]`)
- **E-mail inicial (admin):** `admin@clinica-exemplo.com` *(senha sempre fora de arquivos)*
- **Pedidos/ajustes pendentes:** nenhum

## Escopo
- **Entra agora:** página inicial, lista de serviços, formulário de agendamento com validação e confirmação.
- **Fica fora por enquanto:** pagamento online, prontuário eletrônico e app mobile nativo.

## Marcos
1. **Marco 1:** estrutura base + validação do formulário + testes unitários.
2. **Marco 2:** páginas responsivas + QA real no navegador (`[NAVEGADOR]`).
3. **Marco 3:** revisão final (`[REVISAO]`) + publicação (`[HUMANO]` `[L1]`).

## Revisão adversarial ("Meu Desenvolvedor")
- Campo opcional `email` vazio não pode enviar `null` se o schema espera `string`.
- Proteger formulário contra spam antes de abrir domínio público.
- Publicação DNS e variáveis de produção mantidas como `[HUMANO]` `[L1]`.

## Riscos e travas humanas
- Chaves de API, DNS, cobrança e publicação final permanecem `[HUMANO]` `[L1]`.
