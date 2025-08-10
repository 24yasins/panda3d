from __future__ import annotations
import os
from typing import Optional

from fastapi import FastAPI, Request, Depends, Form
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .database import init_db, SessionLocal
from .repositories import list_items, create_item, update_item, delete_item, record_stock_movement
from .models import Item, StockMovementType


app = FastAPI(title="Depom Web")

# Resolve project base (two levels up from this file)
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")
STATIC_DIR = os.path.join(BASE_DIR, "static")

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
templates = Jinja2Templates(directory=TEMPLATES_DIR)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.get("/")
def root() -> RedirectResponse:
    return RedirectResponse(url="/items", status_code=303)


@app.get("/items")
def items_page(request: Request, db=Depends(get_db)):
    items = list_items(db)
    return templates.TemplateResponse("items_list.html", {"request": request, "items": items})


@app.post("/items")
def create_item_post(
    request: Request,
    name: str = Form(...),
    sku: Optional[str] = Form(None),
    barcode: Optional[str] = Form(None),
    unit: str = Form("adet"),
    min_stock: Optional[float] = Form(None),
    db=Depends(get_db),
):
    with db.begin():
        create_item(db, name=name.strip(), sku=(sku or None), barcode=(barcode or None), unit=unit, min_stock=min_stock)
    return RedirectResponse(url="/items", status_code=303)


@app.get("/items/{item_id}/edit")
def edit_item_get(request: Request, item_id: int, db=Depends(get_db)):
    item = db.get(Item, item_id)
    if item is None:
        return RedirectResponse(url="/items", status_code=303)
    return templates.TemplateResponse("item_edit.html", {"request": request, "item": item})


@app.post("/items/{item_id}/edit")
def edit_item_post(
    request: Request,
    item_id: int,
    name: str = Form(...),
    sku: Optional[str] = Form(None),
    barcode: Optional[str] = Form(None),
    unit: str = Form("adet"),
    min_stock: Optional[float] = Form(None),
    db=Depends(get_db),
):
    item = db.get(Item, item_id)
    if item is None:
        return RedirectResponse(url="/items", status_code=303)
    with db.begin():
        update_item(
            db,
            item,
            name=name.strip(),
            sku=(sku or None),
            barcode=(barcode or None),
            unit=unit,
            min_stock=min_stock,
        )
    return RedirectResponse(url="/items", status_code=303)


@app.post("/items/{item_id}/delete")
def delete_item_post(item_id: int, db=Depends(get_db)):
    item = db.get(Item, item_id)
    if item is not None:
        with db.begin():
            delete_item(db, item)
    return RedirectResponse(url="/items", status_code=303)


@app.post("/items/{item_id}/move-in")
def move_in_item_post(item_id: int, quantity: float = Form(...), db=Depends(get_db)):
    item = db.get(Item, item_id)
    if item is not None and quantity > 0:
        with db.begin():
            record_stock_movement(db, item=item, movement_type=StockMovementType.INWARD, quantity=quantity)
    return RedirectResponse(url="/items", status_code=303)


@app.post("/items/{item_id}/move-out")
def move_out_item_post(item_id: int, quantity: float = Form(...), db=Depends(get_db)):
    item = db.get(Item, item_id)
    if item is not None and quantity > 0:
        with db.begin():
            record_stock_movement(db, item=item, movement_type=StockMovementType.OUTWARD, quantity=quantity)
    return RedirectResponse(url="/items", status_code=303)