import webbrowser
from time import sleep

import httpx

with httpx.Client() as client:
    response = client.get("http://10.32.95.185:8000/github-login2")
    content = response.json()


print(f"""Please enter code: {content["user_code"]} at {content["verification_uri"]} 
          within the next {content["expires_in"]}. Opening now""")

webbrowser.open_new(content["verification_uri"])

json = {
    "decive_code": f"{content['decive_code']}",
    "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
}

with httpx.Client(base_url="http://10.32.95.185:8000/github-poll") as client:
    while True:
        sleep(content["interval"])
        response = client.post(json=json)
        content = response.json()
        if content["error"] == "authorization_pending":
            continue
        else:
            break
