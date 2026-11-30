""" Step 1: Read the raw document from the data folder."""

from langchain_community.document_loaders import TextLoader
from Hr_assistant_src import config
from Hr_assistant_src.logger import get_logger


logger= get_logger(__name__)  # This helps us to find the file name.


def load_document(file_path: str= config.DATA_FILE_PATH):
    """Load a .txt file adn return it as a list of Langchain Document"""
    logger.info("LOADING DOCUMENTS from '%s'", file_path)
    loader= TextLoader(file_path, autodetect_encoding= True)
    documents= loader.load()
    logger.infor("LOADED %d documents(s)", len(documents))
    return documents.load()




