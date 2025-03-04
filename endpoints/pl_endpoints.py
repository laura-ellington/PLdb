from typing import List, Dict, Optional
from fastapi import APIRouter, Query, Response, Request, Depends
from fastapi.responses import HTMLResponse
from sqlmodel import select, and_
from models.pl_models import (
    CandidatePorousLiquid, PorousComponent, PLResponse,
    PorousLiquidType, Solvent, GasUptake, Reference, 
    CandidatePorousLiquidReference, PorousLiquidClass
)
from db.db import session
import pandas as pd
from io import StringIO
from dependencies import get_templates

pl_router = APIRouter()

@pl_router.get("/", response_class=HTMLResponse)
async def read_root(
    request: Request,
    templates = Depends(get_templates)
):
    return templates.TemplateResponse("index.html", {"request": request})

@pl_router.get('/pls', tags=['pl'])
def get_all_pls():
    """Get all porous liquids with their components"""
    query = (
        select(
            CandidatePorousLiquid,
            PorousComponent,
            Solvent,
            PorousLiquidClass
        )
        .join(PorousComponent)
        .join(Solvent)
        .join(PorousLiquidClass)
    )
    try:
        results = session.exec(query).all()
        formatted_pls = [{
            "pl": pl,
            "pc": pc,
            "solvent": solvent,
            "pl_class": pl_class
        } for pl, pc, solvent, pl_class in results]
        return {"pls": formatted_pls}
    except Exception as e:
        print(f"Error fetching data: {e}")
        return {"pls": []}

@pl_router.get('/pls/filtered', tags=['pl'])
def get_filtered_pls(
    pl_type: Optional[int] = None,
    pl_class: Optional[int] = None,
    porous: Optional[bool] = None,
    pc_type: Optional[int] = None,
    has_gas_uptake: Optional[bool] = None
):
    """Query porous liquids with filters"""
    try:
        query = (
            select(
                CandidatePorousLiquid,
                PorousComponent,
                Solvent,
                PorousLiquidClass
            )
            .join(PorousComponent)
            .join(Solvent)
            .join(PorousLiquidClass)
        )
        
        # Apply filters
        if pl_type is not None:
            query = query.where(CandidatePorousLiquid.porous_liquid_type_id == pl_type)
        if pl_class is not None:
            query = query.where(CandidatePorousLiquid.porous_liquid_class_id == pl_class)
        if porous is not None:
            query = query.where(CandidatePorousLiquid.porous == porous)
        if pc_type is not None:
            query = query.where(PorousComponent.porous_component_type == pc_type)
        if has_gas_uptake is not None:
            gas_uptake_subquery = (
                select(GasUptake.pl_id)
                .where(GasUptake.gas_uptake_value.isnot(None))
                .distinct()
            )
            if has_gas_uptake:
                query = query.where(CandidatePorousLiquid.pl_id.in_(gas_uptake_subquery))
            else:
                query = query.where(CandidatePorousLiquid.pl_id.notin_(gas_uptake_subquery))
        
        results = session.exec(query).all()
        formatted_pls = [{
            "pl": pl,
            "pc": pc,
            "solvent": solvent,
            "pl_class": pl_class
        } for pl, pc, solvent, pl_class in results]
        return {"pls": formatted_pls}
    except Exception as e:
        print(f"Error fetching filtered data: {e}")
        return {"pls": []}

@pl_router.get('/pls/export', tags=['pl'])
def export_pls_to_csv(
    pl_type: Optional[int] = None,
    pl_class: Optional[int] = None,
    porous: Optional[bool] = None,
    pc_type: Optional[int] = None,
    has_gas_uptake: Optional[bool] = None
):
    """Export filtered porous liquids data to CSV"""
    try:
        query = (
            select(
                CandidatePorousLiquid,
                PorousComponent,
                Solvent,
                PorousLiquidClass
            )
            .join(PorousComponent)
            .join(Solvent)
            .join(PorousLiquidClass)
        )
        
        # Apply filters
        if pl_type is not None:
            query = query.where(CandidatePorousLiquid.porous_liquid_type_id == pl_type)
        if pl_class is not None:
            query = query.where(CandidatePorousLiquid.porous_liquid_class_id == pl_class)
        if porous is not None:
            query = query.where(CandidatePorousLiquid.porous == porous)
        if pc_type is not None:
            query = query.where(PorousComponent.porous_component_type == pc_type)
        if has_gas_uptake is not None:
            gas_uptake_subquery = (
                select(GasUptake.pl_id)
                .where(GasUptake.gas_uptake_value.isnot(None))
                .distinct()
            )
            if has_gas_uptake:
                query = query.where(CandidatePorousLiquid.pl_id.in_(gas_uptake_subquery))
            else:
                query = query.where(CandidatePorousLiquid.pl_id.notin_(gas_uptake_subquery))

        results = session.exec(query).all()
        
        data = [{
            'pl_id': pl.pl_id,
            'porous_component': pc.porous_component_name,
            'solvent': solvent.name,
            'porous': pl.porous,
            'class': pl_class.porous_liquid_class_name
        } for pl, pc, solvent, pl_class in results]
        
        df = pd.DataFrame(data)
        output = StringIO()
        df.to_csv(output, index=False)
        
        response = Response(content=output.getvalue(), media_type="text/csv")
        response.headers["Content-Disposition"] = "attachment; filename=porous_liquids.csv"
        return response
        
    except Exception as e:
        print(f"Error exporting data: {e}")
        return Response(
            content="Error generating CSV",
            media_type="text/plain",
            status_code=500
        )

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