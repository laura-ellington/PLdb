from typing import List, Dict, Optional
from fastapi import APIRouter, Query, Response, Request, Depends
from fastapi.responses import HTMLResponse
from sqlmodel import select, and_
from models.pl_models import (
    CandidatePorousLiquid, PorousComponent, Solvent, GasUptake, Reference, 
    CandidatePorousLiquidReference, PorousLiquidClass, PorousLiquidType, 
    Viscosity, Density, Gas, GasRetention, Stability, StabilityType, 
    ThermalProperty, ThermalPropertyType, PLResponse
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
    """Export filtered porous liquids data to CSV with all related data"""
    try:
        query = (
            select(
                CandidatePorousLiquid,
                PorousComponent,
                Solvent,
                PorousLiquidClass,
                PorousLiquidType,
                Viscosity,
                Density,
                GasUptake,
                Gas,
                GasRetention,
                Stability,
                StabilityType,
                ThermalProperty,
                ThermalPropertyType
            )
            .join(PorousComponent)
            .join(Solvent)
            .join(PorousLiquidClass)
            .join(PorousLiquidType)
            .outerjoin(Viscosity)
            .outerjoin(Density)
            .outerjoin(GasUptake)
            .outerjoin(Gas, GasUptake.gas_id == Gas.gas_id)
            .outerjoin(GasRetention)
            .outerjoin(Stability)
            .outerjoin(StabilityType)
            .outerjoin(ThermalProperty)
            .outerjoin(ThermalPropertyType)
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
            # Basic PL info
            'pl_id': pl.pl_id,
            'porous': pl.porous,
            'pl_type': plt.porous_liquid_type_name,
            'pl_class': plc.porous_liquid_class_name,
            
            # Porous Component info
            'pc_name': pc.porous_component_name,
            'pc_topology': pc.topology,
            'pc_morphology': pc.morphology,
            
            # Solvent info
            'solvent_name': s.name,
            'solvent_formula': s.formula,
            'solvent_smiles': s.SMILES,
            
            # Physical properties
            'viscosity_value': v.viscosity_value if v else None,
            'viscosity_unit': v.viscosity_unit if v else None,
            'density_value': d.density_value if d else None,
            'density_unit': d.density_unit if d else None,
            
            # Gas properties
            'gas_name': g.gas_name if g else None,
            'gas_uptake_value': gu.gas_uptake_value if gu else None,
            'gas_uptake_unit': gu.gas_uptake_unit if gu else None,
            'gas_uptake_temperature': gu.temperature_value if gu else None,
            'gas_uptake_pressure': gu.pressure_value if gu else None,
            
            # Retention properties
            'gas_retention_time': gr.gas_retention_time_value if gr else None,
            'gas_retention_unit': gr.gas_retention_time_unit if gr else None,
            
            # Stability info
            'stability_type': st.stability_type if st else None,
            'stability_time': s_stab.stable_time_value if s_stab else None,
            'stability_unit': s_stab.stable_time_unit if s_stab else None,
            
            # Thermal properties
            'thermal_property_type': tpt.name if tpt else None,
            'thermal_lower_bound': tp.lower_bound_value if tp else None,
            'thermal_upper_bound': tp.upper_bound_value if tp else None,
            'thermal_unit': tp.temperature_unit if tp else None
            
        } for pl, pc, s, plc, plt, v, d, gu, g, gr, s_stab, st, tp, tpt in results]
        
        df = pd.DataFrame(data)
        output = StringIO()
        df.to_csv(output, index=False, encoding='utf-8-sig')
        
        response = Response(content=output.getvalue(), media_type="text/csv")
        response.headers["Content-Disposition"] = "attachment; filename=porous_liquids_full.csv"
        return response
        
    except Exception as e:
        print(f"Error exporting data: {e}")
        return Response(
            content=f"Error generating CSV: {str(e)}",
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