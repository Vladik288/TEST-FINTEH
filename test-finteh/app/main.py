from fastapi import FastAPI

from app.routers import buildings, organizations, activities

app = FastAPI(
    title="Справочник организаций",
    description="REST API для справочника организаций, зданий и деятельностей",
    version="1.0.0",
)

app.include_router(organizations.router)
app.include_router(buildings.router)
app.include_router(activities.router)


@app.get("/", tags=["Health"])
async def health():
    return {"status": "ok"}
