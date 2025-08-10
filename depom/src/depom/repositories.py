from __future__ import annotations
from decimal import Decimal
from typing import Iterable, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Item, Supplier, StockMovement, StockMovementType


def list_items(session: Session) -> list[Item]:
    return list(session.execute(select(Item).order_by(Item.name.asc())).scalars())


def get_item(session: Session, item_id: int) -> Optional[Item]:
    return session.get(Item, item_id)


def create_item(
    session: Session,
    *,
    name: str,
    sku: Optional[str] = None,
    barcode: Optional[str] = None,
    unit: str = "adet",
    description: Optional[str] = None,
    min_stock: Optional[float] = None,
    supplier: Optional[Supplier] = None,
) -> Item:
    item = Item(
        name=name,
        sku=sku,
        barcode=barcode,
        unit=unit,
        description=description,
        min_stock=min_stock if min_stock is None else Decimal(str(min_stock)),
    )
    if supplier is not None:
        item.supplier = supplier
    session.add(item)
    session.flush()
    return item


def update_item(session: Session, item: Item, **fields) -> Item:
    for key, value in fields.items():
        if hasattr(item, key):
            setattr(item, key, value)
    session.flush()
    return item


def delete_item(session: Session, item: Item) -> None:
    session.delete(item)


def record_stock_movement(
    session: Session,
    *,
    item: Item,
    movement_type: StockMovementType,
    quantity: float,
    reference_no: Optional[str] = None,
    note: Optional[str] = None,
) -> StockMovement:
    qty_dec = Decimal(str(quantity))
    movement = StockMovement(
        item=item,
        movement_type=movement_type,
        quantity=qty_dec,
        reference_no=reference_no,
        note=note,
    )
    session.add(movement)

    # Update running stock
    if movement_type == StockMovementType.INWARD:
        item.current_stock = (item.current_stock or Decimal("0")) + qty_dec
    else:
        item.current_stock = (item.current_stock or Decimal("0")) - qty_dec

    session.flush()
    return movement