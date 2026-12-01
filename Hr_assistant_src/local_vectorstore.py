# This is for the locally store our vector


""" Step 4: Store chunk embeddings in FAISS so we can search them"""

import os

from langchain_qdrant import FAISS
from Hr_assistant_src import config
from Hr_assistant_src.embeddings import get_embedding_model
from langchain_core.documents import Document

from Hr_assistant_src.logger import get_logger

logger= get_logger(__name__)

# Build Vector Store

def build_vector_store(chunks):
    """Embed every chunk and build
    a searchable FAISS index in memory."""

    logger.info("Embedding %d chunk(s) and building FAISS Index.", len(chunks))

    embeddings_model= get_embedding_model()
    vector_store= FAISS.from_documents(chunks, embeddings_model)
    logger.info("FAISS index built in memory.")
    return vector_store


# Save Vector store data

def save_vector_store(vector_store, path: str= config.VECTOR_STORE_PATH) -> None:
    """Save the FAISS index to disk 
    so we don't have to rebuild it every time."""
    vector_store.save_local(path)
    logger.info("Saved FAISS index to '%s'", path)


def load_vector_store(path: str= config.VECTOR_STORE_PATH):
    """Load a previously saved FAISS index from disk."""
    logger.info("Loading FAISS index from '%s'", path)
    embeddings_model= get_embedding_model()
    # allow_dangerous_deserialization is safe here because we only ever load 
    # an index that this same app created and saved.
    return FAISS.load_local(path, embeddings_model, allow_dangerous_deserialization= True)



# Check the vector store exists or not

def vector_store_exists(path: str= config.VECTOR_STORE_PATH) -> bool:
    """Check if a saved FAISS index already exists on disk."""

    return os.path.exists(os.path.join(path, 'index.faiss'))



# Get retriever

def get_retriever(vector_store, k: int= config.TOP_K_RESULTS):
    """Turn a vector store into a retriever
     that returns the top-k matching chunks. """
    logger.info("Creating retriever with top_k= %d", k)
    return vector_store.as_retriever(search_kwargs= {'k': k})


