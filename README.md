# Configuracoes para rodar o projeto de automacao com Maestro

## Pre-requisitos

- Android Emulator ou dispositivo fisico (usado GPOS780 para criacao da estrutura)
- ADB configurado
- Maestro instalado

Instalacao:

```bash
curl -Ls "https://get.maestro.mobile.dev" | bash
```

Validacao:

```bash
maestro --version
```

## Estrutura de execucao

- Testes isolados por funcionalidade: `flows/001 - Ativacao`, `flows/002 - Login`, etc.
- Suites de smoke/regressao: `flows/Smoke/*.yaml`
- Regressivo completo: `flows/Smoke/regressivo.yaml`

## Como executar

### Via script (recomendado)

O script gera um cache de ambiente em `.runtime.env` (incluindo `IP_LOCAL`) e monta em memoria os argumentos `--env` usados pelo Maestro.
A cada execucao, o IP local e redetectado: quando mudar, o script atualiza `IP_LOCAL` no `default.env` e recria automaticamente o `.runtime.env`.
Na etapa de bootstrap (fora do modo `--fast`), o `run.sh` consulta a pasta publica no Google Drive, mantem localmente apenas a APK mais recente desse link e usa essa APK na instalacao.
Se o app ja estiver instalado no dispositivo, o `run.sh` compara a data de modificacao da APK instalada com a da APK mais recente do Drive. Quando as datas divergem, ele desinstala a app atual e instala novamente a APK mais recente do repositorio.

Executar um teste/arquivo especifico:

```bash
./scripts/run.sh teste "flows/001 - Ativacao/02 - Ativacao-homologacao.yaml"
```

Modo rapido (pula validacao/instalacao de APK no bootstrap):

```bash
./scripts/run.sh --fast teste "flows/001 - Ativacao/02 - Ativacao-homologacao.yaml"
```

Exibir testes em execucao (padrao em suite/regressivo):

```bash
./scripts/run.sh --show-tests suite vendas
```

Executar uma suite por dominio:

```bash
./scripts/run.sh suite ativacao
./scripts/run.sh suite login
./scripts/run.sh suite consulta
./scripts/run.sh suite credito
./scripts/run.sh suite sangria
./scripts/run.sh suite suprimento
./scripts/run.sh suite configuracoes
./scripts/run.sh suite menu-atendimento
./scripts/run.sh suite carrinho
./scripts/run.sh suite vendas
```

Executar regressivo completo:

```bash
./scripts/run.sh regressivo
```

Para manter o SQL bridge ativo entre execucoes (evita sobe/desce a cada teste):

```bash
KEEP_SQL_BRIDGE=1 ./scripts/run.sh --fast suite vendas
```

Compatibilidade com uso antigo (caminho direto) continua funcionando:

```bash
./scripts/run.sh "flows/001 - Ativacao"
```

### Via Maestro direto

Executar todos os testes isolados (sem suites/uteis):

```bash
maestro test flows
```

Executar regressivo:

```bash
maestro test flows/Smoke/regressivo.yaml
```

## Reset do aplicativo

Fluxo reutilizavel:

```text
flows/Uteis/Reset.yaml
```

Uso em outros fluxos:

```yaml
- runFlow: ../Uteis/Reset.yaml
```

## Relatorios de teste

JUnit:

```bash
maestro test flows/Smoke/regressivo.yaml --format junit --output relatorios/report.xml
```

HTML:

```bash
maestro test flows/Smoke/regressivo.yaml --format html --output relatorios/report.html
```

Via script (gera nome com timestamp por padrao):

```bash
./scripts/run.sh --report junit regressivo
./scripts/run.sh --report html regressivo
./scripts/run.sh --report allure regressivo
```

O HTML gerado pelo script usa o formato nativo do Maestro.

Atalho para HTML (sempre gera HTML):

```bash
./scripts/report-html.sh regressivo
./scripts/report-html.sh suite vendas
```

Atalho para PDF:

```bash
./scripts/report-pdf.sh regressivo
./scripts/report-pdf.sh suite vendas
./scripts/report-pdf.sh --out "relatorios/regressivo.pdf" regressivo
./scripts/ultra-fast-pdf.sh suite vendas
./scripts/ultra-fast-pdf.sh regressivo
```

