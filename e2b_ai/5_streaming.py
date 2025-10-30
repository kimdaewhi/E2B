from e2b_code_interpreter import Sandbox
from dotenv import load_dotenv
load_dotenv()

# 스트리밍의 의미?
# 코드가 출력되는 즉시 실시간으로 출력 결과를 받을 수 있음
code_to_run = """
import matplotlib.pyplot as plt

# Prepare data
categories = ['Category A', 'Category B', 'Category C', 'Category D']
values = [10, 20, 15, 25]

# Create and customize the bar chart
plt.figure(figsize=(10, 6))
plt.bar(categories, values, color='green')
plt.xlabel('Categories')
plt.ylabel('Values')
plt.title('Values by Category')

# Display the chart
plt.show()
"""

sandbox = Sandbox.create()
sandbox.run_code(
    code_to_run,
    on_result=lambda result: print('result:', result),
)