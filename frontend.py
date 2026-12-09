from pathlib import Path
from sys import argv

from httpx import Client

import auth

token = auth.get_token()

if len(argv) == 4:
    url = "http://10.32.95.185:8000"
    p = Path(f"./{argv[3]}")
    fhash: str
    with Client(base_url=url) as client:
        # submit file
        with p.open(mode="r+b") as file:
            files = {"file": file}
            c = client.post(f"/api/{argv[1]}/submit_file/{token}", files=files)
            fhash = c.json()["file_hash"]

        key = {
            "image":f"{argv[2]}",
            "fHash":f"{fhash}",
            "email":f"{argv[1]}"
        }

        # run pte
        r = client.post(f"/api/run_pte/{token}", json=key)

        # get results  
        g = client.post(f"/api/result/{token}", json=key)
        print(g.json()["json"])
        
    
else:
    print(
        "Incorrect number of arguments given. Please give <email> <Assignment Name> <Path to Submission File>"
    )
