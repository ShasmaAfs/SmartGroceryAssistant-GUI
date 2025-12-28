# Smart Grocery Shopping Assistant - Professional GUI (PySide6)
# Run: python -m gui.app from workspace root
# Requires: PySide6

import sys
import os
import datetime as dt
from typing import List

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QPalette, QColor, QBrush
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QTabWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QMessageBox,
    QCheckBox,
    QFormLayout,
    QListWidget,
    QListWidgetItem,
    QMenu,
)

# Import core from src package (ensure PYTHONPATH includes ./src)
"""
Ensure the 'src' folder is on sys.path so that
the package 'smart_grocery' resolves regardless of environment.
"""
ROOT_DIR = os.path.dirname(os.path.dirname(__file__))
SRC_DIR = os.path.join(ROOT_DIR, "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from smart_grocery import core


def compute_suggestions() -> List[str]:
    today = dt.date.today()
    suggestions = []

    # Rule 1: Items bought 5–9 days ago
    for entry in core.purchase_history:
        name = entry["name"].lower()
        days_ago = (today - entry["date"]).days
        if 5 <= days_ago <= 9 and name not in core.grocery_list:
            if name not in suggestions:
                suggestions.append(name)

    # Rule 2: Staples not bought for 14+ days or never
    for staple in core.STAPLE_ITEMS:
        last = core.find_last_purchase(staple)
        if last is None:
            if staple not in suggestions and staple not in core.grocery_list:
                suggestions.append(staple)
        else:
            days_ago = (today - last["date"]).days
            if days_ago > 14 and staple not in core.grocery_list and staple not in suggestions:
                suggestions.append(staple)

    return suggestions


class GroceryAssistantGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Smart Grocery Assistant")
        self.setMinimumSize(980, 640)
        self._apply_fusion_palette()
        self._build_ui()

    def _apply_fusion_palette(self):
        QApplication.setStyle("Fusion")
        palette = QPalette()
        palette.setColor(QPalette.Window, QColor(245, 245, 245))
        palette.setColor(QPalette.WindowText, Qt.black)
        palette.setColor(QPalette.Base, QColor(255, 255, 255))
        palette.setColor(QPalette.AlternateBase, QColor(240, 240, 240))
        palette.setColor(QPalette.Text, Qt.black)
        palette.setColor(QPalette.Button, QColor(230, 230, 230))
        palette.setColor(QPalette.ButtonText, Qt.black)
        palette.setColor(QPalette.Highlight, QColor(0, 120, 215))
        palette.setColor(QPalette.HighlightedText, Qt.white)
        QApplication.setPalette(palette)

    def _build_ui(self):
        refresh_action = QAction("Refresh", self)
        refresh_action.triggered.connect(self.refresh_all_views)
        self.menuBar().addAction(refresh_action)

        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)

        # Grocery List
        self.tab_list = QWidget(); self.tabs.addTab(self.tab_list, "Grocery List")
        self._build_tab_list()
        # Add Item
        self.tab_add = QWidget(); self.tabs.addTab(self.tab_add, "Add Item")
        self._build_tab_add()
        # Purchase
        self.tab_purchase = QWidget(); self.tabs.addTab(self.tab_purchase, "Mark Purchased")
        self._build_tab_purchase()
        # Suggestions
        self.tab_suggest = QWidget(); self.tabs.addTab(self.tab_suggest, "Smart Suggestions")
        self._build_tab_suggest()
        # Expiry
        self.tab_expiry = QWidget(); self.tabs.addTab(self.tab_expiry, "Expiry Reminders")
        self._build_tab_expiry()
        # History
        self.tab_history = QWidget(); self.tabs.addTab(self.tab_history, "Purchase History")
        self._build_tab_history()

        self.refresh_all_views()

    # ---------- Tab: Grocery List ----------
    def _build_tab_list(self):
        layout = QVBoxLayout(); self.tab_list.setLayout(layout)
        header = QLabel("Your current grocery list"); header.setStyleSheet("font-size: 18px; font-weight: 600;"); layout.addWidget(header)
        self.table_list = QTableWidget(0, 1)
        self.table_list.setHorizontalHeaderLabels(["Item"])
        self.table_list.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table_list.setSelectionBehavior(QTableWidget.SelectRows)
        self.table_list.setSelectionMode(QTableWidget.MultiSelection)
        self.table_list.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table_list.customContextMenuRequested.connect(self._show_list_context_menu)
        layout.addWidget(self.table_list)
        buttons = QHBoxLayout()
        btn_rm = QPushButton("Remove Selected"); btn_rm.clicked.connect(self._remove_selected_from_list); buttons.addWidget(btn_rm)
        btn_clear = QPushButton("Clear List"); btn_clear.clicked.connect(self._clear_grocery_list); buttons.addWidget(btn_clear)
        buttons.addStretch(); layout.addLayout(buttons)

    def _show_list_context_menu(self, pos):
        row = self.table_list.rowAt(pos.y())
        if row < 0:
            return
        name_item = self.table_list.item(row, 0)
        if not name_item:
            return
        name = name_item.text()
        menu = QMenu(self)
        act_remove = menu.addAction("Remove from List")
        chosen = menu.exec(self.table_list.mapToGlobal(pos))
        if chosen == act_remove:
            if name in core.grocery_list:
                core.grocery_list.remove(name)
            self.refresh_list_view()

    def _remove_selected_from_list(self):
        rows = sorted({idx.row() for idx in self.table_list.selectedIndexes()}, reverse=True)
        if not rows:
            QMessageBox.information(self, "No selection", "Select one or more items to remove."); return
        for r in rows:
            name = self.table_list.item(r, 0).text()
            if name in core.grocery_list: core.grocery_list.remove(name)
        self.refresh_list_view()

    def _clear_grocery_list(self):
        if QMessageBox.question(self, "Confirm", "Clear the entire grocery list?") == QMessageBox.Yes:
            core.grocery_list.clear(); self.refresh_list_view()

    def refresh_list_view(self):
        self.table_list.setRowCount(0)
        for item in core.grocery_list:
            r = self.table_list.rowCount(); self.table_list.insertRow(r)
            self.table_list.setItem(r, 0, QTableWidgetItem(item))

    # ---------- Tab: Add Item ----------
    def _build_tab_add(self):
        layout = QVBoxLayout(); self.tab_add.setLayout(layout)
        form = QFormLayout(); self.input_item = QLineEdit(); self.input_item.setPlaceholderText("e.g., milk, white bread, rice"); form.addRow("Item:", self.input_item)
        self.chk_use_healthier = QCheckBox("Use healthier alternative if available"); self.chk_use_healthier.setChecked(True); form.addRow("Healthier:", self.chk_use_healthier)
        layout.addLayout(form)
        actions = QHBoxLayout(); btn_add = QPushButton("Add to List"); btn_add.clicked.connect(self._add_item); actions.addWidget(btn_add); actions.addStretch(); layout.addLayout(actions)
        self.lbl_hint = QLabel(""); self.lbl_hint.setStyleSheet("color: #555;"); layout.addWidget(self.lbl_hint)
        layout.addStretch()

    def _add_item(self):
        raw = self.input_item.text().strip().lower()
        if not raw:
            QMessageBox.warning(self, "Empty", "Please type an item name."); return
        item = raw
        hint_messages = []
        if self.chk_use_healthier.isChecked() and raw in core.HEALTHIER_ALTERNATIVES:
            alt = core.HEALTHIER_ALTERNATIVES[raw]; item = alt; hint_messages.append(f"Healthier option applied: {raw} → {alt}")
        shelf_life = core.get_shelf_life(item)
        if shelf_life <= 3:
            hint_messages.append(f"Warning: This item expires quickly ({shelf_life} days shelf life).")
            reply = QMessageBox.question(
                self,
                "Short Shelf Life Warning",
                f"'{item}' has a short shelf life of {shelf_life} days. Do you still want to add it to the grocery list?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            if reply == QMessageBox.No:
                return
        self.lbl_hint.setText(" ".join(hint_messages))
        # Check for near expiry warning
        if core.is_item_near_expiry(item):
            reply = QMessageBox.question(
                self,
                "Near Expiry Warning",
                f"You have '{item}' in your inventory that is near expiry. Do you still want to add it to the grocery list?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            if reply == QMessageBox.No:
                return
        # Prevent duplicates
        if item in core.grocery_list:
            QMessageBox.information(self, "Already in list", f"'{item}' is already in your grocery list.")
            return
        expiry_date = core.get_expiry_date(item)
        core.grocery_list.append(item); self.input_item.clear(); QMessageBox.information(self, "Added", f"'{item}' added to grocery list. Expected expiry: {expiry_date}.")
        self.refresh_list_view(); self.refresh_suggest_view()

    # ---------- Tab: Mark Purchased ----------
    def _build_tab_purchase(self):
        layout = QVBoxLayout(); self.tab_purchase.setLayout(layout)
        header = QLabel("Select items to mark as purchased"); header.setStyleSheet("font-size: 18px; font-weight: 600;"); layout.addWidget(header)
        self.table_purchase = QTableWidget(0, 1)
        self.table_purchase.setHorizontalHeaderLabels(["Item"])
        self.table_purchase.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table_purchase.setSelectionBehavior(QTableWidget.SelectRows)
        self.table_purchase.setSelectionMode(QTableWidget.MultiSelection)
        layout.addWidget(self.table_purchase)
        actions = QHBoxLayout();
        btn_select_all = QPushButton("Select All")
        btn_select_all.clicked.connect(self._select_all_purchase_rows)
        actions.addWidget(btn_select_all)
        btn_mark = QPushButton("Mark Purchased")
        btn_mark.clicked.connect(self._mark_selected_purchased)
        actions.addWidget(btn_mark)
        actions.addStretch(); layout.addLayout(actions)

    def refresh_purchase_view(self):
        self.table_purchase.setRowCount(0)
        for item in core.grocery_list:
            r = self.table_purchase.rowCount(); self.table_purchase.insertRow(r)
            self.table_purchase.setItem(r, 0, QTableWidgetItem(item))

    def _mark_selected_purchased(self):
        rows = {idx.row() for idx in self.table_purchase.selectedIndexes()}
        if not rows:
            QMessageBox.information(self, "No selection", "Select one or more items to mark purchased."); return
        selected = [self.table_purchase.item(r, 0).text() for r in rows]
        # Confirm
        list_text = "\n".join(f"• {name}" for name in selected)
        confirm = QMessageBox.question(
            self,
            "Confirm Purchase",
            f"Mark these items as purchased and remove from grocery list?\n\n{list_text}",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if confirm != QMessageBox.Yes:
            return
        for item in selected:
            core.purchase_history.append({"name": item, "date": dt.date.today()})
            expiry = core.get_expiry_date(item)
            core.inventory.append({"name": item, "purchase_date": dt.date.today(), "expiry_date": expiry})
            if item in core.grocery_list: core.grocery_list.remove(item)
        QMessageBox.information(self, "Updated", "Selected items have been recorded as purchased."); self.refresh_all_views()

    def _select_all_purchase_rows(self):
        self.table_purchase.selectAll()

    # ---------- Tab: Suggestions ----------
    def _build_tab_suggest(self):
        layout = QVBoxLayout(); self.tab_suggest.setLayout(layout)
        header = QLabel("Smart suggestions based on your history and staples"); header.setStyleSheet("font-size: 18px; font-weight: 600;"); layout.addWidget(header)
        self.list_suggest = QListWidget(); layout.addWidget(self.list_suggest)
        self.list_suggest.itemDoubleClicked.connect(self._add_suggestion_on_double_click)
        actions = QHBoxLayout(); btn_add_sel = QPushButton("Add Selected Suggestions"); btn_add_sel.clicked.connect(self._add_selected_suggestions); actions.addWidget(btn_add_sel)
        btn_refresh = QPushButton("Refresh Suggestions"); btn_refresh.clicked.connect(self.refresh_suggest_view); actions.addWidget(btn_refresh)
        actions.addStretch(); layout.addLayout(actions)

    def refresh_suggest_view(self):
        self.list_suggest.clear(); suggestions = compute_suggestions()
        if not suggestions:
            self.list_suggest.addItem(QListWidgetItem("No suggestions at the moment.")); return
        for item in suggestions:
            last = core.find_last_purchase(item)
            if last:
                days_ago = (dt.date.today() - last["date"]).days; text = f"{item} (last bought {days_ago} days ago)"
            else:
                text = f"{item} (common staple item)"
            lw = QListWidgetItem(text)
            # Store the real item name to avoid splitting issues on multi-word names
            lw.setData(Qt.UserRole, item)
            lw.setFlags(lw.flags() | Qt.ItemIsUserCheckable)
            lw.setCheckState(Qt.Unchecked)
            self.list_suggest.addItem(lw)

    def _add_selected_suggestions(self):
        added = []
        for i in range(self.list_suggest.count()):
            item = self.list_suggest.item(i)
            if item.checkState() == Qt.Checked:
                name = item.data(Qt.UserRole) or item.text()
                if name in core.grocery_list:
                    continue
                core.grocery_list.append(name); added.append(name)
        if added:
            QMessageBox.information(self, "Added", f"Added: {', '.join(added)}")
        self.refresh_list_view()

    def _add_suggestion_on_double_click(self, item: QListWidgetItem):
        name = item.data(Qt.UserRole) or item.text()
        if name in core.grocery_list:
            QMessageBox.information(self, "Already in list", f"'{name}' is already in your grocery list.")
            return
        core.grocery_list.append(name)
        QMessageBox.information(self, "Added", f"Added: {name}")
        self.refresh_list_view()

    # ---------- Tab: Expiry ----------
    def _build_tab_expiry(self):
        layout = QVBoxLayout(); self.tab_expiry.setLayout(layout)
        header = QLabel("Expiry reminders for items in your inventory"); header.setStyleSheet("font-size: 18px; font-weight: 600;"); layout.addWidget(header)
        self.table_expiry = QTableWidget(0, 4)
        self.table_expiry.setHorizontalHeaderLabels(["Item", "Purchased", "Expiry", "Days Left"])
        hv = self.table_expiry.horizontalHeader(); hv.setSectionResizeMode(0, QHeaderView.Stretch); hv.setSectionResizeMode(1, QHeaderView.ResizeToContents); hv.setSectionResizeMode(2, QHeaderView.ResizeToContents); hv.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        layout.addWidget(self.table_expiry)
        btn = QPushButton("Refresh Reminders"); btn.clicked.connect(self.refresh_expiry_view); layout.addWidget(btn)

    def refresh_expiry_view(self):
        self.table_expiry.setRowCount(0); today = dt.date.today()
        for rec in core.inventory:
            name = rec["name"]; purchase_date = rec["purchase_date"]; expiry_date = rec["expiry_date"]; days_left = (expiry_date - today).days
            r = self.table_expiry.rowCount(); self.table_expiry.insertRow(r)
            self.table_expiry.setItem(r, 0, QTableWidgetItem(name))
            self.table_expiry.setItem(r, 1, QTableWidgetItem(str(purchase_date)))
            self.table_expiry.setItem(r, 2, QTableWidgetItem(str(expiry_date)))
            days_item = QTableWidgetItem(str(days_left))
            if days_left < 0:
                days_item.setForeground(QBrush(QColor("red")))
            elif days_left <= 2:
                days_item.setForeground(QBrush(QColor("orange")))
            self.table_expiry.setItem(r, 3, days_item)

    # ---------- Tab: History ----------
    def _build_tab_history(self):
        layout = QVBoxLayout(); self.tab_history.setLayout(layout)
        header = QLabel("Purchase history"); header.setStyleSheet("font-size: 18px; font-weight: 600;"); layout.addWidget(header)
        self.table_history = QTableWidget(0, 2)
        self.table_history.setHorizontalHeaderLabels(["Item", "Date"])
        self.table_history.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table_history.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        layout.addWidget(self.table_history)
        btn = QPushButton("Refresh History"); btn.clicked.connect(self.refresh_history_view); layout.addWidget(btn)

    def refresh_history_view(self):
        self.table_history.setRowCount(0)
        for rec in core.purchase_history:
            r = self.table_history.rowCount(); self.table_history.insertRow(r)
            self.table_history.setItem(r, 0, QTableWidgetItem(rec["name"]))
            self.table_history.setItem(r, 1, QTableWidgetItem(str(rec["date"])))

    # ---------- All views ----------
    def refresh_all_views(self):
        self.refresh_list_view(); self.refresh_purchase_view(); self.refresh_suggest_view(); self.refresh_expiry_view(); self.refresh_history_view()


def main():
    app = QApplication(sys.argv)
    win = GroceryAssistantGUI(); win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
