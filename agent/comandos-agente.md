# Comandos do agente

Este arquivo concentra todos os comandos úteis do agente, quando usar cada um e quais parâmetros precisam ser informados.

## Pré-requisito

Se preferir usar uma interface interativa em terminal/CMD, abra:

```cmd
scripts\agente.cmd
```

Ela mostra as opcoes disponiveis e coleta os parametros obrigatorios de cada workflow.
Nos fluxos que exigem suite, a interface lista as suites existentes para voce escolher por indice, numero, alias ou nome.
Na interface, o assistente aparece como `IAI`.

Antes de usar workflows com IA, carregue a chave local:

```powershell
.\scripts\load-agent-env.ps1
```

Ou execute já carregando a chave no mesmo comando:

```powershell
.\scripts\load-agent-env.ps1 py scripts/agent/main.py build-index
```

Observação:
- Os comandos `build-index`, `sync-references`, `show-memory`, `record-feedback` e `rebuild-lessons` não dependem da API.
- Os comandos `create-case`, `video-to-tests`, `fix-failed-test` e `chat` dependem de `OPENAI_API_KEY`.

## Estrutura geral

Sintaxe base:

```powershell
py scripts/agent/main.py <comando> [argumentos]
```

Com chave carregada no mesmo comando:

```powershell
.\scripts\load-agent-env.ps1 py scripts/agent/main.py <comando> [argumentos]
```

## Comandos de manutenção estrutural

### `build-index`

Gera ou atualiza `agent/repo_index.json` com suites, casos, smokes e utilitários do projeto.

Comando:

```powershell
py scripts/agent/main.py build-index
```

O que você precisa passar:
- Nada além do comando.

Quando usar:
- Depois de criar, mover ou renomear suites e casos.
- Antes de workflows que dependem do índice, se quiser forçar atualização manual.

### `sync-references`

Reconstrói automaticamente:
- `flows/Smoke/*.yaml`
- `flows/Smoke/regressivo.yaml`
- `flows/config.yaml`
- `scripts/flows.txt`
- `scripts/comandos-testes.txt`
- mapeamento de suites no `scripts/run.sh`

Comando:

```powershell
py scripts/agent/main.py sync-references
```

O que você precisa passar:
- Nada além do comando.

Quando usar:
- Depois de criar suite nova.
- Depois de criar vários casos novos.
- Quando a estrutura do projeto mudar e você quiser sincronizar tudo.

## Comandos de criação

### `create-suite`

Cria uma nova suite numerada dentro de `flows/` e sincroniza as referências do projeto.

Preview:

```powershell
py scripts/agent/main.py create-suite --name "Minha Suite"
```

Aplicar de verdade:

```powershell
py scripts/agent/main.py create-suite --name "Minha Suite" --apply
```

Com número explícito:

```powershell
py scripts/agent/main.py create-suite --name "Minha Suite" --number 011 --apply
```

Com alias explícito:

```powershell
py scripts/agent/main.py create-suite --name "Minha Suite" --alias minha-suite --apply
```

O que você precisa passar:
- `--name`: obrigatório. Nome visível da suite.
- `--number`: opcional. Se omitido, o agente usa o próximo número disponível.
- `--alias`: opcional. Se omitido, o agente gera em kebab-case.
- `--apply`: opcional. Sem isso, o agente só faz preview.

Quando usar:
- Quando você quer abrir uma suite funcional nova no projeto.

### `create-case`

Gera um novo caso de teste para uma suite existente, seguindo o padrão do projeto.

Preview:

```powershell
.\scripts\load-agent-env.ps1 py scripts/agent/main.py create-case --suite consulta --title "Consulta-novo-cenario" --goal "Validar o comportamento desejado"
```

Aplicar de verdade:

```powershell
.\scripts\load-agent-env.ps1 py scripts/agent/main.py create-case --suite consulta --title "Consulta-novo-cenario" --goal "Validar o comportamento desejado" --apply
```

Com notas extras:

```powershell
.\scripts\load-agent-env.ps1 py scripts/agent/main.py create-case --suite credito --title "Credito-novo-cenario" --goal "Validar busca de cliente" --notes-file .\agent\input\credito-notas.md --apply
```

O que você precisa passar:
- `--suite`: obrigatório. Pode ser alias, nome ou número da suite.
  Exemplos válidos:
  - `consulta`
  - `Consulta`
  - `003`
