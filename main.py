from contextlib import asynccontextmanager
import os, asyncio
 
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import StreamingResponse
 
from src.app_loop import get_stats, write_diodes, config
from src.drivers.pi_video_stream import FrameBuffer, Camera_wrapper

 
#uv run fastapi run main.py

@asynccontextmanager
async def lifespan(app: FastAPI):
    """FastAPI lifespan context manager."""
    # app.state is a namespace for storing arbitrary data that can be accessed throughout the application.
    # Initialize the FrameBuffer and store it in app.state
    
    #setup
    app.state.cam_output = FrameBuffer(asyncio.get_running_loop())    #shared buff for the camera frames
    app.state.camera = Camera_wrapper(app.state.cam_output, config.camera_encoder) #init the camera with access to the shared buffer

    try:
        #loop
        yield   # This is where the application runs. After this point, the cleanup code will execute.
    finally:
        #after loop
        app.state.camera.stop()

app = FastAPI(title="My Stats Site", lifespan=lifespan)
app.mount("/static", StaticFiles(directory="src/web"), name="static")
templates = Jinja2Templates(directory="src/web")
 
# Address of your other hosted site (set as an environment variable or edit here)
OTHER_SITE_URL = os.getenv("OTHER_SITE_URL", "https://example.com")
REFRESH_INTERVAL = 2000 # [ms]
 
 
@app.get("/")
async def home(request: Request, message: str = ""):
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "stats": get_stats(),
            "controls": [{"name": "LEDControl", "label": "LED Control", "type": "number", "min": 0, "max": 7, "value": 0}],
            "other_site_url": "/bee-monitoring-stream",
            "message": message,
            "refresh_interval": {"val": REFRESH_INTERVAL},  # seconds
        },
    )
 
# creates a site
@app.get("/bee-monitoring-stream")
async def bee_monitoring_stream(request: Request):
    return templates.TemplateResponse(
        request,
        "bee_monitoring_stream.html",
        {
            "message": "",
            "refresh_interval": {"val": REFRESH_INTERVAL},  # seconds
        },
    )

@app.get("/video-stream")
async def video_stream():
    return StreamingResponse(
        app.state.camera.get_video_stream(),
        media_type="multipart/x-mixed-replace; boundary=frame",
        headers={"Cache-Control": "no-store"},  #disable caching to ensure the latest frame is always fetched
    )
 
@app.post("/controls")
async def submit_controls(request: Request):
    form = await request.form()
    raw = form.get("LEDControl")
    try:
        cnt = int(raw)
        if cnt < 0 or cnt > 7:
            raise ValueError("LEDControl must be between 0 and 7")
    except ValueError:
        message = f"Invalid LEDControl value: {raw!r}. Must be an integer between 0 and 7."
    else:
        message = await write_diodes(cnt)
    #return RedirectResponse(f"/?message={quote(message)}", status_code=303)
    return {"message": message}

 
@app.get("/api/statistics")
async def statistics_json():
    """The same statistics as JSON, in case another site wants to read them."""
    return get_stats()
 