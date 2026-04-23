from openai import OpenAI
import os
from datetime import datetime
import json


with open("config.json") as f:
    config = json.load(f)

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
    base_url=config["base_url"],
    api_key="ollama",
)

current_model = config["model"]

while True:
    user_input = input("You: ").lower().strip()
    if user_input == "model":
        current_model=input("please input the model llama3.2:latest or mistral:latest :")
        print(f"model switched to {current_model}")
        continue

    elif user_input == "switch":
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
        model=current_model,
        messages=history,
        stream=True
    )

    reply = ""
    print(f"Assistant: ")
    for chunk in response:
      text = chunk.choices[0].delta.content
      if text is not None:
        print(text, end="", flush=True)
        reply += text
    print() 

    history.append({"role": "assistant", "content": reply})
    

    if len(history) > config["max_history"]:
       old_messages = history[1:6]
       summary_response = client.chat.completions.create(
        model=current_model,
        messages=[
            {"role": "user", "content": f"Summarize briefly: {old_messages}"}
        ]
        )
       summary_text = summary_response.choices[0].message.content        
       summary_message = {"role": "system", "content": f"Previous summary: {summary_text}"} 
       history = [history[0]] + [summary_message] + history[6:]         
    # print(f"Tokens Used:{response.usage.total_tokens}")
    # if response.usage.total_tokens>config["token_warning"]:
    #     print("warning :80% of the token limit reached")

