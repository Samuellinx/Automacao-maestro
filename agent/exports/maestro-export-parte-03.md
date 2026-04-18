# Exportacao Maestro - Parte 03

Suites 006 a 010, em ordem de pasta e arquivo.

## flows\006 - Suprimento\01 - Suprimento-completo.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../Uteis/Setup-inteligente.yaml

- tapOn: button-suprimento
- assertVisible: Valor a suprir
- tapOn: R$0,00
- inputText: 10,00
- tapOn: Observação
- inputText: Suprimento teste automacao com valor
- tapOn: Voltar
- tapOn: Confirmar
- assertVisible: Operação realizada com sucesso
```

## flows\006 - Suprimento\02 - Suprimento-sem-valor.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../Uteis/Setup-inteligente.yaml

- tapOn: button-suprimento
- assertVisible: Valor a suprir
- tapOn: R$0,00
- tapOn: Observação
- inputText: Suprimento teste automacao sem valor
- tapOn: Voltar
- tapOn: Confirmar
- tapOn: button-voltar-suprimento

- assertVisible: Iniciar Atendimento
```

## flows\007 - Configuracoes\01 - Reconfigurar.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../Uteis/Setup-inteligente.yaml

#Reconfiguração menu configurações
- tapOn: button-configuracoes
- assertVisible: Configurações
- tapOn: Reconfigurar
- assertVisible: ATENÇÃO
- tapOn: Não
- tapOn: Reconfigurar
- assertVisible: ATENÇÃO
- tapOn: "Sim "
- assertVisible: ATIVAR
```

## flows\008 - Menu-atendimento\01 - Loading-bicos-abastecimentos.yaml

`$lang
appId: com.smartposv2
---

- runFlow: ../_shared/actions/desabilita-agrupamento-cx.yaml
- runFlow: ../_shared/actions/desabilita-agrupamento-cx-senha.yaml

- runFlow: ../Uteis/Setup-inteligente.yaml

- assertVisible: button-iniciar-atendimento
- tapOn: button-iniciar-atendimento
#Navega pelo listar todos e bicos e atualiza a lista de abastecimentos
- assertVisible: Abastec...
- tapOn:
    id: button-abastecimentos
- tapOn:
    id: button-listar-todos-abastecimentos
- tapOn: button-fechar-abastecimentos
- tapOn:
    id: button-listar-todos-abastecimentos
- swipe:
    direction: DOWN
- tapOn: button-fechar-abastecimentos
- tapOn:
    id: bico-01
- swipe:
    direction: DOWN
- tapOn: button-fechar-abastecimentos
- tapOn:
    id: bico-02
- swipe:
    direction: DOWN
- tapOn: button-fechar-abastecimentos
#Volta do atendimentos para o menu inicial
- tapOn:
    id: backbutton-atendimento
```

## flows\008 - Menu-atendimento\02 - Login-caixa-agrupado.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../_shared/actions/desabilita-agrupamento-cx-senha.yaml
- runFlow: ../_shared/actions/habilita-agrupamento-cx.yaml

- runFlow: ../Uteis/Setup-inteligente.yaml
#Inicia atendimento. Abre e fecha modal de permissão. Inicia atendimento novamente.
- tapOn: button-iniciar-atendimento
- assertVisible: Vendedor
- tapOn: Usuário / Código
- tapOn: button-alfanumerico
- tapOn: button-alfanumerico
- tapOn: button-fechar-modal-permissao
- tapOn: button-iniciar-atendimento

#Adiciona o usuário do caixa agrupado e navega para o carrinho
- assertVisible: Vendedor
- tapOn: Usuário / Código
- inputText: ${USER_CAIXA_AGRUPADO}
- tapOn: Validar
- assertVisible:
    id: button-carrinho-atendimento
#Volta para a tela de início do atendimento
- tapOn:
    id: backbutton-atendimento
- assertVisible: button-iniciar-atendimento
```

## flows\008 - Menu-atendimento\03 - Login-caixa-agrupado-senha.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../_shared/actions/habilita-agrupamento-cx-senha.yaml

