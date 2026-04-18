# Memoria operacional do agente

Esta pasta armazena o historico que o agente usa para melhorar as proximas acoes.

## Arquivos

- `actions.jsonl`: log append-only de cada acao executada pelo agente.
- `feedback.jsonl`: feedback humano vinculado por `action_id`.
- `lessons.md`: resumo sintetizado do que o agente deve repetir e do que deve evitar.

## Ciclo de aprendizado

1. O agente executa uma acao e gera um `action_id`.
2. O resultado da acao entra em `actions.jsonl`.
3. O arquivo `lessons.md` e regenerado automaticamente.
4. Em acoes futuras, o agente consulta `lessons.md` e experiencias relevantes antes de gerar resposta.
5. Quando houver revisao humana, use `record-feedback` para reforcar o comportamento desejado.

