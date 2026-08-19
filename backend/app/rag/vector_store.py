import uuid
from typing import List, Dict, Any, Optional
from qdrant_client import QdrantClient
from qdrant_client.http import models as rest_models
from app.config import settings
from app.schemas.document import DocumentChunk
from app.core.logging import logger
from app.core.exceptions import VectorStoreException


class VectorStoreAdapter:
    """Configurable Qdrant vector database adapter supporting local, cloud, and in-memory modes."""

    def __init__(
        self,
        host: str = None,
        port: int = None,
        url: str = None,
        api_key: str = None,
        collection_name: str = None,
        in_memory: bool = False,
        client_instance: QdrantClient = None
    ):
        self.collection_name = collection_name or getattr(settings, "QDRANT_COLLECTION", settings.QDRANT_COLLECTION_NAME)
        
        if client_instance is not None:
            self.client = client_instance
        elif in_memory:
            logger.info("Initializing QdrantClient in-memory mode for testing.")
            self.client = QdrantClient(":memory:")
        else:
            qdrant_url = url or getattr(settings, "QDRANT_URL", None)
            q_host = host or settings.QDRANT_HOST
            q_port = port or settings.QDRANT_PORT
            q_key = api_key or settings.QDRANT_API_KEY or None

            try:
                if qdrant_url:
                    client = QdrantClient(url=qdrant_url, api_key=q_key, timeout=2.0)
                else:
                    client = QdrantClient(host=q_host, port=q_port, api_key=q_key, timeout=2.0)
                # Actively query collections to verify connection
                client.get_collections()
                self.client = client
                logger.info(f"Connected to Qdrant vector database (collection='{self.collection_name}')")
            except Exception as e:
                logger.warning(f"Qdrant connection warning: {e}. Defaulting to in-memory Qdrant client fallback.")
                self.client = QdrantClient(":memory:")

    def collection_exists(self) -> bool:
        """Check if the target collection exists in Qdrant."""
        try:
            collections = self.client.get_collections().collections
            return any(c.name == self.collection_name for c in collections)
        except Exception as e:
            logger.error(f"Failed to query Qdrant collections: {e}")
            return False

    def ensure_collection_exists(self, vector_size: int = 384):
        """Create Qdrant collection if missing and add payload field indexes."""
        try:
            if not self.collection_exists():
                logger.info(f"Creating Qdrant collection '{self.collection_name}' (vector_size={vector_size}, distance=COSINE)")
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=rest_models.VectorParams(
                        size=vector_size,
                        distance=rest_models.Distance.COSINE
                    )
                )
                self.create_payload_indexes()
        except Exception as e:
            logger.error(f"Error establishing Qdrant collection '{self.collection_name}': {e}")
            raise VectorStoreException(f"Failed to create vector collection '{self.collection_name}': {str(e)}")

    def create_payload_indexes(self):
        """Create payload indexes for metadata fields to support fast filtered retrieval."""
        try:
            for field_name in ["document_id", "source_type", "page_number", "section"]:
                schema_type = rest_models.PayloadSchemaType.INTEGER if field_name == "page_number" else rest_models.PayloadSchemaType.KEYWORD
                self.client.create_payload_index(
                    collection_name=self.collection_name,
                    field_name=field_name,
                    field_schema=schema_type
                )
            logger.info(f"Created payload indexes on collection '{self.collection_name}'")
        except Exception as e:
            logger.warning(f"Payload index creation note: {e}")

    def recreate_collection(self, vector_size: int = 384):
        """Recreate collection from scratch."""
        if self.collection_exists():
            self.client.delete_collection(self.collection_name)
        self.ensure_collection_exists(vector_size=vector_size)

    def upsert_chunks(self, chunks: List[DocumentChunk], embeddings: List[List[float]]):
        """Upsert document chunks and metadata payload into Qdrant vector database."""
        if not chunks or not embeddings:
            return

        if len(chunks) != len(embeddings):
            raise VectorStoreException(f"Mismatch between chunk count ({len(chunks)}) and embedding count ({len(embeddings)})")

        vector_size = len(embeddings[0])
        self.ensure_collection_exists(vector_size=vector_size)

        points = []
        for chunk, vector in zip(chunks, embeddings):
            # Generate deterministic UUID for point from chunk_id
            point_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, chunk.chunk_id))
            
            payload = {
                "document_id": chunk.metadata.document_id,
                "document_name": chunk.metadata.document_name,
                "chunk_id": chunk.chunk_id,
                "page_number": chunk.metadata.page_number,
                "source_type": chunk.metadata.source_type,
                "section": chunk.metadata.section or "General",
                "text": chunk.text
            }

            points.append(
                rest_models.PointStruct(
                    id=point_id,
                    vector=vector,
                    payload=payload
                )
            )

        try:
            self.client.upsert(collection_name=self.collection_name, points=points)
            logger.info(f"Inserted {len(points)} vectors into Qdrant collection '{self.collection_name}'")
        except Exception as e:
            logger.error(f"Failed to upsert points into Qdrant: {e}")
            raise VectorStoreException(f"Vector database upsert failed: {str(e)}")

    def search_similar(
        self,
        query_vector: List[float],
        top_k: int = 5,
        filters: Optional[dict] = None
    ) -> List[Dict[str, Any]]:
        """Perform dense vector similarity search in Qdrant using query_points or search."""
        if not self.collection_exists():
            logger.warning(f"Vector search called on non-existent collection '{self.collection_name}'")
            return []

        qdrant_filter = None
        if filters and "document_id" in filters:
            qdrant_filter = rest_models.Filter(
                must=[
                    rest_models.FieldCondition(
                        key="document_id",
                        match=rest_models.MatchValue(value=filters["document_id"])
                    )
                ]
            )

        try:
            # Query Qdrant for top K matches - supporting query_points and search methods across qdrant-client versions
            if hasattr(self.client, "query_points"):
                response = self.client.query_points(
                    collection_name=self.collection_name,
                    query=query_vector,
                    query_filter=qdrant_filter,
                    limit=top_k
                )
                results = response.points if hasattr(response, "points") else response
            elif hasattr(self.client, "search"):
                results = self.client.search(
                    collection_name=self.collection_name,
                    query_vector=query_vector,
                    query_filter=qdrant_filter,
                    limit=top_k
                )
            else:
                raise VectorStoreException("QdrantClient does not support query_points or search methods.")

            matches = []
            for hit in results:
                payload = getattr(hit, "payload", {}) or {}
                score = getattr(hit, "score", 0.0)
                matches.append({
                    "chunk_id": payload.get("chunk_id", ""),
                    "document_id": payload.get("document_id", ""),
                    "document_name": payload.get("document_name", ""),
                    "page_number": payload.get("page_number", 1),
                    "section": payload.get("section", "General"),
                    "text": payload.get("text", ""),
                    "similarity_score": round(float(score), 4)
                })

            logger.info(f"Qdrant vector search returned {len(matches)} matches (top_k={top_k})")
            return matches
        except Exception as e:
            logger.error(f"Qdrant vector search error: {e}")
            raise VectorStoreException(f"Vector search failed: {str(e)}")

    def delete_document_vectors(self, document_id: str):
        """Delete all vectors matching document_id payload filter."""
        if not self.collection_exists():
            return

        try:
            self.client.delete(
                collection_name=self.collection_name,
                points_selector=rest_models.FilterSelector(
                    filter=rest_models.Filter(
                        must=[
                            rest_models.FieldCondition(
                                key="document_id",
                                match=rest_models.MatchValue(value=document_id)
                            )
                        ]
                    )
                )
            )
            logger.info(f"Deleted vectors for document_id='{document_id}' from Qdrant")
        except Exception as e:
            logger.error(f"Failed to delete document vectors from Qdrant: {e}")
