from dotenv import load_dotenv
load_dotenv()  # Load environment variables from .env file

from app.agent.agent.agent import llm


def test_llm_response():
    response = llm.invoke("What is 2+2?")
    # print the responce from the langchain llm wrapper
    print("LLM Response:", response)

while True:
    input_text = input("Enter a prompt for the LLM (or 'exit' to quit): ")
    if input_text.lower() == 'exit':
        break
    response = llm.invoke(input_text)
    print("LLM Response:", response)