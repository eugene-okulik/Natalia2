import requests
import json
import os

from openai import OpenAI


TOKEN = ""
MODEL = "glm-flash"
FULL_URL = 'https://openwebui.ai.bpcbt.com/api/v1/chat/completions'
URL = 'https://openwebui.ai.bpcbt.com/api/v1'

client = OpenAI(base_url=URL, api_key=TOKEN)

tools = [
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read and return the full content of a file.",
            "parameters": {
                "type": "object",
                "properties": {"path": {"type": "string", "description": "File path"}},
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "File path"},
                    "content": {"type": "string", "description": "File content"}
                },
                "required": ["path", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "find_file",
            "parameters": {
                "type": "object",
                "properties": {
                    "file": {"type": "string", "description": "File name"}
                },
                "required": ["file"]
            }
        }
    }
]


def read_file(path: str) -> str:
    with open(path, encoding="utf-8") as f:
        return f.read()


def write_file(path: str, content: str) -> str:
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return f"Saved {len(content)} characters to {path}"


def find_file(file: str) -> str:
    for root, dirs, files in os.walk("C:\\"):
        for f in files:
            if file == f:
                return f"File {file} has been found: {os.path.join(root, f)}"
    return f"File {file} is not found"


def call_llm(messages):
    return client.chat.completions.create(model=MODEL, messages=messages, tools=tools)


context = []

while True:
    question = input('Your question: ')
    context.append({'role': 'user', 'content': question})

    response = call_llm(context)
    print("=" * 20)
    #print(response.json())
    print(context)
    print("=" * 20)
    message = response.choices[0].message
    answer = message.content
    if answer:
        context.append({'role': 'assistant', 'content': answer})
    tool_call = message.tool_calls
    if tool_call:
        call = tool_call[0]
        context.append({'role': "assistant", "content": f"Call function:{call.function.name} "
                                                        f"with args {call.function.arguments}"})
        function_name = call.function.name
        args = json.loads(call.function.arguments)
        result = ''
        if function_name == "read_file":
            result = read_file(**args)
        elif function_name == "write_file":
            result = write_file(**args)
        elif function_name == "find_file":
            result = find_file(**args)
        context.append({"role": "tool", "content": result, "tool_call_id": call.id})
        print(result)
    print(answer)
