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

def add_image():
    with httpx.Client(transport=transport, base_url=url, headers=auth_header) as client:
        c = client.post("/images/create",
                    params={
                        "fromImage": "leviaj/pte:test1"
                    })

        print(c)

def list_image():
    with httpx.Client(transport=transport, base_url=url, headers=auth_header) as client:
        c = client.get("/images/json")

        print(c)

        content = c.json()

        for i in content:
          print(i)
          print("\n")

def run_contianer(image: str, fHash: str, slu_name: str):
    with httpx.Client(transport=transport, base_url=url, headers=auth_header) as client:
        c = client.post("/containers/create",
                        json={
                            "Image":"leviaj/pte:test1",
                            "ENV":[f"IMAGE={image}", 
                                   f"HASH={fHash}",
                                   f"SLU_NAME={slu_name}"],
                            "HostConfig":{
                                "UsernsMode":""
                            }  
                        }
                        )
        id = c.json()["Id"]

        client.post(f"/containers/{id}/start")

        client.post(f"/containers/{id}/wait")

        client.delete(f"/containers/{id}")

def list_con():
    with httpx.Client(transport=transport, base_url=url, headers=auth_header) as client:
        c = client.get("/containers/json",
                       params={
                           "all":"True"
                       })

        print(c)

        content = c.json()

        for i in content:
          print(i)
          print("\n")


