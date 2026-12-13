#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import math
import re
from qt_compat import (
    QButtonGroup,
    QCheckBox,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QRadioButton,
    QVBoxLayout,
    QWidget,
)
from data.suc_tanimlari import ORTAK_HUKUMLER
from forms.base_form import BaseCrimeForm


class DolandiricilikForm(BaseCrimeForm):
    def __init__(self, crime_data, calculator, parent=None):
        self.bent_158_1 = {}
        self.fraud_module_group = None
        self.fraud_module_toggle = None
        self.fraud_module_content = None
        self.fraud_amount_input = None
        self.fraud_before_radio = None
        self.fraud_after_radio = None
        self.fraud_result_label = None
        self.fraud_days = None
        self.bent_158_1_note = None
        self._critical_bent_active = False
        self._pre_critical_penalty = None
        self._auto_critical_penalty = None
        super().__init__(crime_data, calculator, parent)
        self._normalize_158_3_orgut_template_persist()
        self._normalize_158_2_template_persist()

    def _normalize_158_3_orgut_template_text(self, text):
        s = str(text or "")
        s = s.replace(
            "TCK'nın 157 ve 158. maddelerinde düzenlenen suçun, suç işlemek için teşkil edilmiş bir örgütün faaliyeti çerçevesinde işlendiği anlaşıldığından;",
            "Suçun suç işlemek için teşkil edilmiş bir örgütün faaliyeti çerçevesinde işlendiği anlaşıldığından;",
        )
        return s

    def _normalize_158_3_orgut_template_persist(self):
        self._persist_template_normalization(
            "dolandiricilik/qualified/158_3_orgut/v1",
            self._normalize_158_3_orgut_template_text,
        )

    def _normalize_158_2_template_text(self, text):
        s = str(text or "")
        return s.replace(
            "{Sanığın} kamu görevlileriyle ilişkisinin olduğundan, onlar nezdinde hatırı sayıldığından bahisle ve "
            "belli bir işin gördürüleceği vaadiyle aldatarak menfaat temin ettiği sabit olmakla; ",
            "{Sanığın} <b>nitelikli dolandırıcılık</b> suçunu işlediği sabit olmakla, ",
        )

    def _normalize_158_2_template_persist(self):
        self._persist_template_normalization(
            "dolandiricilik/base_crime/158_2/v1",
            self._normalize_158_2_template_text,
        )

    def init_ui(self):
        """Dolandırıcılık formunda alt sınır modülünü Ceza Miktarı ile Suç Fıkrası arasına yerleştir."""
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(16)

        if "uyari_metni" in self.crime_data and self.crime_data["uyari_metni"]:
            self.create_warning_message(main_layout)

        self.create_penalty_inputs(main_layout)
        self.create_article_selection(main_layout)
        self.create_fraud_min_module(main_layout)
        # Modülü görselde Ceza Miktarı ile Suç Fıkrası arasına yerleştir
        main_layout.removeWidget(self.fraud_module_group)
        main_layout.insertWidget(2, self.fraud_module_group)

        if "ozel_durumlar" in self.crime_data:
            self.create_special_conditions(main_layout)

        self.create_intent_section(main_layout)

        if self.crime_data.get("nitelikli_haller"):
            self.create_qualified_circumstances(main_layout)

        if "agirlasmis_haller" in self.crime_data:
            self.create_aggravated_circumstances(main_layout)

        self.create_common_provisions(main_layout)
        self.create_other_provisions(main_layout)
        self.create_protective_measures_section(main_layout)
        self.create_litigation_costs_section(main_layout)
        self.create_kanun_yollari_section(main_layout)

        main_layout.addStretch()

    def create_fraud_min_module(self, parent_layout):
        self.fraud_module_group = QGroupBox("Menfaatin İki Katı Hesaplama (e, f, j, k ve l)")
        self.fraud_module_group.setObjectName("fraudMinModule")
        self.fraud_module_group.setStyleSheet(
            """
            QGroupBox#fraudMinModule {
                margin-top: 14px;
                padding: 15px 13px 13px 13px;
                border: 1px solid #d7dde5;
                border-radius: 8px;
                background: #fbfcfe;
            }
            QGroupBox#fraudMinModule::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 6px 0 6px;
                color: #1f2937;
                background: #fbfcfe;
                font-weight: 600;
            }
            QLineEdit#fraudAmountInput {
                background: #ffffff;
                border: 1px solid #c9d2dc;
                border-radius: 6px;
                padding: 6px 9px;
                color: #111827;
                font-weight: 600;
                min-height: 22px;
            }
            QLineEdit#fraudAmountInput:focus {
                border: 1px solid #64748b;
            }
            QPushButton#fraudCalcButton {
                background: #334155;
                color: #ffffff;
                border: 1px solid #334155;
                border-radius: 6px;
                padding: 7px 15px;
                font-weight: 700;
                min-width: 96px;
            }
            QPushButton#fraudCalcButton:hover {
                background: #1f2937;
                border-color: #1f2937;
            }
            QPushButton#fraudTransferButton {
                background: #ffffff;
                color: #334155;
                border: 1px solid #c9d2dc;
                border-radius: 6px;
                padding: 7px 15px;
                font-weight: 700;
                min-width: 140px;
            }
            QPushButton#fraudTransferButton:hover {
                background: #f3f6f9;
                border-color: #94a3b8;
            }
            QLabel#fraudResultLabel {
                color: #1f2937;
                background: #ffffff;
                border: 1px solid #d7dde5;
                border-left: 3px solid #64748b;
                border-radius: 6px;
                padding: 9px 11px;
                font-size: 12px;
                font-weight: 600;
            }
            """
        )
        module_layout = QVBoxLayout(self.fraud_module_group)
        module_layout.setSpacing(10)

        self.fraud_module_toggle = QCheckBox("Hesaplama alanını göster")
        self.fraud_module_toggle.toggled.connect(self._emit_form_changed)
        module_layout.addWidget(self.fraud_module_toggle)

        self.fraud_module_content = QWidget()
        content_layout = QVBoxLayout(self.fraud_module_content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(10)

        intro = QLabel("Bu alan yalnız 158/1-(e), (f), (j), (k) ve (l) bentlerindeki adli para alt sınırını hesaplamak içindir.")
        intro.setWordWrap(True)
        intro.setStyleSheet("color: #4b5563; font-size: 11px;")
        content_layout.addWidget(intro)

        amount_row = QHBoxLayout()
        amount_row.addWidget(QLabel("Menfaat Tutarı (TL):"))
        self.fraud_amount_input = QLineEdit()
        self.fraud_amount_input.setObjectName("fraudAmountInput")
        self.fraud_amount_input.setPlaceholderText("Örn: 125.441")
        self.fraud_amount_input.setMinimumWidth(190)
        amount_row.addWidget(self.fraud_amount_input)
        amount_row.addStretch()
        content_layout.addLayout(amount_row)

        date_row = QHBoxLayout()
        date_row.addWidget(QLabel("Suç Tarihi:"))
        self.fraud_before_radio = QRadioButton("01.06.2024 öncesi")
        self.fraud_after_radio = QRadioButton("01.06.2024 ve sonrası")
        self.fraud_before_radio.setObjectName("crimeDateOption")
        self.fraud_after_radio.setObjectName("crimeDateOption")
        self.fraud_after_radio.setChecked(True)
        date_group = QButtonGroup(self)
        date_group.addButton(self.fraud_before_radio)
        date_group.addButton(self.fraud_after_radio)
        date_row.addWidget(self.fraud_before_radio)
        date_row.addWidget(self.fraud_after_radio)
        date_row.addStretch()
        content_layout.addLayout(date_row)

        info = QLabel("Not: (e/f/j/k/l) bentlerinde adli para, suçtan elde edilen menfaatin iki katından az olamaz.")
        info.setStyleSheet("color: #374151; font-size: 11px; background: #f3f6f9; border: 1px solid #e1e7ef; border-radius: 6px; padding: 6px 8px;")
        info.setWordWrap(True)
        content_layout.addWidget(info)

        btn_row = QHBoxLayout()
        calc_btn = QPushButton("Hesapla")
        transfer_btn = QPushButton("Ceza Miktarına Aktar")
        calc_btn.setObjectName("fraudCalcButton")
        transfer_btn.setObjectName("fraudTransferButton")
        calc_btn.clicked.connect(self._on_fraud_calc_clicked)
        transfer_btn.clicked.connect(self._on_fraud_transfer_clicked)
        btn_row.addWidget(calc_btn)
        btn_row.addWidget(transfer_btn)
        btn_row.addStretch()
        content_layout.addLayout(btn_row)

        self.fraud_result_label = QLabel("<b>Sonuç:</b> -")
        self.fraud_result_label.setObjectName("fraudResultLabel")
        self.fraud_result_label.setWordWrap(True)
        content_layout.addWidget(self.fraud_result_label)

        module_layout.addWidget(self.fraud_module_content)
        self.fraud_module_content.setVisible(False)
        self.fraud_module_toggle.toggled.connect(self.fraud_module_content.setVisible)

        self.fraud_module_group.setVisible(False)
        parent_layout.addWidget(self.fraud_module_group)

        self.fraud_amount_input.textChanged.connect(self._emit_form_changed)
        self.fraud_amount_input.editingFinished.connect(self._format_fraud_amount_input)
        self.fraud_before_radio.toggled.connect(self._emit_form_changed)
        self.fraud_after_radio.toggled.connect(self._emit_form_changed)
        self.fraud_before_radio.toggled.connect(self._sync_fine_daily_from_fraud_date)
        self.fraud_after_radio.toggled.connect(self._sync_fine_daily_from_fraud_date)
        if hasattr(self, "article_combo") and self.article_combo is not None:
            self.article_combo.currentTextChanged.connect(self._toggle_fraud_module_visibility)
            self._toggle_fraud_module_visibility()

    def _parse_amount(self, value):
        raw = (value or "").strip()
        if not raw:
            return None
        cleaned = raw.replace("TL", "").replace("tl", "").strip()
        if "," in cleaned:
            cleaned = cleaned.replace(".", "").replace(",", ".")
        else:
            cleaned = cleaned.replace(".", "")
        try:
            val = float(cleaned)
        except ValueError:
            return None
        return val if val > 0 else None

    def _format_fraud_amount_input(self):
        if not self.fraud_amount_input:
            return
        cursor_pos = self.fraud_amount_input.cursorPosition()
        raw = self.fraud_amount_input.text()
        cleaned = raw.replace("TL", "").replace("tl", "").strip()
        if not cleaned:
            return
        has_decimal = "," in cleaned
        if has_decimal:
            integer_part, decimal_part = cleaned.split(",", 1)
        else:
            integer_part, decimal_part = cleaned, ""

        integer_digits = re.sub(r"\D", "", integer_part)
        decimal_digits = re.sub(r"\D", "", decimal_part)[:2]
        if not integer_digits:
            return

        formatted = f"{int(integer_digits):,}".replace(",", ".")
        if has_decimal:
            formatted += "," + decimal_digits
        if raw == formatted:
            return
        self.fraud_amount_input.blockSignals(True)
        self.fraud_amount_input.setText(formatted)
        self.fraud_amount_input.setCursorPosition(len(formatted))
        self.fraud_amount_input.blockSignals(False)
        self._emit_form_changed()

    def _is_158_1_critical_bent_selected(self):
        # (e), (f), (j), (k), (l) bentleri
        critical = {"e", "f", "j", "k", "l"}
        return any(k in self.bent_158_1 and self.bent_158_1[k].isChecked() for k in critical)

    def _calculate_fraud_min_days(self):
        if not self.fraud_amount_input:
            return None

        amount = self._parse_amount(self.fraud_amount_input.text())
        if amount is None:
            return None

        # Menfaatin 2 katı alt sınırı:
        # 01.06.2024 öncesi günlük 20 TL  => gün = ceil(menfaat / 10)
        # 01.06.2024 ve sonrası günlük 100 TL => gün = ceil(menfaat / 50)
        if self.fraud_before_radio and self.fraud_before_radio.isChecked():
            days = int(math.ceil(amount / 10.0))
            daily = 20
        else:
            days = int(math.ceil(amount / 50.0))
            daily = 100

        days = max(5, days)
        total_tl = days * daily
        return days, daily, total_tl

    def _penalty_days(self, years, months, days):
        return max(0, int(years)) * 365 + max(0, int(months)) * 30 + max(0, int(days))

    def _critical_hapis_minimum(self):
        min_cfg = {}
        try:
            min_cfg = self.penalty_duration_registry.get_duration(self.crime_name, "158/1-son cümle")
        except Exception:
            min_cfg = {}
        min_years = int(min_cfg.get("yil", 4) or 0)
        min_months = int(min_cfg.get("ay", 0) or 0)
        min_days = int(min_cfg.get("gun", 0) or 0)
        if self._penalty_days(min_years, min_months, min_days) <= 0:
            min_years, min_months, min_days = 4, 0, 0
        return min_years, min_months, min_days

    def _standard_158_fine_days(self):
        try:
            config = self.penalty_duration_registry.get_duration(self.crime_name, "158/1")
            return max(0, int(config.get("fine_gun", 5)))
        except Exception:
            return 5

    def _ensure_critical_hapis_minimum(self, data):
        """158/1 (e,f,j,k,l) bentlerinde hapis alt sınırını registry'den uygular."""
        if data.get("article") != "158/1":
            return
        if not self._is_158_1_critical_bent_selected():
            return
        min_years, min_months, min_days = self._critical_hapis_minimum()
        p = data.get("penalty", {})
        years = int(p.get("years", 0))
        months = int(p.get("months", 0))
        days = int(p.get("days", 0))
        if self._penalty_days(years, months, days) >= self._penalty_days(min_years, min_months, min_days):
            return
        p["years"], p["months"], p["days"] = min_years, min_months, min_days
        self._set_numeric_input(self.year_spin, min_years)
        self._set_numeric_input(self.month_spin, min_months)
        self._set_numeric_input(self.day_spin, min_days)

    def _sync_fine_daily_from_fraud_date(self):
        """Nitelikli dolandırıcılık tarih seçimine göre ceza miktarı günlük tutarı otomatik seç."""
        if self.article_combo.currentData() != "158/1":
            return
        if not (hasattr(self, "fine_daily_20") and hasattr(self, "fine_daily_100")):
            return
        if self.fraud_before_radio and self.fraud_before_radio.isChecked():
            self.fine_daily_20.setChecked(True)
        elif self.fraud_after_radio and self.fraud_after_radio.isChecked():
            self.fine_daily_100.setChecked(True)

    def _toggle_fraud_module_visibility(self):
        if not self.fraud_module_group:
            return
        should_show = self.article_combo.currentData() == "158/1"
        self.fraud_module_group.setVisible(should_show)
        if not should_show:
            self.fraud_days = None
            if self.fraud_module_toggle:
                self.fraud_module_toggle.setChecked(False)
            if self.fraud_result_label:
                self.fraud_result_label.setText("<b>Sonuç:</b> -")
        else:
            self._sync_fine_daily_from_fraud_date()
        self.form_changed.emit()

    def _on_158_bent_changed(self):
        """158/1 bent değişiminde APC alanını ilgili yaptırım rejimine geçir."""
        if self.article_combo.currentData() == "158/1":
            critical_selected = self._is_158_1_critical_bent_selected()
            current_penalty = (
                self._get_numeric_input(self.year_spin),
                self._get_numeric_input(self.month_spin),
                self._get_numeric_input(self.day_spin),
            )

            if critical_selected and not self._critical_bent_active:
                self._pre_critical_penalty = current_penalty
                minimum = self._critical_hapis_minimum()
                if self._penalty_days(*current_penalty) < self._penalty_days(*minimum):
                    self._set_numeric_input(self.year_spin, minimum[0])
                    self._set_numeric_input(self.month_spin, minimum[1])
                    self._set_numeric_input(self.day_spin, minimum[2])
                    self._auto_critical_penalty = minimum
                else:
                    self._auto_critical_penalty = None
            elif not critical_selected and self._critical_bent_active:
                if (
                    self._auto_critical_penalty is not None
                    and current_penalty == self._auto_critical_penalty
                    and self._pre_critical_penalty is not None
                ):
                    previous = self._pre_critical_penalty
                    self._set_numeric_input(self.year_spin, previous[0])
                    self._set_numeric_input(self.month_spin, previous[1])
                    self._set_numeric_input(self.day_spin, previous[2])
                self._pre_critical_penalty = None
                self._auto_critical_penalty = None

            self._critical_bent_active = critical_selected
            fine_days = 0 if critical_selected else self._standard_158_fine_days()
            self._set_numeric_input(self.fine_spin, fine_days)
            self.fraud_days = None
            if self.fraud_result_label:
                self.fraud_result_label.setText("<b>Sonuç:</b> -")
        self._toggle_fraud_module_visibility()

    def supports_apc_choice(self):
        return bool(self.article_combo.currentData() == "159/1")

    def _on_fraud_calc_clicked(self):
        result = self._calculate_fraud_min_days()
        if not result:
            self.fraud_days = None
            self.fraud_result_label.setText("<b>Sonuç:</b> Geçerli menfaat tutarı giriniz.")
            return
        days, daily, total_tl = result
        self.fraud_days = days
        days_text = f"{days:,}".replace(",", ".")
        self.fraud_result_label.setText(
            f"<b>Sonuç:</b> <b>{days_text} Gün Adli Para Cezası</b>"
        )
        self.form_changed.emit()

    def _on_fraud_transfer_clicked(self):
        if self.fraud_days is None:
            self._on_fraud_calc_clicked()
        if self.fraud_days is None:
            return
        self._sync_fine_daily_from_fraud_date()
        self._set_numeric_input(self.fine_spin, int(self.fraud_days))
        self.form_changed.emit()

    def update_special_conditions(self):
        while self.special_conditions_layout.count():
            child = self.special_conditions_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        self.bent_158_1 = {}
        self._critical_bent_active = False
        self._pre_critical_penalty = None
        self._auto_critical_penalty = None
        if self.article_combo.currentData() != "158/1":
            return

        grp = QGroupBox("158/1 Bentleri")
        lay = QVBoxLayout(grp)
        bentler = [
            ("a", "Dini inanç ve duyguların istismarı (158/1-a)"),
            ("b", "Tehlikeli durum / zor şartlardan yararlanma (158/1-b)"),
            ("c", "Algılama yeteneği zayıflığından yararlanma (158/1-c)"),
            ("d", "Kurum/kuruluş/vakıf/dernek tüzel kişiliklerini araç olarak kullanma (158/1-d)"),
            ("e", "Kamu kurum ve kuruluşlarının zararına (158/1-e)"),
            ("f", "Bilişim sistemi, banka veya kredi kurumu araç olarak (158/1-f)"),
            ("g", "Basın ve yayın araçlarının kolaylığından yararlanma (158/1-g)"),
            ("h", "Tacir/şirket yöneticisi/kooperatif yöneticisi sıfatıyla (158/1-h)"),
            ("i", "Serbest meslek güveninin kötüye kullanılması (158/1-i)"),
            ("j", "Tahsis edilmemesi gereken kredinin açılmasını sağlamak (158/1-j)"),
            ("k", "Sigorta bedelini almak maksadıyla (158/1-k)"),
            ("l", "Kamu görevlisi/banka-sigorta-kredi çalışanı gibi tanıtma (158/1-l)"),
        ]
        for key, text in bentler:
            cb = QCheckBox(text)
            cb.stateChanged.connect(self._on_158_bent_changed)
            cb.stateChanged.connect(self._emit_form_changed)
            lay.addWidget(cb)
            self.bent_158_1[key] = cb

        l_bendi_note = QLabel("⚠️ Ek fıkra: 24/11/2016-6763 s. Kanun 14 md.")
        l_bendi_note.setStyleSheet("color: #856404; font-size: 10px;")
        l_bendi_note.setWordWrap(True)
        l_bendi_note.setVisible(False)
        self.bent_158_1_note = l_bendi_note
        lay.addWidget(l_bendi_note)

        def _toggle_bent_notes():
            l_bendi = self.bent_158_1.get("l")
            l_bendi_note.setVisible(bool(l_bendi and l_bendi.isChecked()))

        for cb in self.bent_158_1.values():
            cb.stateChanged.connect(lambda _=0: _toggle_bent_notes())
        _toggle_bent_notes()

        self.special_conditions_layout.addWidget(grp)
        self._toggle_fraud_module_visibility()

    def clear_form(self):
        """Genel alanlarla birlikte dolandırıcılığa özgü 158/1 alanlarını sıfırla."""
        super().clear_form()

        for cb in self.bent_158_1.values():
            cb.blockSignals(True)
            cb.setChecked(False)
            cb.blockSignals(False)

        self._critical_bent_active = False
        self._pre_critical_penalty = None
        self._auto_critical_penalty = None
        self.fraud_days = None

        if self.bent_158_1_note is not None:
            self.bent_158_1_note.setVisible(False)
        if self.fraud_amount_input is not None:
            self.fraud_amount_input.clear()
        if self.fraud_after_radio is not None:
            self.fraud_after_radio.setChecked(True)
        if self.fraud_module_toggle is not None:
            self.fraud_module_toggle.setChecked(False)
        if self.fraud_result_label is not None:
            self.fraud_result_label.setText("<b>Sonuç:</b> -")

        self._toggle_fraud_module_visibility()
        self.form_changed.emit()

    def get_form_data(self):
        data = super().get_form_data()
        data["bent_158_1"] = [k for k, cb in self.bent_158_1.items() if cb.isChecked()]
        self._ensure_critical_hapis_minimum(data)
        return data

    def _roles(self):
        is_child = self.is_child_crime()
        return {
            "Sanığın": "Sanığın" if not is_child else "Adli süreçteki çocuğun",
            "sanığın": "sanığın" if not is_child else "adli süreçteki çocuğun",
        }

    def _join_with_and(self, values):
        items = [x for x in values if x]
        if len(items) >= 3:
            return ", ".join(items[:-1]) + " ve " + items[-1]
        if len(items) == 2:
            return " ve ".join(items)
        if len(items) == 1:
            return items[0]
        return ""

    def generate_base_sentence(self, form_data, penalty_result):
        roles = self._roles()
        article = form_data.get("article", "157/1")
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        ceza_metni = f"<b>{penalty_text} ile cezalandırılmasına,</b>"
        tesdit = self.get_tesdit_or_takdiren(form_data)

        if article == "158/2":
            return self.render_form_template(
                template_id="dolandiricilik/base_crime/158_2/v1",
                variables={
                    "{Sanığın}": roles["Sanığın"],
                    "{sanığın}": roles["sanığın"],
                    "{teşdit_varsa}": tesdit,
                    "{ceza_metni}": ceza_metni,
                },
                fallback=(
                    "{Sanığın} <b>nitelikli dolandırıcılık</b> suçunu işlediği sabit olmakla, suçun işleniş biçimi, "
                    "suçun işlendiği yer ve zaman, suçun konusu ve önemi, {sanığın} amaç ve saiki göz önüne alınarak "
                    "eylemine uyan TCK'nın 158/2 maddesi delaleti ile TCK'nın 158/1 maddesi uyarınca {teşdit_varsa}{ceza_metni}"
                ),
                group="Temel Suç",
                title="158/2",
                rules_ref="dolandiricilik_158_2_base",
            )

        if article == "158/1":
            bent_map = {
                "a": "dini inanç ve duyguların istismar edilmesi suretiyle",
                "b": "kişinin içinde bulunduğu tehlikeli durum veya zor şartlardan yararlanmak suretiyle",
                "c": "kişinin algılama yeteneğinin zayıflığından yararlanmak suretiyle",
                "d": "kamu kurum ve kuruluşlarının, kamu meslek kuruluşlarının, siyasi parti, vakıf veya dernek tüzel kişiliklerinin araç olarak kullanılması suretiyle",
                "e": "kamu kurum ve kuruluşlarının zararına",
                "f": "bilişim sistemleri banka veya kredi kurumlarının araç olarak kullanılması suretiyle",
                "g": "basın ve yayın araçlarının sağladığı kolaylıktan yararlanmak suretiyle",
                "h": "tacir veya şirket yöneticisi olan ya da şirket adına hareket eden kişilerin ticari faaliyetleri sırasında; kooperatif yöneticilerinin kooperatifin faaliyeti kapsamında",
                "i": "serbest meslek sahibi kişiler tarafından, mesleklerinden dolayı kendilerine duyulan güvenin kötüye kullanılması suretiyle",
                "j": "banka veya diğer kredi kurumlarınca tahsis edilmemesi gereken bir kredinin açılmasını sağlamak maksadıyla",
                "k": "sigorta bedelini almak maksadıyla",
                "l": "kişinin, kendisini kamu görevlisi veya banka, sigorta ya da kredi kurumlarının çalışanı olarak tanıtması veya bu kurum ve kuruluşlarla ilişkili olduğunu söylemesi suretiyle",
            }
            selected = [k for k in form_data.get("bent_158_1", []) if k in bent_map]
            bentler = self._join_with_and([bent_map[k] for k in selected])
            kod = "158/1-" + ".".join(selected) if selected else "158/1"
            critical_bents = {"e", "f", "j", "k", "l"}
            has_critical = any(b in critical_bents for b in selected)
            if has_critical:
                kod = f"{kod} ve son cümlesi"
            kod_uyarinca = f"{kod} uyarınca" if "ve son cümlesi" in kod else f"{kod} maddesi uyarınca"
            birden_fazla = "kanunda öngörülen nitelikli hallerden birden fazlasının birlikte bulunması, " if len(selected) > 1 else ""

            if selected:
                bent_phrase = bentler.strip()
                needs_plain_join = (
                    bent_phrase.endswith("suretiyle")
                    or bent_phrase.endswith("maksadıyla")
                    or bent_phrase.endswith("kapsamında")
                    or bent_phrase.endswith("zararına")
                )
                if needs_plain_join:
                    giris = f"{roles['Sanığın']} <b>{bent_phrase}</b> dolandırıcılık suçunu işlediği sabit olmakla, "
                else:
                    giris = f"{roles['Sanığın']} <b>{bent_phrase}</b> suretiyle dolandırıcılık suçunu işlediği sabit olmakla, "
                # Olası anlatım bozukluklarını normalize et.
                giris = giris.replace("olarak suretiyle", "suretiyle")
                giris = giris.replace("zararına olarak", "zararına")
            else:
                giris = f"{roles['Sanığın']} <b>nitelikli dolandırıcılık</b> suçunu işlediği sabit olmakla, "

            return self.render_form_template(
                template_id="dolandiricilik/base_crime/158_1/v1",
                variables={
                    "{giris}": giris,
                    "{birden_fazla_nitelikli}": birden_fazla,
                    "{sanığın}": roles["sanığın"],
                    "{kod_uyarinca}": kod_uyarinca,
                    "{teşdit_varsa}": tesdit,
                    "{ceza_metni}": ceza_metni,
                },
                fallback=(
                    "{giris}suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, "
                    "{birden_fazla_nitelikli}{sanığın} amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın {kod_uyarinca} "
                    "{teşdit_varsa}{ceza_metni}"
                ),
                group="Temel Suç",
                title="158/1",
                rules_ref="dolandiricilik_158_1_base",
            )

        if article == "159/1":
            return self.render_form_template(
                template_id="dolandiricilik/base_crime/159_1/v4",
                variables={
                    "{Sanığın}": roles["Sanığın"],
                    "{sanığın}": roles["sanığın"],
                    "{teşdit_varsa}": tesdit,
                    "{ceza_metni}": ceza_metni,
                },
                fallback=(
                    "{Sanığın} <b>bir hukuki ilişkiye dayanan alacağı tahsil amacıyla</b> dolandırıcılık suçunu işlediği sabit olmakla; "
                    "suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, {sanığın} amaç ve saiki göz önüne alınarak "
                    "eylemine uyan TCK'nın 159/1 maddesi uyarınca {teşdit_varsa}{ceza_metni}"
                ),
                group="Temel Suç",
                title="159/1",
                rules_ref="dolandiricilik_159_1_base",
            )

        return self.render_form_template(
            template_id="dolandiricilik/base_crime/157_1/v1",
            variables={
                "{Sanığın}": roles["Sanığın"],
                "{sanığın}": roles["sanığın"],
                "{teşdit_varsa}": tesdit,
                "{ceza_metni}": ceza_metni,
            },
            fallback=(
                "{Sanığın} dolandırıcılık suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, "
                "suçun konusu ve önemi, {sanığın} amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 157/1 maddesi uyarınca "
                "{teşdit_varsa}{ceza_metni}"
            ),
            group="Temel Suç",
            title="157/1",
            rules_ref="dolandiricilik_157_1_base",
        )

    def generate_qualified_sentence(self, qualified_data, penalty_result):
        code = qualified_data.get("code", "")
        roles = self._roles()
        ratio = self.format_ratio_with_kat(qualified_data.get("ratio", "1/2"))
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        ceza_metni = f"<b>{penalty_text} ile cezalandırılmasına,</b>"

        if code == "158/3-birlikte":
            return self.render_form_template(
                template_id="dolandiricilik/qualified/158_3_birlikte/v1",
                variables={
                    "{oran}": ratio,
                    "{ceza_metni}": ceza_metni,
                },
                fallback=(
                    "Suçun üç veya daha fazla kişi tarafından birlikte işlendiği anlaşıldığından; "
                    "cezada TCK'nın 158/3 maddesi uyarınca {oran} oranında artırım yapılarak {ceza_metni}"
                ),
                group="Nitelikli Haller",
                title="158/3 - Birlikte",
                rules_ref="dolandiricilik_158_3_birlikte",
            )
        if code == "158/3-orgut":
            return self.render_form_template(
                template_id="dolandiricilik/qualified/158_3_orgut/v1",
                variables={
                    "{oran}": ratio,
                    "{ceza_metni}": ceza_metni,
                },
                fallback=(
                    "Suçun suç işlemek için teşkil edilmiş bir örgütün faaliyeti çerçevesinde işlendiği anlaşıldığından; "
                    "cezada TCK'nın 158/3 maddesi uyarınca {oran} oranında artırım yapılarak {ceza_metni}"
                ),
                group="Nitelikli Haller",
                title="158/3 - Örgüt",
                rules_ref="dolandiricilik_158_3_orgut",
            )
        if code == "158/4":
            mode = self._selected_158_4_mode(qualified_data)
            if mode == "suphe":
                return self.render_form_template(
                    template_id="dolandiricilik/qualified/158_4_sanik_lehine_suphe/v1",
                    variables={
                        "{Sanığın}": roles["Sanığın"],
                        "{sanığın}": roles["sanığın"],
                        "{oran}": ratio,
                        "{ceza_metni}": ceza_metni,
                    },
                    fallback=(
                        "{Sanığın} TCK'nın 158/4. maddesi kapsamında sayılan hallere ilişkin savunmasının aksini gösterir "
                        "her türlü şüpheden uzak somut delilin bulunmadığı, bu şüpheden {sanığın} yararlanması gerektiği, "
                        "bu suretle suça iştirakin TCK'nın 158/4. maddesinde belirtilen fiille sınırlı olduğunun kabulü "
                        "gerekeceği anlaşıldığından; cezada TCK'nın 158/4 maddesi uyarınca {oran} oranında indirim "
                        "yapılarak {ceza_metni}"
                    ),
                    group="Nitelikli Haller",
                    title="158/4 - Sanık lehine şüphe var",
                    rules_ref="dolandiricilik_158_4_sanik_lehine_suphe",
                )
            if mode == "yok":
                return self.render_form_template(
                    template_id="dolandiricilik/qualified/158_4_uygulama_sarti_yok/v1",
                    variables={
                        "{sanığın}": roles["sanığın"],
                    },
                    fallback=(
                        "Suça iştirakin, kendisine veya başkasına haksız bir menfaat sağlamak amacıyla kendisine veya "
                        "başkasına ait banka veya kredi kartı gibi ödeme araçlarını ya da banka, aracı kurum, ödeme "
                        "hizmeti sağlayıcıları veya kripto varlık hizmet sağlayıcıları nezdinde bulunan hesabın "
                        "kullanılmasını sağlayan zorunlu bilgileri veya araçları başkasına vermek fiiliyle sınırlı "
                        "olmadığı, söz konusu eylemi {sanığın} bizzat gerçekleştirdiği anlaşılmakla, hakkında "
                        "<b>TCK'nın 158/4. maddesinin uygulanmasına yer olmadığına,</b>"
                    ),
                    group="Nitelikli Haller",
                    title="158/4 - Uygulama şartı yok",
                    rules_ref="dolandiricilik_158_4_uygulama_sarti_yok",
                )
            return self.render_form_template(
                template_id="dolandiricilik/qualified/158_4/v1",
                variables={
                    "{oran}": ratio,
                    "{ceza_metni}": ceza_metni,
                },
                fallback=(
                    "Suça iştirakin, TCK'nın 158/4. maddesinde belirtilen fiille sınırlı olduğu anlaşıldığından; "
                    "cezada TCK'nın 158/4 maddesi uyarınca {oran} oranında indirim yapılarak {ceza_metni}"
                ),
                group="Nitelikli Haller",
                title="158/4 - Sınırlı İştirak",
                rules_ref="dolandiricilik_158_4",
            )
        return self.render_form_template(
            template_id="dolandiricilik/qualified/fallback/v1",
            variables={
                "{kod}": code,
                "{ceza_metni}": ceza_metni,
            },
            fallback="Nitelikli hal ({kod}) uygulanarak {ceza_metni}",
            group="Nitelikli Haller",
            title="Fallback",
            rules_ref="dolandiricilik_qualified_fallback",
        )

    def _selected_158_4_mode(self, qualified_data):
        sub_options = qualified_data.get("sub_options", []) if isinstance(qualified_data, dict) else []
        if isinstance(sub_options, str):
            sub_options = [sub_options]
        selected = " ".join(str(item) for item in (sub_options or []))
        if "Sanık lehine şüphe var" in selected:
            return "suphe"
        if "uygulama şartı yok" in selected:
            return "yok"
        return "kapsam"

    def get_ordered_qualified_adjustments(self, qualified_circumstances):
        no_change_158_4 = None
        filtered = []
        for qual in qualified_circumstances or []:
            if str(qual.get("code", "")) == "158/4" and self._selected_158_4_mode(qual) == "yok":
                no_change_158_4 = {
                    "type": "no_change",
                    "ratio": "0",
                    "description": "Nitelikli hal (158/4)",
                }
            else:
                filtered.append(qual)
        adjustments = super().get_ordered_qualified_adjustments(filtered)
        if no_change_158_4:
            adjustments.append(no_change_158_4)
        return adjustments

    def _find_qualified(self, form_data, code):
        for qual in form_data.get("qualified_circumstances", []):
            if qual.get("code") == code:
                return qual
        return None

    def generate_sentence_parts(self, form_data, penalty_result):
        try:
            parts = []
            steps = penalty_result.get("calculation_steps", [])

            if steps:
                base_penalty = steps[0]["penalty"]
                base_text = self.generate_base_sentence(form_data, {"final_penalty": base_penalty})
                base_text = self._apply_joint_perpetration_delalet(base_text, form_data)
                if base_text:
                    parts.append({"type": "base_crime", "text": base_text, "description": "Temel Suç", "penalty": base_penalty.copy()})

            for step in steps[1:]:
                step_penalty = step["penalty"]
                desc = step.get("description", "")

                if self._append_yas_kucuklugu_cap_part(parts, desc, step_penalty):
                    continue

                if "Olası Kast" in desc or "Bilinçli Taksir" in desc:
                    intent_data = {
                        "type": "olasi_kast" if "Olası Kast" in desc else "bilinçli_taksir",
                        "ratio": step.get("ratio", "1/4"),
                    }
                    txt = self.generate_intent_sentence(intent_data, {"final_penalty": step_penalty})
                    if txt:
                        parts.append({"type": "intent", "text": txt, "description": desc, "penalty": step_penalty.copy()})
                    continue

                m = re.search(r"Nitelikli hal \(([^)]+)\)", desc)
                if m:
                    code = m.group(1)
                    qual = self._find_qualified(form_data, code)
                    if qual:
                        txt = self.generate_qualified_sentence(qual, {"final_penalty": step_penalty})
                        parts.append({"type": "qualified", "text": txt, "description": desc, "penalty": step_penalty.copy()})
                    continue

                if "Basit Yargılama Usulü" in desc:
                    txt = self.generate_provision_sentence(
                        {"key": "basit_yargilama_usulu", "ratio": step.get("ratio", "1/4")},
                        {"final_penalty": step_penalty},
                    )
                    if txt:
                        parts.append({"type": "provision", "text": txt, "description": desc, "penalty": step_penalty.copy()})
                    continue

                for prov in self.get_ordered_common_provisions(form_data.get("common_provisions", [])):
                    prov_data = ORTAK_HUKUMLER.get(prov.get("key"), {})
                    if not self._is_matching_common_provision_step(prov, prov_data, desc):
                        continue
                    if prov.get("key") == "takdiri_indirim":
                        if "Uygulanmasın" in str(prov.get("sub_option", "")):
                            txt = self.generate_takdiri_indirim_red_sentence({"final_penalty": step_penalty})
                            parts.append({"type": "takdiri_indirim_red", "text": txt, "description": "Takdiri İndirim Uygulanmaması", "penalty": step_penalty.copy()})
                        else:
                            txt = self.generate_takdiri_indirim_sentence({"final_penalty": step_penalty})
                            parts.append({"type": "takdiri_indirim", "text": txt, "description": "Takdiri İndirim", "penalty": step_penalty.copy()})
                    else:
                        txt = self.generate_provision_sentence(prov, {"final_penalty": step_penalty})
                        if txt:
                            parts.append({"type": "provision", "text": txt, "description": desc, "penalty": step_penalty.copy()})
                    break

            has_takdiri_red = any(p.get("type") == "takdiri_indirim_red" for p in parts)
            if not has_takdiri_red:
                for prov in form_data.get("common_provisions", []):
                    if prov.get("key") == "takdiri_indirim" and "Uygulanmasın" in str(prov.get("sub_option", "")):
                        txt = self.generate_takdiri_indirim_red_sentence({"final_penalty": penalty_result.get("final_penalty", {})})
                        parts.append({
                            "type": "takdiri_indirim_red",
                            "text": txt,
                            "description": "Takdiri İndirim Uygulanmaması",
                            "penalty": penalty_result.get("final_penalty", {}).copy() if isinstance(penalty_result.get("final_penalty", {}), dict) else {},
                        })
                        break

            self.append_shared_tail_parts(parts, form_data, penalty_result, include_auto_adli=True)
            return parts
        except Exception as e:
            print(f"Hata: {e}")
            return []






