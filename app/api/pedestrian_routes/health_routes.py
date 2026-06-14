from fastapi import APIRouter

router = APIRouter()

@router.get("/")
def health_check():

    return {
        "status": "healthy",
        "service": "AI Crowd Monitoring Backend"
    }