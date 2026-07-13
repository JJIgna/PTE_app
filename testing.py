import httpx
import json
import base64
import dotenv

# set up client
# credentials
dot_env = dotenv.find_dotenv()
token = dotenv.get_key(dot_env, 'DOCKER_CRED')
cred = {
    "username": "leviaj",
    "password": token,
    "serveraddress": "https://index.docker.io/v1/"
}
auth = base64.b64encode(json.dumps(cred).encode()).decode()
auth_header = {"X-Registry-Auth": auth}

transport = httpx.HTTPTransport(uds="/var/run/docker.sock")
with httpx.Client(transport=transport, base_url="http://docker", headers={"X-Registry-Auth": auth}) as client:



    # payload
    payload_image = {
        "fromImage": "leviaj/pte:app_test",
        "fromSrc": "https://hub.docker.com/repository/docker/leviaj/pte"
    }

    payload_container = {
        "Image": "sha256:72ba646b4f39fe04bb6fee2500566700366bd56b1d9bb174f2baf126d9439ff9",
        "HostConfig": {
            "Binds": [
                "/home/jjign/linux_dev/PTE_app/submission:/autograder/submission",
                "/home/jjign/linux_dev/PTE_app/results:/autograder/results"
            ]
        }
    }

    #with client.stream("POST", "/images/create", params=payload_image) as p:
     #   print(p)
      #  for line in p.iter_lines():
       #     print(line)

    #d = client.delete("/images/",
    #                  headers=auth_header)

    #g = client.get("/images/json", headers=auth_header)
    #print(g)
    #print(g.json())

    #c = client.post("/containers/create", json=payload_container)
    #print(c)
    #print(c.json())

    #with client.stream("Post", "/containers/1a0a7694d46369e87edbcae0908c88079fcabdadcf3b34032fde7702e15717df/start") as c1:
     #   print(c1)
      #  for line in c1.iter_lines():
       #     print(line)

    #with client.stream("Post", "/containers/1a0a7694d46369e87edbcae0908c88079fcabdadcf3b34032fde7702e15717df/stop") as c1:
     #   print(c1)
      #  for line in c1.iter_lines():
       #     print(line)

    #s = client.delete("/containers/1a0a7694d46369e87edbcae0908c88079fcabdadcf3b34032fde7702e15717df")
    #print(s)