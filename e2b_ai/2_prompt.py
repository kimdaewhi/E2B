import base64
import json
import sys
# from anthropic import Anthropic
from openai import OpenAI
from e2b_code_interpreter import Sandbox
from dotenv import load_dotenv
load_dotenv()


sbx = Sandbox.create()

# DataSet 파일 샌드박스에 업로드
dataset_path_in_sandbox = ""
with open("dataset.csv", "rb") as f:
    dataset_path_in_sandbox = sbx.files.write("dataset.csv", f)


# AI Model이 생성한 코드를 샌드박스 내에서 실행 후 결과 반환
def run_ai_generated_code(ai_generated_code: str):
    print('Running the code in the sandbox....')
    execution = sbx.run_code(ai_generated_code)
    print('Code execution finished!')
    print(execution)
    
    if execution.error:
        print('AI-generated code had an error.')
        print(execution.error.name)
        print(execution.error.value)
        print(execution.error.traceback)
        sys.exit(1)
    
    # 모든 결과를 반복하고 차트를 나타낼 png 파일을 구체적으로 확인
    result_idx = 0
    for result in execution.results:
        if result.png:
            # png를 파일로 저장
            # png는 base64 형식으로 인코딩되어 있으므로 디코딩이 필요
            with open(f'chart-{result_idx}.png', 'wb') as f:
                f.write(base64.b64decode(result.png))
            print(f'Chart saved to chart-{result_idx}.png')
            result_idx += 1


# user prompt 정의
prompt = f"""
You are a Python data analyst. 
I uploaded a CSV with ~10k movies at this absolute path:
DATASET_PATH = "{dataset_path_in_sandbox}"

Columns:
- id (int), original_language (str), original_title (str), overview (str),
  popularity (float), release_date (yyyy-mm-dd as string), title (str),
  vote_average (float 0–10), vote_count (int)

Task:
- Analyze how the viewers' vote average changed over years and produce a clean chart.

Strict requirements:
1) Load the CSV with pandas using the exact path in DATASET_PATH.
   - Use dtype={{'release_date': 'string'}}, low_memory=False.
   - Convert release_date with: pd.to_datetime(..., errors="coerce"); then drop rows with NaT or missing vote_average.
   - Create column year = release_date.dt.year.

2) Use a **weighted average by vote_count** per year:
   - For each year, compute: weighted_mean = sum(vote_average * vote_count) / sum(vote_count).
   - Also compute: n_movies (count) and total_votes = sum(vote_count).
   - Drop years where n_movies < 10 OR total_votes < 2000 (to avoid noisy, sparse years).

3) Smooth the curve:
   - Add a 3-year centered rolling **weighted** mean as "weighted_mean_3yr".

4) Plot:
   - One figure with two axes: 
     - Primary y-axis: line of weighted_mean_3yr (marker='o').
     - Secondary y-axis: bar chart of total_votes by year (alpha≈0.3).
   - X ticks every 5 years using matplotlib.dates.YearLocator(base=5) or range logic.
   - Rotate x labels 45°, enable a light grid, apply tight_layout.
   - Title: "Weighted Average Vote by Year (3-year rolling)"; 
     y-labels: "Avg vote (0~10)" and "Total votes".
   - Save to 'vote_avg_by_year.png'. Do NOT call plt.show() in headless environments.

5) Print a short summary:
   - First/last year in the final series, number of years plotted, min/median/max of weighted_mean_3yr, overall trend direction.

Return ONLY runnable Python code (no explanations). 
"""

