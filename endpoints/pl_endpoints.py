from typing import List, Dict, Optional
from fastapi import APIRouter, Query
from sqlmodel import select, and_
from models.pl_models import (
    CandidatePorousLiquid, PorousComponent, PLResponse,
    PorousLiquidType, Solvent, GasUptake, Reference, CandidatePorousLiquidReference
)
from db.db import session

pl_router = APIRouter()

# Keep existing endpoint
@pl_router.get('/pls', tags=['pl'], response_model=Dict[str, List[PLResponse]])
def get_all_pls():
    statement = select(CandidatePorousLiquid, PorousComponent).join(PorousComponent)
    results = session.exec(statement).all()
    formatted_pls = [{"pl": pl, "pc": pc} for pl, pc in results]
    return {"pls": formatted_pls}

@pl_router.get('/pls/filtered', tags=['pl'], response_model=Dict[str, List[PLResponse]])
def get_filtered_pls(
    pl_type: Optional[int] = None,
    porous: Optional[bool] = None,
    min_viscosity: Optional[float] = None,
    max_viscosity: Optional[float] = None
):
    """Query porous liquids with filters"""
    query = select(CandidatePorousLiquid, PorousComponent).join(PorousComponent)
    
    # Apply filters
    if pl_type is not None:
        query = query.where(CandidatePorousLiquid.porous_liquid_type_id == pl_type)
    if porous is not None:
        query = query.where(CandidatePorousLiquid.porous == porous)
    
    results = session.exec(query).all()
    formatted_pls = [{"pl": pl, "pc": pc} for pl, pc in results]
    return {"pls": formatted_pls}

@pl_router.get('/pls/{pl_id}', tags=['pl'], response_model=PLResponse)
def get_pl_by_id(pl_id: int):
    """Get a specific porous liquid by ID"""
    query = select(CandidatePorousLiquid, PorousComponent)\
        .join(PorousComponent)\
        .where(CandidatePorousLiquid.pl_id == pl_id)
    result = session.exec(query).first()
    if result:
        pl, pc = result
        return {"pl": pl, "pc": pc}
    return {"error": "Porous liquid not found"}

@pl_router.get('/pls/{pl_id}/gas-uptake', tags=['pl'])
def get_pl_gas_uptake(pl_id: int):
    """Get gas uptake data for a specific porous liquid"""
    query = select(GasUptake).where(GasUptake.pl_id == pl_id)
    results = session.exec(query).all()
    return {"gas_uptake": results}

@pl_router.get('/pls/{pl_id}/references', tags=['pl'])
def get_pl_references(pl_id: int):
    """Get references for a specific porous liquid"""
    query = select(Reference)\
        .join(CandidatePorousLiquidReference)\
        .where(CandidatePorousLiquidReference.pl_id == pl_id)
    results = session.exec(query).all()
    return {"references": results}

# @pl_router.get('/pls/types', tags=['pl'])
# def get_pl_types():
#     """Get all porous liquid types"""
#     query = select(PorousLiquidType)
#     results = session.exec(query).all()
#     return {"types": results}

# gives error 422:
# {
#   "detail": [
#     {
#       "type": "int_parsing",
#       "loc": [
#         "path",
#         "pl_id"
#       ],
#       "msg": "Input should be a valid integer, unable to parse string as an integer",
#       "input": "types"
#     }
#   ]
# }

# @pl_router.get('/pls/solvents', tags=['pl'])
# def get_solvents():
#     """Get all solvents used in porous liquids"""
#     query = select(Solvent)
#     results = session.exec(query).all()
#     return {"solvents": results}

# gives error 422:
# {
#   "detail": [
#     {
#       "type": "int_parsing",
#       "loc": [
#         "path",
#         "pl_id"
#       ],
#       "msg": "Input should be a valid integer, unable to parse string as an integer",
#       "input": "solvents"
#     }
#   ]
# }