- `--title`: obrigatório. Título desejado do caso.
- `--goal`: obrigatório. O objetivo funcional do teste.
- `--notes-file`: opcional. Arquivo com contexto extra.
- `--example-limit`: opcional. Quantidade de exemplos que o agente vai usar da suite atual.
- `--apply`: opcional. Sem isso, o agente gera só preview.

O que o agente devolve:
- `case_title`
- `summary`
- `target_file` ou `created_file`
- `validation_command`
- `yaml_content` quando for preview
- `action_id`

### `video-to-tests`

Transforma notas ou transcrição de um vídeo em vários casos de teste.

Preview:

```powershell
.\scripts\load-agent-env.ps1 py scripts/agent/main.py video-to-tests --suite credito --notes-file .\agent\input\video-notes.md
```

Aplicar de verdade:

```powershell
.\scripts\load-agent-env.ps1 py scripts/agent/main.py video-to-tests --suite credito --notes-file .\agent\input\video-notes.md --apply
```

O que você precisa passar:
- `--suite`: obrigatório. Suite onde os casos serão criados.
- `--notes-file`: obrigatório. Arquivo `.txt` ou `.md` com o que aconteceu no vídeo.
- `--example-limit`: opcional. Quantidade de exemplos da suite.
- `--apply`: opcional. Sem isso, fica em preview.

O que colocar no `notes-file`:
- Fluxo executado
- Telas acessadas
- Botões clicados
- Erros encontrados
- Variações de cenário
- Regras de negócio percebidas

Importante:
- O agente não interpreta o `.mkv` diretamente.
- Você precisa passar as notas ou a transcrição do vídeo.

## Comandos de manutenção de testes

### `chat`

Responde perguntas livres sobre o projeto usando contexto local do repositório, índice, documentação e histórico recente da sessão.

Uso simples:

```powershell
.\scripts\load-agent-env.ps1 py scripts/agent/main.py chat --question "Quais suites existem hoje no projeto?"
```

Modo amigável para terminal:

```powershell
.\scripts\load-agent-env.ps1 -Quiet py scripts/agent/main.py chat --question "Como rodo a suite vendas?" --plain
```

Com histórico de sessão:

```powershell
.\scripts\load-agent-env.ps1 -Quiet py scripts/agent/main.py chat --question "Quais suites existem?" --session-id chat_samuel --plain
.\scripts\load-agent-env.ps1 -Quiet py scripts/agent/main.py chat --question "E quantos casos tem em consulta?" --session-id chat_samuel --plain
```

Com contexto adicional:

```powershell
.\scripts\load-agent-env.ps1 -Quiet py scripts/agent/main.py chat --question "Resuma as regras do agente" --context-file .\agent\standards.md --plain
```

O que você precisa passar:
- `--question`: obrigatório. A pergunta sobre o projeto.
- `--session-id`: opcional. Mantém contexto entre perguntas.
- `--history-limit`: opcional. Quantas trocas anteriores reaproveitar.
- `--context-file`: opcional. Arquivo `.txt` ou `.md` com contexto complementar.
- `--plain`: opcional. Mostra a resposta formatada em texto.

Na interface CMD:

```cmd
scripts\agente.cmd
```

Depois escolha `10. Conversar com o projeto (chatbot)`.

No chat interativo:
- `Voce:` continua a conversa normalmente
- `/nova` inicia uma sessão limpa
- `/limpar` limpa a tela sem perder a sessão atual
- `/sair` volta ao menu principal

Ao fim de cada resposta, o `IAI` mostra:
- `Autoanalise`
- `Melhorias sugeridas`
- `Memoria registrada`

### `fix-failed-test`

Analisa uma falha e sugere a correção do caso alvo.

Preview com texto da falha:

```powershell
.\scripts\load-agent-env.ps1 py scripts/agent/main.py fix-failed-test --target "flows/003 - Consulta/01 - Consulta-vendas-lista-vazia.yaml" --failure-text "Assertion is false: \"button-x\" is visible"
```

Preview com arquivo de erro:

```powershell
.\scripts\load-agent-env.ps1 py scripts/agent/main.py fix-failed-test --target "flows/003 - Consulta/01 - Consulta-vendas-lista-vazia.yaml" --failure-file .\erro.txt
```

Aplicar de verdade:

