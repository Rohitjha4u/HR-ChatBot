from typing import List,Dict,Any
from llm.gemini_client import LLMClient
from utils import get_logger
from .executor import LLMExecutor
from .parser import OutputParser
from .builder import build_prompt
from llm.ollama_client import OllamaClient

#Logger
logger = get_logger(__name__)

class ChatDetector:
    """
    A class to detect scams in messages.
    """

    def __init__(self,strategy: str = "llama_prompt"):
        """
        Initializes the llama_prompt with necessary configurations.
        """
        logger.info("llama_prompt initialized.")
        self.executor = LLMExecutor()
        self.parser = OutputParser()
        self.strategy = strategy
        self.initialized = False
        logger.info(f"Using strategy: {self.strategy}")


    def chatbot(self, message: str) -> Dict[str, Any]:
        """
        Runs the main chatbot pipeline.
         """
        logger.info("Building prompt for chatbot.")

        try:
            if not self.initialized:
                system_instructions = build_prompt("", self.strategy)
                self.executor.llm.start_chat(system_instructions)
                self.initialized = True

            raw_response = self.executor.execute(message)
            parsed_output = self.parser.parse_llm_output(raw_response)
            logger.info("Chatbot pipeline completed successfully.")
            return parsed_output
        except Exception as e:
            logger.error(f"Error in chatbot pipeline: {e}")
            raise
 
        