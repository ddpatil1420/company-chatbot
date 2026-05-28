from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.api.routes import router
from app.core.tracing import enable_tracing
from app.db.database import engine, Base
from app.db import models

enable_tracing()


def init_db():
    print("🔄 Checking database schema tables...")
    Base.metadata.create_all(bind=engine)
    print("✅ Schema check complete. Existing data safe, missing tables added.")


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(lifespan=lifespan)
app.include_router(router)

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8000)
