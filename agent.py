
import os
import numexpr
from dotenv import load_dotenv
from ddgs import DDGS
from langchain_groq import ChatGroq
from langchain.agents import create_agent
from langchain.tools import tool

# STEP 1: Load API Key
load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not found in .env file")

print("Groq API Key loaded successfully!")

# STEP 2: Connect Groq LLM
# Use the same model name that worked in your previous agent.py
llm = ChatGroq(
     model="openai/gpt-oss-20b",
    temperature=0
)

print("Groq LLM connected successfully!")


# STEP 3: DuckDuckGo Search Tool
@tool
def web_search(query: str) -> str:
    """Search the web using DuckDuckGo and return relevant results."""
    try:
        results = list(
            DDGS().text(query, max_results=5)
        )

        if not results:
            return "No search results found."

        output = ""
        for item in results:
            output += (
                f"\nTitle: {item.get('title', '')}\n"
                f"Link: {item.get('href', '')}\n"
                f"Description: {item.get('body', '')}\n"
            )

        return output

    except Exception as e:
        return f"Search error: {str(e)}"


# STEP 4: Calculator Tool
@tool
def calculator(expression: str) -> str:
    """Calculate mathematical expressions."""
    try:
        result = numexpr.evaluate(expression).item()
        return str(result)
    except Exception as e:
        return f"Calculation error: {str(e)}"


# STEP 5: Add Tools to Agent
tools = [web_search, calculator]

# STEP 6: Create AI Agent
agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt=(
        "You are a helpful Smart AI Agent. "
        "Use the DuckDuckGo search tool for current information "
        "and the calculator tool for mathematical calculations. "
        "Give clear and accurate answers."
    )
)

print("AI Agent created successfully!")


# STEP 7: Test AI Agent
if __name__ == "__main__":

    questions = [
        "Calculate 125 * 8",
        "Search the web for latest AI technology trends"
    ]

    for question in questions:
        print("\nUser:", question)

        response = agent.invoke({
            "messages": [
                {"role": "user", "content": question}
            ]
        })

        print("\nAI Agent Response:")
        print(response["messages"][-1].content)
        print("\n" + "=" * 60)
