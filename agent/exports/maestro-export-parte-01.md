# Exportacao Maestro - Parte 01

Arquivos estruturais e Smoke, em ordem.

## agent/repo_index.json

`$lang
{
  "generated_at": "2026-04-07T23:58:02.616598+00:00",
  "project_root": "C:\\codigos_fontes\\automacao-maestro",
  "suite_count": 10,
  "case_count": 39,
  "suites": [
    {
      "number": 1,
      "name": "Ativacao",
      "alias": "ativacao",
      "folder": "001 - Ativacao",
      "path": "flows/001 - Ativacao",
      "smoke_file": "flows/Smoke/ativacao.yaml",
      "smoke_exists": true,
      "smoke_entries": [
        "../001 - Ativacao/01 - Ativacao-invalida.yaml",
        "../001 - Ativacao/02 - Ativacao-homologacao.yaml",
        "../001 - Ativacao/03 - Ativacao-Nuvem.yaml",
        "../001 - Ativacao/04 - Ativacao-local.yaml",
        "../001 - Ativacao/05 - Ativacao-login-desabilitado.yaml",
        "../001 - Ativacao/06 - Ativacao-login-habilitado.yaml"
      ],
      "cases": [
        {
          "number": 1,
          "title": "Ativacao-invalida",
          "filename": "01 - Ativacao-invalida.yaml",
          "path": "flows/001 - Ativacao/01 - Ativacao-invalida.yaml"
        },
        {
          "number": 2,
          "title": "Ativacao-homologacao",
          "filename": "02 - Ativacao-homologacao.yaml",
          "path": "flows/001 - Ativacao/02 - Ativacao-homologacao.yaml"
        },
        {
          "number": 3,
          "title": "Ativacao-Nuvem",
          "filename": "03 - Ativacao-Nuvem.yaml",
          "path": "flows/001 - Ativacao/03 - Ativacao-Nuvem.yaml"
        },
        {
          "number": 4,
          "title": "Ativacao-local",
          "filename": "04 - Ativacao-local.yaml",
          "path": "flows/001 - Ativacao/04 - Ativacao-local.yaml"
        },
        {
          "number": 5,
          "title": "Ativacao-login-desabilitado",
          "filename": "05 - Ativacao-login-desabilitado.yaml",
          "path": "flows/001 - Ativacao/05 - Ativacao-login-desabilitado.yaml"
        },
        {
          "number": 6,
          "title": "Ativacao-login-habilitado",
          "filename": "06 - Ativacao-login-habilitado.yaml",
          "path": "flows/001 - Ativacao/06 - Ativacao-login-habilitado.yaml"
        }
      ]
    },
    {
      "number": 2,
      "name": "Login",
      "alias": "login",
      "folder": "002 - Login",
      "path": "flows/002 - Login",
      "smoke_file": "flows/Smoke/login.yaml",
      "smoke_exists": true,
      "smoke_entries": [
        "../002 - Login/01 - Login-local.yaml",
        "../002 - Login/02 - Opcao-nao-estou-conseguindo-acessar.yaml",
        "../002 - Login/03 - Login-nuvem.yaml",
        "../002 - Login/04 - Login-com-usuario-invalido.yaml",
        "../002 - Login/05 - Login-com-id-de-usuario.yaml",
        "../002 - Login/06 - Realizar-logoff.yaml"
      ],
      "cases": [
        {
          "number": 1,
          "title": "Login-local",
          "filename": "01 - Login-local.yaml",
          "path": "flows/002 - Login/01 - Login-local.yaml"
        },
        {
          "number": 2,
          "title": "Opcao-nao-estou-conseguindo-acessar",
          "filename": "02 - Opcao-nao-estou-conseguindo-acessar.yaml",
          "path": "flows/002 - Login/02 - Opcao-nao-estou-conseguindo-acessar.yaml"
        },
        {
          "number": 3,
          "title": "Login-nuvem",
          "filename": "03 - Login-nuvem.yaml",
          "path": "flows/002 - Login/03 - Login-nuvem.yaml"
        },
        {
          "number": 4,
          "title": "Login-com-usuario-invalido",
          "filename": "04 - Login-com-usuario-invalido.yaml",
          "path": "flows/002 - Login/04 - Login-com-usuario-invalido.yaml"
        },
        {
          "number": 5,
          "title": "Login-com-id-de-usuario",
          "filename": "05 - Login-com-id-de-usuario.yaml",
          "path": "flows/002 - Login/05 - Login-com-id-de-usuario.yaml"
        },
        {
          "number": 6,
          "title": "Realizar-logoff",
          "filename": "06 - Realizar-logoff.yaml",
          "path": "flows/002 - Login/06 - Realizar-logoff.yaml"
        }
      ]
    },
    {
      "number": 3,
      "name": "Consulta",
      "alias": "consulta",
      "folder": "003 - Consulta",
      "path": "flows/003 - Consulta",
      "smoke_file": "flows/Smoke/consulta.yaml",
      "smoke_exists": true,
      "smoke_entries": [
        "../003 - Consulta/01 - Consulta-vendas-lista-vazia.yaml",
        "../003 - Consulta/02 - Consulta-produtos-listagem.yaml",
        "../003 - Consulta/03 - Consulta-produtos-busca.yaml",
        "../003 - Consulta/04 - Consulta-vendas-atualizar-lista.yaml",
        "../003 - Consulta/05 - Teste-agente.yaml"
      ],
      "cases": [
        {
          "number": 1,
          "title": "Consulta-vendas-lista-vazia",
          "filename": "01 - Consulta-vendas-lista-vazia.yaml",
          "path": "flows/003 - Consulta/01 - Consulta-vendas-lista-vazia.yaml"
        },
        {
          "number": 2,
          "title": "Consulta-produtos-listagem",
          "filename": "02 - Consulta-produtos-listagem.yaml",
          "path": "flows/003 - Consulta/02 - Consulta-produtos-listagem.yaml"
        },
        {
          "number": 3,
          "title": "Consulta-produtos-busca",
          "filename": "03 - Consulta-produtos-busca.yaml",
          "path": "flows/003 - Consulta/03 - Consulta-produtos-busca.yaml"
        },
        {
          "number": 4,
          "title": "Consulta-vendas-atualizar-lista",
          "filename": "04 - Consulta-vendas-atualizar-lista.yaml",
          "path": "flows/003 - Consulta/04 - Consulta-vendas-atualizar-lista.yaml"
        },
        {
          "number": 5,
          "title": "Teste-agente",
          "filename": "05 - Teste-agente.yaml",
          "path": "flows/003 - Consulta/05 - Teste-agente.yaml"
        }
      ]
    },
    {
      "number": 4,
      "name": "Credito",
      "alias": "credito",
      "folder": "004 - Credito",
      "path": "flows/004 - Credito",
      "smoke_file": "flows/Smoke/credito.yaml",
      "smoke_exists": true,
      "smoke_entries": [
        "../004 - Credito/01 - Credito-acesso-tela.yaml",
        "../004 - Credito/02 - Credito-busca-clientes-encontrados.yaml",
        "../004 - Credito/03 - Credito-consulta-detalhes-cliente.yaml",
        "../004 - Credito/04 - Credito-motoristas-listagem.yaml",
        "../004 - Credito/05 - Credito-limites-motorista.yaml"
      ],
      "cases": [
        {
          "number": 1,
          "title": "Credito-acesso-tela",
          "filename": "01 - Credito-acesso-tela.yaml",
          "path": "flows/004 - Credito/01 - Credito-acesso-tela.yaml"
        },
        {
          "number": 2,
          "title": "Credito-busca-clientes-encontrados",
          "filename": "02 - Credito-busca-clientes-encontrados.yaml",
          "path": "flows/004 - Credito/02 - Credito-busca-clientes-encontrados.yaml"
        },
        {
          "number": 3,
          "title": "Credito-consulta-detalhes-cliente",
          "filename": "03 - Credito-consulta-detalhes-cliente.yaml",
          "path": "flows/004 - Credito/03 - Credito-consulta-detalhes-cliente.yaml"
        },
        {
          "number": 4,
          "title": "Credito-motoristas-listagem",
          "filename": "04 - Credito-motoristas-listagem.yaml",
          "path": "flows/004 - Credito/04 - Credito-motoristas-listagem.yaml"
        },
        {
          "number": 5,
          "title": "Credito-limites-motorista",
          "filename": "05 - Credito-limites-motorista.yaml",
          "path": "flows/004 - Credito/05 - Credito-limites-motorista.yaml"
        }
      ]
    },
    {
      "number": 5,
      "name": "Sangria",
      "alias": "sangria",
      "folder": "005 - Sangria",
      "path": "flows/005 - Sangria",
      "smoke_file": "flows/Smoke/sangria.yaml",
      "smoke_exists": true,
      "smoke_entries": [
        "../005 - Sangria/01 - Sangria-completa.yaml",
        "../005 - Sangria/02 - Sangria-sem-valor.yaml"
      ],
      "cases": [
        {
          "number": 1,
          "title": "Sangria-completa",
          "filename": "01 - Sangria-completa.yaml",
          "path": "flows/005 - Sangria/01 - Sangria-completa.yaml"
        },
        {
          "number": 2,
          "title": "Sangria-sem-valor",
          "filename": "02 - Sangria-sem-valor.yaml",
          "path": "flows/005 - Sangria/02 - Sangria-sem-valor.yaml"
        }
      ]
    },
    {
      "number": 6,
      "name": "Suprimento",
      "alias": "suprimento",
      "folder": "006 - Suprimento",
      "path": "flows/006 - Suprimento",
      "smoke_file": "flows/Smoke/suprimento.yaml",
      "smoke_exists": true,
      "smoke_entries": [
        "../006 - Suprimento/01 - Suprimento-completo.yaml",
        "../006 - Suprimento/02 - Suprimento-sem-valor.yaml"
      ],
      "cases": [
        {
          "number": 1,
          "title": "Suprimento-completo",
          "filename": "01 - Suprimento-completo.yaml",
          "path": "flows/006 - Suprimento/01 - Suprimento-completo.yaml"
        },
        {
          "number": 2,
          "title": "Suprimento-sem-valor",
          "filename": "02 - Suprimento-sem-valor.yaml",
          "path": "flows/006 - Suprimento/02 - Suprimento-sem-valor.yaml"
        }
      ]
    },
    {
      "number": 7,
      "name": "Configuracoes",
      "alias": "configuracoes",
      "folder": "007 - Configuracoes",
      "path": "flows/007 - Configuracoes",
      "smoke_file": "flows/Smoke/configuracoes.yaml",
      "smoke_exists": true,
      "smoke_entries": [
        "../007 - Configuracoes/01 - Reconfigurar.yaml"
      ],
      "cases": [
        {
          "number": 1,
          "title": "Reconfigurar",
          "filename": "01 - Reconfigurar.yaml",
          "path": "flows/007 - Configuracoes/01 - Reconfigurar.yaml"
        }
      ]
    },
    {
      "number": 8,
      "name": "Menu-atendimento",
      "alias": "menu-atendimento",
      "folder": "008 - Menu-atendimento",
      "path": "flows/008 - Menu-atendimento",
      "smoke_file": "flows/Smoke/menu-atendimento.yaml",
      "smoke_exists": true,
      "smoke_entries": [
        "../008 - Menu-atendimento/01 - Loading-bicos-abastecimentos.yaml",
        "../008 - Menu-atendimento/02 - Login-caixa-agrupado.yaml",
        "../008 - Menu-atendimento/03 - Login-caixa-agrupado-senha.yaml"
      ],
      "cases": [
        {
          "number": 1,
          "title": "Loading-bicos-abastecimentos",
          "filename": "01 - Loading-bicos-abastecimentos.yaml",
          "path": "flows/008 - Menu-atendimento/01 - Loading-bicos-abastecimentos.yaml"
        },
        {
          "number": 2,
          "title": "Login-caixa-agrupado",
          "filename": "02 - Login-caixa-agrupado.yaml",
          "path": "flows/008 - Menu-atendimento/02 - Login-caixa-agrupado.yaml"
        },
        {
          "number": 3,
          "title": "Login-caixa-agrupado-senha",
          "filename": "03 - Login-caixa-agrupado-senha.yaml",
          "path": "flows/008 - Menu-atendimento/03 - Login-caixa-agrupado-senha.yaml"
        }
      ]
    },
    {
      "number": 9,
      "name": "Carrinho",
      "alias": "carrinho",
      "folder": "009 - Carrinho",
      "path": "flows/009 - Carrinho",
      "smoke_file": "flows/Smoke/carrinho.yaml",
      "smoke_exists": true,
      "smoke_entries": [
        "../009 - Carrinho/01 - Adiciona-produto.yaml",
        "../009 - Carrinho/02 - Adiciona-abastecimento.yaml",
        "../009 - Carrinho/03 - Adiciona-comanda.yaml",
        "../009 - Carrinho/04 - Limpar-carrinho.yaml"
      ],
      "cases": [
        {
          "number": 1,
          "title": "Adiciona-produto",
          "filename": "01 - Adiciona-produto.yaml",
          "path": "flows/009 - Carrinho/01 - Adiciona-produto.yaml"
        },
        {
          "number": 2,
          "title": "Adiciona-abastecimento",
          "filename": "02 - Adiciona-abastecimento.yaml",
          "path": "flows/009 - Carrinho/02 - Adiciona-abastecimento.yaml"
        },
        {
          "number": 3,
          "title": "Adiciona-comanda",
          "filename": "03 - Adiciona-comanda.yaml",
          "path": "flows/009 - Carrinho/03 - Adiciona-comanda.yaml"
        },
        {
          "number": 4,
          "title": "Limpar-carrinho",
          "filename": "04 - Limpar-carrinho.yaml",
          "path": "flows/009 - Carrinho/04 - Limpar-carrinho.yaml"
        }
      ]
    },
    {
      "number": 10,
      "name": "Vendas",
      "alias": "vendas",
      "folder": "010 - Vendas",
      "path": "flows/010 - Vendas",
      "smoke_file": "flows/Smoke/vendas.yaml",
      "smoke_exists": true,
      "smoke_entries": [
        "../010 - Vendas/01 - Venda-produto-dinheiro.yaml",
        "../010 - Vendas/02 - Venda-produto-cliente.yaml",
        "../010 - Vendas/03 - Venda-produto-notaPrazo.yaml",
        "../010 - Vendas/04 - Venda-abastecimento-dinheiro.yaml",
        "../010 - Vendas/05 - Venda-abastecimento-notaPrazo.yaml"
      ],
      "cases": [
        {
          "number": 1,
          "title": "Venda-produto-dinheiro",
          "filename": "01 - Venda-produto-dinheiro.yaml",
          "path": "flows/010 - Vendas/01 - Venda-produto-dinheiro.yaml"
        },
        {
          "number": 2,
          "title": "Venda-produto-cliente",
          "filename": "02 - Venda-produto-cliente.yaml",
          "path": "flows/010 - Vendas/02 - Venda-produto-cliente.yaml"
        },
        {
          "number": 3,
          "title": "Venda-produto-notaPrazo",
          "filename": "03 - Venda-produto-notaPrazo.yaml",
          "path": "flows/010 - Vendas/03 - Venda-produto-notaPrazo.yaml"
        },
        {
          "number": 4,
          "title": "Venda-abastecimento-dinheiro",
          "filename": "04 - Venda-abastecimento-dinheiro.yaml",
          "path": "flows/010 - Vendas/04 - Venda-abastecimento-dinheiro.yaml"
        },
        {
          "number": 5,
          "title": "Venda-abastecimento-notaPrazo",
          "filename": "05 - Venda-abastecimento-notaPrazo.yaml",
          "path": "flows/010 - Vendas/05 - Venda-abastecimento-notaPrazo.yaml"
        }
      ]
    }
  ],
  "smoke_files": [
    {
      "filename": "ativacao.yaml",
      "path": "flows/Smoke/ativacao.yaml",
      "runflows": [
        "../001 - Ativacao/01 - Ativacao-invalida.yaml",
        "../001 - Ativacao/02 - Ativacao-homologacao.yaml",
        "../001 - Ativacao/03 - Ativacao-Nuvem.yaml",
        "../001 - Ativacao/04 - Ativacao-local.yaml",
        "../001 - Ativacao/05 - Ativacao-login-desabilitado.yaml",
        "../001 - Ativacao/06 - Ativacao-login-habilitado.yaml"
      ]
    },
    {
      "filename": "carrinho.yaml",
      "path": "flows/Smoke/carrinho.yaml",
      "runflows": [
        "../009 - Carrinho/01 - Adiciona-produto.yaml",
        "../009 - Carrinho/02 - Adiciona-abastecimento.yaml",
        "../009 - Carrinho/03 - Adiciona-comanda.yaml",
        "../009 - Carrinho/04 - Limpar-carrinho.yaml"
      ]
    },
    {
      "filename": "configuracoes.yaml",
      "path": "flows/Smoke/configuracoes.yaml",
      "runflows": [
        "../007 - Configuracoes/01 - Reconfigurar.yaml"
      ]
    },
    {
      "filename": "consulta.yaml",
      "path": "flows/Smoke/consulta.yaml",
      "runflows": [
        "../003 - Consulta/01 - Consulta-vendas-lista-vazia.yaml",
        "../003 - Consulta/02 - Consulta-produtos-listagem.yaml",
        "../003 - Consulta/03 - Consulta-produtos-busca.yaml",
        "../003 - Consulta/04 - Consulta-vendas-atualizar-lista.yaml",
        "../003 - Consulta/05 - Teste-agente.yaml"
      ]
    },
    {
      "filename": "credito.yaml",
      "path": "flows/Smoke/credito.yaml",
      "runflows": [
        "../004 - Credito/01 - Credito-acesso-tela.yaml",
        "../004 - Credito/02 - Credito-busca-clientes-encontrados.yaml",
        "../004 - Credito/03 - Credito-consulta-detalhes-cliente.yaml",
        "../004 - Credito/04 - Credito-motoristas-listagem.yaml",
        "../004 - Credito/05 - Credito-limites-motorista.yaml"
      ]
    },
    {
      "filename": "login.yaml",
      "path": "flows/Smoke/login.yaml",
      "runflows": [
        "../002 - Login/01 - Login-local.yaml",
        "../002 - Login/02 - Opcao-nao-estou-conseguindo-acessar.yaml",
        "../002 - Login/03 - Login-nuvem.yaml",
        "../002 - Login/04 - Login-com-usuario-invalido.yaml",
        "../002 - Login/05 - Login-com-id-de-usuario.yaml",
        "../002 - Login/06 - Realizar-logoff.yaml"
      ]
    },
    {
      "filename": "menu-atendimento.yaml",
      "path": "flows/Smoke/menu-atendimento.yaml",
      "runflows": [
        "../008 - Menu-atendimento/01 - Loading-bicos-abastecimentos.yaml",
        "../008 - Menu-atendimento/02 - Login-caixa-agrupado.yaml",
        "../008 - Menu-atendimento/03 - Login-caixa-agrupado-senha.yaml"
      ]
    },
    {
      "filename": "regressivo.yaml",
      "path": "flows/Smoke/regressivo.yaml",
      "runflows": [
        "./ativacao.yaml",
        "./login.yaml",
        "./consulta.yaml",
        "./credito.yaml",
        "./sangria.yaml",
        "./suprimento.yaml",
        "./configuracoes.yaml",
        "./menu-atendimento.yaml",
        "./carrinho.yaml",
        "./vendas.yaml"
      ]
    },
    {
      "filename": "sangria.yaml",
      "path": "flows/Smoke/sangria.yaml",
      "runflows": [
        "../005 - Sangria/01 - Sangria-completa.yaml",
        "../005 - Sangria/02 - Sangria-sem-valor.yaml"
      ]
    },
    {
      "filename": "suprimento.yaml",
      "path": "flows/Smoke/suprimento.yaml",
      "runflows": [
        "../006 - Suprimento/01 - Suprimento-completo.yaml",
        "../006 - Suprimento/02 - Suprimento-sem-valor.yaml"
      ]
    },
    {
      "filename": "vendas.yaml",
      "path": "flows/Smoke/vendas.yaml",
      "runflows": [
        "../010 - Vendas/01 - Venda-produto-dinheiro.yaml",
        "../010 - Vendas/02 - Venda-produto-cliente.yaml",
        "../010 - Vendas/03 - Venda-produto-notaPrazo.yaml",
        "../010 - Vendas/04 - Venda-abastecimento-dinheiro.yaml",
        "../010 - Vendas/05 - Venda-abastecimento-notaPrazo.yaml"
      ]
    }
  ],
  "utilities": [
    "flows/Uteis/Abertura-de-caixa.yaml",
    "flows/Uteis/Adicao-cliente.yaml",
    "flows/Uteis/clearState.yaml",
    "flows/Uteis/Fechamento-de-caixa.yaml",
    "flows/Uteis/Menu-ajuda.yaml",
    "flows/Uteis/Reset.yaml",
    "flows/Uteis/Setup-inteligente.yaml",
    "flows/Uteis/Timeout-conexao.yaml"
  ],
  "shared_actions": [
    "flows/_shared/actions/abertura-caixa.yaml",
    "flows/_shared/actions/ativa-produtos-sem-ean.yaml",
    "flows/_shared/actions/ativa-regrade-preco.yaml",
    "flows/_shared/actions/baixa-combustivel-data-desabilitado.yaml",
    "flows/_shared/actions/baixa-combustivel-data-habilitado.yaml",
    "flows/_shared/actions/bloqueio-regrade-preco.yaml",
    "flows/_shared/actions/desabilita-agrupamento-cx-senha.yaml",
    "flows/_shared/actions/desabilita-agrupamento-cx.yaml",
    "flows/_shared/actions/desabilita-combustivel.yaml",
    "flows/_shared/actions/desabilita-forma-outras.yaml",
    "flows/_shared/actions/desabilita-forma-pagto-dinheiro.yaml",
    "flows/_shared/actions/desabilita-forma-pagto-prazo.yaml",
    "flows/_shared/actions/desabilita-produtos.yaml",
    "flows/_shared/actions/desativa-produtos-sem-ean.yaml",
    "flows/_shared/actions/estoque-negativo-produto-nao.yaml",
    "flows/_shared/actions/estoque-negativo-produto-sim.yaml",
    "flows/_shared/actions/fechamento-caixa.yaml",
    "flows/_shared/actions/habilita-agrupamento-cx-senha.yaml",
    "flows/_shared/actions/habilita-agrupamento-cx.yaml",
    "flows/_shared/actions/habilita-combustivel.yaml",
    "flows/_shared/actions/habilita-forma-outras-pix.yaml",
    "flows/_shared/actions/habilita-forma-pagto-dinheiro.yaml",
    "flows/_shared/actions/habilita-forma-pagto-qr-linx.yaml",
    "flows/_shared/actions/habilita-formas-pagtos.yaml",
    "flows/_shared/actions/habilita-produtos.yaml",
    "flows/_shared/actions/inserir-combustivel.yaml",
    "flows/_shared/actions/nao-permite-estoque-negativo.yaml",
    "flows/_shared/actions/nao-solicita-login-smart.yaml",
    "flows/_shared/actions/permite-estoque-negativo.yaml",
    "flows/_shared/actions/restart-smartpos.yaml",
    "flows/_shared/actions/solicita-login-smart.yaml"
  ]
}
```

