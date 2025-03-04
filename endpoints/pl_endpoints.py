from typing import List, Dict, Optional
from fastapi import APIRouter, Query, Response, Request, Depends
from fastapi.responses import HTMLResponse
from sqlmodel import select, and_
from models.pl_models import (
    CandidatePorousLiquid, PorousComponent, Solvent, GasUptake, Reference, 
    CandidatePorousLiquidReference, PorousLiquidClass, PorousLiquidType, 
    Viscosity, Density, Gas, GasRetention, Stability, StabilityType, 
    ThermalProperty, ThermalPropertyType, PLResponse, Author, AuthorReference,
    MOFProperties, Solubility, WindowDiameter, PoreSize, ParticleSize, PorousComponentType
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
                ThermalPropertyType,
                MOFProperties
            )
            .select_from(CandidatePorousLiquid)
            .join(PorousComponent, 
                  CandidatePorousLiquid.porous_component_id == PorousComponent.porous_component_id)
            .join(Solvent, 
                  CandidatePorousLiquid.solvent_id == Solvent.solvent_id)
            .join(PorousLiquidClass, 
                  CandidatePorousLiquid.porous_liquid_class_id == PorousLiquidClass.porous_liquid_class_id)
            .join(PorousLiquidType, 
                  CandidatePorousLiquid.porous_liquid_type_id == PorousLiquidType.porous_liquid_type_id)
            .outerjoin(Viscosity, 
                      Viscosity.pl_id == CandidatePorousLiquid.pl_id)
            .outerjoin(Density, 
                      Density.pl_id == CandidatePorousLiquid.pl_id)
            .outerjoin(GasUptake, 
                      GasUptake.pl_id == CandidatePorousLiquid.pl_id)
            .outerjoin(Gas, 
                      GasUptake.gas_id == Gas.gas_id)
            .outerjoin(GasRetention, 
                      GasRetention.pl_id == CandidatePorousLiquid.pl_id)
            .outerjoin(Stability, 
                      Stability.pl_id == CandidatePorousLiquid.pl_id)
            .outerjoin(StabilityType, 
                      Stability.stability_type_id == StabilityType.stability_type_id)
            .outerjoin(ThermalProperty, 
                      ThermalProperty.pl_id == CandidatePorousLiquid.pl_id)
            .outerjoin(ThermalPropertyType, 
                      ThermalProperty.thermal_property_type_id == ThermalPropertyType.thermal_property_type_id)
            .outerjoin(MOFProperties, 
                      MOFProperties.porous_component_id == PorousComponent.porous_component_id)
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
            'pc_type': pc.porous_component_type,
            'pc_topology': pc.topology,
            'pc_morphology': pc.morphology,
            
            # MOF Properties
            'mof_id': mof.MOFid if mof else None,
            'mof_key': mof.MOFkey if mof else None,
            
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
            'thermal_unit': tp.temperature_unit if tp else None,
            
        } for pl, pc, s, plc, plt, v, d, gu, g, gr, s_stab, st, tp, tpt, mof in results]
        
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

