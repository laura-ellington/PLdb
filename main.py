from fastapi import FastAPI
import uvicorn
from sqlmodel import SQLModel
# from endpoints.gem_endpoints import gem_router
# from endpoints.user_endpoints import user_router
from endpoints.pl_endpoints import pl_router
# from models.gem_models import *
from models.pl_models import *
from db.db import engine


app = FastAPI()

# app.include_router(gem_router)
# app.include_router(user_router)
app.include_router(pl_router)


def create_db_and_tables():
    # Drop all tables
    # SQLModel.metadata.drop_all(engine)
    # Create all tables
    SQLModel.metadata.create_all(engine)


if __name__ == '__main__':
    # create_db_and_tables()
    uvicorn.run('main:app', host="localhost", port=8000, reload=True)
