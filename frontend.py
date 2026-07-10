from httpx import post, get
from pathlib import Path
from dotenv import find_dotenv, set_key
from sys import argv

dot_env = find_dotenv()
if len(argv) == 3:
    set_key(dotenv_path=dot_env, key_to_set="PTE_VERSION", value_to_set=f"{argv[1]}")
    p = Path(f"./submission/{argv[2]}")
    with p.open(mode='r+b') as file:
        files = {'file': file}
        post = post("http://localhost:8000/sub", files=files)

    print(post.text)
    r = get("http://localhost:8000/results")
    print(r.text)
else:
    print("Incorrect number of arguments given. Please give <Assignment Name> <Path to Submission File>")