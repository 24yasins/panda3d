from __future__ import annotations
from typing import Optional

from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLineEdit,
    QComboBox,
    QVBoxLayout,
)


class ItemDialog(QDialog):
    def __init__(self, parent=None, *, title: str = "Ürün / Malzeme", initial: Optional[dict] = None) -> None:
        super().__init__(parent)
        self.setWindowTitle(title)

        self.name_edit = QLineEdit()
        self.sku_edit = QLineEdit()
        self.barcode_edit = QLineEdit()
        self.unit_combo = QComboBox()
        self.unit_combo.addItems(["adet", "kg", "koli", "paket", "metre"]) 
        self.min_stock_edit = QLineEdit()

        form = QFormLayout()
        form.addRow("Ad", self.name_edit)
        form.addRow("Stok Kodu", self.sku_edit)
        form.addRow("Barkod", self.barcode_edit)
        form.addRow("Birim", self.unit_combo)
        form.addRow("Asgari Stok", self.min_stock_edit)

        self.buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(self.buttons)

        if initial:
            self.name_edit.setText(initial.get("name", ""))
            self.sku_edit.setText(initial.get("sku", ""))
            self.barcode_edit.setText(initial.get("barcode", ""))
            unit = initial.get("unit") or "adet"
            idx = max(0, self.unit_combo.findText(unit))
            self.unit_combo.setCurrentIndex(idx)
            self.min_stock_edit.setText(str(initial.get("min_stock", "")))

    def get_values(self) -> dict:
        min_stock_text = self.min_stock_edit.text().strip()
        return {
            "name": self.name_edit.text().strip(),
            "sku": self.sku_edit.text().strip() or None,
            "barcode": self.barcode_edit.text().strip() or None,
            "unit": self.unit_combo.currentText(),
            "min_stock": float(min_stock_text) if min_stock_text else None,
        }