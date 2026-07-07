from fastapi import FastAPI
from app.routers import sessions

app = FastAPI()


@app.get("/healthy")
def health_check():
    """To check the health of the server"""
    return {'status': 'Healthy'}


app.include_router(sessions.router, prefix="/sessions", tags=["sessions"])
