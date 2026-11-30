from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def home():
    return {"message" : "Welcome to Leadpilot !"}

@app.get("/health")
def health_check():
    return {
        "status" : "healthy",
        "project" : "LeadPilot"
    }