## flows/Smoke/regressivo.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ./ativacao.yaml
- runFlow: ./login.yaml
- runFlow: ./consulta.yaml
- runFlow: ./credito.yaml
- runFlow: ./sangria.yaml
- runFlow: ./suprimento.yaml
- runFlow: ./configuracoes.yaml
- runFlow: ./menu-atendimento.yaml
- runFlow: ./carrinho.yaml
- runFlow: ./vendas.yaml
```

## flows\Smoke\ativacao.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../001 - Ativacao/01 - Ativacao-invalida.yaml
- runFlow: ../001 - Ativacao/02 - Ativacao-homologacao.yaml
- runFlow: ../001 - Ativacao/03 - Ativacao-Nuvem.yaml
- runFlow: ../001 - Ativacao/04 - Ativacao-local.yaml
- runFlow: ../001 - Ativacao/05 - Ativacao-login-desabilitado.yaml
- runFlow: ../001 - Ativacao/06 - Ativacao-login-habilitado.yaml
```

## flows\Smoke\carrinho.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../009 - Carrinho/01 - Adiciona-produto.yaml
- runFlow: ../009 - Carrinho/02 - Adiciona-abastecimento.yaml
- runFlow: ../009 - Carrinho/03 - Adiciona-comanda.yaml
- runFlow: ../009 - Carrinho/04 - Limpar-carrinho.yaml
```

## flows\Smoke\configuracoes.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../007 - Configuracoes/01 - Reconfigurar.yaml
```

