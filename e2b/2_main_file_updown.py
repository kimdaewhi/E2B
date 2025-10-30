# [SandBox에 로컬 파일 업/다운로드하기]
# ⚠️ 흠... 파일이 하나씩밖에 안올라가는데? 만약 파일을 여러개 올리면 파일 개수만큼 샌드박스가 생성됨...add()
from e2b_code_interpreter import Sandbox
from dotenv import load_dotenv
import os

load_dotenv()

sbx = Sandbox.create()

# 현재 작업 디렉토리를 기준으로 로컬 파일을 읽습니다
# 공식 문서에는 각 파일을 따로 업로드해야 한다고 나와있음.
with open("3_체르마트마을.jpg", "rb") as file:
    # 샌드박스에 파일을 절대 경로 '/home/user/my-file'로 업로드합니다.
    sbx.files.write("/home/user/my-file", file)



content = sbx.files.read('/home/user/my-file')
# 현재 작업 디렉토리를 기준으로 로컬 경로에 파일을 다운로드합니다
with open('local', 'w') as file:
    file.write(content)