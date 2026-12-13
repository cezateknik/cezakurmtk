#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from qt_compat import QMessageBox


def ask_yes_no(parent, title, text, default_button=QMessageBox.No):
    """Yes/No soru kutusunu Türkçe butonlarla göster."""
    msg = QMessageBox(parent)
    msg.setIcon(QMessageBox.Question)
    msg.setWindowTitle(title)
    msg.setText(text)
    msg.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
    msg.setDefaultButton(default_button)

    yes_button = msg.button(QMessageBox.Yes)
    no_button = msg.button(QMessageBox.No)
    if yes_button is not None:
        yes_button.setText("Evet")
    if no_button is not None:
        no_button.setText("Hayır")

    return msg.exec()

