from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI()


def main():
    messages = []

    while True:
        user_input = input("User: ")

        # Sliding Window
        if len(messages) > 5:
            messages = messages[-5:]

        messages.append({"role": "user", "content": user_input})
        # Summarizing Sliding Window
        # if len(messages) > 5:
        #     summary_messages = [
        #         {"role": "system", "content": "You are conversation summarizer, Please summarize this context and provide concise summarize for future references."},
        #         *messages,
        #         {"role": "user", "content": "Summarize the conversation so far."}
        #     ]
        #     summary_response = client.chat.completions.create(
        #         model="gpt-4.1",
        #         messages=summary_messages
        #     )
        #     summary = summary_response.choices[0].message
        #     messages = [{ "role": "system", "content": f"You are helpful assistant, here is previous summarized conversation history {summary}" }] + messages[-5:]

        response = client.chat.completions.create(model="gpt-4.1", messages=messages)
        answer = response.choices[0].message
        messages.append(answer)
        print(answer.content)

        print("---" * 20)
        print(messages)
        print("---" * 20)


if __name__ == "__main__":
    main()
