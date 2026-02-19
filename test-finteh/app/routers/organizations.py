from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.dependencies import get_db, api_key_auth
from app.models.organization import Organization, organization_activities
from app.models.building import Building
from app.models.activity import Activity
from app.schemas.organization import OrganizationResponse

router = APIRouter(
    prefix="/api/organizations",
    tags=["Organizations"],
    dependencies=[Depends(api_key_auth)],
)


def _org_query():
    """Base query with eager loading of related entities."""
    return (
        select(Organization)
        .options(
            selectinload(Organization.building),
            selectinload(Organization.phones),
            selectinload(Organization.activities),
        )
    )


# --- Search routes MUST be before /{organization_id} to avoid path conflicts ---


@router.get(
    "/search/by-name",
    response_model=list[OrganizationResponse],
    summary="Поиск организаций по названию",
)
async def search_by_name(
    name: str = Query(..., min_length=1, description="Часть названия организации"),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        _org_query().where(Organization.name.ilike(f"%{name}%"))
    )
    orgs = result.scalars().all()
    return [OrganizationResponse.from_orm_model(o) for o in orgs]


@router.get(
    "/search/by-building/{building_id}",
    response_model=list[OrganizationResponse],
    summary="Все организации в конкретном здании",
)
async def get_by_building(building_id: int, db: AsyncSession = Depends(get_db)):
    building = await db.get(Building, building_id)
    if not building:
        raise HTTPException(status_code=404, detail="Building not found")

    result = await db.execute(
        _org_query().where(Organization.building_id == building_id)
    )
    orgs = result.scalars().all()
    return [OrganizationResponse.from_orm_model(o) for o in orgs]


async def _get_activity_subtree_ids(db: AsyncSession, activity_id: int) -> list[int]:
    """Get all activity IDs in the subtree (including the root) using recursive CTE.
    Limited to 3 nesting levels as per requirements."""
    cte_query = text("""
        WITH RECURSIVE activity_tree AS (
            SELECT id, 1 AS depth FROM activities WHERE id = :root_id
            UNION ALL
            SELECT a.id, t.depth + 1 FROM activities a
            JOIN activity_tree t ON a.parent_id = t.id
            WHERE t.depth < 3
        )
        SELECT id FROM activity_tree
    """)
    result = await db.execute(cte_query, {"root_id": activity_id})
    return [row[0] for row in result.fetchall()]


@router.get(
    "/search/by-activity/{activity_id}",
    response_model=list[OrganizationResponse],
    summary="Организации по виду деятельности (рекурсивно по дереву)",
)
async def get_by_activity(activity_id: int, db: AsyncSession = Depends(get_db)):
    activity = await db.get(Activity, activity_id)
    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")

    activity_ids = await _get_activity_subtree_ids(db, activity_id)

    result = await db.execute(
        _org_query()
        .join(organization_activities)
        .where(organization_activities.c.activity_id.in_(activity_ids))
        .distinct()
    )
    orgs = result.scalars().unique().all()
    return [OrganizationResponse.from_orm_model(o) for o in orgs]


@router.get(
    "/search/in-radius",
    response_model=list[OrganizationResponse],
    summary="Организации в радиусе от точки (км)",
)
async def get_in_radius(
    lat: float = Query(..., description="Широта центра"),
    lng: float = Query(..., description="Долгота центра"),
    radius_km: float = Query(..., gt=0, description="Радиус в километрах"),
    db: AsyncSession = Depends(get_db),
):
    haversine_query = text("""
        SELECT b.id FROM buildings b
        WHERE (
            6371 * acos(
                cos(radians(:lat)) * cos(radians(b.latitude))
                * cos(radians(b.longitude) - radians(:lng))
                + sin(radians(:lat)) * sin(radians(b.latitude))
            )
        ) <= :radius
    """)
    result = await db.execute(haversine_query, {"lat": lat, "lng": lng, "radius": radius_km})
    building_ids = [row[0] for row in result.fetchall()]

    if not building_ids:
        return []

    result = await db.execute(
        _org_query().where(Organization.building_id.in_(building_ids))
    )
    orgs = result.scalars().all()
    return [OrganizationResponse.from_orm_model(o) for o in orgs]


@router.get(
    "/search/in-area",
    response_model=list[OrganizationResponse],
    summary="Организации в прямоугольной области",
)
async def get_in_area(
    lat1: float = Query(..., description="Широта первого угла"),
    lng1: float = Query(..., description="Долгота первого угла"),
    lat2: float = Query(..., description="Широта второго угла"),
    lng2: float = Query(..., description="Долгота второго угла"),
    db: AsyncSession = Depends(get_db),
):
    min_lat = min(lat1, lat2)
    max_lat = max(lat1, lat2)
    min_lng = min(lng1, lng2)
    max_lng = max(lng1, lng2)

    result = await db.execute(
        select(Building.id).where(
            Building.latitude.between(min_lat, max_lat),
            Building.longitude.between(min_lng, max_lng),
        )
    )
    building_ids = [row[0] for row in result.fetchall()]

    if not building_ids:
        return []

    result = await db.execute(
        _org_query().where(Organization.building_id.in_(building_ids))
    )
    orgs = result.scalars().all()
    return [OrganizationResponse.from_orm_model(o) for o in orgs]


# --- Dynamic path route LAST to avoid conflicts ---


@router.get(
    "/{organization_id}",
    response_model=OrganizationResponse,
    summary="Информация об организации по ID",
)
async def get_organization(organization_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(_org_query().where(Organization.id == organization_id))
    org = result.scalars().first()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    return OrganizationResponse.from_orm_model(org)
