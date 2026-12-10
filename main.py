from contextlib import asynccontextmanager

from fastapi import FastAPI

from database import engine
from routers import aggregates, authentication, pte_functions

# uv run fastapi dev --host 0.0.0.0 --port 8000
# for endpoints that need a db connection db: Annotated[Sessoin, Depends(get_db())]
# db.app(model)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    yield
    # shutdown
    await engine.dispose()


app = FastAPI(lifespan=lifespan)

app.include_router(pte_functions.router, prefix="/api")
app.include_router(aggregates.router, prefix="/api/average")
app.include_router(authentication.router, prefix="/auth")

@app.get("/")
async def home():
    return {"gretting": "hello, I love testing"}
