from fastapi import FastAPI
from os import path, getenv
import uvicorn
from sqlmodel import SQLModel
from fastapi.staticfiles import StaticFiles
from endpoints.pl_endpoints import pl_router
from models.pl_models import *
from db.db import engine

URL_PREFIX = getenv("URL_PREFIX", "")

app = FastAPI()

app.mount(f"{URL_PREFIX}/static", StaticFiles(directory="static"), name="static")
app.include_router(pl_router, prefix=URL_PREFIX)

# used in initial development
# def create_db_and_tables():
    # Create all tables
    # SQLModel.metadata.create_all(engine)


if __name__ == '__main__':
    # create_db_and_tables()
    uvicorn.run('main:app', host="localhost", port=8000, reload=True)
