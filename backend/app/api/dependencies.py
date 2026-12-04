"""
Shared application dependencies.

Creates and reuses AI providers, vector storage and application
services instead of initializing them for every API request.
"""

from dataclasses import dataclass
from functools import lru_cache

from app.ai.embeddings.ollama import OllamaEmbeddingProvider
from app.ai.generation.ollama import OllamaChatProvider
from app.config import settings
from app.documents.services.ingestion import DocumentIngestionService
from app.rag.services.context import ContextAssembler
from app.rag.services.generation import AnswerGenerationService
from app.rag.services.indexing import DocumentIndexingService
from app.rag.services.pipeline import RAGPipeline
from app.rag.services.retrieval import RetrievalService
from app.vectorstores.chroma import ChromaVectorStore


@dataclass
class ApplicationServices:
    """Shared services used by API routes."""

    document_ingestion: DocumentIngestionService
    document_indexing: DocumentIndexingService
    rag_pipeline: RAGPipeline
    vector_store: ChromaVectorStore


@lru_cache(maxsize=1)
def get_services() -> ApplicationServices:
    """
    Initialize application services once per application process.

    The same embedding provider is shared by document indexing
    and question retrieval.
    """

    # Infrastructure: AI providers and vector storage.
    embedding_provider = OllamaEmbeddingProvider(
        base_url=settings.ollama_base_url,
        model=settings.ollama_embedding_model,
        timeout=settings.ollama_timeout_seconds,
    )

    generation_provider = OllamaChatProvider(
        base_url=settings.ollama_base_url,
        model=settings.ollama_chat_model,
        timeout=settings.ollama_timeout_seconds,
    )

    vector_store = ChromaVectorStore(
        persist_directory=settings.chroma_persist_directory,
        collection_name=settings.chroma_collection_name,
    )

    # Document processing and indexing.
    document_ingestion = DocumentIngestionService()

    document_indexing = DocumentIndexingService(
        embedding_provider=embedding_provider,
        vector_store=vector_store,
    )

    # RAG question-answering pipeline.
    retrieval_service = RetrievalService(
        embedding_provider=embedding_provider,
        vector_store=vector_store,
    )

    context_assembler = ContextAssembler()

    answer_generation_service = AnswerGenerationService(
        generation_provider=generation_provider,
    )

    rag_pipeline = RAGPipeline(
        retrieval_service=retrieval_service,
        context_assembler=context_assembler,
        answer_generation_service=answer_generation_service,
    )

    return ApplicationServices(
        document_ingestion=document_ingestion,
        document_indexing=document_indexing,
        rag_pipeline=rag_pipeline,
        vector_store=vector_store,
    )