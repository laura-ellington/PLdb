from typing import List, Dict, Optional #  Union

from fastapi import APIRouter, Query # Security, security, Depends
# from fastapi.security import HTTPAuthorizationCredentials
from sqlmodel import select
# from starlette.responses import JSONResponse
# from starlette.status import HTTP_204_NO_CONTENT, HTTP_404_NOT_FOUND, HTTP_401_UNAUTHORIZED
# from fastapi.encoders import jsonable_encoder
# import repos.gem_repository
# from endpoints.user_endpoints import auth_handler
# from populate import calculate_gem_price
from models.pl_models import CandidatePorousLiquid, PorousComponent, PLType, PLResponse
from db.db import session

pl_router = APIRouter()


@pl_router.get('/pls', tags=['pl'], response_model=Dict[str, List[PLResponse]])
def pls():
    statement = select(CandidatePorousLiquid, PorousComponent).join(PorousComponent)
    results = session.exec(statement).all()
    formatted_pls = [{"pl": pl, "pc": pc} for pl, pc in results]
    return {"pls": formatted_pls}