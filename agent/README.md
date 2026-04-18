# Agente de IA do projeto

Esta pasta concentra a memoria local e os artefatos gerados pelo agente.

## Arquivos principais

- `standards.md`: regras do repositorio que o agente deve seguir.
- `repo_index.json`: indice gerado automaticamente com suites, casos, smokes e utilitarios.
- `evals/tasks.jsonl`: tarefas iniciais para avaliar o comportamento do agente.
- `memory/`: historico operacional do agente, feedback humano e licoes sintetizadas.
- `comandos-agente.md`: guia completo de comandos, parâmetros e exemplos de uso.
- `prompts-prontos.md`: prompts prontos para copiar, adaptar e usar no dia a dia.

## Fluxo recomendado

1. Gere ou atualize o indice:
   - `py scripts/agent/main.py build-index`
   - ou abra a interface interativa: `scripts\agente.cmd`
2. Quando a estrutura do projeto mudar, ressincronize referencias:
   - `py scripts/agent/main.py sync-references`
3. Para carregar a chave da API a partir de um arquivo local ignorado:
   - `.\scripts\load-agent-env.ps1`
   - ou em um comando unico: `.\scripts\load-agent-env.ps1 py scripts/agent/main.py build-index`
4. Para criar uma suite:
   - `py scripts/agent/main.py create-suite --name "Minha Suite" --apply`
5. Para criar um caso novo via LLM:
   - `py scripts/agent/main.py create-case --suite consulta --title "Consulta-novo-cenario" --goal "Descreva o objetivo" --apply`
6. Para transformar notas de video em casos:
   - `py scripts/agent/main.py video-to-tests --suite credito --notes-file agent/input/video-notes.md --apply`
7. Para diagnosticar uma falha:
   - `py scripts/agent/main.py fix-failed-test --target "flows/003 - Consulta/01 - Consulta-vendas-lista-vazia.yaml" --failure-file erro.txt`
8. Para conversar livremente com o projeto:
   - `.\scripts\load-agent-env.ps1 -Quiet py scripts/agent/main.py chat --question "Como rodo a suite vendas?" --plain`
   - ou pela interface: `scripts\agente.cmd` e depois opcao `10`
9. Para registrar feedback humano:
   - `py scripts/agent/main.py record-feedback --action-id act_20260407_123000_ab12cd34 --verdict accepted --notes "Boa estrutura e uso correto de testID."`
10. Para inspecionar a memoria atual:
   - `py scripts/agent/main.py show-memory --suite consulta --limit 5`
11. Para regenerar as licoes sintetizadas:
   - `py scripts/agent/main.py rebuild-lessons`

## Observacoes

- Os workflows com IA exigem `OPENAI_API_KEY`.
- A chave deve ficar em `.agent.local.env`, arquivo local ignorado pelo Git.
- A entrada interativa para uso em CMD fica em `scripts/agente.cmd`.
- Na interface interativa, o assistente aparece como `IAI`.
- A interface lista as suites existentes nos fluxos guiados e evita passar video bruto no workflow `video-to-tests`.
- O chatbot do projeto usa contexto local do repositorio e pode manter historico curto por `session-id`.
- No chat do `IAI`, voce pode usar `/nova`, `/limpar` e `/sair`.
- Ao final de cada resposta, o `IAI` faz autoanalise, sugere melhorias e registra uma memoria curta para perguntas futuras.
- `video-to-tests` trabalha com notas ou transcricao do video, nao com o arquivo `.mkv` bruto.
- `sync-references` reconstroi os arquivos auxiliares a partir do filesystem atual.
- Toda acao do agente gera um `action_id` e entra em `agent/memory/actions.jsonl`.
- O agente usa `agent/memory/lessons.md` e experiencias relevantes para melhorar prompts futuros.
