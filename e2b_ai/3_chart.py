import base64
from e2b_code_interpreter import Sandbox
from dotenv import load_dotenv
load_dotenv()


code_to_run = """
import matplotlib.pyplot as plt

plt.plot([1, 2, 3, 4])
plt.ylabel('some numbers')
plt.show()
"""

sandbox = Sandbox.create()

# 샌드박스 내에서 코드 실행(text 기반)
execution = sandbox.run_code(code_to_run)

# `plt.show()`로 생성된 차트 결과 가져오기
first_result = execution.results[0]

if first_result.png:
    # 다음은 base64 형식의 PNG 이미지를 파일로 저장하는 간단한 Python 코드입니다
    with open('chart.png', 'wb') as f:
        f.write(base64.b64decode(first_result.png))
        print('Chart saved as chart.png')