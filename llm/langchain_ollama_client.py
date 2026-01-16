from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage, BaseMessage
from helper import langchain_tools
from config import Ollama_Model
from utils import get_logger

logger = get_logger(__name__)

class LangchainClient:
    def __init__(self, model_name=Ollama_Model):
        self.model_name = model_name if model_name else "llama3.1"

        # Initialize the LangChain Chat Model
        self.llm = ChatOllama(
            model=self.model_name,
            temperature=0,
        )

        # Bind the tools (LangChain handles the schema conversion automatically)
        self.llm_with_tools = self.llm.bind_tools(langchain_tools)

        # LangChain uses a list of Message objects for history
        self.chat_history: list[BaseMessage] = []        
        logger.info(f"Initialized LangChain Client with model: {self.model_name}")

    def start_chat(self, system_instructions: str):
        # Initialize history with the System Message
        self.chat_history = [
            SystemMessage(content=system_instructions)
        ]

    def generate_response(self, prompt: str) -> str:
        try:
            # 1. Add User Message to History
            self.chat_history.append(HumanMessage(content=prompt))

            # LangChain automatically checks if tools are needed
            ai_msg = self.llm_with_tools.invoke(self.chat_history)
            
            # Save AI's initial response (Text or Tool Call)
            self.chat_history.append(ai_msg)

            # 4. Check for Tool Calls
            if ai_msg.tool_calls:
                logger.info(f"🛠️ Tool Calls Detected: {len(ai_msg.tool_calls)}")
                
                # Loop through all requested tools
                for tool_call in ai_msg.tool_calls:
                    selected_tool = tool_call["name"].lower()
                    
                    # Find the matching function from our list
                    tool_func = next((t for t in langchain_tools if t.name.lower() == selected_tool), None)
                    
                    if tool_func:
                        # Execute the tool
                        logger.info(f"Running {selected_tool}...")
                        tool_output = tool_func.invoke(tool_call["args"])
                    else:
                        tool_output = "Error: Tool not found."

                    # Add the Tool Output to history
                    self.chat_history.append(ToolMessage(
                        content=str(tool_output),
                        tool_call_id=tool_call["id"]
                    ))

                # Final Call: Get the summary after tools are run
                final_response = self.llm_with_tools.invoke(self.chat_history)
                self.chat_history.append(final_response)
                
                return str(final_response.content)

            # If no tools were called, just return the text
            return str(ai_msg.content)

        except Exception as e:
            logger.error(f"LangChain Error: {e}")
            return "System Error: Unable to process request."