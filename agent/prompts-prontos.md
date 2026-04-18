# Prompts prontos para usar com o agente

Este arquivo reúne pedidos prontos para você copiar, ajustar e usar com o agente do projeto.

## Como usar

1. Substitua os campos entre `<...>`.
2. Se o fluxo depender de IA, carregue a chave antes:

```powershell
.\scripts\load-agent-env.ps1
```

3. Use primeiro em preview.
4. Só depois rode com `--apply`.

## 1. Criar uma suite nova

### Prompt em linguagem natural

```text
Crie uma nova suite chamada "<NOME_DA_SUITE>" seguindo o padrão do projeto. Quero preview primeiro.
```

### Comando direto

```powershell
py scripts/agent/main.py create-suite --name "<NOME_DA_SUITE>"
```

### Aplicar de verdade

```powershell
py scripts/agent/main.py create-suite --name "<NOME_DA_SUITE>" --apply
```

## 2. Criar um caso novo em uma suite existente

### Prompt em linguagem natural

```text
Crie um novo caso na suite "<SUITE>" com o título "<TITULO_DO_CASO>".
Objetivo: <OBJETIVO_FUNCIONAL>.
Use o padrão do projeto, priorizando testID para cliques e asserts.
Quero preview primeiro.
```

### Comando direto

```powershell
.\scripts\load-agent-env.ps1 py scripts/agent/main.py create-case --suite "<SUITE>" --title "<TITULO_DO_CASO>" --goal "<OBJETIVO_FUNCIONAL>"
```

### Aplicar de verdade

```powershell
.\scripts\load-agent-env.ps1 py scripts/agent/main.py create-case --suite "<SUITE>" --title "<TITULO_DO_CASO>" --goal "<OBJETIVO_FUNCIONAL>" --apply
```

## 3. Criar caso novo com contexto extra

### Prompt em linguagem natural

```text
Crie um novo caso na suite "<SUITE>" com o título "<TITULO_DO_CASO>".
Objetivo: <OBJETIVO_FUNCIONAL>.
Considere também este contexto adicional:
<COLE_AQUI_AS_REGRAS_DE_NEGOCIO_OU_FLUXO_ESPERADO>
Quero preview primeiro.
```

### Comando com arquivo de notas

```powershell
.\scripts\load-agent-env.ps1 py scripts/agent/main.py create-case --suite "<SUITE>" --title "<TITULO_DO_CASO>" --goal "<OBJETIVO_FUNCIONAL>" --notes-file ".\agent\input\<ARQUIVO_DE_NOTAS>.md"
```

## 4. Criar vários casos a partir de vídeo

### Prompt em linguagem natural

```text
Analise as notas do vídeo e proponha os casos necessários para a suite "<SUITE>".
Quero que você siga o padrão do projeto, focando no uso de testID.
Quero preview primeiro.
```

### Comando direto

```powershell
.\scripts\load-agent-env.ps1 py scripts/agent/main.py video-to-tests --suite "<SUITE>" --notes-file ".\agent\input\<VIDEO_NOTES>.md"
```

### Aplicar de verdade

```powershell
.\scripts\load-agent-env.ps1 py scripts/agent/main.py video-to-tests --suite "<SUITE>" --notes-file ".\agent\input\<VIDEO_NOTES>.md" --apply
```

### Modelo de conteúdo para `notes-file`

```text
Fluxo validado:
- <PASSO_1>
- <PASSO_2>

Telas acessadas:
- <TELA_1>
- <TELA_2>

Botões e IDs percebidos:
- <ID_1>
- <ID_2>

Validações feitas:
- <VALIDACAO_1>
- <VALIDACAO_2>

Erros ou comportamentos especiais:
- <ERRO_OU_REGRA>
```

## 5. Corrigir um teste com falha

### Prompt em linguagem natural

```text
Analise a falha do arquivo "<ARQUIVO_ALVO>" e proponha a menor correção segura possível, mantendo o padrão do projeto.
Quero preview primeiro.
Falha:
<MENSAGEM_DE_ERRO>
```

