from app.api.routes.leads import router as leads_router

from fastapi import FastAPI

app = FastAPI()
app.include_router(leads_router)