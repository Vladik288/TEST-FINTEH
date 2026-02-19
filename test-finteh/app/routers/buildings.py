from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db, api_key_auth
from app.models.building import Building
from app.schemas.building import BuildingResponse

router = APIRouter(prefix="/api/buildings", tags=["Buildings"], dependencies=[Depends(api_key_auth)])


@router.get("", response_model=list[BuildingResponse], summary="Список всех зданий")
async def get_buildings(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Building))
    buildings = result.scalars().all()
    return buildings


@router.get("/{building_id}", response_model=BuildingResponse, summary="Здание по ID")
async def get_building(building_id: int, db: AsyncSession = Depends(get_db)):
    building = await db.get(Building, building_id)
    if not building:
        raise HTTPException(status_code=404, detail="Building not found")
    return building
