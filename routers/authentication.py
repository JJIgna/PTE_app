import httpx
from fastapi import APIRouter

from config import settings
from schemas import GitHubPoll

router = APIRouter()

@router.post("/github-login")
async def github_login():
    github_client_id = settings.github_client_id
    with httpx.Client() as client:
        response = client.post(
            url="https://github.com/login/device/code",
            data={"client_id": f"{github_client_id}"},
            headers={"Accept": "application/json"},
        )
    content = response.json()
    return content

@router.post("/github-poll")
async def github_poll(poll_data: GitHubPoll):
    github_client_id = settings.github_client_id
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://github.com/login/oauth/access_token",
            data={
                "client_id": f"{github_client_id}",
                "device_code": f"{poll_data.device_code}",
                "grant_type": f"{poll_data.grant_type}",
            },
            headers={"Accept": "application/json"},
        )
        return response.json()