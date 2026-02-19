from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db, api_key_auth
from app.models.activity import Activity
from app.schemas.activity import ActivityTreeResponse

router = APIRouter(prefix="/api/activities", tags=["Activities"], dependencies=[Depends(api_key_auth)])


MAX_DEPTH = 3


def build_tree(
    activities: list[Activity], parent_id: int | None = None, depth: int = 1
) -> list[ActivityTreeResponse]:
    """Build activity tree limited to MAX_DEPTH levels."""
    if depth > MAX_DEPTH:
        return []
    tree = []
    for a in activities:
        if a.parent_id == parent_id:
            children = build_tree(activities, a.id, depth + 1)
            tree.append(ActivityTreeResponse(id=a.id, name=a.name, children=children))
    return tree


@router.get("", response_model=list[ActivityTreeResponse], summary="Дерево деятельностей")
async def get_activities_tree(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Activity))
    activities = result.scalars().all()
    return build_tree(activities, parent_id=None)
