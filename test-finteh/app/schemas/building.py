from pydantic import BaseModel


class BuildingResponse(BaseModel):
    id: int
    address: str
    latitude: float
    longitude: float

    model_config = {"from_attributes": True}
