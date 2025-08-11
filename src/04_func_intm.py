import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI()


# ===================
# Tools

my_flight = []


def get_flight_schedules(origin: str, destination: str):
    print(f"Get flight schedule for {origin} to {destination}")
    schedule = [
        {
            "flight_number": "AA123",
            "origin": "JAKARTA",
            "destination": "TOKYO",
            "departure_time": "2025-08-15 10:00",
            "arrival_time": "2025-08-15 14:00",
        },
        {
            "flight_number": "AA456",
            "origin": "JAKARTA",
            "destination": "TOKYO",
            "departure_time": "2025-08-15 16:00",
            "arrival_time": "2025-08-15 20:00",
        },
        {
            "flight_number": "AA789",
            "origin": "JAKARTA",
            "destination": "THAILAND",
            "departure_time": "2025-08-15 22:00",
            "arrival_time": "2025-08-16 02:00",
        },
        {
            "flight_number": "AA101",
            "origin": "JAKARTA",
            "destination": "SINGAPORE",
            "departure_time": "2025-08-16 04:00",
            "arrival_time": "2025-08-16 08:00",
        },
    ]
    return json.dumps(schedule)


def book_flight(flight_number: str):
    my_flight.append(flight_number)
    return f"Book flight {flight_number} Successfully"


# ===================

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_flight_schedules",
            "description": "Get the flight schedules from origin to destination",
            "parameters": {
                "type": "object",
                "properties": {
                    "origin": {
                        "type": "string",
                        "description": "The origin city",
                    },
                    "destination": {
                        "type": "string",
                        "description": "The destination city",
                    },
                },
                "required": ["origin", "destination"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "book_flight",
            "description": "Book a flight",
            "parameters": {
                "type": "object",
                "properties": {
                    "flight_number": {
                        "type": "string",
                        "description": "The flight number",
                    },
                },
                "required": ["flight_number"],
            },
        },
    },
]

SYSTEM_PROMPT = """
You are travel assistant, you can help user to book flight and get flight schedule!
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
                if function_name == "get_flight_schedules":
                    schedule = get_flight_schedules(
                        function_args["origin"], function_args["destination"]
                    )
                    messages.append(
                        {
                            "role": "tool",
                            "content": schedule,
                            "tool_call_id": tool.id,
                        }
                    )
                elif function_name == "book_flight":
                    result = book_flight(function_args["flight_number"])
                    messages.append(
                        {
                            "role": "tool",
                            "content": result,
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

        print("---" * 20)
        print(my_flight)
        print("---" * 20)


if __name__ == "__main__":
    main()
