# Exportacao Maestro - Parte 02

Suites 001 a 005, em ordem de pasta e arquivo.

## flows\001 - Ativacao\01 - Ativacao-invalida.yaml

`$lang
appId: com.smartposv2
---
- launchApp:
    clearState: true

- assertVisible: ATIVAR

- tapOn: ATIVAR

- assertVisible: "Informe o campo CNPJ."

- tapOn: OK
```

## flows\001 - Ativacao\02 - Ativacao-homologacao.yaml

`$lang
appId: com.smartposv2
---
- launchApp:
    clearState: true

- assertVisible: ATIVAR
- repeat:
    times: 10
    commands:
      - tapOn: logo-linx-smartpos

- assertVisible: Autorização
- tapOn: button-voltar-autorizacao-first-step

- repeat:
    times: 10
    commands:
      - tapOn: logo-linx-smartpos

- tapOn: Senha
- inputText: ${PASS_HOMOLOGACAO}

- assertVisible: Validar acesso
- tapOn: Validar acesso

- waitForAnimationToEnd

- assertVisible: ATIVAR

- tapOn: "EX: 11.111.111/1111-11"

- eraseText

- inputText: ${CNPJ_LOCAL}

- tapOn: ATIVAR

- assertVisible: HOMOLOGAÇÃO
- tapOn: HOMOLOGAÇÃO
```

## flows\001 - Ativacao\03 - Ativacao-Nuvem.yaml

`$lang
appId: com.smartposv2
---
- launchApp:
    clearState: true

- tapOn: "EX: 11.111.111/1111-11"

- eraseText

- inputText: ${CNPJ_NUVEM}

- tapOn: ATIVAR

- tapOn: 󰅡, NUVEM

- runFlow:
    when:
      visible: Ativando cliente...
    commands:
      - assertVisible: Ativação Concluída

- assertVisible: Login
```

## flows\001 - Ativacao\04 - Ativacao-local.yaml

`$lang
appId: com.smartposv2
---
- launchApp:
    clearState: true

- extendedWaitUntil:
    visible: "EX: 11.111.111/1111-11"
    timeout: 20000

- tapOn: "EX: 11.111.111/1111-11"
- inputText: ${CNPJ_LOCAL}
- tapOn: ATIVAR
- tapOn: "EX: 192.168.0.100"
- inputText: ${IP_LOCAL}
- tapOn: "EX: 9000"
- inputText: ${PORTA_LOCAL}
- tapOn: CONECTAR
```

## flows\001 - Ativacao\05 - Ativacao-login-desabilitado.yaml

`$lang
appId: com.smartposv2
---
- launchApp:
    clearState: true

- runFlow: "../_shared/actions/nao-solicita-login-smart.yaml"
- runFlow: ../001 - Ativacao/04 - Ativacao-local.yaml
- waitForAnimationToEnd
- assertVisible: Iniciar Atendimento
```

## flows\001 - Ativacao\06 - Ativacao-login-habilitado.yaml

`$lang
appId: com.smartposv2
---
- launchApp:
    clearState: true
    
- runFlow: "../_shared/actions/abertura-caixa.yaml"
- runFlow: "../_shared/actions/solicita-login-smart.yaml"
- runFlow: ../001 - Ativacao/04 - Ativacao-local.yaml
- waitForAnimationToEnd
- assertVisible: Login
```

## flows\002 - Login\01 - Login-local.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../001 - Ativacao/04 - Ativacao-local.yaml
# Login Local
- assertVisible: Usuário
- tapOn: Usuário
- inputText: ${USER_LOGIN_LOCAL}
- tapOn: Senha
- inputText: ${PASS_LOGIN_LOCAL}
- tapOn: Entrar
- waitForAnimationToEnd
- assertVisible: Iniciar Atendimento
```

## flows\002 - Login\02 - Opcao-nao-estou-conseguindo-acessar.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../001 - Ativacao/04 - Ativacao-local.yaml

- assertVisible: Não está conseguindo acessar?
- tapOn: Não está conseguindo acessar?

- runFlow: ../Uteis/Menu-ajuda.yaml
```

## flows\002 - Login\03 - Login-nuvem.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../001 - Ativacao/03 - Ativacao-nuvem.yaml

- tapOn: Usuário
- inputText: ${USER_LOGIN_NUVEM}

- tapOn: Senha
- inputText: ${PASS_LOGIN_NUVEM}

- tapOn: Entrar

- assertVisible: Iniciar Atendimento
```

## flows\002 - Login\04 - Login-com-usuario-invalido.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../001 - Ativacao/04 - Ativacao-local.yaml

- assertVisible: Usuário

- tapOn: Usuário
- inputText: ${USER_LOGIN_LOCAL_INVALIDO}

- tapOn: Senha
- inputText: ${PASS_LOGIN_LOCAL_INVALIDO}

- tapOn: Entrar

- assertVisible: Nome de usuário e/ou senha inválidos!

- tapOn: OK
```

