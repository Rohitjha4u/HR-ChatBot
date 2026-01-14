"""
LLm CLient for Google Generative AI Services with retry logic and error handling.
"""

import time
from google import genai
from config import GEMINI_API_KEY, DEFAULT_MODEL, MAX_RETRIES, RETRY_DELAY
from utils import get_logger
from helper import tools_definitions, available_functions
from google.genai import types


#logger setup
logger = get_logger(__name__)

class LLMClient:
    def __init__(self, model_name=DEFAULT_MODEL,max_retries=MAX_RETRIES, retry_delay=RETRY_DELAY):
        self.api_key = GEMINI_API_KEY
        self.model = model_name
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.chat_session = None 
        self.client = genai.Client(api_key=self.api_key)
        logger.info(f"Initialized LLMClient with model: {self.model}")

    
    def start_chat(self):
        """Initializes a new chat session with tools."""

        if not self.model:
            raise ValueError("Model name is not set. Please provide a valid model name.")

        self.chat_session = self.client.chats.create(
            model=self.model,
            config=types.GenerateContentConfig(
                tools=[tools_definitions],
                temperature=0 
            )
        )


    def generate_response(self, prompt: str, **kwargs) -> str:
        """
        Generates a response from the Gemini API with retry logic.
        """
        if not self.model:
            raise ValueError("Model name is not set. Please provide a valid model name.")

        if self.chat_session is None:
            self.start_chat()
        
        if self.chat_session is None:
            raise RuntimeError("Chat session is not initialized.")

        try:
            response = self.chat_session.send_message(prompt)
            
            while True:
                if not response.candidates:
                    return "Error: No response from model."
    
                candidate = response.candidates[0]
    
                if not candidate.content or not candidate.content.parts:
                    if candidate.finish_reason != types.FinishReason.STOP:
                        return f"Response stopped due to: {candidate.finish_reason}"
                    return "Error: Model returned empty content."

                part = candidate.content.parts[0]
                # Check for Function Call
                if not part.function_call:
                    return response.text or "".strip() 

                function_call = part.function_call
                function_name = function_call.name
                arguments = function_call.args if function_call.args else {}

                logger.info(f"🤖 Model requesting tool: {function_name} with args: {arguments}")
                
                if function_name in available_functions:
                    try:
                        api_result = available_functions[function_name](**arguments)
                    except Exception as e:
                        api_result = f"Error: {str(e)}"
                else:
                    api_result = f"Error: Function {function_name} not found in map."
                
                # Send the tool result back to the model
                finalResponse = self.chat_session.send_message(
                    types.Part(
                        function_response=types.FunctionResponse(
                            name=function_name,
                            response={"result": api_result} 
                        )
                    )
                )

                return (finalResponse.text or "").strip()

        except Exception as e:
            logger.error(f"failed: {e}")
            return "Error: Failed to generate response."

        

