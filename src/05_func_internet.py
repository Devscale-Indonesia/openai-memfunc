import json
from openai import OpenAI
from dotenv import load_dotenv
from tavily import TavilyClient

load_dotenv()

client = OpenAI()
tavily_client = TavilyClient()


# ===================
# Tools
def search_internet(query: str):
    response = tavily_client.search(query=query, include_raw_content="markdown")
    return json.dumps(response.get("results"))

# ===================

tools = [
    {
        "type": "function",
        "function": {
            "name": "search_internet",
            "description": "Search the internet for the given query",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The query to search for",
                    },
                },
                "required": ["query"],
            },
        },
    },
]

SYSTEM_PROMPT = """
You are a helpful assistant, you can help user to search the internet for the given query!
"""


def main():
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
    ]

    while True:
        user_input = input("User: ")
        messages.append({"role": "user", "content": user_input})
        response = client.chat.completions.create(
            model="gpt-4.1",
            messages=messages,
            tools=tools,
            tool_choice="auto",
        )
        answer = response.choices[0].message
        messages.append(answer)
        if answer.tool_calls:
            for tool in answer.tool_calls:
                function_name = tool.function.name
                function_args = json.loads(tool.function.arguments)
                if function_name == "search_internet":
                    schedule = search_internet(function_args["query"])
                    messages.append(
                        {
                            "role": "tool",
                            "content": schedule,
                            "tool_call_id": tool.id,
                        }
                    )

            response = client.chat.completions.create(
                model="gpt-4.1",
                messages=messages,
                tools=tools,
                tool_choice="auto",
            )
            answer = response.choices[0].message
            messages.append(answer)
            print(answer.content)
        else:
            print(answer.content)


if __name__ == "__main__":
    main()
