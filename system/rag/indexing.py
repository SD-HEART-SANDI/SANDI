"""
File Name: indexing.py
Purpose: indexing pipeline so PDF-derived knowledge becomes searchable
Goals:
- Embed knowledge items and populate VectorDatabase
"""

from system.rag.embeddings import EmbeddingService
from system.rag.vector_db import VectorDatabase
from system.models.knowledge_items import KnowledgeItem

def index_knowedlge_item(knowledge_items: list[KnowledgeItem], embedding_service: EmbeddingService, vector_db: VectorDatabase) -> None:
    """
    Description: Update vector database
    knowledge_items requirement: non-empty, valid text chunks before embedding
    """
    document_texts : list[str] = [ ]

    #VALIDATE: Knowledge items
    if not knowledge_items:
        raise ValueError(f"INDEXING: knowledge items are empty")
    
    #VALIDATE: text chunks
    document_texts = ([item.text_chunk.text for item in knowledge_items])
    #Call embed document()
    if any(not text.strip() for text in document_texts): 
        raise ValueError(f"INDEXING; one of document texts is empty")

    embeded_document = embedding_service.embed_documents(document_texts)
    embedding_matrix = embeded_document.ndim

    if embedding_matrix.ndim == 2 and embedding_matrix.shape[0] == len(knowledge_items):
        vector_db.add(knowledge_items, embedding_matrix)
