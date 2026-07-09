from httpx import post, get
from pathlib import Path
from dotenv import find_dotenv, set_key

# p = Path("./submission/submission.sql")
# with p.open(mode='r+b') as file:
#     files = {'file': file}
#     post = post("http://localhost:8000/sub", files=files)
#
# print(post.text)
#
# r = get("http://localhost:8000/results")
#
# print(r.text)

dot_env = find_dotenv()
i= input("give")
