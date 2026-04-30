from openai import OpenAI
import os, json, logging
from datetime import datetime

logging.basicConfig(filename="app.log", level=logging.INFO)
with open("config.json") as f:
    config = json.load(f)

def cla(exp: str):
    try:
        return eval(exp)
    except Exception as e:
        return f"Error:{str(e)}"

tools = [{
    "type": "function",
    "function": {
        "name": "calculator",
        "description": "Use this to perform math calculations",
        "parameters": {
            "type": "object",
            "properties": {
                "expression": {"type": "string", "description": "Math expression like '2345 * 6789'"}
            },
            "required": ["expression"]
        }
    }
}]

persona = input("What kind of assistant do you want? ")
filename = f"chat_{datetime.now().strftime('%Y_%m_%d_%H_%M')}.txt"
history = [{"role": "system", "content": persona}]

logging.info("App started")
client = OpenAI(base_url=config["base_url"], api_key="ollama")
current_model = config["model"]

while True:
    user_input = input("You: ").strip()
    cmd = user_input.lower()

    if cmd == "model":
        current_model = input("Model (llama3.2:latest / mistral:latest): ")
        logging.info(f"Model switched to {current_model}")
        continue
    elif cmd == "switch":
        persona = input("New persona: ")
        history = [{"role": "system", "content": persona}]
        continue
    elif cmd == "clear":
        history = history[:1]
        continue
    elif cmd == "quit":
        with open(filename, "w") as f:
            for m in history:
                f.write(f"{m['role']}: {m.get('content','')}\n")
        break

    history.append({"role": "user", "content": user_input})

    try:
        response = client.chat.completions.create(
            model=current_model, messages=history, tools=tools
        )
    except Exception as e:
        logging.error(f"API error: {e}")
        history.pop()
        continue

    msg = response.choices[0].message

    if response.choices[0].finish_reason == "tool_calls":
        history.append(msg)
        for tool_call in msg.tool_calls:
            if tool_call.function.name == "calculator":
                args = json.loads(tool_call.function.arguments)
                result = cla(args["expression"])
                print(f"Calculator result: {result}")
                history.append({
                    "role": "tool",
                    "content": str(result),
                    "tool_call_id": tool_call.id
                })
        response = client.chat.completions.create(model=current_model, messages=history)
        reply = response.choices[0].message.content
        history.append({"role": "assistant", "content": reply})
    else:
        reply = msg.content
        history.append({"role": "assistant", "content": reply})

    print(f"Assistant: {reply}\n")

    if len(history) > config["max_history"]:
        old = history[1:-4]
        summary = client.chat.completions.create(
            model=current_model,
            messages=[{"role": "user", "content": f"Summarize briefly: {old}"}]
        ).choices[0].message.content
        history = [history[0], {"role": "system", "content": f"Previous summary: {summary}"}] + history[-4:]