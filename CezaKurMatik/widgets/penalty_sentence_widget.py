#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from qt_compat import *
from utils.messagebox_utils import ask_yes_no

class PenaltySentenceWidget(QWidget):
    sentence_changed = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.sentence_parts = []
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        
        # Başlık
        title = QLabel("Hüküm Cümleleri")
        title.setStyleSheet("font-weight: bold; font-size: 14px; color: #2d3748;")
        layout.addWidget(title)
        
        # Liste widget
        self.list_widget = QListWidget()
        self.list_widget.setDragDropMode(QAbstractItemView.InternalMove)
        self.list_widget.setDefaultDropAction(Qt.MoveAction)
        
        # Stil
        self.list_widget.setStyleSheet("""
            QListWidget {
                border: 2px solid #e2e8f0;
                border-radius: 8px;
                background-color: white;
                font-size: 12px;
                min-height: 200px;
            }
            
            QListWidget::item {
                padding: 8px;
                margin: 2px;
                border: 1px solid #e2e8f0;
                border-radius: 4px;
                background-color: #f8f9fa;
            }
            
            QListWidget::item:selected {
                background-color: #2E86AB;
                color: white;
            }
        """)
        
        layout.addWidget(self.list_widget)
        
        # Butonlar
        button_layout = QHBoxLayout()
        
        self.add_btn = QPushButton("Ekle")
        self.edit_btn = QPushButton("Düzenle")
        self.delete_btn = QPushButton("Sil")
        
        button_layout.addWidget(self.add_btn)
        button_layout.addWidget(self.edit_btn)
        button_layout.addWidget(self.delete_btn)
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        
        # Bağlantılar
        self.add_btn.clicked.connect(self.add_sentence)
        self.edit_btn.clicked.connect(self.edit_sentence)
        self.delete_btn.clicked.connect(self.delete_sentence)
        
    def add_sentence_part(self, part_data):
        """Hüküm parçası ekle"""
        self.sentence_parts.append(part_data)
        self.update_list()
        
    def update_list(self):
        """Listeyi güncelle"""
        self.list_widget.clear()
        for i, part in enumerate(self.sentence_parts, 1):
            item_text = f"{i}. {part.get('description', 'Hüküm Parçası')}"
            self.list_widget.addItem(item_text)
            
    def add_sentence(self):
        """Yeni cümle ekle"""
        text, ok = QInputDialog.getText(self, "Yeni Cümle", "Hüküm cümlesini girin:")
        if ok and text:
            part_data = {"description": text, "text": text, "type": "manual"}
            self.add_sentence_part(part_data)
            self.sentence_changed.emit()
            
    def edit_sentence(self):
        """Seçili cümleyi düzenle"""
        current_row = self.list_widget.currentRow()
        if current_row >= 0:
            part = self.sentence_parts[current_row]
            text, ok = QInputDialog.getText(
                self, "Cümle Düzenle", "Hüküm cümlesini düzenleyin:",
                text=part.get('text', '')
            )
            if ok and text:
                self.sentence_parts[current_row]['text'] = text
                self.sentence_parts[current_row]['description'] = text
                self.update_list()
                self.sentence_changed.emit()
                
    def delete_sentence(self):
        """Se?ili c?mleyi sil"""
        current_row = self.list_widget.currentRow()
        if current_row >= 0:
            reply = ask_yes_no(self, "Onay", "Bu c?mleyi silmek istedi?inizden emin misiniz?")
            if reply == QMessageBox.Yes:
                del self.sentence_parts[current_row]
                self.update_list()
                self.sentence_changed.emit()

    def get_sentence_parts(self):
        """Tüm hüküm parçalarını al"""
        return self.sentence_parts
        
    def clear_sentences(self):
        """Tüm cümleleri temizle"""
        self.sentence_parts.clear()
        self.update_list()
        self.sentence_changed.emit()
