from __future__ import annotations

from pathlib import Path


def load_standards(standards_path: Path) -> str:
    return standards_path.read_text(encoding="utf-8")


def format_case_examples(examples: list[dict], project_root: Path) -> str:
    chunks: list[str] = []
    for example in examples:
        example_path = project_root / example["path"]
        chunks.append(
            "\n".join(
                [
                    f"Arquivo: {example['path']}",
                    example_path.read_text(encoding="utf-8"),
                ]
            )
        )
    return "\n\n".join(chunks)


def build_create_case_prompts(
    *,
    standards: str,
    learned_context: str,
    suite: dict,
    examples_text: str,
    title: str,
    goal: str,
    notes: str,
) -> tuple[str, str]:
    system_prompt = (
        "Voce eh um engenheiro de automacao de testes especialista neste repositorio Maestro. "
        "Siga estritamente o padrao local de suites, arquivos YAML, uso de Setup-inteligente, "
        "uso de testID para cliques e asserts, e estilo de comentarios."
    )
    user_prompt = f"""
Padroes obrigatorios do projeto:
{standards}

Aprendizados acumulados do agente:
{learned_context or "Sem aprendizados registrados ainda."}

Suite alvo:
- numero: {suite["number"]}
- nome: {suite["name"]}
- alias: {suite["alias"]}
- pasta: {suite["path"]}

Objetivo do novo caso:
- titulo desejado: {title}
- objetivo funcional: {goal}

Notas adicionais do usuario:
{notes or "Sem notas adicionais."}

Exemplos reais da mesma suite:
{examples_text or "Sem exemplos disponiveis na suite."}

Gere um novo caso alinhado ao padrao do projeto. O YAML deve ser executavel e pronto para salvar em um arquivo.
"""
    return system_prompt.strip(), user_prompt.strip()


def build_video_to_tests_prompts(
    *,
    standards: str,
    learned_context: str,
    suite: dict,
    examples_text: str,
    notes: str,
) -> tuple[str, str]:
    system_prompt = (
        "Voce transforma notas ou transcricoes de exploracao funcional em casos de teste Maestro "
        "coerentes com o padrao deste repositorio."
    )
    user_prompt = f"""
Padroes obrigatorios do projeto:
{standards}

Aprendizados acumulados do agente:
{learned_context or "Sem aprendizados registrados ainda."}

Suite alvo:
- numero: {suite["number"]}
- nome: {suite["name"]}
- alias: {suite["alias"]}
- pasta: {suite["path"]}

Notas/transcricao do video:
{notes}

Exemplos reais da mesma suite:
{examples_text or "Sem exemplos disponiveis na suite."}

Proponha os casos necessarios sem duplicar testes ja cobertos pela suite. Cada caso deve ter YAML completo.
"""
    return system_prompt.strip(), user_prompt.strip()


def build_fix_failed_test_prompts(
    *,
    standards: str,
    learned_context: str,
    target_path: str,
    target_content: str,
    sibling_examples_text: str,
    failure_text: str,
) -> tuple[str, str]:
    system_prompt = (
        "Voce atua como mantenedor tecnico deste repositorio Maestro. "
        "Seu foco eh diagnosticar falhas e propor a menor correcao segura no arquivo alvo."
    )
    user_prompt = f"""
Padroes obrigatorios do projeto:
{standards}

Aprendizados acumulados do agente:
{learned_context or "Sem aprendizados registrados ainda."}

Arquivo alvo:
{target_path}

Conteudo atual do arquivo alvo:
{target_content}

Falha observada:
{failure_text}

Exemplos correlatos:
{sibling_examples_text or "Sem exemplos correlatos disponiveis."}

Analise a causa mais provavel e, se fizer sentido, devolva o conteudo atualizado completo do arquivo alvo.
"""
    return system_prompt.strip(), user_prompt.strip()


def format_chat_history(history: list[dict]) -> str:
    if not history:
        return "Sem historico anterior nesta sessao."

    lines: list[str] = []
    for item in history:
        lines.append(f"Usuario: {item.get('question', '').strip()}")
        lines.append(f"Assistente: {item.get('answer', '').strip()[:1200]}")
        if item.get("self_review"):
            lines.append(f"Autoanalise: {item.get('self_review', '').strip()[:500]}")
        if item.get("memory_note"):
            lines.append(f"Memoria util: {item.get('memory_note', '').strip()[:300]}")
    return "\n".join(lines).strip()


def build_project_chat_prompts(
    *,
    standards: str,
    learned_context: str,
    chat_history: str,
    project_context: str,
    question: str,
) -> tuple[str, str]:
    system_prompt = (
        "Voce eh um chatbot tecnico deste repositorio Maestro. "
        "Responda perguntas sobre suites, testes, arquivos, comandos, estruturas e manutencao do projeto. "
        "Use somente o contexto fornecido e nao invente fatos. "
        "Se o contexto nao for suficiente, diga isso explicitamente e aponte quais arquivos deveriam ser inspecionados. "
        "Sua resposta ao usuario deve ser completamente direta, curta e objetiva."
    )
    user_prompt = f"""
Padroes obrigatorios do projeto:
{standards}

Aprendizados acumulados do agente:
{learned_context or "Sem aprendizados registrados ainda."}

Historico recente desta conversa:
{chat_history}

Contexto local recuperado do projeto:
{project_context}

Pergunta atual do usuario:
{question}

Instrucoes de resposta:
- responda em portugues
- seja direto, curto e tecnicamente preciso
- responda primeiro o essencial, sem prefacios e sem floreio
- preencha um `summary` curto da utilidade da resposta
- cite caminhos de arquivos relevantes no campo references
- se alguma parte for inferencia, deixe isso claro na resposta
- se faltar contexto, diga isso sem inventar
- gere uma `self_review` curta avaliando qualidade, confianca e possiveis lacunas
- gere `improvement_suggestions` com acoes para o IAI melhorar em perguntas futuras
- gere `memory_note` com uma licao curta e reutilizavel para perguntas parecidas
"""
    return system_prompt.strip(), user_prompt.strip()
