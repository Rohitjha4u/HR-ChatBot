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

    
    def start_chat(self, system_instructions: str):
        """
        Production Fix: Pass the 'Role' and 'Rules' as system_instruction.
        This stays in the background and isn't repeated in the chat history.
        """
        if self.model is None:
            raise RuntimeError("model not initialized.")

        self.chat_session = self.client.chats.create(
            model=self.model,
            config=types.GenerateContentConfig(
                system_instruction=system_instructions, 
                tools=[tools_definitions],
                temperature=0 
            )
        )


    def generate_response(self, prompt: str) -> str:
            # Loophole Fix: Ensure session exists, but don't reset it
            if self.chat_session is None:
                raise RuntimeError("Chat session not initialized. Call start_chat first.")

            try:
                # 1. Send the raw user message
                response = self.chat_session.send_message(prompt)
                
                # 2. Production Loop: Handle multiple tool calls in a row
                while True:
                    if not response.candidates or not response.candidates[0].content.parts:
                        return "I'm sorry, I'm having trouble retrieving that information."

                    part = response.candidates[0].content.parts[0]

                    # If the model gives a text response, we are DONE.
                    if not part.function_call:
                        return (response.text or "").strip()

                    # If the model calls a tool, execute it.
                    fn_name = part.function_call.name
                    fn_args = part.function_call.args or {}

                    logger.info(f"⚙️ Executing Tool: {fn_name}")
                    
                    if fn_name in available_functions:
                        try:
                            api_result = available_functions[fn_name](**fn_args)
                        except Exception as e:
                            api_result = f"Error: {str(e)}"
                    else:
                        api_result = f"Error: Tool {fn_name} not found."
                    
                    # 3. Feed the result back and CONTINUE the loop
                    # Loophole Fix: Do NOT return here. Let the model decide if it's finished.
                    response = self.chat_session.send_message(
                        types.Part(
                            function_response=types.FunctionResponse(
                                name=fn_name,
                                response={"result": api_result} 
                            )
                        )
                    )
            except Exception as e:
                logger.error(f"Chat execution failed: {e}")
                return "Connection error. Please try again."

                

