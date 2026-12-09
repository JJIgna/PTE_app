import sys
import webbrowser
from time import sleep

import httpx


def get_token():
    with httpx.Client() as client:
        response = client.post(
            "http://10.32.95.185:8000/github-login",
            follow_redirects=True,
            headers={"Accept": "application/json"},
        )
        content = response.json()
    print(response)
    print(content)

    print(f"""Please enter code: {content["user_code"]} at {content["verification_uri"]} 
            within the next {content["expires_in"]} seconds. Opening in 5 seconds""")

    sleep(5)

    webbrowser.open_new(content["verification_uri"])

    json = {
        "device_code": f"{content['device_code']}",
        "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
    }

    token: str

    interval = int(content["interval"])

    with httpx.Client() as client:
        while True:
            sleep(interval)
            response = client.post(
                url="http://10.32.95.185:8000/github-poll",
                json=json,
                headers={"Accept": "application/json"},
            )
            content = response.json()
            if "access_token" in content:
                token = content["access_token"]
                break
            if content["error"] == "authorization_pending":
                continue
            else:
                print(content["error"])
                sys.exit()
    return token

# headers = {"Authorization": f"Bearer {token}"}
# with httpx.Client() as client:
#     response = client.get("https://api.github.com/user", headers=headers)
# print(response.json())
