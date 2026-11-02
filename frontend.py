from pathlib import Path
from sys import argv

from httpx import Client

if argv[1] == "test":
    url = "http://10.32.95.185:8000"
    with Client(base_url=url) as client:
        a = client.get("/api/average/student")
        print(a.json())

if len(argv) == 4:
    url = "http://10.32.95.185:8000"
    p = Path(f"./{argv[3]}")
    fhash: str
    with Client(base_url=url) as client:
        # submit file
        with p.open(mode="r+b") as file:
            files = {"file": file}
            c = client.post(f"/api/{argv[1]}/submit_file", files=files)
            fhash = c.json()["file_hash"]

        key = {
            "image":f"{argv[2]}",
            "fHash":f"{fhash}",
            "slu_name":f"{argv[1]}"
        }

        # run pte
        r = client.post("/api/run_pte", json=key)

        # get results  
        g = client.post("/api/result", json=key)
        print(g.json()["json"])
        
    
else:
    print(
        "Incorrect number of arguments given. Please give <SLU_Name> <Assignment Name> <Path to Submission File>"
    )
