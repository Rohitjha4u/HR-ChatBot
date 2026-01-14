"""
This file contains main prompt development functionality.
"""

from llm.prompt import generate_prompt

def build_prompt(message: str, strategy: str = "initial_prompt") -> str:
    """
    Build a prompt for the given user message based on selected strategy.

    Args:
        message: The input message from the user
        strategy: The prompting strategy for the HR Chatbot application
    Returns:
        A formatted prompt ready for LLM consumption
    """
    if strategy == "initial_prompt":
        return generate_prompt(message)
    else:
        raise NotImplementedError(f"Strategy '{strategy}' is not supported.")

