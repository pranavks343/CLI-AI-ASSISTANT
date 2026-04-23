from openai import OpenAI
import os
from datetime import datetime

persona = input("What kind of assistant do you want? ")
filename=f"chat_{datetime.now().strftime('%Y_%m_%d_%H_%M')}.txt"
history = [
    {"role": "system", "content": persona}
]

if os.path.exists(filename):
    with open(filename,"r") as f:
        for line in f.readlines():
            parts=line.strip().split(": ", 1)
            history.append({"role":parts[0],"content":parts[1]})

client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama",
)

while True:
    user_input = input("You: ").lower().strip()

    if user_input == "switch":
        persona = input("New persona: ")
        history = [{"role": "system", "content": persona}]
        print("Switched!")
        continue

    elif user_input == "clear":
        history = history[0:1]
        print("Conversation history got cleared")
        continue

    elif user_input == "quit":
        with open(filename, "w") as f:
            for message in history:
                f.write(f"{message['role']}: {message['content']}\n")
        break

    history.append({"role": "user", "content": user_input})

    response = client.chat.completions.create(
        model="llama3.2",
        messages=history
    )

    reply = response.choices[0].message.content
    history.append({"role": "assistant", "content": reply})

    print(f"Assistant: {reply}")
    print(f"Tokens Used:{response.usage.total_tokens}")
    if response.usage.total_tokens>102400:
        print("warning :80% of the token limit reached")