## flows\002 - Login\05 - Login-com-id-de-usuario.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../001 - Ativacao/04 - Ativacao-local.yaml

- assertVisible: Usuário

- tapOn: Usuário
- inputText: ${ID_LOGIN_LOCAL}

- tapOn: Senha
- inputText: ${PASS_LOGIN_LOCAL}

- tapOn: Entrar

- waitForAnimationToEnd

- assertVisible: Iniciar Atendimento
```

## flows\002 - Login\06 - Realizar-logoff.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../002 - Login/01 - Login-local.yaml

- tapOn: button-logout
- assertVisible: Deseja realmente sair?
- tapOn: Sim
```

## flows\003 - Consulta\01 - Consulta-vendas-lista-vazia.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../_shared/actions/desabilita-agrupamento-cx-senha.yaml

- runFlow: ../Uteis/Setup-inteligente.yaml

- tapOn: button-consulta
- assertVisible: Consulta
- assertVisible: consulta-vendas
- assertVisible: Lista Vazia!
- assertVisible: atualiza-lista-consulta

- tapOn: backbutton-consulta
```

## flows\003 - Consulta\02 - Consulta-produtos-listagem.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../Uteis/Setup-inteligente.yaml

- tapOn: button-consulta
- assertVisible: Consulta
- tapOn: consulta-produtos
- assertVisible: consulta-produtos
- assertVisible: "Pesquisar Produtos..."
- extendedWaitUntil:
    visible: AGUA CRYSTAL COM GAS 500ML
    timeout: 5000
- assertVisible: AGUA CRYSTAL SEM GAS 15LT

- tapOn: backbutton-consulta
```

## flows\003 - Consulta\03 - Consulta-produtos-busca.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../Uteis/Setup-inteligente.yaml

- tapOn: button-consulta
- assertVisible: Consulta
- tapOn: consulta-produtos
- assertVisible: consulta-produtos
- tapOn: "Pesquisar Produtos..."
- inputText: agua
- waitForAnimationToEnd
- extendedWaitUntil:
    visible: AGUA CRYSTAL COM GAS 500ML
    timeout: 5000
- assertVisible: AGUA CRYSTAL SPARKLING LIMAO, 510ML

- tapOn: backbutton-consulta
```

## flows\003 - Consulta\04 - Consulta-vendas-atualizar-lista.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../Uteis/Setup-inteligente.yaml

- tapOn: button-consulta
- assertVisible: Consulta
- assertVisible: consulta-vendas
- tapOn: atualiza-lista-consulta
- extendedWaitUntil:
    visible: Lista Vazia!
    timeout: 5000
- assertVisible: atualiza-lista-consulta

- tapOn: backbutton-consulta
```

## flows\003 - Consulta\05 - Teste-agente.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../Uteis/Setup-inteligente.yaml

- tapOn: button-consulta
- assertVisible: Consulta
- tapOn: consulta-produtos
- assertVisible: consulta-produtos
- assertVisible: "Pesquisar Produtos..."
- inputText: agente
- waitForAnimationToEnd
- extendedWaitUntil:
    visible: AGUA CRYSTAL COM GAS 500ML
    timeout: 5000
- assertVisible: AGUA CRYSTAL SEM GAS 15LT

- tapOn: backbutton-consulta
```

## flows\004 - Credito\01 - Credito-acesso-tela.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../Uteis/Setup-inteligente.yaml

#Acessa tela de crédito, valida campos e navega de volta pro menu inicial
- tapOn: button-credito
- assertVisible: Consulta de Crédito
- assertVisible: input-dados-cliente
- assertVisible: button-buscar-dados-cliente
- assertVisible: backbutton-credito

- tapOn: backbutton-credito
```

## flows\004 - Credito\02 - Credito-busca-clientes-encontrados.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../Uteis/Setup-inteligente.yaml

#Navega pra tela de credito
- tapOn: button-credito
- tapOn: input-dados-cliente
#Pesquisa cliente
- eraseText
- inputText: SAMUEL
- tapOn:
    id: button-buscar-dados-cliente
- tapOn:
    id: button-buscar-dados-cliente
- extendedWaitUntil:
    visible: Resultado
    timeout: 10000
#Valida dados do cliente pesquisado
- assertVisible: Clientes encontrados
- assertVisible: cliente-credito-01
- assertVisible: button-fechar-clientes-encontrados

