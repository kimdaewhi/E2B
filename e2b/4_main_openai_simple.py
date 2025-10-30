# [기본 OpenAI와 E2B Code Interpreter 통합하기]
# pip install openai e2b-code-interpreter
from openai import OpenAI
from e2b_code_interpreter import Sandbox
from dotenv import load_dotenv
import os

load_dotenv()

# OpenAI 클라이언트 생성
client = OpenAI()

# OpenAI API 키 설정 (환경 변수 또는 직접 설정)
client.api_key = os.getenv("OPENAI_API_KEY")

system = "Jupyter Notebook에서 파이썬 코드를 실행할 수 있는 유용한 어시스턴트입니다. 실행할 코드만 응답하고 다른 내용은 입력하지 마세요. 코드 블록에서 백틱(\n)을 제거하세요."
prompt = "'strawberry'라는 단어에 r이 몇 개 있는지 계산해 보세요."

# OpenAI API에 메시지 전송
response = client.chat.completions.create(
    model="gpt-4o",
    messages=[
        {"role": "system", "content": system},
        {"role": "user", "content": prompt}
    ]
)

# response에서 코드 추출
code = response.choices[0].message.content
print(code)

# E2B Sandbox 내에서 코드 실행
if code:
    with Sandbox.create() as sandbox:
        execution = sandbox.run_code(code)
        result = execution.text

    print(result)