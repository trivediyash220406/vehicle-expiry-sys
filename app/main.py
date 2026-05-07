from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.database import engine, Base
from app.routers import vehicles, challans, camera, stats


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Vehicle Expiry Enforcement System",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(vehicles.router)
app.include_router(challans.router)
app.include_router(camera.router)
app.include_router(stats.router)

app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
def dashboard():
    return FileResponse("static/index.html")


@app.get("/vehicles")
def vehicles_page():
    return FileResponse("static/vehicles.html")


@app.get("/challans")
def challans_page():
    return FileResponse("static/challans.html")


@app.get("/camera")
def camera_page():
    return FileResponse("static/camera.html")
