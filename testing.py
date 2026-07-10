import httpx
import json
import base64
import dotenv

transport = httpx.HTTPTransport(uds="/var/run/docker.sock")
client = httpx.Client(transport=transport)
dot_env = find_dotenv()
token =
payload = {
    "idenitytoken":
}
r = client.post("http://docker/auth", json=payload)
print(r)
print(r.json())

print("hello")