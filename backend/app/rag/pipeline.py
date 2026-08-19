from typing import Dict, Any, List, Optional
from datetime import datetime
import re
from app.config import settings
from app.core.logging import logger
from app.rag.retriever import HybridRetriever
from app.rag.llm import LLMProvider
from app.rag.prompt import build_rag_prompt, EXAMRAG_SYSTEM_PROMPT
from app.schemas.chat import ChatResponse, Citation, RetrievedChunkDebug


class RAGPipeline:
    """End-to-end grounded RAG orchestrator pipeline."""

    INSUFFICIENT_INFO_MSG = "This question is irrelevant to the uploaded documents. I could not find sufficient information in the uploaded files to answer this question."

    def __init__(
        self,
        retriever: HybridRetriever = None,
        llm_provider: LLMProvider = None
    ):
        self.retriever = retriever or HybridRetriever()
        self.llm_provider = llm_provider or LLMProvider()
        self.similarity_threshold = getattr(settings, "SIMILARITY_THRESHOLD", 0.35)

    def answer_question(
        self,
        question: str,
        conversation_id: str = None,
        filters: Optional[dict] = None,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """Execute complete end-to-end question answering pipeline.
        
        Steps:
            1. Retrieve top chunks via Hybrid Search & Reranking
            2. Check relevance threshold & hallucination guardrails
            3. Build strict context prompt
            4. Synthesize answer with LLM Provider
            5. Extract structured source citations
        """
        logger.info(f"RAG Pipeline execution started for: '{question}' (conv_id={conversation_id})")

        if not question or len(question.strip()) < 2:
            return {
                "conversation_id": conversation_id or "default_session",
                "question": question,
                "answer": self.INSUFFICIENT_INFO_MSG,
                "sources": [],
                "retrieved_chunks": []
            }

        # Step 1: Execute Hybrid Retrieval & Cross-Encoder Reranking
        retrieved_chunks = self.retriever.retrieve(
            query=question,
            top_k=getattr(settings, "FINAL_TOP_K", 5),
            filters=filters
        )

        # Step 2: Hallucination Guardrail & Relevance Check
        if not retrieved_chunks:
            logger.info("RAG Pipeline: Zero chunks retrieved. Returning insufficient info response.")
            return {
                "conversation_id": conversation_id or "default_session",
                "question": question,
                "answer": self.INSUFFICIENT_INFO_MSG,
                "sources": [],
                "retrieved_chunks": []
            }

        top_chunk = retrieved_chunks[0]
        top_dense = top_chunk.get("dense_score", 0.0)
        top_rerank = top_chunk.get("rerank_score", None)

        # Relevance Guardrail:
        # 1. If dense score is below similarity threshold (0.35) AND rerank score is low/negative (< 0.0)
        # 2. Or if top dense score is below 0.20
        is_irrelevant = False
        if top_dense < 0.20:
            is_irrelevant = True
        elif top_dense < self.similarity_threshold and (top_rerank is not None and top_rerank < 0.0):
            is_irrelevant = True

        # Check keyword presence for domain specific query terms (e.g., "NASA", "ISRO", "Astronaut")
        query_nouns = [w.lower() for w in re.findall(r"\b[A-Za-z]{3,}\b", question) if w.lower() not in {
            "what", "where", "when", "which", "about", "is", "are", "the", "for", "with", "from", "limit", "qualification", "eligibility", "pattern", "fee"
        }]
        if query_nouns:
            combined_text = " ".join([c.get("text", "").lower() for c in retrieved_chunks])
            if not any(noun in combined_text for noun in query_nouns):
                is_irrelevant = True

        if is_irrelevant:
            logger.info(f"RAG Pipeline: Guardrail triggered (dense={top_dense}, rerank={top_rerank}). Returning insufficient info response.")
            return {
                "conversation_id": conversation_id or "default_session",
                "question": question,
                "answer": self.INSUFFICIENT_INFO_MSG,
                "sources": [],
                "retrieved_chunks": []
            }

        # Step 3: Build Grounded Prompt
        prompt = build_rag_prompt(
            question=question,
            context_chunks=retrieved_chunks,
            conversation_history=conversation_history
        )

        # Step 4: LLM Generation
        answer_text = self.llm_provider.generate_answer(
            prompt=prompt,
            system_prompt=EXAMRAG_SYSTEM_PROMPT
        )

        # Ensure fallback message if LLM produced empty output or insufficient info
        if not answer_text or not answer_text.strip():
            answer_text = self.INSUFFICIENT_INFO_MSG

        # Step 5: Format Structured Citations
        sources = []
        seen_citations = set()
        for chunk in retrieved_chunks:
            doc_name = chunk.get("document_name", "Document.pdf")
            page_num = chunk.get("page_number", 1)
            chunk_id = chunk.get("chunk_id", "")
            section = chunk.get("section", "General")
            
            cite_key = (doc_name, page_num, chunk_id)
            if cite_key not in seen_citations:
                seen_citations.add(cite_key)
                sources.append({
                    "document_name": doc_name,
                    "page_number": page_num,
                    "chunk_id": chunk_id,
                    "section": section,
                    "similarity_score": chunk.get("dense_score"),
                    "rerank_score": chunk.get("rerank_score")
                })

        debug_chunks = [
            {
                "chunk_id": c.get("chunk_id", ""),
                "document_name": c.get("document_name", ""),
                "page_number": c.get("page_number", 1),
                "text_snippet": c.get("text", "")[:120] + "...",
                "similarity_score": c.get("dense_score", 0.0),
                "rerank_score": c.get("rerank_score")
            }
            for c in retrieved_chunks
        ]

        logger.info(f"RAG Pipeline finished answering query with {len(sources)} source citations.")

        return {
            "conversation_id": conversation_id or "default_session",
            "question": question,
            "answer": answer_text,
            "sources": sources,
            "retrieved_chunks": debug_chunks,
            "created_at": datetime.utcnow().isoformat()
        }
