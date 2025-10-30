import os
import io, base64
from dotenv import load_dotenv
from openai import OpenAI
from e2b_code_interpreter import Sandbox

load_dotenv()

# OpenAI 클라이언트 생성
client = OpenAI()

# 코드 생성을 위한 시스템/유저 프롬프트
system = (
    "당신은 Jupyter/파이썬 코드만 출력하는 어시스턴트입니다. "
    "다른 설명 없이 파이썬 코드만 출력해주세요. "
    "반드시 다음 요구사항을 준수하세요:\n"
    "코드 블록 백틱(```) 사용 금지. "
    "1) yfinance로 AAPL 최근 20거래일 종가를 가져온다.\n"
    "2) matplotlib의 Agg 백엔드를 사용해 라인 차트를 그린다.\n"
    "3) x축은 날짜(YYYY-MM-DD), y축은 종가로 설정한다.\n"
    "4) 그림은 'aapl_20d_close.png' 파일로 저장한다.\n"
    "5) 마지막에 print('SAVED:', 절대경로) 형태로 저장 경로를 출력한다.\n"
    "6) 모든 필요한 import와 설치 가이드는 코드 안에서 처리하지 말고, "
    "   실행 시 필요한 패키지는 import 수준에서만 사용한다.(예: import yfinance as yf)."
)

user_prompt = (
    "애플(AAPL) 최근 20일 종가를 조회해서 라인 차트로 그리고 "
    "'aapl_20d_close.png' 파일로 저장한 뒤, 저장 경로를 "
    "print('SAVED:', 절대경로) 형태로 출력해주세요."
)

# OpenAI에 파이썬 코드 생성 요청
resp = client.chat.completions.create(
    model="gpt-4o",
    messages=[
        {"role": "system", "content": system},
        {"role": "user", "content": user_prompt},
    ],
)

code = resp.choices[0].message.content
print("=== Generated Code ===")
print(code)
print("======================")

# E2B 샌드박스에서 코드 실행
if code:
    sbx = Sandbox.create()  # ← with 사용 X (살려두기 위함)
    print(f"[INFO] Sandbox ID: {sbx.sandbox_id}")

    # 1) 필요한 패키지 설치 (동기 실행: 반환 시 완료 상태)
    install = sbx.commands.run("pip install -q yfinance pandas matplotlib mplfinance")
    if install.stderr:
        print("pip install stderr:")
        print(install.stderr)

    # 2) 생성된 'code' 문자열을 샌드박스에 업로드
    sbx.files.write("/home/user/script.py", io.BytesIO(code.encode("utf-8")))

    # 3) 업로드한 스크립트 실행 (동기)
    run = sbx.commands.run("python /home/user/script.py")
    if run.stdout:
        print("=== STDOUT (first 50) ===")
        print("\n".join(run.stdout.splitlines()[:50]))
    if run.stderr:
        print("=== STDERR (first 50) ===")
        print("\n".join(run.stderr.splitlines()[:50]))

    # 4) 샌드박스 내 생성된 이미지 파일을 로컬로 다운로드
    remote_png = "/home/user/aapl_20d_close.png"

    try:
        data = sbx.files.read(remote_png)  # 일부 환경: bytes, 일부 환경: str
        if isinstance(data, str):
            # 샌드박스 쪽에서 base64로 인코딩해서 가져오는 경우 처리
            b64 = sbx.commands.run(
                "python - << 'PY'\n"
                "import base64, sys\n"
                "with open(r'''/home/user/aapl_20d_close.png''', 'rb') as f:\n"
                "    sys.stdout.write(base64.b64encode(f.read()).decode('ascii'))\n"
                "PY"
            )
            data = base64.b64decode(b64.stdout or "")
    except Exception as e:
        # base64 인코딩 경로 재시도
        b64 = sbx.commands.run(
            "python - << 'PY'\n"
            "import base64, sys\n"
            "with open(r'''/home/user/aapl_20d_close.png''', 'rb') as f:\n"
            "    sys.stdout.write(base64.b64encode(f.read()).decode('ascii'))\n"
            "PY"
        )
        data = base64.b64decode(b64.stdout or b"")

    with open("aapl_20d_close.png", "wb") as f:
        f.write(data)

    print("[OK] 샌드박스 '/home/user/aapl_20d_close.png' → 로컬 'aapl_20d_close.png' 저장 완료")

