# Regras do agente para este projeto

## Objetivo

O agente existe para criar novos casos Maestro, criar novas suites e prestar manutencao nos testes existentes sem quebrar a estrutura do repositorio.

## Regras de estrutura

1. Suites funcionais vivem em `flows/NNN - Nome-da-suite`.
2. Casos vivem dentro da suite no formato `NN - Titulo-do-caso.yaml`.
3. Cada suite funcional precisa ter um smoke correspondente em `flows/Smoke/<alias>.yaml`.
4. O regressivo principal fica em `flows/Smoke/regressivo.yaml`.
5. As referencias auxiliares do projeto precisam permanecer coerentes:
   - `flows/config.yaml`
   - `scripts/run.sh`
   - `scripts/flows.txt`
   - `scripts/comandos-testes.txt`

## Regras de conteudo dos YAMLs

1. Todo caso novo deve comecar com:
   - `appId: com.smartposv2`
   - `---`
2. Sempre preferir `testID` para cliques e asserts quando existir um id estavel.
3. Evitar `tapOn` por texto visivel quando houver `id`.
4. Evitar `assertVisible` em texto generico quando houver `id` estavel para validar a tela.
5. Reusar `../Uteis/Setup-inteligente.yaml` quando o fluxo precisar garantir ambiente base.
6. Reusar `_shared/actions` e `Uteis` quando houver comportamento padrao ja implementado.
7. Manter comentarios curtos e objetivos, no mesmo estilo do repositorio.

## Regras de criacao de suites

1. Nao apagar suite vazia sem instrucao explicita.
2. Ao criar suite nova, criar a pasta da suite e o smoke correspondente.
3. Ao criar suite nova, atualizar as referencias do runner e do regressivo.
4. O alias da suite deve ser derivado do nome da pasta em formato kebab-case minusculo.

## Regras de manutencao

1. Priorizar a menor correcao segura.
2. Nao renumerar arquivos nem pastas sem necessidade.
3. Nao mudar o comportamento funcional esperado do teste sem evidencias no erro ou no pedido.
4. Quando corrigir um caso, validar o arquivo alvo e, se necessario, a suite inteira.

## Heuristicas de geracao

1. Para novos casos, usar como referencia os exemplos mais proximos da mesma suite.
2. Se a suite nao tiver casos suficientes, usar suites vizinhas com contexto semelhante.
3. Gerar nomes de arquivo curtos, objetivos e consistentes com o padrao existente.
4. Sempre sugerir um comando de validacao ao final.

## Aprendizagem continua

1. Toda acao relevante do agente deve gerar um `action_id`.
2. Toda acao deve ser registrada em `agent/memory/actions.jsonl`.
3. Feedback humano deve ser registrado em `agent/memory/feedback.jsonl`.
4. As licoes sintetizadas em `agent/memory/lessons.md` devem ser usadas como contexto em novas geracoes e correcoes.
5. Quando houver historico suficiente, priorizar aprendizados validados por feedback humano sobre heuristicas automaticas.
