import os
from urllib.parse import quote
 
from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
 
from src.app_loop import get_stats, write_diodes
 
#uv run fastapi run main.py

app = FastAPI(title="My Stats Site")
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
            #"other_site_url": OTHER_SITE_URL,
            "message": message,
            "refresh_interval": {"val": REFRESH_INTERVAL},  # seconds
        },
    )
 
@app.get("/bee-monitoring-stream")
async def bee_monitoring_stream(request: Request):
    return templates.TemplateResponse(
        request,
        "bee_monitoring_stream.html",
        {
            "stats": get_stats(),
            "controls": [{"name": "LEDControl", "label": "LED Control", "type": "number", "min": 0, "max": 7, "value": 0}],
            #"other_site_url": OTHER_SITE_URL,
            "message": "",
            "refresh_interval": {"val": REFRESH_INTERVAL},  # seconds
        },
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
 