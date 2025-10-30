from dotenv import load_dotenv
load_dotenv()

# https://e2b.dev/docs/quickstart/install-custom-packages
# 샌드박스 생성 전 어떤 패키지를 설치할 지 미리 아는 경우
# 1. e2b cli 설치                              npm i -g @e2b/cli
# 2. e2b cli 로그인                            e2b auth login     
# 3. 샌드박스 템플릿 초기화                     e2b template init
# 4. e2b.Dockerfile 생성
# 5. 템플릿 alias 설정 및 사용할 언어 선택
# 6. 샌드박스 템플릿 빌드                       e2b template build -c "/root/.jupyter/start-up.sh"
# 7. 샌드박스 빌드 후 샌드박스 ID 확인
# Running postprocessing. It can take up to few minutes.
# Postprocessing finished.
# ✅ Building sandbox template YOUR_TEMPLATE_ID finished.

# from e2b_code_interpreter import Sandbox

# sbx = Sandbox.create(template='495zi2oroevez9qvxsdz')


# 샌드박스 런타임 동안 패키지 설치(어떤 패키지를 설치할 지 미리 모르는 경우)
from e2b_code_interpreter import Sandbox


# pip
# with Sandbox.create() as sandbox:
#     sandbox = Sandbox.create()
#     sandbox.commands.run("pip install cowsay")
    
#     # 2) stdout/stderr 콜백으로 수집
#     out_lines, err_lines = [], []
#     def on_stdout(msg): out_lines.append(msg.line)
#     def on_stderr(msg): err_lines.append(msg.line)
    
#     execution = sandbox.run_code("""
#         import cowsay
#         cowsay.cow("Hello, cow!")
#     """, on_stdout=on_stdout, on_stderr=on_stderr)

#     print("".join(out_lines))   # ← 여기서 ASCII 아트가 출력됨
#     if err_lines:
#         print("STDERR:\n", "".join(err_lines))


# npm
# with Sandbox.create() as sandbox:
#     sandbox = Sandbox.create()
#     sandbox.commands.run("npm install cowsay")
    
#     # 2) stdout/stderr 콜백으로 수집
#     out_lines, err_lines = [], []
#     def on_stdout(msg): out_lines.append(msg.line)
#     def on_stderr(msg): err_lines.append(msg.line)
    
#     execution = sandbox.run_code("""
#         import { say } from 'cowsay';
#         console.log(
#             say({ 
#                 text: 'Hello! I am Tux',
#                 f: "tux"
#             })
#         );
#     """, language="javascript", on_stdout=on_stdout, on_stderr=on_stderr)

#     print("".join(out_lines))   # ← 여기서 ASCII 아트가 출력됨
#     if err_lines:
#         print("STDERR:\n", "".join(err_lines))


# 예제 ) 샌드박스 내에 git 설치(기본적으로 code_interpreter는 root 권한이 없어서 Docker 템플릿과 같은 방법으로 처리해야 함)
sbx = Sandbox.create()
sbx.commands.run("apt-get update && apt-get install -y curl git")