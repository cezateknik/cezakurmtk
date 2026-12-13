#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from qt_compat import *
from utils.messagebox_utils import ask_yes_no


class DragDropListDelegate(QStyledItemDelegate):
    """Sürükle-bırak sırasında hafif görsel geri bildirim sağlar."""

    def __init__(self, owner):
        super().__init__(owner)
        self.owner = owner

    def paint(self, painter, option, index):
        super().paint(painter, option, index)

        # Bırakılan satırda kısa süreli vurgu animasyonu
        if (
            index.row() == getattr(self.owner, "_flash_row", -1)
            and getattr(self.owner, "_flash_level", 0.0) > 0.0
        ):
            alpha = int(85 * float(self.owner._flash_level))
            if alpha > 0:
                painter.save()
                r = option.rect.adjusted(1, 1, -1, -1)
                painter.setPen(Qt.NoPen)
                painter.setBrush(QColor(14, 165, 233, alpha))
                painter.drawRoundedRect(r, 6, 6)
                painter.restore()


class DragDropListItem(QListWidgetItem):
    def __init__(self, sentence_part):
        super().__init__()
        self.sentence_part = sentence_part
        self.setText(sentence_part.get("description", "Hüküm Parçası"))
        self.setFlags(self.flags() | Qt.ItemIsEditable)


class DragDropListWidget(QListWidget):
    itemOrderChanged = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setDragDropMode(QAbstractItemView.InternalMove)
        self.setDefaultDropAction(Qt.MoveAction)
        self.setSelectionMode(QAbstractItemView.SingleSelection)
        self.setDragEnabled(True)
        self.setAcceptDrops(True)
        self.setDropIndicatorShown(True)
        self.setDragDropOverwriteMode(False)
        self.setAutoScroll(True)
        self.setAutoScrollMargin(42)

        self.setStyleSheet(
            """
            QListWidget {
                border: 2px solid #e2e8f0;
                border-radius: 8px;
                background-color: white;
                font-size: 13px;
                padding: 8px;
            }

            QListWidget::item {
                padding: 12px;
                margin: 4px 0;
                border: 1px solid #e2e8f0;
                border-radius: 6px;
                background-color: #f7fafc;
            }

            QListWidget::item:selected {
                background-color: #2E86AB;
                color: white;
                border-color: #2E86AB;
            }

            QListWidget::item:hover {
                background-color: #edf2f7;
                color: #1f2937;
                border-color: #2E86AB;
            }

            QListWidget::item:selected:hover {
                background-color: #2E86AB;
                color: white;
                border-color: #2E86AB;
            }

            QListWidget::item:drop {
                border-top: 2px solid #0ea5e9;
            }
            """
        )

        self._flash_row = -1
        self._flash_level = 0.0
        self._flash_anim = None
        self.setItemDelegate(DragDropListDelegate(self))

    def add_sentence_part(self, sentence_part):
        item = DragDropListItem(sentence_part)
        self.addItem(item)

    def get_sentence_order(self):
        order = []
        for i in range(self.count()):
            item = self.item(i)
            if isinstance(item, DragDropListItem):
                order.append(item.sentence_part)
        return order

    def get_all_parts(self):
        return self.get_sentence_order()

    def dropEvent(self, event):
        super().dropEvent(event)
        self._play_drop_flash()
        QTimer.singleShot(100, self.itemOrderChanged.emit)

    def _play_drop_flash(self):
        row = self.currentRow()
        if row < 0:
            return
        self._flash_row = row
        if self._flash_anim is not None:
            try:
                self._flash_anim.stop()
            except Exception:
                pass
        self._flash_anim = QVariantAnimation(self)
        self._flash_anim.setStartValue(1.0)
        self._flash_anim.setEndValue(0.0)
        self._flash_anim.setDuration(320)
        self._flash_anim.setEasingCurve(QEasingCurve.OutCubic)
        self._flash_anim.valueChanged.connect(self._on_flash_changed)
        self._flash_anim.finished.connect(self._on_flash_finished)
        self._flash_anim.start()

    def _on_flash_changed(self, value):
        try:
            self._flash_level = float(value)
        except Exception:
            self._flash_level = 0.0
        self.viewport().update()

    def _on_flash_finished(self):
        self._flash_row = -1
        self._flash_level = 0.0
        self.viewport().update()

    def mousePressEvent(self, event):
        super().mousePressEvent(event)
        if event.button() == Qt.RightButton:
            self.show_context_menu(event.pos())

    def show_context_menu(self, position):
        item = self.itemAt(position)
        if item:
            menu = QMenu(self)

            edit_action = menu.addAction("Düzenle")
            delete_action = menu.addAction("Sil")
            menu.addSeparator()
            move_up_action = menu.addAction("Yukarı Taşı")
            move_down_action = menu.addAction("Aşağı Taşı")

            action = menu.exec(self.mapToGlobal(position))

            if action == edit_action:
                self.edit_item(item)
            elif action == delete_action:
                self.delete_item(item)
            elif action == move_up_action:
                self.move_item_up(item)
            elif action == move_down_action:
                self.move_item_down(item)

    def edit_item(self, item):
        current_text = item.sentence_part.get("text", "")
        text, ok = QInputDialog.getMultiLineText(
            self,
            "Hüküm Parçasını Düzenle",
            "Hüküm metnini düzenleyin:",
            current_text,
        )
        if ok and text:
            item.sentence_part["text"] = text
            item.sentence_part["description"] = text[:50] + "..." if len(text) > 50 else text
            item.setText(item.sentence_part["description"])
            self.itemOrderChanged.emit()

    def delete_item(self, item):
        reply = ask_yes_no(
            self,
            "Onay",
            "Bu hüküm parçasını silmek istediğinizden emin misiniz?",
        )
        if reply == QMessageBox.Yes:
            row = self.row(item)
            self.takeItem(row)
            self.itemOrderChanged.emit()

    def move_item_up(self, item):
        row = self.row(item)
        if row > 0:
            item = self.takeItem(row)
            self.insertItem(row - 1, item)
            self.setCurrentRow(row - 1)
            self.itemOrderChanged.emit()

    def move_item_down(self, item):
        row = self.row(item)
        if row < self.count() - 1:
            item = self.takeItem(row)
            self.insertItem(row + 1, item)
            self.setCurrentRow(row + 1)
            self.itemOrderChanged.emit()

    def move_selected_up(self):
        item = self.currentItem()
        if item is None:
            return
        self.move_item_up(item)

    def move_selected_down(self):
        item = self.currentItem()
        if item is None:
            return
        self.move_item_down(item)