""" 📖 번역
당신은 파이썬 데이터 분석가입니다.  
저는 약 10,000편의 영화가 담긴 CSV 파일을 업로드했습니다. 이 파일의 절대 경로는 다음과 같습니다:
DATASET_PATH = "{dataset_path_in_sandbox}"

컬럼(Columns):
- id (정수), original_language (문자열), original_title (문자열), overview (문자열),
  popularity (실수), release_date (문자열, yyyy-mm-dd 형식), title (문자열),
  vote_average (실수 0–10), vote_count (정수)

작업(Task):
- 시청자들의 평균 평점(vote_average)이 연도별로 어떻게 변화했는지 분석하고 깔끔한 차트를 만들어주세요.

엄격한 요구사항(Strict requirements):

1) Pandas를 사용해 DATASET_PATH의 CSV 파일을 정확히 불러오세요.
   - dtype={'release_date': 'string'}, low_memory=False 옵션을 사용하세요.
   - release_date 컬럼은 pd.to_datetime(..., errors="coerce")로 변환하고,
     NaT 또는 vote_average가 누락된 행은 삭제하세요.
   - release_date.dt.year를 사용해 ‘year’ 컬럼을 생성하세요.

2) 연도별로 **vote_count를 가중치로 한 가중평균(weighted average)** 을 계산하세요.
   - 각 연도에 대해 다음을 계산합니다:
     weighted_mean = sum(vote_average * vote_count) / sum(vote_count)
   - 추가로 다음도 계산하세요:
     n_movies (해당 연도의 영화 개수), total_votes = sum(vote_count)
   - 데이터가 희소하거나 잡음이 많은 연도를 피하기 위해,
     n_movies < 10 또는 total_votes < 2000인 연도는 제외하세요.

3) 추세를 부드럽게 하세요(Smooth the curve):
   - "weighted_mean_3yr"라는 이름의 **3년 중심 이동 가중평균(3-year centered rolling weighted mean)** 컬럼을 추가하세요.

4) 시각화(Plot):
   - 하나의 Figure에 두 개의 y축을 만드세요.
     - 첫 번째(왼쪽) y축: weighted_mean_3yr 라인을 marker='o'로 표시합니다.
     - 두 번째(오른쪽) y축: total_votes를 연도별로 bar 차트(alpha≈0.3)로 표시합니다.
   - X축은 matplotlib.dates.YearLocator(base=5) 또는 range 로직을 이용해 5년 단위로 표시합니다.
   - X축 라벨은 45도 회전, 격자(grid)는 밝게, tight_layout 적용.
   - 제목: "Weighted Average Vote by Year (3-year rolling)"
   - y축 라벨: 왼쪽 "Avg vote (0~10)", 오른쪽 "Total votes"
   - 결과를 'vote_avg_by_year.png'로 저장하고, headless 환경에서는 plt.show()를 호출하지 마세요.

5) 짧은 요약문을 출력하세요(Print a short summary):
   - 최종 시리즈의 첫 연도 / 마지막 연도, 플로팅된 연도 수,
     weighted_mean_3yr의 최소값/중앙값/최대값, 그리고 전체적인 추세 방향을 출력하세요.

출력 형식(Output):
- **설명 없이 실행 가능한 순수 Python 코드만 반환하세요.**

"""


openai = OpenAI()

# 1) 도구(함수) 스펙 정의: Anthropic의 tools → OpenAI의 tools 형식
tools = [
    {
        "type": "function",
        "function": {
            "name": "run_python_code",
            "description": "Run Python Code",
            "parameters": {
                "type": "object",
                "properties": {
                    "code": {
                        "type": "string",
                        "description": "The Python code to run."
                    }
                },
                "required": ["code"]
            },
        },
    }
]
# 2) 메시지 생성 호출
resp = openai.chat.completions.create(
    model="gpt-4o-mini",   # 계정에 맞게 변경 가능: gpt-4o / o4-mini 등
    temperature=0.2,
    messages=[
        {"role": "system", "content": "You write clean, runnable Python only."},
        {"role": "user", "content": prompt},
    ],
    tools=tools,
    tool_choice="auto",
    max_tokens=1024,
)

msg = resp.choices[0].message


# 3) 도구 호출 파싱 & 실행: Anthropic의 content_block → OpenAI의 tool_calls
if msg.tool_calls:
    for tc in msg.tool_calls:
        if tc.function.name == "run_python_code":
            args = json.loads(tc.function.arguments or "{}")
            code = args.get("code", "")
            print("Will run following code in the sandbox")
            print(code)
            run_ai_generated_code(code)
else:
    # 도구 호출 없이 코드 본문을 직접 반환하는 경우 대비(가끔 모델이 바로 코드만 줌)
    code = (msg.content or "").strip()
    if code:
        print("Will run following code in the sandbox", code)
        run_ai_generated_code(code)
    else:
        print("No code returned from the model.")