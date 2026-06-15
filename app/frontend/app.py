from __future__ import annotations

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

router = APIRouter(tags=["debug-ui"])
templates = Jinja2Templates(directory="app/frontend/templates")


@router.get("/debug", response_class=HTMLResponse)
def debug_home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

