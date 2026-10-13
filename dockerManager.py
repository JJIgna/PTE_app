import base64
import json

import dotenv
import httpx

dot_env = dotenv.find_dotenv()
token = dotenv.get_key(dot_env, "DOCKER_CRED")

cred = {
    "username": "leviaj",
    "password": token,
    "serveraddress": "https://index.docker.io/v1/",
}

auth = base64.b64encode(json.dumps(cred).encode()).decode()
auth_header = {"X-Registry-Auth": auth}

transport = httpx.HTTPTransport(uds="/var/run/docker.sock")
url = "http://docker"

def add_image(image: str):
    with httpx.Client(transport=transport, base_url=url, headers=auth_header) as client:
        client.post("/images/create",
                    json={
                        "fromImage": image
                    })

def run_container():
    with httpx.Client(transport=transport, base_url=url, headers=auth_header) as client:
        c = client.post(
            "/containers/create",
            json={
                "Image": "leviaj/pte:arm",
                "HostConfig": {
                    "Binds": [
                        "/home/jjigna23/summer26/PTE_app/submission:/autograder/submission",
                        "/home/jjigna23/summer26/PTE_app/results:/autograder/results",
                    ]
                },
            },
        )
        print(c)
        cid = c.json()["Id"]

        with client.stream("POST", f"/containers/{cid}/start") as s:
            print(s)
            for line in s.iter_lines():
                print(line)

        w = client.post(f"/containers/{cid}/wait")
        print(w)
        print(w.json())

        d = client.delete(f"/containers/{cid}")
        print(d)

        return 0
