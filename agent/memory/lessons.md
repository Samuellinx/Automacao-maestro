# Aprendizados do agente

## Resumo
- Acoes registradas: 42
- Feedbacks registrados: 2
- Workflows com mais sucesso:
  - chat: 23
  - build-index: 4
  - create-case: 3
  - show-memory: 2
  - record-feedback: 2
- Workflows com mais falhas:
  - create-case: 2
  - video-to-tests: 2

## Heuristicas automaticas
- Suites com mais historico util:
  - consulta: 3 acoes bem-sucedidas
- Comandos de validacao mais recorrentes:
  - ./scripts/run.sh teste "flows/003 - Consulta/05 - Teste-agente.yaml" (2)
  - maestro test "flows/003 - Consulta/NN - Teste-agente.yaml" (1)

## Autoaprendizado do chatbot
- Memorias sintetizadas pelo proprio IAI:
  - Para identificar lentidao em testes Maestro, o indice sozinho nao basta: confirme nos YAMLs da suite e nos smokes antes de concluir.
  - Para identificar lentidao em Maestro, o indice da repo nao basta; confirme o fluxo nos YAMLs da suite e nos smokes antes de concluir.
  - Sem acesso ao YAML real, o agente deve explicar a limitação e pedir `repo_index` + suite/smoke antes de concluir sobre comportamento ou lentidão.
  - Para inspeção real, peça ao Codex os YAMLs exatos + o regressivo/smokes; sem isso, qualquer conclusão sobre comportamento ou lentidão é inferência.
  - Para inspeção real, peça ao Codex os YAMLs exatos + regressivo/smokes e os arquivos de referência; sem isso, qualquer conclusão sobre comportamento é inferência.
  - Para perguntas sobre qual caso cobre um fluxo específico, usar primeiro o índice do repositório e confirmar pelo nome do arquivo YAML da suite.
  - Para perguntar qual caso tem mais linhas, o índice atual não basta; é preciso contar os YAMLs reais das suites.
  - Para saber qual caso tem mais linhas, o índice estrutural não basta; é preciso contar as linhas dos YAMLs reais antes de concluir.
  - Para inspecionar arquivos com precisão, o pedido deve trazer os caminhos exatos ou o objetivo da verificação.
  - Para identificar o caso com mais linhas, o índice estrutural não basta; é preciso contar as linhas dos YAMLs reais antes de concluir.
- Melhorias sugeridas pelo proprio IAI:
  - Manter um resumo de métricas estruturais atualizado em `agent/memory/lessons.md`.
  - Ao perguntar sobre maior quantidade de linhas, fornecer a listagem real dos YAMLs ou um `repo_index` com metadados de linha.
  - Se a intenção for comparar dentro de uma suite, informar o alias da suite para reduzir a busca.
  - Incluir se a comparação deve considerar smokes ou apenas casos funcionais.
  - Quando pedir inspeção, incluir a lista de caminhos.
  - Informar o objetivo da análise: estrutura, comportamento, validação ou correção.
  - Se houver contexto de suite, enviar o alias ou o caminho da pasta.
  - Disponibilizar um índice do repositório com contagem de linhas por caso.
  - Criar um comando auxiliar para listar os YAMLs mais longos.
  - Sempre informar o escopo exato quando o usuário pedir inspeção de todos os arquivos.

## Feedback explicito aceito
- Boa base inicial do indice do projeto.

## Feedback explicito para evitar
- No futuro, sintetizar tambem licoes por suite quando houver historico suficiente.

## Acoes recentes
- 2026-04-08T00:55:03.556070+00:00 | chat | status=success | suite=- | action_id=act_20260407_215458_4ec784c8
  - resumo: Forneci um prompt pronto para o Codex acessar e extrair o conteúdo relevante do projeto.
- 2026-04-10T17:18:42.278696+00:00 | chat | status=success | suite=- | action_id=act_20260410_141835_220310f1
  - resumo: Identifiquei o caso de teste de ativacao local na suite Ativacao.
- 2026-04-10T17:19:10.142494+00:00 | chat | status=success | suite=- | action_id=act_20260410_141905_7de6cea4
  - resumo: Falta contexto para identificar com certeza o caso com mais linhas de código.
- 2026-04-10T17:19:31.531356+00:00 | chat | status=success | suite=- | action_id=act_20260410_141925_760c4482
  - resumo: Indico a limitação: sem inspecionar os YAMLs reais, não é possível responder com certeza qual caso tem mais linhas.
- 2026-04-10T17:20:18.827456+00:00 | chat | status=success | suite=- | action_id=act_20260410_141953_f3cfa321
  - resumo: Não foi especificado quais arquivos inspecionar, então preciso do caminho exato ou do objetivo da inspeção.
- 2026-04-10T17:21:15.476141+00:00 | chat | status=success | suite=- | action_id=act_20260410_142052_a267c1a8
  - resumo: Não é possível afirmar qual caso tem mais linhas sem inspecionar os YAMLs reais de todos os casos.
- 2026-04-10T17:23:51.513663+00:00 | rebuild-lessons | status=applied | suite=- | action_id=act_20260410_142351_97a2bbb2
  - resumo: Licoes do agente regeneradas.
- 2026-04-10T19:41:45.604000+00:00 | sync-references | status=applied | suite=- | action_id=act_20260410_164145_a1edbaa4
  - resumo: Referencias do projeto resincronizadas.
- 2026-04-10T19:44:21.901141+00:00 | sync-references | status=applied | suite=- | action_id=act_20260410_164421_33f02b49
  - resumo: Referencias do projeto resincronizadas.
- 2026-04-10T21:01:27.027026+00:00 | build-index | status=applied | suite=- | action_id=act_20260410_180127_ffc4b597
  - resumo: Indice do repositorio atualizado.
