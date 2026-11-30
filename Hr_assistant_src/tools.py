"""Step 5: Wrap the retriever as  a tool the agent can call."""

from langchain.tools import tool
from Hr_assistant_src.logger import get_logger

logger= get_logger(__name__)

def create_search_tool(retriever):
    """
    Return a @tool fuction that searches the HR policy document.
    """
    @tool
    def search_hr_policy(question: str) -> str:
        """Search the HR Policy document for information about leave, work from home,
        probation, notice period, reimbursement, code of conduct, holidays, or exit process."""
        logger.info("Search_Hr_Policy called with query: %s", question)
        matching_chunks= retriever.invoke(question)
        logger.infor("Found %d matching chunk(s)", len(matching_chunks))
        return '\n\n'.join(chunk.page_content for chunk in matching_chunks)

    return search_hr_policy


