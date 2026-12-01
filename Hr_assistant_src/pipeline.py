"""Wires all the components together into one ready-to-use agent.

This is the single entry point that main.py (CLI) and app.py (Streamlit) both call.
Each step is handled by its own small module.
"""

from Hr_assistant_src import config
from Hr_assistant_src.agent import create_hr_agent
from Hr_assistant_src.document_loader import load_document
from Hr_assistant_src.guardrails import REFUSAL_MESSAGE, check_input, check_output
from Hr_assistant_src.llm import get_llm
from Hr_assistant_src.logger import get_logger
from Hr_assistant_src.splitter import split_into_chunks
from Hr_assistant_src.tools import create_search_tool
from Hr_assistant_src.tracing import check_langsmith_tracing
from Hr_assistant_src.vector_store import (
    build_vector_store,
    get_retriever,
    load_vector_store,
    vector_store_exists,
)

logger = get_logger(__name__)


# Data Ingestion
def build_vector_store_for_documents(file_path: str = config.DATA_FILE_PATH):
    """Load, split, and embed the document, reusing a saved index if available."""
    if vector_store_exists():
        logger.info("Found an existing Qdrant Cloud collection, reusing it.")
        return load_vector_store()

    logger.info("No Qdrant Cloud collection found, building one from scratch...")
    documents = load_document(file_path)
    chunks = split_into_chunks(documents)
    logger.info("Loaded '%s' and split it into %d chunks.", file_path, len(chunks))

    vector_store = build_vector_store(chunks)
    logger.info("Vector store built and saved for future use.")
    return vector_store


# Data Retrieval & Agent Setup
def build_hr_assistant(file_path: str = config.DATA_FILE_PATH):
    """Build the full RAG agent, ready to answer questions."""
    logger.info("Building HR assistant...")
    config.check_api_keys()
    check_langsmith_tracing()

    vector_store = build_vector_store_for_documents(file_path)
    retriever = get_retriever(vector_store)
    search_tool = create_search_tool(retriever)
    llm = get_llm()

    agent = create_hr_agent(llm, [search_tool])
    logger.info("HR Assistant is ready to take questions.")
    return agent


def ask(agent, question: str) -> str:
    """Ask a question and return the final answer as plain text."""
    logger.info("User question: %s", question)

    # Input guard to ensure safe inputs
    input_is_safe, _ = check_input(question)
    if not input_is_safe:
        logger.warning("Input blocked by guardrails.")
        return REFUSAL_MESSAGE

    response = agent.invoke({"messages": [{"role": "user", "content": question}]})
    answer = response["messages"][-1].content
    logger.info("Final answer: %s", answer)

    # Output guard to ensure the agent gives a safe answer
    output_is_safe, _ = check_output(answer)
    if not output_is_safe:
        logger.warning("Output blocked by guardrails.")
        return REFUSAL_MESSAGE

    return answer
