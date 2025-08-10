from __future__ import annotations
from typing import Any, Sequence

from PySide6.QtCore import Qt, QAbstractTableModel, QModelIndex

from ..models import Item


class ItemsTableModel(QAbstractTableModel):
    def __init__(self, items: list[Item] | None = None) -> None:
        super().__init__()
        self._items: list[Item] = items or []
        self._headers: list[str] = [
            "ID",
            "Ad",
            "Stok Kodu",
            "Barkod",
            "Birim",
            "Mevcut Stok",
            "Asgari Stok",
        ]

    def setItems(self, items: list[Item]) -> None:  # noqa: N802 - Qt naming
        self.beginResetModel()
        self._items = list(items)
        self.endResetModel()

    # --- Model basics
    def rowCount(self, parent: QModelIndex | None = None) -> int:  # noqa: N802
        return 0 if parent and parent.isValid() else len(self._items)

    def columnCount(self, parent: QModelIndex | None = None) -> int:  # noqa: N802
        return 0 if parent and parent.isValid() else len(self._headers)

    def headerData(self, section: int, orientation: Qt.Orientation, role: int = Qt.DisplayRole) -> Any:  # noqa: N802
        if role != Qt.DisplayRole:
            return None
        if orientation == Qt.Horizontal and 0 <= section < len(self._headers):
            return self._headers[section]
        return int(section + 1)

    def data(self, index: QModelIndex, role: int = Qt.DisplayRole) -> Any:  # noqa: N802
        if not index.isValid() or not (0 <= index.row() < len(self._items)):
            return None
        item = self._items[index.row()]
        col = index.column()

        if role in (Qt.DisplayRole, Qt.EditRole):
            if col == 0:
                return item.id
            if col == 1:
                return item.name
            if col == 2:
                return item.sku
            if col == 3:
                return item.barcode
            if col == 4:
                return item.unit
            if col == 5:
                return str(item.current_stock)
            if col == 6:
                return str(item.min_stock) if item.min_stock is not None else ""
        return None

    def itemAt(self, row: int) -> Item | None:
        if 0 <= row < len(self._items):
            return self._items[row]
        return None