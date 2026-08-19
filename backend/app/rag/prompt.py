from typing import List, Dict, Any, Optional

EXAMRAG_SYSTEM_PROMPT = """You are ExamRAG, an AI assistant for government exam preparation.

Answer the user's question using ONLY the provided context.

Do not use unsupported facts.

If the context does not contain enough information or if the user's question is irrelevant to the uploaded documents, state clearly: "This question is irrelevant to the uploaded documents. I could not find sufficient information in the uploaded files to answer this question."

When possible, cite the relevant source.

Distinguish clearly between information directly supported by the documents and reasonable interpretation.

Never fabricate page numbers, dates, vacancies, eligibility requirements, deadlines, marks, or other factual details."""

EXAMRAG_USER_PROMPT_TEMPLATE = """Context Documents:
{context}

{history_section}Question:
{question}

Provide a precise, grounded answer with references to the document name and page number where applicable."""


def build_context_string(context_chunks: List[Dict[str, Any]]) -> str:
    """Format retrieved candidate chunks into structured text blocks for LLM prompt."""
    if not context_chunks:
        return "No relevant context found in uploaded documents."

    formatted_blocks = []
    for idx, chunk in enumerate(context_chunks, start=1):
        doc_name = chunk.get("document_name", "Document")
        page_num = chunk.get("page_number", "?")
        chunk_id = chunk.get("chunk_id", f"c{idx}")
        section = chunk.get("section", "General")
        text = chunk.get("text", "").strip()

        block = (
            f"[Source {idx}: Document='{doc_name}' | Page={page_num} | Section='{section}' | ChunkID='{chunk_id}']\n"
            f"{text}"
        )
        formatted_blocks.append(block)

    return "\n\n".join(formatted_blocks)


def build_history_string(history: Optional[List[Dict[str, str]]] = None) -> str:
    """Format recent conversation history turns."""
    if not history:
        return ""

    history_lines = ["Recent Conversation History:"]
    for turn in history[-3:]:  # Truncate context window to last 3 turns
        role = turn.get("role", "user").capitalize()
        content = turn.get("content", "").strip()
        history_lines.append(f"{role}: {content}")

    return "\n".join(history_lines) + "\n\n"


def build_rag_prompt(
    question: str,
    context_chunks: List[Dict[str, Any]],
    conversation_history: Optional[List[Dict[str, str]]] = None
) -> str:
    """Construct full grounded prompt for LLM generation."""
    context_str = build_context_string(context_chunks)
    history_str = build_history_string(conversation_history)

    return EXAMRAG_USER_PROMPT_TEMPLATE.format(
        context=context_str,
        history_section=history_str,
        question=question.strip()
    )
