import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
MODEL = os.getenv("MODEL", "openai/gpt-oss-120b")

if not GROQ_API_KEY:
    raise ValueError(
        "GROQ_API_KEY is missing. Please check your .env file."
    )
llm = ChatGroq(
    model=MODEL,
    api_key=GROQ_API_KEY,
    temperature=0.7,
    max_tokens=5000,
    max_retries=2
)

def generate_response(prompt: str) -> str:
    response = llm.invoke([HumanMessage(content=prompt)])

    content = response.content

    if not content:
        raise ValueError("The AI returned an empty response.")

    if not isinstance(content, str):
        raise ValueError("Unexpected response format from the AI.")

    return content