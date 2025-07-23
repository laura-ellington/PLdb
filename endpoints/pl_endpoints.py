from typing import List, Dict, Optional
from fastapi import APIRouter, Query, Response, Request, Depends
from fastapi.responses import HTMLResponse
from sqlmodel import select, and_
from sqlalchemy import func  # Add this import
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
                .where(GasUptake.gas_uptake_value_mmolg.isnot(None))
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
    """Export filtered porous liquids basic data to CSV"""
    try:
        query = (
            select(
                CandidatePorousLiquid,
                PorousComponent,
                Solvent,
                PorousLiquidClass,
                PorousLiquidType,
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
                .where(GasUptake.gas_uptake_value_mmolg.isnot(None))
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
            
        } for pl, pc, s, plc, plt, mof in results]
        
        df = pd.DataFrame(data)
        output = StringIO()
        df.to_csv(output, index=False, encoding='utf-8-sig')
        
        response = Response(content=output.getvalue(), media_type="text/csv")
        response.headers["Content-Disposition"] = "attachment; filename=porous_liquids_data.csv"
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
            .distinct()  # Add distinct here
            .join(CandidatePorousLiquid)
            .join(PorousLiquidClass)
        )
        
        # Apply filters
        if pl_type is not None:
            base_query = base_query.where(CandidatePorousLiquid.porous_liquid_type_id == pl_type)
        if pl_class is not None:
            base_query = base_query.where(CandidatePorousLiquid.porous_liquid_class_id == pl_class)
        if porous is not None:
            base_query = base_query.where(CandidatePorousLiquid.porous == porous)
        if pc_type is not None:
            base_query = base_query.where(PorousComponent.porous_component_type == pc_type)

        filtered_pc_ids = session.exec(base_query).all()

        # Get all PC-related data with proper join conditions
        query = (
            select(
                PorousComponent.porous_component_id,
                PorousComponent.porous_component_name,
                PorousComponent.topology,
                PorousComponent.morphology,
                MOFProperties.MOFid,
                MOFProperties.MOFkey,
                PorousComponentType.porous_component_type_name,
                PoreSize.pore_diameter_value,
                PoreSize.pore_diameter_unit,
                PoreSize.pore_volume_value,
                PoreSize.pore_volume_unit,
                ParticleSize.particle_diameter_value,
                ParticleSize.particle_diameter_unit,
                WindowDiameter.window_diameter_value,
                WindowDiameter.window_diameter_unit,
                Solubility.solubility_value,
                Solubility.solubility_unit,
                Solubility.temperature_value,
                Solubility.temperature_unit,
                Solubility.experimental.label('solubility_experimental'),
                Solubility.std_dev.label('solubility_std_dev')
            )
            .distinct()  # Add distinct here
            .select_from(PorousComponent)
            .outerjoin(MOFProperties, 
                      MOFProperties.porous_component_id == PorousComponent.porous_component_id)
            .outerjoin(PoreSize, 
                      PoreSize.porous_component_id == PorousComponent.porous_component_id)
            .outerjoin(ParticleSize, 
                      ParticleSize.porous_component_id == PorousComponent.porous_component_id)
            .outerjoin(WindowDiameter, 
                      WindowDiameter.porous_component_id == PorousComponent.porous_component_id)
            .outerjoin(Solubility, 
                      Solubility.porous_component_id == PorousComponent.porous_component_id)
            .outerjoin(PorousComponentType, 
                      PorousComponent.porous_component_type == PorousComponentType.porous_component_type_id)
            .where(PorousComponent.porous_component_id.in_(filtered_pc_ids))
        )

        results = session.exec(query).all()
        
        # Convert results to DataFrame and drop duplicates
        df = pd.DataFrame(results)
        df = df.drop_duplicates()
        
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