### Comando com texto da falha

```powershell
.\scripts\load-agent-env.ps1 py scripts/agent/main.py fix-failed-test --target "<ARQUIVO_ALVO>" --failure-text "<MENSAGEM_DE_ERRO>"
```

### Comando com arquivo de falha

```powershell
.\scripts\load-agent-env.ps1 py scripts/agent/main.py fix-failed-test --target "<ARQUIVO_ALVO>" --failure-file ".\agent\input\<ERRO>.txt"
```

### Aplicar de verdade

```powershell
.\scripts\load-agent-env.ps1 py scripts/agent/main.py fix-failed-test --target "<ARQUIVO_ALVO>" --failure-file ".\agent\input\<ERRO>.txt" --apply
```

## 6. Pedir revisão de uma suite antes de aplicar

### Prompt em linguagem natural

```text
Revise a suite "<SUITE>" e me diga:
1. quais casos já cobrem bem o fluxo
2. quais cenários faltam
3. quais asserts estão fracos
4. onde ainda estamos usando texto visível em vez de testID
```

### Comando útil para consultar memória antes

```powershell
py scripts/agent/main.py show-memory --suite "<SUITE>" --limit 10
```

## 7. Conversar livremente com o projeto

### Prompt em linguagem natural

```text
Responda com base no projeto:
<SUA_PERGUNTA_SOBRE_SUITES_ARQUIVOS_COMANDOS_OU_ESTRUTURA>
```

### Comando direto

```powershell
.\scripts\load-agent-env.ps1 -Quiet py scripts/agent/main.py chat --question "<SUA_PERGUNTA>" --plain
```

### Com histórico de conversa

```powershell
.\scripts\load-agent-env.ps1 -Quiet py scripts/agent/main.py chat --question "<PERGUNTA_1>" --session-id chat_local --plain
.\scripts\load-agent-env.ps1 -Quiet py scripts/agent/main.py chat --question "<PERGUNTA_2>" --session-id chat_local --plain
```

### Exemplos úteis

```text
Quais suites existem hoje no projeto?
Qual comando eu uso para rodar a suite vendas?
Quantos casos existem na suite consulta?
Quais arquivos preciso atualizar quando crio uma nova suite?
Como o agente aprende com feedback no projeto?
```

### O que o IAI devolve ao final

- resposta principal
- referências
- sugestões de continuação
- autoanálise da resposta
- melhorias que ele mesmo sugere para próximas execuções
- memória curta registrada para reutilização futura

## 8. Reforçar aprendizado com feedback

### Prompt em linguagem natural

```text
Registre este feedback para a ação "<ACTION_ID>":
Veredito: <accepted|rejected|improve>
Feedback: <O_QUE_O_AGENTE_DEVE_REPETIR_OU_EVITAR>
```

### Comando direto

```powershell
py scripts/agent/main.py record-feedback --action-id "<ACTION_ID>" --verdict "<accepted|rejected|improve>" --notes "<O_QUE_O_AGENTE_DEVE_REPETIR_OU_EVITAR>"
```

## 9. Regenerar lições do agente

### Prompt em linguagem natural

```text
Regenere as lições do agente a partir do histórico atual.
```

### Comando direto

```powershell
py scripts/agent/main.py rebuild-lessons
```

## 10. Consultar memória recente

### Prompt em linguagem natural

```text
Mostre a memória recente do agente para a suite "<SUITE>".
```

### Comando direto

```powershell
py scripts/agent/main.py show-memory --suite "<SUITE>" --limit 10
```

## 11. Fluxo recomendado para qualquer tarefa nova

1. Gere ou atualize o índice:

```powershell
py scripts/agent/main.py build-index
```

2. Rode o workflow em preview.

3. Revise o resultado.

4. Rode com `--apply`.

5. Valide com o comando retornado em `validation_command`.

6. Registre feedback com `record-feedback`.