@pl_router.get('/pls/export/references', tags=['pl'])
def export_references_to_csv(
    pl_type: Optional[int] = None,
    pl_class: Optional[int] = None,
    porous: Optional[bool] = None,
    pc_type: Optional[int] = None,
    has_gas_uptake: Optional[bool] = None
):
    """Export references for filtered porous liquids"""
    try:
        # First get the filtered PLs
        base_query = (
            select(CandidatePorousLiquid.pl_id)
            .join(PorousComponent)
            .join(Solvent)
            .join(PorousLiquidClass)
        )
        
        # Apply the same filters as main query
        if pl_type is not None:
            base_query = base_query.where(CandidatePorousLiquid.porous_liquid_type_id == pl_type)
        if pl_class is not None:
            base_query = base_query.where(CandidatePorousLiquid.porous_liquid_class_id == pl_class)
        if porous is not None:
            base_query = base_query.where(CandidatePorousLiquid.porous == porous)
        if pc_type is not None:
            base_query = base_query.where(PorousComponent.porous_component_type == pc_type)
        if has_gas_uptake is not None:
            gas_uptake_subquery = (
                select(GasUptake.pl_id)
                .where(GasUptake.gas_uptake_value.isnot(None))
                .distinct()
            )
            if has_gas_uptake:
                base_query = base_query.where(CandidatePorousLiquid.pl_id.in_(gas_uptake_subquery))
            else:
                base_query = base_query.where(CandidatePorousLiquid.pl_id.notin_(gas_uptake_subquery))

        filtered_pl_ids = session.exec(base_query).all()

        # Get references for filtered PLs with explicit join paths
        refs_query = (
            select(
                CandidatePorousLiquid,
                Reference,
                Author,
                AuthorReference
            )
            .select_from(CandidatePorousLiquid)
            .join(CandidatePorousLiquidReference, 
                  CandidatePorousLiquidReference.pl_id == CandidatePorousLiquid.pl_id)
            .join(Reference, 
                  Reference.reference_id == CandidatePorousLiquidReference.reference_id)
            .join(AuthorReference, 
                  AuthorReference.reference_id == Reference.reference_id)
            .join(Author, 
                  Author.author_id == AuthorReference.author_id)
            .where(CandidatePorousLiquid.pl_id.in_(filtered_pl_ids))
        )

        results = session.exec(refs_query).all()
        
        data = [{
            'pl_id': pl.pl_id,
            'doi': ref.DOI,
            'title': ref.title,
            'journal': ref.journal,
            'year': ref.year,
            'volume': ref.volume,
            'issue': ref.issue,
            'pages': ref.pages,
            'author_name': author.author_name,
            'author_position': author_ref.author_position,
            'author_orcid': author.ORCID
        } for pl, ref, author, author_ref in results]
        
        df = pd.DataFrame(data)
        output = StringIO()
        df.to_csv(output, index=False, encoding='utf-8-sig')
        
        response = Response(content=output.getvalue(), media_type="text/csv")
        response.headers["Content-Disposition"] = "attachment; filename=porous_liquids_references.csv"
        return response
        
    except Exception as e:
        print(f"Error exporting references: {e}")
        return Response(
            content=f"Error generating references CSV: {str(e)}",
            media_type="text/plain",
            status_code=500
        )

