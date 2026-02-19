from pydantic import BaseModel

from app.schemas.building import BuildingResponse
from app.schemas.activity import ActivityResponse


class OrganizationResponse(BaseModel):
    id: int
    name: str
    phones: list[str]
    building: BuildingResponse
    activities: list[ActivityResponse]

    model_config = {"from_attributes": True}

    @classmethod
    def from_orm_model(cls, org) -> "OrganizationResponse":
        return cls(
            id=org.id,
            name=org.name,
            phones=[p.phone for p in org.phones],
            building=BuildingResponse.model_validate(org.building),
            activities=[ActivityResponse.model_validate(a) for a in org.activities],
        )