- runFlow: ../Uteis/Setup-inteligente.yaml
#Inicia atendimento. Abre e fecha modal de permissão. Inicia atendimento novamente.
- tapOn: button-iniciar-atendimento
- assertVisible: Vendedor
- tapOn: Usuário / Código
- tapOn: button-alfanumerico
- tapOn: button-alfanumerico
- tapOn: button-fechar-modal-permissao
- tapOn: button-iniciar-atendimento

#Adiciona o usuário do caixa agrupado e navega para o carrinho
- assertVisible: Vendedor
- tapOn: Usuário / Código
- inputText: ${USER_CAIXA_AGRUPADO}
- tapOn: Senha
- inputText: ${PASS_CAIXA_AGRUPADO}
- tapOn: Validar
- assertVisible:
    id: button-carrinho-atendimento
#Volta para a tela de início do atendimento
- tapOn:
    id: backbutton-atendimento
- assertVisible: button-iniciar-atendimento

```

## flows\009 - Carrinho\01 - Adiciona-produto.yaml

`$lang
appId: com.smartposv2
---

- runFlow: ../_shared/actions/desabilita-agrupamento-cx.yaml

- runFlow: ../Uteis/Setup-inteligente.yaml

#Inicia atendimento e adiciona produto no carrinho

- assertVisible: button-iniciar-atendimento
- tapOn: button-iniciar-atendimento

# Adiciona e remove produto do carrinho
- assertVisible: PRODUTOS
- tapOn:
    id: button-produtos
- tapOn:
    id: primeiro-produto
- tapOn:
    id: button-valor-produto
- tapOn: button-carrinho-atendimento
- waitForAnimationToEnd
- tapOn:
    id: button-remove-item-carrinho
- tapOn: Confirmar
- tapOn: button-carrinho
```

## flows\009 - Carrinho\02 - Adiciona-abastecimento.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../Uteis/Setup-inteligente.yaml

- assertVisible: button-iniciar-atendimento
- tapOn: button-iniciar-atendimento
#Adiciona combustível do carrinho
- assertVisible: Abastec...
- tapOn:
    id: button-abastecimentos
- tapOn:
    id: button-listar-todos-abastecimentos
- tapOn: button-fechar-abastecimentos
- tapOn:
    id: button-listar-todos-abastecimentos
- tapOn:
    id: abastecimentos01
- waitForAnimationToEnd

#Remove o abastecimento do carrinho
- tapOn:
    id: button-remove-item-carrinho
- tapOn: Confirmar
- tapOn: button-carrinho
```

## flows\009 - Carrinho\03 - Adiciona-comanda.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../Uteis/Setup-inteligente.yaml

- assertVisible: button-iniciar-atendimento
- tapOn: button-iniciar-atendimento
#Adiciona e remove comandas do carrinho
- assertVisible: Comandas
- tapOn:
    id: button-comandas
- tapOn:
    id: comanda01
- tapOn: button-carrinho-atendimento
- waitForAnimationToEnd
- tapOn:
    id: button-remove-item-carrinho
- tapOn: Confirmar
- tapOn: button-carrinho
```

## flows\009 - Carrinho\04 - Limpar-carrinho.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../Uteis/Setup-inteligente.yaml

#Inicia atendimento e adiciona produto no carrinho

- assertVisible: button-iniciar-atendimento
- tapOn: button-iniciar-atendimento

# Adiciona e remove produto do carrinho
- assertVisible: PRODUTOS
- tapOn:
    id: button-produtos
- tapOn:
    id: primeiro-produto
- tapOn:
    id: button-valor-produto
- tapOn: button-carrinho-atendimento
- waitForAnimationToEnd

- tapOn: button-limpar-carrinho
- tapOn: Confirmar
- waitForAnimationToEnd
- assertVisible: Lista Vazia!
- tapOn: backbutton-carrinho2
- tapOn:
    id: backbutton-atendimento
```

## flows\010 - Vendas\01 - Venda-produto-dinheiro.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../Uteis/Setup-inteligente.yaml

#Inicia atendimento e adiciona produto no carrinho

- tapOn: button-iniciar-atendimento
- assertVisible: Atendimento

# Adiciona produto no carrinho
- tapOn:
    id: button-produtos
- tapOn:
    id: primeiro-produto
- tapOn:
    id: button-valor-produto
- tapOn:
    id: button-carrinho-atendimento

