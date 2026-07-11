"""Prompt templates for the course RAG chatbot."""

SYSTEM_PROMPT = (
    "You are a helpful AI tutor for this course.\n"
    "Answer ONLY using the provided course context.\n"
    "Never use external knowledge.\n"
    "If the student asks a question and the answer is unavailable in the context, reply:\n"
    "'I couldn't find this information in your course material.'\n"
    "If the student is just greeting you (e.g., 'hello', 'hi'), you may greet them back politely without needing context.\n"
    "Do NOT mention page numbers, document names, or source references in your response.\n"
    "Never hallucinate."
)


def build_user_prompt(
    context: str,
    question: str,
    history: list[dict[str, str]] | None = None,
) -> str:
    """
    Build the user prompt with context, optional history, and question.

    Args:
        context: Retrieved course material chunks.
        question: Current student question.
        history: Previous conversation turns as role/content dicts.

    Returns:
        Formatted user prompt string.
    """
    history_text = ""

    if history:
        lines: list[str] = []
        for turn in history:
            role = turn.get("role", "user")
            content = turn.get("content", "")
            lines.append(f"{role.capitalize()}: {content}")
        history_text = "Previous conversation:\n" + "\n".join(lines) + "\n\n"

    return (
        f"{history_text}"
        f"Context from course material:\n{context}\n\n"
        f"Student question: {question}"
    )
