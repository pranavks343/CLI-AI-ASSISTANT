from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama",
)

persona = input("What kind of assistant do you want? ")
history = [
    {"role": "system", "content": persona}
]
while True:
    user_input=input("You :")
    if user_input=="clear":
        history=history[0:1]
        print("conversation history got cleared")
        continue
    if user_input=="quit":
        with open("history.txt","w") as f:
            for message in history:
               f.write(f"{message['role']}: {message['content']}\n")
        break
    history.append({"role":"user","content":user_input})
    response=client.chat.completions.create(
        model="llama3.2",
        messages=history
    )
    reply=response.choices[0].message.content
    history.append({"role":"assistant","content":reply})
    print(f"Assistant : {reply}")

    
    
    

