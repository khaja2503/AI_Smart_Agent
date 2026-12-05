
import os
import ast
import operator
import requests
import numexpr

from dotenv import load_dotenv
from ddgs import DDGS

from langchain_groq import ChatGroq
from langchain.agents import create_agent
from langchain.tools import tool


# -----------------------------------------
# 1. Load API Key
# -----------------------------------------

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError(
        "GROQ_API_KEY not found. Check your .env file."
    )


# -----------------------------------------
# 2. Initialize LLM
# -----------------------------------------

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0,
    api_key=api_key
)


# -----------------------------------------
# 3. Calculator Tool
# -----------------------------------------

@tool
def calculator(expression: str) -> str:
    """Calculate mathematical expressions like 125 * 8."""

    try:
        result = numexpr.evaluate(expression)
        return str(result)

    except Exception as e:
        return f"Calculation error: {e}"


# -----------------------------------------
# 4. Wikipedia Tool
# -----------------------------------------

@tool
def wikipedia_tool(query: str) -> str:
    """Search Wikipedia for factual information."""

    try:
        url = "https://en.wikipedia.org/w/api.php"

        params = {
            "action": "query",
            "list": "search",
            "srsearch": query,
            "format": "json"
        }

        response = requests.get(
            url,
            params=params,
            timeout=10
        )

        response.raise_for_status()

        data = response.json()

        results = data.get("query", {}).get("search", [])

        if not results:
            return "No Wikipedia results found."

        output = []

        for item in results[:3]:
            output.append(
                f"Title: {item['title']}\n"
                f"Information: {item['snippet']}"
            )

        return "\n\n".join(output)

    except Exception as e:
        return f"Wikipedia error: {e}"


# -----------------------------------------
# 5. Python Tool
# -----------------------------------------

SAFE_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos
}


def safe_calculate(node):

    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)):
            return node.value

    elif isinstance(node, ast.BinOp):
        op_type = type(node.op)

        if op_type in SAFE_OPERATORS:
            left = safe_calculate(node.left)
            right = safe_calculate(node.right)

            if op_type == ast.Pow and abs(right) > 10:
                raise ValueError("Exponent is too large.")

            return SAFE_OPERATORS[op_type](left, right)

    elif isinstance(node, ast.UnaryOp):
        op_type = type(node.op)

        if op_type in SAFE_OPERATORS:
            return SAFE_OPERATORS[op_type](
                safe_calculate(node.operand)
            )

    raise ValueError("Only basic arithmetic expressions are supported.")


@tool
def python_tool(code: str) -> str:
    """Evaluate simple Python arithmetic expressions."""

    try:
        tree = ast.parse(code, mode="eval")
        result = safe_calculate(tree.body)
        return str(result)

    except Exception as e:
        return f"Python tool error: {e}"


# -----------------------------------------
# 6. Weather Tool
# -----------------------------------------

@tool
def weather_tool(city: str) -> str:
    """Get current weather information for a city."""

    try:
        response = requests.get(
            f"https://wttr.in/{city}?format=j1",
            timeout=10
        )

        response.raise_for_status()

        data = response.json()

        current = data["current_condition"][0]

        temperature = current["temp_C"]
        condition = current["weatherDesc"][0]["value"]
        humidity = current["humidity"]

        return (
            f"City: {city}\n"
            f"Temperature: {temperature} °C\n"
            f"Condition: {condition}\n"
            f"Humidity: {humidity}%"
        )

    except Exception as e:
        return f"Weather error: {e}"


# -----------------------------------------
# 7. Word Count Tool
# -----------------------------------------

@tool
def word_count(text: str) -> str:
    """Count the number of words and characters in text."""

    words = len(text.split())
    characters = len(text)

    return (
        f"Total Words: {words}\n"
        f"Total Characters: {characters}"
    )


# -----------------------------------------
# 8. DuckDuckGo Search Tool
# -----------------------------------------

@tool
def search_tool(query: str) -> str:
    """Search the internet for latest information and news."""

    try:
        results = DDGS().text(
            query,
            max_results=5
        )

        if not results:
            return "No search results found."

        output = []

        for item in results:

            title = item.get("title", "")
            body = item.get("body", "")
            link = item.get("href", "")

            output.append(
                f"Title: {title}\n"
                f"Information: {body}\n"
                f"URL: {link}"
            )

        return "\n\n".join(output)

    except Exception as e:
        return f"Search temporarily unavailable: {e}"


# -----------------------------------------
# 9. Add All Tools
# -----------------------------------------

tools = [
    calculator,
    wikipedia_tool,
    python_tool,
    weather_tool,
    word_count,
    search_tool
]


# -----------------------------------------
# 10. Create LangChain Agent
# -----------------------------------------

agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt=(
        "You are a helpful AI assistant. "

        "Use the available tools whenever needed. "

        "Use calculator for mathematical calculations. "

        "Use wikipedia_tool for factual information. "

        "Use python_tool for simple arithmetic expressions. "

        "Use weather_tool for current weather information. "

        "Use word_count to count words and characters. "

        "Use search_tool for internet searches and latest news. "

        "If a tool fails, explain that it is temporarily unavailable."
    )
)


# -----------------------------------------
# 11. Function for Streamlit
# -----------------------------------------

def ask_agent(question: str) -> str:

    try:

        response = agent.invoke({
            "messages": [
                {
                    "role": "user",
                    "content": question
                }
            ]
        })

        return response["messages"][-1].content

    except Exception as e:

        return f"Agent Error: {str(e)}"


# -----------------------------------------
# 12. Terminal Testing
# -----------------------------------------

if __name__ == "__main__":

    print("\n================================")
    print("        SMART AI AGENT")
    print("================================")

    print("Available Tools:")
    print("1. Calculator")
    print("2. Wikipedia")
    print("3. Python Tool")
    print("4. Weather")
    print("5. Word Count")
    print("6. DuckDuckGo Search")

    while True:

        question = input(
            "\nAsk your AI Agent (type exit to stop): "
        )

        if question.lower().strip() == "exit":
            print("AI Agent stopped.")
            break

        answer = ask_agent(question)

        print("\nAI Agent:", answer)