#Fecha tela da pesquisa do cliente e navega para menu inicial
- tapOn: button-fechar-clientes-encontrados
- tapOn: backbutton-credito
```

## flows\004 - Credito\03 - Credito-consulta-detalhes-cliente.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../Uteis/Setup-inteligente.yaml

#Navega pra tela de credito
- tapOn: button-credito
- tapOn: input-dados-cliente
#Pesquisa cliente
- eraseText
- inputText: SAMUEL
- tapOn:
    id: button-buscar-dados-cliente
- tapOn:
    id: button-buscar-dados-cliente
- extendedWaitUntil:
    visible: Resultado
    timeout: 10000
#Valida dados do cliente pesquisado
- assertVisible: Clientes encontrados
- assertVisible: cliente-credito-01
- assertVisible: button-fechar-clientes-encontrados
#Seleciona segundo cliente da lista
- tapOn: cliente-credito-02
#Valida dados do cliente selecionado
- assertVisible: Crédito Geral
- assertVisible: Disponível
- assertVisible: Limite
- assertVisible: button-motoristas
#Navega de volta para o menu inicial
- tapOn: backbutton-credito
```

## flows\004 - Credito\04 - Credito-motoristas-listagem.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../Uteis/Setup-inteligente.yaml

#Navega pra tela de credito
- tapOn: button-credito
- tapOn: input-dados-cliente
#Pesquisa cliente
- eraseText
- inputText: SAMUEL
- tapOn:
    id: button-buscar-dados-cliente
- tapOn:
    id: button-buscar-dados-cliente
- extendedWaitUntil:
    visible: Resultado
    timeout: 10000
#Valida dados do cliente pesquisado
- assertVisible: Clientes encontrados
- assertVisible: cliente-credito-01
- assertVisible: button-fechar-clientes-encontrados
#Seleciona segundo cliente da lista
- tapOn: cliente-credito-02
#Valida dados do cliente selecionado
- assertVisible: Crédito Geral
- assertVisible: Disponível
- assertVisible: Limite
- assertVisible: button-motoristas
#Seleciona o motorista do cliente pesquisado
- tapOn: button-motoristas
#Valida os dados do motorista selecionado
- assertVisible: Motoristas
- assertVisible: Selecione o motorista para visualizar os limites
- assertVisible: motorista-credito-01
#Navega de volta da tela de motorista para credito e de credito para o menu inicial
- tapOn: backbutton-motorista
- tapOn: backbutton-credito
```

## flows\004 - Credito\05 - Credito-limites-motorista.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../Uteis/Setup-inteligente.yaml

#Navega pra tela de credito
- tapOn: button-credito
- tapOn: input-dados-cliente
#Pesquisa cliente
- eraseText
- inputText: SAMUEL
- tapOn:
    id: button-buscar-dados-cliente
- tapOn:
    id: button-buscar-dados-cliente
- extendedWaitUntil:
    visible: Resultado
    timeout: 10000
#Valida dados do cliente pesquisado
- assertVisible: Clientes encontrados
- assertVisible: cliente-credito-01
- assertVisible: button-fechar-clientes-encontrados
#Seleciona segundo cliente da lista
- tapOn: cliente-credito-02
#Valida dados do cliente selecionado
- assertVisible: Crédito Geral
- assertVisible: Disponível
- assertVisible: Limite
- assertVisible: button-motoristas
#Seleciona o motorista do cliente pesquisado
- tapOn: button-motoristas
#Valida os dados do motorista selecionado
- assertVisible: Motoristas
- assertVisible: Selecione o motorista para visualizar os limites
- assertVisible: motorista-credito-01
#Seleciona o primeiro motorista da lista
- tapOn: motorista-credito-01
- assertVisible: Limites
#Fecha os limites do motorista e navega de volta para o menu inicial
- tapOn: button-fechar-limites-motorista
- tapOn: backbutton-motorista
- tapOn: backbutton-credito
```

## flows\005 - Sangria\01 - Sangria-completa.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../Uteis/Setup-inteligente.yaml

- tapOn: button-sangria
- assertVisible: Valor a retirar
- tapOn: R$0,00
- inputText: 10,00
- tapOn: Observação
- inputText: Sangria teste automacao com valor
- tapOn: Confirmar

- assertVisible: Operação realizada com sucesso
```

## flows\005 - Sangria\02 - Sangria-sem-valor.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../Uteis/Setup-inteligente.yaml

- tapOn: button-sangria
- assertVisible: Valor a retirar
- tapOn: R$0,00
- tapOn: Observação
- inputText: Sangria teste automacao sem valor
- tapOn: Confirmar

- assertVisible: O valor deve ser maior que zero.
- tapOn: button-voltar-sangria

- assertVisible: Iniciar Atendimento
```