def _get_base_pl_info_query(
    pl_type: Optional[int] = None,
    pl_class: Optional[int] = None,
    porous: Optional[bool] = None,
    pc_type: Optional[int] = None,
    has_gas_uptake: Optional[bool] = None
):
    """Helper function to build base query with filters for PL identification columns"""
    query = (
        select(
            CandidatePorousLiquid,
            PorousComponent,
            Solvent,
            PorousLiquidClass,
            PorousLiquidType,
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
            .where(GasUptake.gas_uptake_value_mmolg.isnot(None))
            .distinct()
        )
        if has_gas_uptake:
            query = query.where(CandidatePorousLiquid.pl_id.in_(gas_uptake_subquery))
        else:
            query = query.where(CandidatePorousLiquid.pl_id.notin_(gas_uptake_subquery))
    
    return query

def _get_base_pl_identification_columns(pl, pc, s, plc, plt, mof):
    """Helper function to get the standard PL identification columns"""
    return {
        'pl_id': pl.pl_id,
        'porous': pl.porous,
        'pl_type': plt.porous_liquid_type_name,
        'pl_class': plc.porous_liquid_class_name,
        'pc_name': pc.porous_component_name,
        'pc_type': pc.porous_component_type,
        'pc_topology': pc.topology,
        'pc_morphology': pc.morphology,
        'mof_id': mof.MOFid if mof else None,
        'mof_key': mof.MOFkey if mof else None,
        'solvent_name': s.name,
        'solvent_formula': s.formula,
        'solvent_smiles': s.SMILES,
    }

@pl_router.get('/pls/export/gas-uptake', tags=['pl'])
def export_gas_uptake_to_csv(
    pl_type: Optional[int] = None,
    pl_class: Optional[int] = None,
    porous: Optional[bool] = None,
    pc_type: Optional[int] = None,
    has_gas_uptake: Optional[bool] = None
):
    """Export gas uptake data to CSV"""
    try:
        # Build query with all tables we need
        query = (
            select(
                CandidatePorousLiquid,
                PorousComponent,
                Solvent,
                PorousLiquidClass,
                PorousLiquidType,
                MOFProperties,
                GasUptake,
                Gas,
                Reference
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
            .outerjoin(MOFProperties, 
                      MOFProperties.porous_component_id == PorousComponent.porous_component_id)
            .join(GasUptake, GasUptake.pl_id == CandidatePorousLiquid.pl_id)
            .join(Gas, GasUptake.gas_id == Gas.gas_id)
            .join(Reference, GasUptake.reference_id == Reference.reference_id)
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
            if has_gas_uptake:
                query = query.where(GasUptake.gas_uptake_value_mmolg.isnot(None))
            else:
                # This filter doesn't make sense for gas uptake export, so we'll ignore it
                pass

        results = session.exec(query).all()
        
        data = []
        for pl, pc, s, plc, plt, mof, gu, g, ref in results:
            base_info = _get_base_pl_identification_columns(pl, pc, s, plc, plt, mof)
            gas_info = {
                'gas_name': g.gas_name,
                'gas_uptake_value': gu.gas_uptake_value,
                'gas_uptake_unit': gu.gas_uptake_unit,
                'gas_uptake_value_mmolg': gu.gas_uptake_value_mmolg,
                'gas_uptake_pressure_value': gu.pressure_value,
                'gas_uptake_pressure_unit': gu.pressure_unit,
                'gas_uptake_pressure_value_bar': gu.pressure_value_bar,
                'gas_uptake_temperature_value': gu.temperature_value,
                'gas_uptake_temperature_unit': gu.temperature_unit,
                'gas_uptake_temperature_value_K': gu.temperature_value_K,
                'gas_uptake_pl_concentration_value': gu.concentration_value,
                'gas_uptake_pl_concentration_unit': gu.concentration_unit,
                'gas_uptake_pl_concentration_value_wt': gu.concentration_value_wt,
                'doi': ref.DOI
            }
            data.append({**base_info, **gas_info})
        
        df = pd.DataFrame(data)
        output = StringIO()
        df.to_csv(output, index=False, encoding='utf-8-sig')
        
        response = Response(content=output.getvalue(), media_type="text/csv")
        response.headers["Content-Disposition"] = "attachment; filename=porous_liquids_gas_uptake.csv"
        return response
        
    except Exception as e:
        print(f"Error exporting gas uptake data: {e}")
        return Response(
            content=f"Error generating CSV: {str(e)}",
            media_type="text/plain",
            status_code=500
        )

@pl_router.get('/pls/export/viscosity', tags=['pl'])
def export_viscosity_to_csv(
    pl_type: Optional[int] = None,
    pl_class: Optional[int] = None,
    porous: Optional[bool] = None,
    pc_type: Optional[int] = None,
    has_gas_uptake: Optional[bool] = None
):
    """Export viscosity data to CSV"""
    try:
        query = (
            select(
                CandidatePorousLiquid,
                PorousComponent,
                Solvent,
                PorousLiquidClass,
                PorousLiquidType,
                MOFProperties,
                Viscosity,
                Reference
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
            .outerjoin(MOFProperties, 
                      MOFProperties.porous_component_id == PorousComponent.porous_component_id)
            .join(Viscosity, Viscosity.pl_id == CandidatePorousLiquid.pl_id)
            .join(Reference, Viscosity.reference_id == Reference.reference_id)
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
                .where(GasUptake.gas_uptake_value_mmolg.isnot(None))
                .distinct()
            )
            if has_gas_uptake:
                query = query.where(CandidatePorousLiquid.pl_id.in_(gas_uptake_subquery))
            else:
                query = query.where(CandidatePorousLiquid.pl_id.notin_(gas_uptake_subquery))

        results = session.exec(query).all()
        
        data = []
        for pl, pc, s, plc, plt, mof, v, ref in results:
            base_info = _get_base_pl_identification_columns(pl, pc, s, plc, plt, mof)
            viscosity_info = {
                'viscosity_value': v.viscosity_value,
                'viscosity_unit': v.viscosity_unit,
                'temperature_value': v.temperature_value,
                'temperature_unit': v.temperature_unit,
                'pressure_value': v.pressure_value,
                'pressure_unit': v.pressure_unit,
                'concentration_value': v.concentration_value,
                'concentration_unit': v.concentration_unit,
                'experimental': v.experimental,
                'std_dev': v.std_dev,
                'comment': v.comment,
                'doi': ref.DOI
            }
            data.append({**base_info, **viscosity_info})
        
        df = pd.DataFrame(data)
        output = StringIO()
        df.to_csv(output, index=False, encoding='utf-8-sig')
        
        response = Response(content=output.getvalue(), media_type="text/csv")
        response.headers["Content-Disposition"] = "attachment; filename=porous_liquids_viscosity.csv"
        return response
        
    except Exception as e:
        print(f"Error exporting viscosity data: {e}")
        return Response(
            content=f"Error generating CSV: {str(e)}",
            media_type="text/plain",
            status_code=500
        )

@pl_router.get('/pls/export/density', tags=['pl'])
def export_density_to_csv(
    pl_type: Optional[int] = None,
    pl_class: Optional[int] = None,
    porous: Optional[bool] = None,
    pc_type: Optional[int] = None,
    has_gas_uptake: Optional[bool] = None
):
    """Export density data to CSV"""
    try:
        query = (
            select(
                CandidatePorousLiquid,
                PorousComponent,
                Solvent,
                PorousLiquidClass,
                PorousLiquidType,
                MOFProperties,
                Density,
                Reference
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
            .outerjoin(MOFProperties, 
                      MOFProperties.porous_component_id == PorousComponent.porous_component_id)
            .join(Density, Density.pl_id == CandidatePorousLiquid.pl_id)
            .join(Reference, Density.reference_id == Reference.reference_id)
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
                .where(GasUptake.gas_uptake_value_mmolg.isnot(None))
                .distinct()
            )
            if has_gas_uptake:
                query = query.where(CandidatePorousLiquid.pl_id.in_(gas_uptake_subquery))
            else:
                query = query.where(CandidatePorousLiquid.pl_id.notin_(gas_uptake_subquery))

        results = session.exec(query).all()
        
        data = []
        for pl, pc, s, plc, plt, mof, d, ref in results:
            base_info = _get_base_pl_identification_columns(pl, pc, s, plc, plt, mof)
            density_info = {
                'density_value': d.density_value,
                'density_unit': d.density_unit,
                'temperature_value': d.temperature_value,
                'temperature_unit': d.temperature_unit,
                'pressure_value': d.pressure_value,
                'pressure_unit': d.pressure_unit,
                'concentration_value': d.concentration_value,
                'concentration_unit': d.concentration_unit,
                'experimental': d.experimental,
                'doi': ref.DOI
            }
            data.append({**base_info, **density_info})
        
        df = pd.DataFrame(data)
        output = StringIO()
        df.to_csv(output, index=False, encoding='utf-8-sig')
        
        response = Response(content=output.getvalue(), media_type="text/csv")
        response.headers["Content-Disposition"] = "attachment; filename=porous_liquids_density.csv"
        return response
        
    except Exception as e:
        print(f"Error exporting density data: {e}")
        return Response(
            content=f"Error generating CSV: {str(e)}",
            media_type="text/plain",
            status_code=500
        )

@pl_router.get('/pls/export/stability', tags=['pl'])
def export_stability_to_csv(
    pl_type: Optional[int] = None,
    pl_class: Optional[int] = None,
    porous: Optional[bool] = None,
    pc_type: Optional[int] = None,
    has_gas_uptake: Optional[bool] = None
):
    """Export stability data to CSV"""
    try:
        base_query = _get_base_pl_info_query(pl_type, pl_class, porous, pc_type, has_gas_uptake)
        query = (
            base_query
            .add_columns(Stability, StabilityType, Reference)
            .join(Stability, Stability.pl_id == CandidatePorousLiquid.pl_id)
            .join(StabilityType, Stability.stability_type_id == StabilityType.stability_type_id)
            .join(Reference, Stability.reference_id == Reference.reference_id)
        )

        results = session.exec(query).all()
        
        data = []
        for pl, pc, s, plc, plt, mof, stab, stab_type, ref in results:
            base_info = _get_base_pl_identification_columns(pl, pc, s, plc, plt, mof)
            stability_info = {
                'stability_type': stab_type.stability_type,
                'stable_time_value': stab.stable_time_value,
                'stable_time_unit': stab.stable_time_unit,
                'environment': stab.environment,
                'breakdown_process': stab.breakdown_process,
                'concentration_value': stab.concentration_value,
                'concentration_unit': stab.concentration_unit,
                'experimental': stab.experimental,
                'comment': stab.comment,
                'doi': ref.DOI
            }
            data.append({**base_info, **stability_info})
        
        df = pd.DataFrame(data)
        output = StringIO()
        df.to_csv(output, index=False, encoding='utf-8-sig')
        
        response = Response(content=output.getvalue(), media_type="text/csv")
        response.headers["Content-Disposition"] = "attachment; filename=porous_liquids_stability.csv"
        return response
        
    except Exception as e:
        print(f"Error exporting stability data: {e}")
        return Response(
            content=f"Error generating CSV: {str(e)}",
            media_type="text/plain",
            status_code=500
        )

@pl_router.get('/pls/export/thermal-properties', tags=['pl'])
def export_thermal_properties_to_csv(
    pl_type: Optional[int] = None,
    pl_class: Optional[int] = None,
    porous: Optional[bool] = None,
    pc_type: Optional[int] = None,
    has_gas_uptake: Optional[bool] = None
):
    """Export thermal properties data to CSV"""
    try:
        base_query = _get_base_pl_info_query(pl_type, pl_class, porous, pc_type, has_gas_uptake)
        query = (
            base_query
            .add_columns(ThermalProperty, ThermalPropertyType, Reference)
            .join(ThermalProperty, ThermalProperty.pl_id == CandidatePorousLiquid.pl_id)
            .join(ThermalPropertyType, ThermalProperty.thermal_property_type_id == ThermalPropertyType.thermal_property_type_id)
            .join(Reference, ThermalProperty.reference_id == Reference.reference_id)
        )

        results = session.exec(query).all()
        
        data = []
        for pl, pc, s, plc, plt, mof, tp, tp_type, ref in results:
            base_info = _get_base_pl_identification_columns(pl, pc, s, plc, plt, mof)
            thermal_info = {
                'thermal_property_type': tp_type.name,
                'lower_bound_value': tp.lower_bound_value,
                'upper_bound_value': tp.upper_bound_value,
                'temperature_unit': tp.temperature_unit,
                'pressure_value': tp.pressure_value,
                'pressure_unit': tp.pressure_unit,
                'concentration_value': tp.concentration_value,
                'concentration_unit': tp.concentration_unit,
                'experimental': tp.experimental,
                'comment': tp.comment,
                'doi': ref.DOI
            }
            data.append({**base_info, **thermal_info})
        
        df = pd.DataFrame(data)
        output = StringIO()
        df.to_csv(output, index=False, encoding='utf-8-sig')
        
        response = Response(content=output.getvalue(), media_type="text/csv")
        response.headers["Content-Disposition"] = "attachment; filename=porous_liquids_thermal_properties.csv"
        return response
        
    except Exception as e:
        print(f"Error exporting thermal properties data: {e}")
        return Response(
            content=f"Error generating CSV: {str(e)}",
            media_type="text/plain",
            status_code=500
        )

@pl_router.get('/pls/export/gas-retention', tags=['pl'])
def export_gas_retention_to_csv(
    pl_type: Optional[int] = None,
    pl_class: Optional[int] = None,
    porous: Optional[bool] = None,
    pc_type: Optional[int] = None,
    has_gas_uptake: Optional[bool] = None
):
    """Export gas retention data to CSV"""
    try:
        base_query = _get_base_pl_info_query(pl_type, pl_class, porous, pc_type, has_gas_uptake)
        query = (
            base_query
            .add_columns(GasRetention, Gas, Reference)
            .join(GasRetention, GasRetention.pl_id == CandidatePorousLiquid.pl_id)
            .join(Gas, GasRetention.gas_id == Gas.gas_id)
            .join(Reference, GasRetention.reference_id == Reference.reference_id)
        )

        results = session.exec(query).all()
        
        data = []
        for pl, pc, s, plc, plt, mof, gr, g, ref in results:
            base_info = _get_base_pl_identification_columns(pl, pc, s, plc, plt, mof)
            retention_info = {
                'gas_name': g.gas_name,
                'gas_retention_time_value': gr.gas_retention_time_value,
                'gas_retention_time_unit': gr.gas_retention_time_unit,
                'temperature_value': gr.temperature_value,
                'temperature_unit': gr.temperature_unit,
                'pressure_value': gr.pressure_value,
                'pressure_unit': gr.pressure_unit,
                'concentration_value': gr.concentration_value,
                'concentration_unit': gr.concentration_unit,
                'experimental': gr.experimental,
                'comment': gr.comment,
                'doi': ref.DOI
            }
            data.append({**base_info, **retention_info})
        
        df = pd.DataFrame(data)
        output = StringIO()
        df.to_csv(output, index=False, encoding='utf-8-sig')
        
        response = Response(content=output.getvalue(), media_type="text/csv")
        response.headers["Content-Disposition"] = "attachment; filename=porous_liquids_gas_retention.csv"
        return response
        
    except Exception as e:
        print(f"Error exporting gas retention data: {e}")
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