from __future__ import annotations
from typing import Optional

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QTableView,
    QMessageBox,
)

from ..database import SessionLocal
from ..repositories import (
    list_items,
    create_item,
    update_item,
    delete_item,
    record_stock_movement,
)
from ..models import Item, StockMovementType
from .items_model import ItemsTableModel
from .item_dialog import ItemDialog


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Depom - Depo Yönetimi")
        self.resize(1000, 600)

        self.session = SessionLocal()

        self.items_model = ItemsTableModel([])
        self.items_view = QTableView()
        self.items_view.setModel(self.items_model)
        self.items_view.setSelectionBehavior(QTableView.SelectRows)
        self.items_view.setSelectionMode(QTableView.SingleSelection)
        self.items_view.setEditTriggers(QTableView.NoEditTriggers)
        self.items_view.setAlternatingRowColors(True)
        self.items_view.horizontalHeader().setStretchLastSection(True)

        # Buttons
        self.add_btn = QPushButton("Ekle")
        self.edit_btn = QPushButton("Düzenle")
        self.delete_btn = QPushButton("Sil")
        self.in_btn = QPushButton("Giriş")
        self.out_btn = QPushButton("Çıkış")
        self.refresh_btn = QPushButton("Yenile")

        self.add_btn.clicked.connect(self.on_add)
        self.edit_btn.clicked.connect(self.on_edit)
        self.delete_btn.clicked.connect(self.on_delete)
        self.in_btn.clicked.connect(lambda: self.on_move(StockMovementType.INWARD))
        self.out_btn.clicked.connect(lambda: self.on_move(StockMovementType.OUTWARD))
        self.refresh_btn.clicked.connect(self.refresh_items)

        buttons_layout = QHBoxLayout()
        for b in (self.add_btn, self.edit_btn, self.delete_btn, self.in_btn, self.out_btn, self.refresh_btn):
            buttons_layout.addWidget(b)
        buttons_layout.addStretch(1)

        central = QWidget()
        v = QVBoxLayout(central)
        v.addLayout(buttons_layout)
        v.addWidget(self.items_view, 1)
        self.setCentralWidget(central)

        self.refresh_items()

    # --- Helpers
    def selected_item(self) -> Optional[Item]:
        idxs = self.items_view.selectionModel().selectedRows()
        if not idxs:
            return None
        row = idxs[0].row()
        return self.items_model.itemAt(row)

    def refresh_items(self) -> None:
        items = list_items(self.session)
        self.items_model.setItems(items)

    # --- Actions
    def on_add(self) -> None:
        dlg = ItemDialog(self, title="Ürün / Malzeme Ekle")
        if dlg.exec() == dlg.Accepted:
            values = dlg.get_values()
            if not values["name"]:
                QMessageBox.warning(self, "Eksik Bilgi", "Ad alanı boş olamaz")
                return
            with self.session.begin():
                create_item(self.session, **values)
            self.refresh_items()

    def on_edit(self) -> None:
        item = self.selected_item()
        if not item:
            QMessageBox.information(self, "Seçim Yok", "Lütfen bir satır seçin")
            return
        dlg = ItemDialog(
            self,
            title="Ürün / Malzeme Düzenle",
            initial={
                "name": item.name,
                "sku": item.sku,
                "barcode": item.barcode,
                "unit": item.unit,
                "min_stock": item.min_stock,
            },
        )
        if dlg.exec() == dlg.Accepted:
            values = dlg.get_values()
            if not values["name"]:
                QMessageBox.warning(self, "Eksik Bilgi", "Ad alanı boş olamaz")
                return
            with self.session.begin():
                update_item(self.session, item, **values)
            self.refresh_items()

    def on_delete(self) -> None:
        item = self.selected_item()
        if not item:
            QMessageBox.information(self, "Seçim Yok", "Lütfen bir satır seçin")
            return
        if QMessageBox.question(
            self,
            "Sil",
            f"'{item.name}' kaydını silmek istediğinize emin misiniz?",
        ) == QMessageBox.Yes:
            try:
                with self.session.begin():
                    delete_item(self.session, item)
                self.refresh_items()
            except Exception as exc:  # pragma: no cover
                QMessageBox.critical(self, "Hata", f"Silme işlemi başarısız: {exc}")

    def on_move(self, movement_type: StockMovementType) -> None:
        item = self.selected_item()
        if not item:
            QMessageBox.information(self, "Seçim Yok", "Lütfen bir satır seçin")
            return
        from PySide6.QtWidgets import QInputDialog

        title = "Stok Girişi" if movement_type == StockMovementType.INWARD else "Stok Çıkışı"
        qty, ok = QInputDialog.getDouble(self, title, "Miktar", 1.0, 0.0, 1e9, 2)
        if not ok or qty <= 0:
            return
        with self.session.begin():
            record_stock_movement(self.session, item=item, movement_type=movement_type, quantity=qty)
        self.refresh_items()