@pl_router.get('/pls/export/pc-data', tags=['pl'])
def export_pc_data_to_csv(
    pl_type: Optional[int] = None,
    pl_class: Optional[int] = None,
    porous: Optional[bool] = None,
    pc_type: Optional[int] = None,
    has_gas_uptake: Optional[bool] = None
):
    """Export porous component related data to CSV"""
    try:
        # First get the filtered PCs
        base_query = (
            select(PorousComponent.porous_component_id)
            .join(CandidatePorousLiquid)
            .join(PorousLiquidClass)
        )
        
        # Apply the same filters
        if pl_type is not None:
            base_query = base_query.where(CandidatePorousLiquid.porous_liquid_type_id == pl_type)
        if pl_class is not None:
            base_query = base_query.where(CandidatePorousLiquid.porous_liquid_class_id == pl_class)
        if porous is not None:
            base_query = base_query.where(CandidatePorousLiquid.porous == porous)
        if pc_type is not None:
            base_query = base_query.where(PorousComponent.porous_component_type == pc_type)

        filtered_pc_ids = session.exec(base_query).all()

        # Split the queries to avoid multiplicative join effects
        pc_query = (
            select(PorousComponent, PorousComponentType, MOFProperties)
            .select_from(PorousComponent)
            .outerjoin(PorousComponentType, 
                      PorousComponent.porous_component_type == PorousComponentType.porous_component_type_id)
            .outerjoin(MOFProperties)
            .where(PorousComponent.porous_component_id.in_(filtered_pc_ids))
        )
        
        # Execute base queries
        pc_results = session.exec(pc_query).all()
        
        # Create a dictionary to store aggregated data
        pc_data = {}
        
        # Process base PC data
        for pc, pct, mof in pc_results:
            pc_id = pc.porous_component_id
            if pc_id not in pc_data:
                pc_data[pc_id] = {
                    'pc_id': pc.porous_component_id,
                    'pc_name': pc.porous_component_name,
                    'pc_type': pct.porous_component_type_name if pct else None,
                    'topology': pc.topology,
                    'morphology': pc.morphology,
                    'mof_id': mof.MOFid if mof else None,
                    'mof_key': mof.MOFkey if mof else None,
                    'pore_sizes': [],
                    'particle_sizes': [],
                    'window_diameters': [],
                    'solubilities': []
                }
        
        # Query and add pore sizes
        poresize_query = (
            select(PorousComponent.porous_component_id, PoreSize)
            .select_from(PorousComponent)
            .join(PoreSize)
            .where(PorousComponent.porous_component_id.in_(filtered_pc_ids))
        )
        for pc_id, ps in session.exec(poresize_query):
            if pc_id in pc_data:
                # Only add if there's actual data
                if ps.pore_diameter_value is not None or ps.pore_volume_value is not None:
                    pc_data[pc_id]['pore_sizes'].append({
                        'diameter': ps.pore_diameter_value,
                        'diameter_unit': ps.pore_diameter_unit,
                        'volume': ps.pore_volume_value,
                        'volume_unit': ps.pore_volume_unit
                    })

        # Query and add particle sizes
        particlesize_query = (
            select(PorousComponent.porous_component_id, ParticleSize)
            .select_from(PorousComponent)
            .join(ParticleSize)
            .where(PorousComponent.porous_component_id.in_(filtered_pc_ids))
        )
        for pc_id, pts in session.exec(particlesize_query):
            if pc_id in pc_data and pts.particle_diameter_value is not None:
                pc_data[pc_id]['particle_sizes'].append({
                    'diameter': pts.particle_diameter_value,
                    'diameter_unit': pts.particle_diameter_unit
                })

        # Query and add window diameters
        window_query = (
            select(PorousComponent.porous_component_id, WindowDiameter)
            .select_from(PorousComponent)
            .join(WindowDiameter)
            .where(PorousComponent.porous_component_id.in_(filtered_pc_ids))
        )
        for pc_id, wd in session.exec(window_query):
            if pc_id in pc_data and wd.window_diameter_value is not None:
                pc_data[pc_id]['window_diameters'].append({
                    'diameter': wd.window_diameter_value,
                    'diameter_unit': wd.window_diameter_unit
                })

        # Query and add solubilities
        solubility_query = (
            select(PorousComponent.porous_component_id, Solubility)
            .select_from(PorousComponent)
            .join(Solubility)
            .where(PorousComponent.porous_component_id.in_(filtered_pc_ids))
        )
        for pc_id, sol in session.exec(solubility_query):
            if pc_id in pc_data and sol.solubility_value is not None:
                pc_data[pc_id]['solubilities'].append({
                    'value': sol.solubility_value,
                    'unit': sol.solubility_unit,
                    'temperature': sol.temperature_value,
                    'temperature_unit': sol.temperature_unit,
                    'experimental': sol.experimental,
                    'std_dev': sol.std_dev
                })

        # Convert to list for DataFrame
        data = list(pc_data.values())
        
        # Convert nested lists to strings for CSV
        for item in data:
            item['pore_sizes'] = str(item['pore_sizes']) if item['pore_sizes'] else ''
            item['particle_sizes'] = str(item['particle_sizes']) if item['particle_sizes'] else ''
            item['window_diameters'] = str(item['window_diameters']) if item['window_diameters'] else ''
            item['solubilities'] = str(item['solubilities']) if item['solubilities'] else ''
        
        df = pd.DataFrame(data)
        output = StringIO()
        df.to_csv(output, index=False, encoding='utf-8-sig')
        
        response = Response(content=output.getvalue(), media_type="text/csv")
        response.headers["Content-Disposition"] = "attachment; filename=porous_components_data.csv"
        return response
        
    except Exception as e:
        print(f"Error exporting PC data: {e}")
        return Response(
            content=f"Error generating PC data CSV: {str(e)}",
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