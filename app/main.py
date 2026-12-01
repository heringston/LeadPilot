from app.api.routes.leads import router as leads_router

from fastapi import FastAPI

app = FastAPI()
app.include_router(leads_router)

@app.get("/")
def home():
    return {"message" : "Welcome to Leadpilot !"}

@app.get("/health")
def health_check():
    return {
        "status" : "healthy",
        "project" : "LeadPilot"
    }