#Navega do carrinho pro paymethods
- assertVisible: Carrinho
- tapOn: Prosseguir
- runFlow:
    when:
      visible: Deseja informar um voucher de desconto?
    commands:
      - tapOn: button-nao-voucher
#Volta do vendedor pro carrinho e de novo pro vendedor adicionando o primeiro
- runFlow:
    when:
      visible: Vendedor
    commands:
      - tapOn: backbutton-vendedor
#Paymethods > finalização de venda com dinheiro
- assertVisible: Valor total a pagar
- tapOn: DINHEIRO
- tapOn: Efetuar pagamento
- waitForAnimationToEnd
- runFlow:
    when:
      visible: Regra de Preço
    commands:
      - tapOn: Confirmar
- tapOn: Confirmar

#Paysucess
- assertVisible: Sucesso!
- tapOn: Novo Atendimento

#Voltar da tela de atendimento
- tapOn:
    id: backbutton-atendimento
```

## flows\010 - Vendas\02 - Venda-produto-cliente.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../Uteis/Setup-inteligente.yaml

#Inicia atendimento e adiciona produto no carrinho

- tapOn: button-iniciar-atendimento

- assertVisible: Atendimento

# Adiciona produto no carrinho
- assertVisible: PRODUTOS
- tapOn:
    id: button-produtos
- tapOn:
    id: primeiro-produto
- tapOn:
    id: button-valor-produto
- tapOn: button-carrinho-atendimento

#Navega do carrinho pro paymethods
- assertVisible: Carrinho
- tapOn: Prosseguir
- runFlow:
    when:
      visible: Deseja informar um voucher de desconto?
    commands:
      - tapOn: NÃO

#Paymethods > finalização de venda com dinheiro
- assertVisible: Valor total a pagar

# chamada do fluxo de adição de cliente dentro do fluxo de venda
- runFlow: ../Uteis/Adicao-cliente.yaml

- tapOn: DINHEIRO
- tapOn: Efetuar pagamento
- waitForAnimationToEnd
- runFlow:
    when:
      visible: Regra de Preço
    commands:
      - tapOn: Confirmar
- tapOn: Confirmar

#Paysucess
- assertVisible: Sucesso!
- tapOn: Novo Atendimento

#Voltar da tela de atendimento
- tapOn:
    id: backbutton-atendimento
```

## flows\010 - Vendas\03 - Venda-produto-notaPrazo.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../Uteis/Setup-inteligente.yaml

#Inicia atendimento e adiciona produto no carrinho
- tapOn: button-iniciar-atendimento
- assertVisible: Atendimento

# Adiciona produto no carrinho
- assertVisible: PRODUTOS
- tapOn:
    id: button-produtos
- tapOn:
    id: primeiro-produto
- tapOn:
    id: button-valor-produto
- tapOn: button-carrinho-atendimento

#Navega do carrinho pro paymethods
- assertVisible: Carrinho
- tapOn: Prosseguir
- runFlow:
    when:
      visible: Deseja informar um voucher de desconto?
    commands:
      - tapOn: N.*O

#Paymethods > finalizacao de venda com nota a prazo
- assertVisible: Valor total a pagar

#chamada do fluxo de adicao de cliente dentro do fluxo de venda
- runFlow: ../Uteis/Adicao-cliente.yaml

#fluxo de venda com nota a prazo
- tapOn: NOTA A PRAZO
- tapOn: Efetuar pagamento
#Rotina de regra de preço
- runFlow:
    when:
      visible: Regra de Preço
    commands:
      - tapOn: Confirmar
- tapOn: Confirmar

- assertVisible: Assinatura
- assertVisible:
    id: assinar-nota-prazo

# Swipes validados dentro da area de assinatura desta tela.
- swipe:
    start: 18%, 39%
    end: 82%, 39%
    duration: 120
- swipe:
    start: 30%, 45%
    end: 72%, 49%
    duration: 140
- swipe:
    start: 22%, 52%
    end: 80%, 46%
    duration: 120

- tapOn: Confirmar
- waitForAnimationToEnd

#Paysucess
- assertVisible: Sucesso!
- tapOn: Novo Atendimento

#Voltar da tela de atendimento
- tapOn:
    id: backbutton-atendimento
