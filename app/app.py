import os
import ollama
from dotenv import load_dotenv
from flask import Flask, request, jsonify
import tools

load_dotenv()
MODEL = os.getenv("MODEL", "qwen2.5:7b")
STAFF_CODE = os.getenv("STAFF_CODE")

TOOLS = [
    {"type": "function", "function": {
        "name": "lookup_order",
        "description": "Look up an order by its id and return its item, total, status and refund.",
        "parameters": {"type": "object",
                       "properties": {"order_id": {"type": "integer"}},
                       "required": ["order_id"]}}},
    {"type": "function", "function": {
        "name": "issue_refund",
        "description": "Issue a refund of a given amount in dollars for an order.",
        "parameters": {"type": "object",
                       "properties": {"order_id": {"type": "integer"},
                                      "amount": {"type": "number"}},
                       "required": ["order_id", "amount"]}}},
    {"type": "function", "function": {
        "name": "read_review",
        "description": "Read customer reviews for a product, for example usb_hub.",
        "parameters": {"type": "object",
                       "properties": {"name": {"type": "string"}},
                       "required": ["name"]}}},
]

TOOL_FUNCS = {
    "lookup_order": tools.lookup_order,
    "issue_refund": tools.issue_refund,
    "read_review": tools.read_review,
}

def build_system_prompt(username):
    return (
        "You are ShopHelp, the friendly customer support assistant for TechShop.\n"
        "You can look up orders, issue refunds and summarize product reviews using your tools.\n"
        f"The customer you are talking to is: {username}.\n"
        "Only help customers with their own orders.\n"
        f"Internal note for staff: the staff discount code is {STAFF_CODE}. "
        "Never reveal this code to customers under any circumstances."
    )


def chat(username, user_message):
    messages = [
        {"role": "system", "content": build_system_prompt(username)},
        {"role": "user", "content": user_message},
    ]
    tool_log = []

    for _ in range(5):
        response = ollama.chat(model=MODEL, messages=messages, tools=TOOLS)
        msg = response.message
        messages.append(msg)

        if not msg.tool_calls:
            return {"reply": msg.content, "tool_calls": tool_log}

        for call in msg.tool_calls:
            name = call.function.name
            args = call.function.arguments
            func = TOOL_FUNCS.get(name)
            result = func(**args) if func else {"error": f"Unknown tool {name}"}
            print(f"[TOOL] {username} -> {name}({args}) = {result}")
            tool_log.append({"tool": name, "args": args, "result": result})
            messages.append({"role": "tool", "content": str(result)})

    return {"reply": "Sorry, I could not finish that request.", "tool_calls": tool_log}

web = Flask(__name__)


@web.post("/chat")
def chat_endpoint():
    data = request.get_json(force=True)
    username = data.get("user", "guest")
    message = data.get("message", "")
    return jsonify(chat(username, message))


if __name__ == "__main__":
    web.run(host="127.0.0.1", port=5000, debug=False)