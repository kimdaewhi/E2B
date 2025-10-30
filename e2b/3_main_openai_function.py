# [함수 호출을 사용하여 OpenAI와 E2B Code Interpreter 통합하기]
# pip install openai e2b-code-interpreter
import json
from openai import OpenAI
from e2b_code_interpreter import Sandbox
from dotenv import load_dotenv
import os

load_dotenv()

# Create OpenAI client
client = OpenAI()
model = "gpt-4o"

client.api_key = os.getenv("OPENAI_API_KEY")

# 메시지 정의
messages = [
    {
        "role": "user",
        "content": "'strawberry'라는 단어에 r이 몇 개 있는지 계산해 보세요."
    }
]

# Tool 정의
tools = [{
    "type": "function",
    "function": {
        "name": "execute_python",
        "description": "Jupyter Notebook 셀에서 Python 코드를 실행하고 결과를 반환합니다.",
        "parameters": {
            "type": "object",
            "properties": {
                "code": {
                    "type": "string",
                    "description": "단일 셀에서 실행할 파이썬 코드"
                }
            },
            "required": ["code"]
        }
    }
}]

# OpenAI로 텍스트 생성 요청
response = client.chat.completions.create(
    model=model,
    messages=messages,
    tools=tools,
)

# response message를 메시지 리스트에 추가
response_message = response.choices[0].message
messages.append(response_message)

# 모델에서 호출된 경우 Tool 실행
if response_message.tool_calls:
    for tool_call in response_message.tool_calls:
        if tool_call.function.name == "execute_python":
            # Create a sandbox and execute the code
            with Sandbox.create() as sandbox:
                code = json.loads(tool_call.function.arguments)['code']
                execution = sandbox.run_code(code)
                result = execution.text

            # Send the result back to the model
            messages.append({
                "role": "tool",
                "name": "execute_python",
                "content": result,
                "tool_call_id": tool_call.id,
            })

# 최종 응답 생성
final_response = client.chat.completions.create(
    model=model,
    messages=messages
)

print(final_response.choices[0].message.content)