from fastapi import APIRouter

from app.api.pedestrian_routes.vodeo_alert_routes import router as alert_router

from app.api.pedestrian_routes.job_routes import router as job_router

# from app.api.routes.stream_routes import router as stream_router
from app.api.stream_routes.websocket_routes import router as websocket_router

from app.tests.pedestrian_tests.test_stream_route import (
    router as test_stream_router,
)

from app.api.pedestrian_routes.video_processing_routes import (
    router as video_processing_router,
)

from app.api.pedestrian_routes.result_routes import (
    router as result_router,
)

api_router = APIRouter()

# Alert routes
api_router.include_router(alert_router, tags=["Alerts"])

# Job routes
api_router.include_router(job_router, prefix="/jobs", tags=["Jobs"])

api_router.include_router(websocket_router, tags=["Realtime Streams"])


api_router.include_router(
    test_stream_router,
    prefix="/test",
    tags=["Test Stream"],
)

api_router.include_router(
    result_router,
    prefix="/results",
    tags=["Results"],
)


api_router.include_router(
    video_processing_router,
    tags=["Video Processing"],
)


@api_router.get("/")
def health_check():

    return {"status": "healthy", "service": "AI Crowd Monitoring Backend"}