## flows\Smoke\consulta.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../003 - Consulta/01 - Consulta-vendas-lista-vazia.yaml
- runFlow: ../003 - Consulta/02 - Consulta-produtos-listagem.yaml
- runFlow: ../003 - Consulta/03 - Consulta-produtos-busca.yaml
- runFlow: ../003 - Consulta/04 - Consulta-vendas-atualizar-lista.yaml
- runFlow: ../003 - Consulta/05 - Teste-agente.yaml
```

## flows\Smoke\credito.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../004 - Credito/01 - Credito-acesso-tela.yaml
- runFlow: ../004 - Credito/02 - Credito-busca-clientes-encontrados.yaml
- runFlow: ../004 - Credito/03 - Credito-consulta-detalhes-cliente.yaml
- runFlow: ../004 - Credito/04 - Credito-motoristas-listagem.yaml
- runFlow: ../004 - Credito/05 - Credito-limites-motorista.yaml
```

## flows\Smoke\login.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../002 - Login/01 - Login-local.yaml
- runFlow: ../002 - Login/02 - Opcao-nao-estou-conseguindo-acessar.yaml
- runFlow: ../002 - Login/03 - Login-nuvem.yaml
- runFlow: ../002 - Login/04 - Login-com-usuario-invalido.yaml
- runFlow: ../002 - Login/05 - Login-com-id-de-usuario.yaml
- runFlow: ../002 - Login/06 - Realizar-logoff.yaml
```

## flows\Smoke\menu-atendimento.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../008 - Menu-atendimento/01 - Loading-bicos-abastecimentos.yaml
- runFlow: ../008 - Menu-atendimento/02 - Login-caixa-agrupado.yaml
- runFlow: ../008 - Menu-atendimento/03 - Login-caixa-agrupado-senha.yaml
```

## flows\Smoke\sangria.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../005 - Sangria/01 - Sangria-completa.yaml
- runFlow: ../005 - Sangria/02 - Sangria-sem-valor.yaml
```

## flows\Smoke\suprimento.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../006 - Suprimento/01 - Suprimento-completo.yaml
- runFlow: ../006 - Suprimento/02 - Suprimento-sem-valor.yaml
```

## flows\Smoke\vendas.yaml

`$lang
appId: com.smartposv2
---
- runFlow: ../010 - Vendas/01 - Venda-produto-dinheiro.yaml
- runFlow: ../010 - Vendas/02 - Venda-produto-cliente.yaml
- runFlow: ../010 - Vendas/03 - Venda-produto-notaPrazo.yaml
- runFlow: ../010 - Vendas/04 - Venda-abastecimento-dinheiro.yaml
- runFlow: ../010 - Vendas/05 - Venda-abastecimento-notaPrazo.yaml
```


