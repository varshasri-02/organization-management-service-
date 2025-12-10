from fastapi import FastAPI
from app.routers import org, admin

app = FastAPI(title="Organization Management Service", version="1.0.0")

app.include_router(org.router, prefix="/org", tags=["Organization"])
app.include_router(admin.router, prefix="/admin", tags=["Admin"])

@app.get("/")
async def root():
    return {"message": "Organization Management Service"}