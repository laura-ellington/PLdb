from fastapi import FastAPI
import uvicorn
from endpoints.gem_endpoints import gem_router
from endpoints.user_endpoints import user_router
from models.gem_models import *
# from models.user_models import *
from models.pl_models import *
from db.db import engine


app = FastAPI()

app.include_router(gem_router)
app.include_router(user_router)



def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


if __name__ == '__main__':
    create_db_and_tables()
    uvicorn.run('main:app', host="localhost", port=8000, reload=True)
