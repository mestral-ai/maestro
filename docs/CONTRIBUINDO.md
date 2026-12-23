# Contribuindo com o Maestro

Obrigado por ajudar a melhorar o método **Maestro**.

## Princípios

1. **Simplicidade radical:** prefira arquivos legíveis (`.md` / `.json`) e Python stdlib puro em vez de servidores pesados ou bancos obrigatórios.
2. **Segurança no código:** toda trava crítica (limite seguido, parada após falhas, whitelist de arquivos, não duplicar tarefas em andamento) deve ser validada em código e coberta por teste.
3. **Zero segredos:** nunca envie `.env`, tokens, caminhos pessoais ou dados privados em PRs ou issues.
4. **Prova real:** inclua o resultado dos testes ao propor mudanças em `scripts/maestro.py`.
