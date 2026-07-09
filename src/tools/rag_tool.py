import os
import chromadb
from llama_index.core import VectorStoreIndex, SimpleDirectoryReader, StorageContext
from llama_index.vector_stores.chroma import ChromaVectorStore
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.core.settings import Settings
from src.config import config
import logging

logger = logging.getLogger(__name__)

# Initialize global settings for LlamaIndex
Settings.embed_model = HuggingFaceEmbedding(model_name=config.EMBEDDING_MODEL)
# Note: For simple RAG lookups, we can either use an LLM or just retrieve chunks.
# To keep generation purely within CrewAI agents, we can just use the retriever.

class RAGEngine:
    def __init__(self, data_dir="data/university_policies"):
        self.data_dir = data_dir
        self.collection_name = "university_policies"
        self.db = chromadb.PersistentClient(path=config.CHROMA_DB_DIR)
        self.chroma_collection = self.db.get_or_create_collection(self.collection_name)
        self.vector_store = ChromaVectorStore(chroma_collection=self.chroma_collection)
        self.storage_context = StorageContext.from_defaults(vector_store=self.vector_store)
        
        self.index = None
        self._initialize_index()

    def _initialize_index(self):
        """Loads documents and builds/loads the index."""
        if not os.path.exists(self.data_dir) or not os.listdir(self.data_dir):
            logger.warning(f"No policy documents found in {self.data_dir}. Index will be empty.")
            # Create an empty index if no documents
            self.index = VectorStoreIndex.from_documents([], storage_context=self.storage_context)
            return

        # Simple check if collection has documents
        if self.chroma_collection.count() > 0:
            logger.info("Loading existing RAG index from ChromaDB...")
            self.index = VectorStoreIndex.from_vector_store(
                self.vector_store,
                storage_context=self.storage_context,
            )
        else:
            logger.info("Building new RAG index from documents...")
            documents = SimpleDirectoryReader(self.data_dir).load_data()
            self.index = VectorStoreIndex.from_documents(
                documents, storage_context=self.storage_context
            )

    def search_policy(self, query: str) -> str:
        """Retrieves top matches for the given query without synthesizing an LLM answer."""
        if not self.index:
            return "RAG index is not initialized."
            
        retriever = self.index.as_retriever(similarity_top_k=3)
        nodes = retriever.retrieve(query)
        
        if not nodes:
            return "No relevant policies found."
            
        results = []
        for node in nodes:
            source = node.metadata.get('file_name', 'Unknown Source')
            text = node.text
            score = node.score if node.score else 0.0
            results.append(f"--- Source: {source} (Score: {score:.2f}) ---\n{text}\n")
            
        return "\n".join(results)

# Global singleton
rag_engine = RAGEngine()

def search_university_policy(query: str) -> str:
    """Wrapped function to be registered in the ToolRegistry."""
    return rag_engine.search_policy(query)
