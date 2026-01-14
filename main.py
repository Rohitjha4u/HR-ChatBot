from pathlib import Path
import sys
from pipeline.chatbot.detector import ChatDetector
from utils import get_logger, load_file

#Path normalization
project_root = Path(__file__).parent
sys.path.append(str(project_root))
logger = get_logger(__name__)

def main():
    """
    Main function to run the chatbot pipeline.
    """
    detector = ChatDetector()
    test_message = input("Enter the message to chat: ")

    try:
        logger.info("Starting chatbot...")
        result = detector.chatbot(test_message)
        print("Chatbot Result:", result)
        logger.info("Chatbot completed.")
    except Exception as e:
        logger.error(f"An error occurred during chatbot: {e}")
        print("An error occurred. Please check the logs for details.")


if __name__ == "__main__":
    main()