```powershell
.\scripts\load-agent-env.ps1 py scripts/agent/main.py fix-failed-test --target "flows/003 - Consulta/01 - Consulta-vendas-lista-vazia.yaml" --failure-file .\erro.txt --apply
```

O que você precisa passar:
- `--target`: obrigatório. Arquivo YAML que será analisado.
- `--failure-text` ou `--failure-file`: obrigatório. Uma das duas opções.
- `--example-limit`: opcional. Quantos casos correlatos usar como referência.
- `--apply`: opcional. Sem isso, só faz preview.

O que o agente devolve:
- `analysis`
- `validation_command`
- `should_update_file`
- `updated_content` quando for preview
- `action_id`

## Comandos de memória e aprendizagem

### `show-memory`

Mostra o histórico recente do agente, feedbacks e trecho das lições sintetizadas.

Comando:

```powershell
py scripts/agent/main.py show-memory --limit 5
```

Filtrando por suite:

```powershell
py scripts/agent/main.py show-memory --suite consulta --limit 5
```

Filtrando por workflow:

```powershell
py scripts/agent/main.py show-memory --workflow create-case --limit 10
```

O que você precisa passar:
- `--limit`: opcional. Quantidade de itens.
- `--suite`: opcional. Filtra por suite.
- `--workflow`: opcional. Filtra por tipo de ação.

### `record-feedback`

Registra feedback humano sobre uma ação anterior do agente.

Comando:

```powershell
py scripts/agent/main.py record-feedback --action-id act_20260407_204346_e526018e --verdict accepted --notes "Bom uso de testID e bom comando de validação."
```

Usando arquivo:

```powershell
py scripts/agent/main.py record-feedback --action-id act_20260407_204346_e526018e --verdict improve --notes-file .\feedback.txt
```

O que você precisa passar:
- `--action-id`: obrigatório. O ID da ação que você está avaliando.
- `--verdict`: obrigatório. Valores aceitos:
  - `accepted`
  - `rejected`
  - `improve`
- `--notes` ou `--notes-file`: obrigatório. O que o agente deve repetir ou evitar.

Quando usar:
- Depois de revisar um caso gerado pelo agente.
- Depois de ajustar manualmente algo que o agente errou.
- Quando quiser reforçar um padrão do projeto.

### `rebuild-lessons`

Regenera `agent/memory/lessons.md` com base em `actions.jsonl` e `feedback.jsonl`.

Comando:

```powershell
py scripts/agent/main.py rebuild-lessons
```

O que você precisa passar:
- Nada além do comando.

Quando usar:
- Depois de muito feedback.
- Se quiser forçar uma síntese nova do histórico.

## O que você precisa passar para o agente trabalhar bem

### Para criar um caso novo

Passe sempre:
- A suite correta
- Um título curto e objetivo
- O objetivo funcional

Passe idealmente também:
- O fluxo esperado
- O `testID` dos componentes, se já souber
- Regras de negócio específicas
- Um exemplo semelhante da suite

Exemplo bom:

```powershell
.\scripts\load-agent-env.ps1 py scripts/agent/main.py create-case --suite consulta --title "Consulta-produtos-sem-resultado" --goal "Validar busca de produto sem retorno, mantendo o padrão de testID e navegação da suite"
```

### Para gerar casos a partir de vídeo

Passe:
- A suite correta
- Um arquivo de notas/transcrição

No arquivo de notas, descreva:
- Passo a passo do operador
- O que foi validado
- O que falhou
- Quais variações existem
- Quais IDs ou textos apareceram na interface

### Para corrigir uma falha

Passe:
- O arquivo exato que falhou
- A mensagem de erro real
- Se possível, o comando que falhou

Quanto melhor o contexto, melhor a correção.

## Fluxo recomendado de uso

1. Carregue a chave:

```powershell
.\scripts\load-agent-env.ps1
```

2. Gere ou atualize o índice:

```powershell
py scripts/agent/main.py build-index
```

3. Use o workflow desejado em preview.

4. Revise o resultado.

5. Rode de novo com `--apply` quando estiver bom.

6. Registre feedback com `record-feedback` para o agente melhorar nas próximas execuções.

## Arquivos envolvidos no aprendizado

- `agent/repo_index.json`
- `agent/standards.md`
- `agent/memory/actions.jsonl`
- `agent/memory/feedback.jsonl`
- `agent/memory/lessons.md`
