"""
LLM Client for Ollama with fixes for Context Memory and Tool Chains.
"""

from config import Ollama_Model
from utils import get_logger
import ollama
from helper import tools_definitions, available_functions

# Logger setup
logger = get_logger(__name__)

class OllamaClient:
    def __init__(self, model_name=Ollama_Model):
        if not model_name:
            logger.warning("Model name missing. Defaulting to 'llama3.1'")
            self.model = "llama3.1"
        else:
            self.model = model_name
            
        self.client = ollama.Client()
        self.messages = []
        logger.info(f"Initialized OllamaClient with model: {self.model}")

    def start_chat(self, system_instructions: str):

        json_instruction = f"{system_instructions}\n\nIMPORTANT: When you provide a final textual answer, it MUST be valid JSON."
        self.messages = [{"role": "system", "content": json_instruction}]

    def generate_response(self, prompt: str) -> str:
        try:
            #Add User Message to History
            # self.messages.append({"role": "user", "content": prompt})

            # response = self.client.chat(
            #     model=self.model,
            #     messages=self.messages,
            #     tools=tools_definitions, 
            # )

            # #Add the model's decision (Text OR Tool Call) to history
            # self.messages.append(response['message'])

            # #The model did NOT call a tool (Generic chat)
            # if not response['message'].get('tool_calls'):
                
            #     content = response['message']['content']
            #     if "{" not in content:
            #         return f'{{"answer": "{content}", "employee_id": null}}'
            #     return content

            # # The model Wants to use Tools
            # if response['message'].get('tool_calls'):
            #     for tool in response['message']['tool_calls']:
                    
            #         fn_name = tool['function']['name']
            #         fn_args = tool['function']['arguments']
                    
            #         logger.info(f"🛠️ Tool Call: {fn_name}")

            #         if fn_name in available_functions:
            #             try:
            #                 func_result = available_functions[fn_name](**fn_args)
            #                 tool_output = str(func_result)
            #             except Exception as e:
            #                 tool_output = f"Error: {e}"
            #         else:
            #             tool_output = "Error: Tool not found"

            #         #Feed the Result back to History
            #         self.messages.append({
            #             'role': 'tool',
            #             'content': tool_output,
            #         })

            #     # The model sees: User -> Tool Call -> Tool Result -> [Now summarize]
            #     final_response = self.client.chat(
            #         model=self.model,
            #         messages=self.messages,
            #         format='json'
            #     )
                
            #     # Save the final answer to history so it remembers for next time
            #     self.messages.append(final_response['message'])
                
            #     return final_response['message']['content']
            
            return '{"answer": "No response generated.", "employee_id": null}'

        except Exception as e:
            logger.error(f"Ollama Error: {e}")
            return '{"answer": "I could not retrieve the data due to a system error.", "employee_id": null}'