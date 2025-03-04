from fastapi import FastAPI
import uvicorn
from sqlmodel import SQLModel
from fastapi.staticfiles import StaticFiles
from endpoints.pl_endpoints import pl_router
from models.pl_models import *
from db.db import engine

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")
app.include_router(pl_router)


def create_db_and_tables():
    # Drop all tables
    # SQLModel.metadata.drop_all(engine)
    # Create all tables
    SQLModel.metadata.create_all(engine)


if __name__ == '__main__':
    # create_db_and_tables()
    uvicorn.run('main:app', host="localhost", port=8000, reload=True)
