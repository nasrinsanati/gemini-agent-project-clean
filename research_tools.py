# research_tools.py
# DESCRIPTION: Domain-specific tools for the Research Agent.

from typing import List


def count_papers(papers: List[str]) -> int:
    """
    Counts the number of papers in a provided list.

    Args:
      papers: A list of strings, where each string is a research paper title.
    Returns:
      The total number of papers.
    """
    # This version includes the type-hint fix from our debugging session
    return len(papers)