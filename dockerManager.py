"""
Docker Manager
Jai-Jai Ignac

This file allows the API to interact with the Docker Daemon through HTTP requests
"""

import base64
import json

import dotenv
import httpx

dot_env = dotenv.find_dotenv()
token = dotenv.get_key(dot_env, "DOCKER_CRED")

# credidentionals feed to Daemon
cred = {
    "username": "leviaj",
    "password": token,
    "serveraddress": "https://index.docker.io/v1/",
}

# set up of auth header
auth = base64.b64encode(json.dumps(cred).encode()).decode()
auth_header = {"X-Registry-Auth": auth}

# location of and basic url to use
transport = httpx.HTTPTransport(uds="/var/run/docker.sock")
url = "http://docker"


def run_contianer(image: str, fHash: str, email: str):
    """
    Runs the specified PTE image to test the given file.
    Parameters:
        image: the name of the images to run.
        fHash: hash of file to be tested.
        emial: file owner's email,
                used to ensure the test result are atributed
                to the correct person
    """
    with httpx.Client(transport=transport, base_url=url, headers=auth_header) as client:
        c = client.post(
            "/containers/create",
            json={
                "Image": "leviaj/pte:test1",
                "ENV": [f"IMAGE={image}", f"HASH={fHash}", f"SLU_NAME={email}"],
                "HostConfig": {"UsernsMode": ""},
            },
        )
        id = c.json()["Id"]

        client.post(f"/containers/{id}/start")

        client.post(f"/containers/{id}/wait")

        client.delete(f"/containers/{id}")