```

## flows\010 - Vendas\04 - Venda-abastecimento-dinheiro.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../Uteis/Setup-inteligente.yaml

#Inicia atendimento e adiciona produto no carrinho

- tapOn: button-iniciar-atendimento
- assertVisible: Atendimento

#Adicionacombustível do carrinho
- assertVisible: Abastec...
- tapOn:
    id: button-abastecimentos
- tapOn:
    id: button-listar-todos-abastecimentos
- tapOn: button-fechar-abastecimentos
- tapOn:
    id: button-listar-todos-abastecimentos
- tapOn:
    id: abastecimentos01
- waitForAnimationToEnd

#Navega do carrinho pro paymethods
- assertVisible: Carrinho
- tapOn: Prosseguir
- runFlow:
    when:
      visible: Deseja informar um voucher de desconto?
    commands:
      - tapOn: button-nao-voucher
#Volta do vendedor pro carrinho e de novo pro vendedor adicionando o primeiro
- runFlow:
    when:
      visible: Vendedor
    commands:
      - tapOn: backbutton-vendedor
- tapOn:
    id: button-carrinho-atendimento
- assertVisible: Carrinho
- tapOn: Prosseguir
- runFlow:
    when:
      visible: Deseja informar um voucher de desconto?
    commands:
      - tapOn: button-nao-voucher
- tapOn: operador-01

#Paymethods > finalização de venda com dinheiro
- assertVisible: Valor total a pagar
- tapOn: DINHEIRO
- tapOn: Efetuar pagamento
- waitForAnimationToEnd
#Rotina de regra de preço
- runFlow:
    when:
      visible: Regra de Preço
    commands:
      - tapOn: Confirmar
- tapOn: Confirmar

#Paysucess
- assertVisible: Sucesso!
- tapOn: Novo Atendimento

#Voltar da tela de atendimento
- tapOn:
    id: backbutton-atendimento
```

## flows\010 - Vendas\05 - Venda-abastecimento-notaPrazo.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../Uteis/Setup-inteligente.yaml

#Inicia atendimento e adiciona produto no carrinho
- tapOn: button-iniciar-atendimento
- assertVisible: Atendimento

#Adicionacombustível do carrinho
- assertVisible: Abastec...
- tapOn:
    id: button-abastecimentos
- tapOn:
    id: button-listar-todos-abastecimentos
- tapOn: button-fechar-abastecimentos
- tapOn:
    id: button-listar-todos-abastecimentos
- tapOn:
    id: abastecimentos01
- waitForAnimationToEnd

#Navega do carrinho pro paymethods
- assertVisible: Carrinho
- tapOn: Prosseguir
- runFlow:
    when:
      visible: Deseja informar um voucher de desconto?
    commands:
      - tapOn: button-nao-voucher
#Volta do vendedor pro carrinho e de novo pro vendedor adicionando o primeiro
- runFlow:
    when:
      visible: Vendedor
    commands:
      - tapOn: backbutton-vendedor
- tapOn:
    id: button-carrinho-atendimento
- assertVisible: Carrinho
- tapOn: Prosseguir
- runFlow:
    when:
      visible: Deseja informar um voucher de desconto?
    commands:
      - tapOn: button-nao-voucher
- tapOn: operador-01

#Paymethods > finalizacao de venda com nota a prazo
- assertVisible: Valor total a pagar

#chamada do fluxo de adicao de cliente dentro do fluxo de venda
- runFlow: ../Uteis/Adicao-cliente.yaml

#fluxo de venda com nota a prazo
- tapOn: NOTA A PRAZO
- tapOn: Efetuar pagamento
#Rotina de regra de preço
- runFlow:
    when:
      visible: Regra de Preço
    commands:
      - tapOn: Confirmar
- tapOn: Confirmar

- assertVisible: Assinatura
- assertVisible:
    id: assinar-nota-prazo

# Swipes validados dentro da area de assinatura desta tela.
- swipe:
    start: 18%, 39%
    end: 82%, 39%
    duration: 120
- swipe:
    start: 30%, 45%
    end: 72%, 49%
    duration: 140
- swipe:
    start: 22%, 52%
    end: 80%, 46%
    duration: 120

- tapOn: Confirmar
- waitForAnimationToEnd

#Paysucess
- assertVisible: Sucesso!
- tapOn: Novo Atendimento

#Voltar da tela de atendimento
- tapOn:
    id: backbutton-atendimento
```


