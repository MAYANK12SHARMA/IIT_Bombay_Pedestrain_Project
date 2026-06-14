import asyncio

from fastapi import FastAPI

from fastapi.middleware.cors import (
    CORSMiddleware,
)

from app.api.api_router import (
    api_router,
)

from app.database.session import (
    engine,
)

from app.database.base import (
    Base,
)

from fastapi.staticfiles import StaticFiles

# =====================================
# IMPORT MODELS
# =====================================

from app.models.pedestrian_models.job_model import Job

from app.models.pedestrian_models.alert_model import Alert

# =====================================
# REALTIME RUNTIME MANAGER
# =====================================

from app.services.pedestrian_services.streaming_services.runtime import (
    runtime_manager,
)

# =====================================
# CREATE DATABASE TABLES
# =====================================

Base.metadata.create_all(bind=engine)

# =====================================
# FASTAPI APP
# =====================================

app = FastAPI(
    title="AI Crowd Monitoring System",
    version="1.0.0",
)

# =====================================
# CORS
# =====================================

origins = [
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =====================================
# REGISTER API ROUTES
# =====================================

app.include_router(api_router)

# =====================================
# STARTUP EVENT
# =====================================


@app.on_event("startup")
async def startup_event():

    # =====================================
    # REGISTER UVICORN EVENT LOOP
    # =====================================

    loop = asyncio.get_running_loop()

    runtime_manager.set_loop(loop)

    print("[RUNTIME LOOP REGISTERED]")

    print("[APP STARTUP COMPLETE]")


# =====================================
# SHUTDOWN EVENT
# =====================================


@app.on_event("shutdown")
async def shutdown_event():

    print("[APP SHUTDOWN]")


# =====================================
# ROOT ROUTE
# =====================================


@app.get("/")
def root():

    return {"message": ("Crowd Monitoring Backend Running")}


# =====================================
# STATIC OUTPUT FILES
# =====================================

app.mount(
    "/outputs",
    StaticFiles(directory="outputs"),
    name="outputs",
)