Por padrao, o PDF e o HTML de apoio ficam salvos em `relatorios/` na raiz do projeto. O `report-pdf.sh` usa o `commands-*.json` gerado pelo Maestro para montar um HTML detalhado com etapas, status de sucesso/falha e mensagem resumida de erro antes de converter para PDF. Se esse artefato nao estiver disponivel, o script cai no HTML nativo do Maestro como fallback.

Customizando o caminho do relatorio:

```bash
./scripts/run.sh --report html --report-out relatorios/regressivo.html regressivo
```

Converter JUnit (XML) em HTML sem rerodar:

```bash
py scripts/tools/junit-to-html.py --input relatorios/report.xml --output relatorios/report.html
```

Allure (requer Allure Commandline instalado):

```bash
./scripts/run.sh --report allure regressivo
```

## Agente de IA

O projeto agora possui um MVP de agente local em `scripts/agent/` para indexar o repositorio, sincronizar referencias, criar suites, criar novos casos e sugerir manutencao.

Preparar o indice local:

```bash
py scripts/agent/main.py build-index
```

Carregar a chave local do agente:

```powershell
.\scripts\load-agent-env.ps1
.\scripts\load-agent-env.ps1 py scripts/agent/main.py build-index
```

Ressincronizar smoke, regressivo e arquivos auxiliares a partir do filesystem:

```bash
py scripts/agent/main.py sync-references
```

Criar uma suite nova:

```bash
py scripts/agent/main.py create-suite --name "Minha Suite" --apply
```

Criar um caso novo via LLM:

```bash
py scripts/agent/main.py create-case --suite consulta --title "Consulta-novo-cenario" --goal "Descreva o objetivo" --apply
```

Transformar notas/transcricao em varios casos:

```bash
py scripts/agent/main.py video-to-tests --suite credito --notes-file agent/input/video-notes.md --apply
```

Analisar uma falha de teste:

```bash
py scripts/agent/main.py fix-failed-test --target "flows/003 - Consulta/01 - Consulta-vendas-lista-vazia.yaml" --failure-file erro.txt
```

Registrar feedback humano para o agente:

```bash
py scripts/agent/main.py record-feedback --action-id act_20260407_123000_ab12cd34 --verdict accepted --notes "Boa estrutura e uso correto de testID."
```

Inspecionar a memoria e as licoes do agente:

```bash
py scripts/agent/main.py show-memory --suite consulta --limit 5
py scripts/agent/main.py rebuild-lessons
```

Observacoes:

- Os workflows com IA exigem `OPENAI_API_KEY`.
- A chave pode ficar em `.agent.local.env`, arquivo local ignorado pelo Git.
- As regras locais do agente ficam em `agent/standards.md`.
- O indice do projeto fica em `agent/repo_index.json`.
- A memoria operacional fica em `agent/memory/`.

## Azure DevOps

O repositorio ja pode ser conectado a um pipeline YAML usando o arquivo `azure-pipelines.yml` na raiz.

Premissas para este projeto:

- usar um agente self-hosted Windows
- manter Git Bash instalado
- manter Maestro CLI, Python e ADB instalados
- deixar um dispositivo Android ou emulador disponivel para a pipeline
- publicar as variaveis do `default.env` em um Variable Group do Azure DevOps

Passo a passo sugerido:

1. Criar um `Agent Pool` Windows no Azure DevOps, por exemplo `SmartPOS-Maestro-Windows`.
2. Registrar a maquina Windows nesse pool e instalar o agente como servico.
3. Criar um `Variable Group` chamado `maestro-ci`.
4. Copiar para esse grupo as variaveis usadas no projeto, incluindo credenciais, dados de login, banco e SQL bridge.
5. Fazer push do arquivo `azure-pipelines.yml`.
6. No Azure DevOps, criar uma pipeline baseada nesse YAML.
7. Ajustar a variavel `gitBashExe` no YAML caso o Git Bash esteja instalado em outro caminho.
8. Executar a pipeline manualmente para validar ambiente, smoke e publicacao de relatorios.

Comportamento atual do YAML:

- valida o ambiente local do agente
- valida `scripts/run.sh` e `scripts/agent/`
- roda smoke da suite `vendas`
- publica JUnit e a pasta `relatorios/`
- roda o regressivo completo somente em execucoes agendadas

Se quiser trocar a suite principal do smoke, altere a variavel `smokeSuite` dentro de `azure-pipelines.yml`.
