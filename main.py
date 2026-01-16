from pathlib import Path
import sys
from pipeline.chatbot.detector import ChatDetector
from utils import get_logger

# Path normalization
project_root = Path(__file__).parent
sys.path.append(str(project_root))
logger = get_logger(__name__)

def main():
    """
    Main function to run the chatbot pipeline in a loop.
    """
    detector = ChatDetector()
    
    print("\n💬 HR Assistant Terminal (Type 'exit' or 'quit' to stop)\n" + "-"*50)

    while True:
        try:
            user_input = input("\n👤 You: ").strip()

            if user_input.lower() in ["exit", "quit", "bye"]:
                print("\n👋 Exiting chatbot. Goodbye!")
                break
            
            if not user_input:
                continue

            logger.info(f"Processing message: {user_input}")

            result = detector.chatbot(user_input)
            answer = result.get('answer', str(result))
            
            print(f"🤖 AI: {answer}")
            
            if result.get('employee_id'):
                print(f"   [Debug] Context ID: {result['employee_id']}")

        except KeyboardInterrupt:
            print("\n\n👋 Forced exit.")
            break
        except Exception as e:
            logger.error(f"Loop Error: {e}")
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()