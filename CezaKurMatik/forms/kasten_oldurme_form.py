#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import re

from qt_compat import (
    QButtonGroup,
    QCheckBox,
    QFont,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QRadioButton,
    Qt,
    QVBoxLayout,
    QWidget,
)

from forms.base_form import BaseCrimeForm, NumericLineEdit, NoWheelComboBox


class KastenOldurmeForm(BaseCrimeForm):
    BASE_TEMPLATE_ID = "kasten_oldurme/base_crime/81_82/v1"
    TES_TEMPLATE_ID = "kasten_oldurme/provision/35_2/v1"
    TES_TERM_TEMPLATE_ID = "kasten_oldurme/provision/35_2_term/v1"
    HT_SPECIAL_TEMPLATE_ID = "kasten_oldurme/provision/29_1_special/v1"
    HT_TERM_TEMPLATE_ID = "kasten_oldurme/provision/29_1_term/v1"
    HT_UNKNOWN_SPECIAL_TEMPLATE_ID = "kasten_oldurme/provision/29_1_unknown_special/v1"
    HT_UNKNOWN_TERM_TEMPLATE_ID = "kasten_oldurme/provision/29_1_unknown_term/v1"
    OLASI_SPECIAL_TEMPLATE_ID = "kasten_oldurme/provision/21_2_special/v1"
    OLASI_TERM_TEMPLATE_ID = "kasten_oldurme/provision/21_2_term/v1"
    YAS_SPECIAL_TEMPLATE_ID = "kasten_oldurme/provision/31_special/v1"
    YAS_TERM_TEMPLATE_ID = "kasten_oldurme/provision/31_term/v1"
    YAS_31_4_APPLY_SPECIAL_TEMPLATE_ID = "kasten_oldurme/provision/31_4_apply_31_3_special/v1"
    YAS_31_4_APPLY_TEMPLATE_ID = "kasten_oldurme/provision/31_4_apply_31_3/v1"
    YAS_31_4_NO_TEMPLATE_ID = "kasten_oldurme/provision/31_4_no_31_3/v1"
    TAKDIRI_SPECIAL_TEMPLATE_ID = "kasten_oldurme/provision/62_1_special/v1"
    TAKDIRI_TERM_TEMPLATE_ID = "kasten_oldurme/provision/62_1_term/v1"
    TAKDIRI_RED_TEMPLATE_ID = "kasten_oldurme/provision/62_1_red/v1"
    TES_OLDLAW_PREFIX_TEMPLATE_ID = "kasten_oldurme/provision/35_2_oldlaw_prefix/v1"

    def __init__(self, crime_data, calculator, parent=None):
        self.qualifier_groups = {}
        self.crime_date_group = None
        self.crime_date_old_rb = None
        self.crime_date_new_rb = None
        self.regime_label = None
        self.tesebbus_term_inputs = {}
        self.tesebbus_note = None
        self.tesebbus_term_widget = None
        self.tesebbus_ratio_widget = None
        self.tesebbus_ratio_edit = None
        self.olasi_kast_cb = None
        self.olasi_note = None
        self.olasi_term_inputs = {}
        self.olasi_term_widget = None
        self.olasi_ratio_widget = None
        self.olasi_ratio_edit = None
        self.haksiz_term_inputs = {}
        self.haksiz_ratio_edit = None
        self.haksiz_note = None
        self.haksiz_term_widget = None
        self.haksiz_ratio_widget = None
        self.haksiz_source_group = None
        self.haksiz_magdur_rb = None
        self.haksiz_belli_degil_rb = None
        self.yas_term_inputs = {}
        self.yas_ratio_edit = None
        self.yas_note = None
        self.yas_term_widget = None
        self.yas_ratio_widget = None
        self.yas_law_date_group = None
        self.yas_law_old_rb = None
        self.yas_law_new_rb = None
        self.yas_31_4_widget = None
        self.yas_31_4_apply_313_cb = None
        self.yas_31_4_no_313_cb = None
        self.yas_31_4_notice = None
        self.kasten_oldurme_other_group = None
        self._last_tesebbus_context = None
        self._last_haksiz_context = None
        self._last_olasi_context = None
        self._last_yas_context = None
        super().__init__(crime_data, calculator, parent)
        self._ensure_templates()
        self._update_dynamic_state()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(16)

        self.create_penalty_inputs(main_layout)
        self.create_article_selection(main_layout)
        self.create_qualified_circumstances(main_layout)
        self.create_common_provisions(main_layout)
        self.create_other_provisions(main_layout)
        self.create_protective_measures_section(main_layout)
        self.create_litigation_costs_section(main_layout)
        self.create_kanun_yollari_section(main_layout)
        main_layout.addStretch()

    def _ensure_templates(self):
        templates = [
            (
                self.BASE_TEMPLATE_ID,
                "[Sanığın] <b>[SUC_IFADESI]</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın [MADDE_KODU] maddesi uyarınca <b>[CEZA_METNI] ile cezalandırılmasına,</b>",
                "Temel Suç",
                "Temel Suç - 81/82",
                "kasten_oldurme_base_81_82",
            ),
            (
                self.TES_TEMPLATE_ID,
                "[Sanığın] [SUC_IFADESI] suçuna teşebbüs ettiği sabit olmakla; meydana gelen zarar ve tehlikenin ağırlığı göz önüne alınarak [MADDE_REF] <b>[CEZA_METNI] ile cezalandırılmasına,</b>",
                "Ortak Hükümler",
                "Teşebbüs (TCK 35/2)",
                "kasten_oldurme_tesebbus_35_2",
            ),
            (
                self.TES_TERM_TEMPLATE_ID,
                "[Sanığın] [SUC_IFADESI] suçuna teşebbüs ettiği sabit olmakla; meydana gelen zarar ve tehlikenin ağırlığı göz önüne alınarak cezasında [MADDE_REF] [ORAN] oranında indirim yapılarak <b>[CEZA_METNI] ile cezalandırılmasına,</b>",
                "Ortak Hükümler",
                "Teşebbüs (TCK 35/2) - Süreli Ceza",
                "kasten_oldurme_tesebbus_35_2_term",
            ),
            (
                self.HT_SPECIAL_TEMPLATE_ID,
                "[Sanığın] haksız bir fiilin meydana getirdiği hiddet ve şiddetli elemin etkisi altında suçu işlediği anlaşılmakla; TCK'nın 29/1 maddesi uyarınca [ONCEKI_CEZA] yerine <b>[CEZA_METNI] ile cezalandırılmasına,</b>",
                "Ortak Hükümler",
                "Haksız Tahrik (TCK 29/1)",
                "kasten_oldurme_haksiz_tahrik_special_29_1",
            ),
            (
                self.HT_TERM_TEMPLATE_ID,
                "[Sanığın] haksız bir fiilin meydana getirdiği hiddet ve şiddetli elemin etkisi altında suçu işlediği anlaşılmakla; cezasında TCK'nın 29/1 maddesi uyarınca [ORAN] oranında indirim yapılarak <b>[CEZA_METNI] ile cezalandırılmasına,</b>",
                "Ortak Hükümler",
                "Haksız Tahrik (TCK 29/1) - Süreli Ceza",
                "kasten_oldurme_haksiz_tahrik_term_29_1",
            ),
            (
                self.HT_UNKNOWN_SPECIAL_TEMPLATE_ID,
                "[Sanık] ile mağdur arasında gerçekleşen olayda, ilk haksız hareketin kimden kaynaklandığı tespit edilemediğinden, bu durum [sanık] lehine haksız tahrik nedeni kabul edilmekle; TCK'nın 29/1 maddesi uyarınca [ONCEKI_CEZA] yerine <b>[CEZA_METNI] ile cezalandırılmasına,</b>",
                "Ortak Hükümler",
                "Haksız Tahrik - İlk Haksız Hareket Belli Değilse",
                "kasten_oldurme_haksiz_tahrik_unknown_special_29_1",
            ),
            (
                self.HT_UNKNOWN_TERM_TEMPLATE_ID,
                "[Sanık] ile mağdur arasında gerçekleşen olayda, ilk haksız hareketin kimden kaynaklandığı tespit edilemediğinden, bu durum [sanık] lehine haksız tahrik nedeni kabul edilmekle; cezasında TCK'nın 29/1 maddesi uyarınca [ORAN] oranında indirim yapılarak <b>[CEZA_METNI] ile cezalandırılmasına,</b>",
                "Ortak Hükümler",
                "Haksız Tahrik - İlk Haksız Hareket Belli Değilse - Süreli Ceza",
                "kasten_oldurme_haksiz_tahrik_unknown_term_29_1",
            ),
            (
                self.OLASI_SPECIAL_TEMPLATE_ID,
                "[Sanığın] eylemini olası kastla gerçekleştirdiği anlaşılmakla; TCK'nın 21/2 maddesi uyarınca [ONCEKI_CEZA] yerine <b>[CEZA_METNI] ile cezalandırılmasına,</b>",
                "Ortak Hükümler",
                "Olası Kast (TCK 21/2)",
                "kasten_oldurme_olasi_kast_special_21_2",
            ),
            (
                self.OLASI_TERM_TEMPLATE_ID,
                "[Sanığın] eylemini olası kastla gerçekleştirdiği anlaşılmakla; cezasında TCK'nın 21/2 maddesi uyarınca [ORAN] oranında indirim yapılarak <b>[CEZA_METNI] ile cezalandırılmasına,</b>",
                "Ortak Hükümler",
                "Olası Kast (TCK 21/2) - Süreli Ceza",
                "kasten_oldurme_olasi_kast_term_21_2",
            ),
            (
                self.YAS_SPECIAL_TEMPLATE_ID,
                "Fiili işlediği sırada [YAS_ARALIGI] yaş aralığında bulunan [sanığın], işlediği suç [ONCEKI_CEZA] gerektirdiğinden, TCK'nın [MADDE_KODU] maddesi uyarınca <b>[CEZA_METNI] ile cezalandırılmasına,</b>",
                "Ortak Hükümler",
                "Yaş Küçüklüğü (TCK 31)",
                "kasten_oldurme_yas_kucuklugu_special_31",
            ),
            (
                self.YAS_TERM_TEMPLATE_ID,
                "Fiili işlediği sırada [YAS_ARALIGI] yaş aralığında bulunan [sanığın] hakkında, cezasında TCK'nın [MADDE_KODU] maddesi uyarınca [ORAN] oranında indirim yapılarak <b>[CEZA_METNI] ile cezalandırılmasına,</b>",
                "Ortak Hükümler",
                "Yaş Küçüklüğü (TCK 31) - Süreli Ceza",
                "kasten_oldurme_yas_kucuklugu_term_31",
            ),
            (
                self.YAS_31_4_APPLY_SPECIAL_TEMPLATE_ID,
                "Somut olayda <span style=\"color:#2563eb;\">kasta dayalı kusurun ağırlığı, güdülen amaç ve saik, suçun işleniş şekli, daha önceden kasıtlı bir suçtan dolayı hapis cezasına mahkûm edilmiş olması</span> hususları göz önünde bulundurularak fiili işlediği sırada [YAS_ARALIGI] yaş aralığında bulunan [sanık] hakkında TCK'nın 31/2. maddesi yerine TCK'nın 31/3. maddesi uygulanmak suretiyle, işlediği suç [ONCEKI_CEZA] gerektirdiğinden TCK'nın 31/4. maddesi delaletiyle TCK'nın 31/3. maddesi uyarınca <b>[CEZA_METNI] ile cezalandırılmasına,</b>",
                "Ortak Hükümler",
                "Yaş Küçüklüğü (TCK 31/4) - 31/3 Uygulama",
                "kasten_oldurme_yas_kucuklugu_31_4_apply_31_3_special",
            ),
            (
                self.YAS_31_4_APPLY_TEMPLATE_ID,
                "Somut olayda <span style=\"color:#2563eb;\">kasta dayalı kusurun ağırlığı, güdülen amaç ve saik, suçun işleniş şekli, daha önceden kasıtlı bir suçtan dolayı hapis cezasına mahkûm edilmiş olması</span> hususları göz önünde bulundurularak fiili işlediği sırada [YAS_ARALIGI] yaş aralığında bulunan [sanık] hakkında TCK'nın 31/2. maddesi yerine TCK'nın 31/3. maddesi uygulanmak suretiyle cezasında [MADDE_REF] [ORAN] oranında indirim yapılarak <b>[CEZA_METNI] ile cezalandırılmasına,</b>",
                "Ortak Hükümler",
                "Yaş Küçüklüğü (TCK 31/4) - 31/3 Uygulama",
                "kasten_oldurme_yas_kucuklugu_31_4_apply_31_3",
            ),
            (
                self.YAS_31_4_NO_TEMPLATE_ID,
                "Somut olayda <span style=\"color:#2563eb;\">kasta dayalı kusurun ağırlığı, güdülen amaç ve saik, suçun işleniş şekli, daha önceden kasıtlı bir suçtan dolayı hapis cezasına mahkûm edilmiş olması</span> hususları göz önünde bulundurularak adli süreçteki çocuk hakkında TCK'nın 31/3. maddesinin <b>uygulanmasına yer olmadığına,</b>",
                "Ortak Hükümler",
                "Yaş Küçüklüğü (TCK 31/4) - 31/3 Uygulanmaması",
                "kasten_oldurme_yas_kucuklugu_31_4_no_31_3",
            ),
            (
                self.TAKDIRI_SPECIAL_TEMPLATE_ID,
                "[Sanığın] geçmişi, sosyal ilişkileri, fiilden sonraki ve yargılama sürecindeki davranışları ile cezanın geleceği üzerindeki olası etkileri lehine takdiri indirim nedeni kabul edilerek, TCK'nın 62/1 maddesi uyarınca [ONCEKI_CEZA] yerine <b>[CEZA_METNI] ile cezalandırılmasına,</b>",
                "Ortak Hükümler",
                "Takdiri İndirim (TCK 62/1)",
                "kasten_oldurme_takdiri_indirim_special_62_1",
            ),
            (
                self.TAKDIRI_TERM_TEMPLATE_ID,
                "[Sanığın] geçmişi, sosyal ilişkileri, fiilden sonraki ve yargılama sürecindeki davranışları ile cezanın geleceği üzerindeki olası etkileri lehine takdiri indirim nedeni kabul edilerek, cezasında TCK'nın 62/1 maddesi uyarınca [ORAN] oranında indirim yapılarak <b>[CEZA_METNI] ile cezalandırılmasına,</b>",
                "Ortak Hükümler",
                "Takdiri İndirim (TCK 62/1) - Süreli Ceza",
                "kasten_oldurme_takdiri_indirim_term_62_1",
            ),
            (
                self.TAKDIRI_RED_TEMPLATE_ID,
                "[Sanığın] geçmişi ve sosyal ilişkileri, fiilden sonraki ve yargılama sürecindeki davranışları ile pişmanlığını ortaya koyar tavır ve davranışlar sergilememesi gözetilerek [sanık] hakkında TCK'nın 62/1 maddesinin <b>uygulanmasına yer olmadığına,</b>",
                "Ortak Hükümler",
                "Takdiri İndirim Uygulanmaması",
                "kasten_oldurme_takdiri_indirim_red_62_1",
            ),
            (
                self.TES_OLDLAW_PREFIX_TEMPLATE_ID,
                "7550 sayılı Kanun ile değişiklik öncesi lehe olan",
                "Ortak Hükümler",
                "35/2 Eski Kanun İbaresi",
                "oldlaw_prefix_7550_35_2",
            ),
        ]
        for template_id, fallback, group, title, rules_ref in templates:
            self.template_registry.ensure_template(
                template_id=template_id,
                fallback_text=fallback,
                module="Kasten Öldürme",
                group=group,
                title=title,
                format_hint="rich",
                rules_ref=rules_ref,
            )
            rec = self.template_registry.get_record(template_id)
            if rec and rec.template_text != fallback:
                rec.template_text = fallback
                rec.placeholders = self.template_registry._extract_protected_tokens(fallback)
                rec.protected_tokens = list(rec.placeholders)
        self.template_registry._persist_defaults()

    def create_pre_penalty_controls(self, parent_layout):
        group = QGroupBox("Suç Tarihi")
        group.setObjectName("crimeDateGroup")
        layout = QHBoxLayout(group)
        layout.setContentsMargins(8, 6, 8, 6)
        layout.setSpacing(10)

        self.crime_date_group = QButtonGroup(self)
        self.crime_date_old_rb = QRadioButton("04.06.2025 öncesi")
        self.crime_date_new_rb = QRadioButton("04.06.2025 ve sonrası")
        self.crime_date_old_rb.setObjectName("crimeDateOption")
        self.crime_date_new_rb.setObjectName("crimeDateOption")
        self.crime_date_new_rb.setChecked(True)

        self.crime_date_group.addButton(self.crime_date_old_rb)
        self.crime_date_group.addButton(self.crime_date_new_rb)

        self.crime_date_old_rb.toggled.connect(self.on_crime_date_changed)
        self.crime_date_new_rb.toggled.connect(self.on_crime_date_changed)

        layout.addWidget(self.crime_date_old_rb)
        layout.addWidget(self.crime_date_new_rb)
        layout.addStretch()
        parent_layout.addWidget(group)

    def is_new_date_regime(self):
        return bool(self.crime_date_new_rb is None or self.crime_date_new_rb.isChecked())

    def is_yas_kucuklugu_new_regime(self):
        return bool(self.yas_law_new_rb is None or self.yas_law_new_rb.isChecked())

    def _effective_yas_madde(self):
        if self.yas_312 is not None and self.yas_312.isChecked():
            return "31/3" if self._is_yas_31_4_apply_313_selected() else "31/2"
        return "31/3"

    def _is_yas_31_4_apply_313_selected(self):
        return bool(
            self.is_yas_kucuklugu_new_regime()
            and self.yas_312 is not None
            and self.yas_312.isChecked()
            and self.yas_31_4_apply_313_cb is not None
            and not self.yas_31_4_apply_313_cb.isHidden()
            and self.yas_31_4_apply_313_cb.isChecked()
        )

    def _is_yas_31_4_no_313_selected(self):
        return bool(
            self.is_yas_kucuklugu_new_regime()
            and self.yas_313 is not None
            and self.yas_313.isChecked()
            and self.yas_31_4_no_313_cb is not None
            and not self.yas_31_4_no_313_cb.isHidden()
            and self.yas_31_4_no_313_cb.isChecked()
        )

    def _update_yas_31_4_visibility(self):
        if self.yas_31_4_widget is None:
            return
        visible = bool(self.yas_kucuklugu_cb and self.yas_kucuklugu_cb.isChecked() and self.is_yas_kucuklugu_new_regime())
        self.yas_31_4_widget.setVisible(visible)
        apply_visible = visible and self.yas_312 is not None and self.yas_312.isChecked()
        no_visible = visible and self.yas_313 is not None and self.yas_313.isChecked()
        if self.yas_31_4_apply_313_cb is not None:
            self.yas_31_4_apply_313_cb.setVisible(apply_visible)
            if not apply_visible and self.yas_31_4_apply_313_cb.isChecked():
                self.yas_31_4_apply_313_cb.setChecked(False)
        if self.yas_31_4_no_313_cb is not None:
            self.yas_31_4_no_313_cb.setVisible(no_visible)
            if not no_visible and self.yas_31_4_no_313_cb.isChecked():
                self.yas_31_4_no_313_cb.setChecked(False)
        if self.yas_31_4_notice is not None:
            self.yas_31_4_notice.setVisible(bool(visible and (
                (self.yas_31_4_apply_313_cb is not None and self.yas_31_4_apply_313_cb.isChecked() and not self.yas_31_4_apply_313_cb.isHidden())
                or (self.yas_31_4_no_313_cb is not None and self.yas_31_4_no_313_cb.isChecked() and not self.yas_31_4_no_313_cb.isHidden())
            )))

    def on_crime_date_changed(self):
        self._update_dynamic_state()
        self.form_changed.emit()

    def create_penalty_inputs(self, parent_layout):
        self.regime_label = QLabel("")
        self.regime_label.hide()

        hidden = QWidget()
        hidden_layout = QHBoxLayout(hidden)
        hidden_layout.setContentsMargins(0, 0, 0, 0)
        self.year_spin = NumericLineEdit(0, 9999)
        self.month_spin = NumericLineEdit(0, 9999)
        self.day_spin = NumericLineEdit(0, 9999)
        self.fine_spin = NumericLineEdit(0, 999999)
        self.year_spin.hide()
        self.month_spin.hide()
        self.day_spin.hide()
        self.fine_spin.hide()
        hidden_layout.addWidget(self.year_spin)
        hidden_layout.addWidget(self.month_spin)
        hidden_layout.addWidget(self.day_spin)
        hidden_layout.addWidget(self.fine_spin)
        hidden.hide()

        self.threat_checkbox = QCheckBox("Teşdit Var")
        self.threat_checkbox.hide()
        self.joint_perp_checkbox = QCheckBox("37/1")
        self.joint_perp_checkbox.hide()

        parent_layout.addWidget(hidden)

    def create_article_selection(self, parent_layout):
        article_group = QGroupBox("Suç Fıkrası")
        article_group.setProperty("emphasizedSection", True)
        article_layout = QVBoxLayout(article_group)
        self.article_combo = NoWheelComboBox()
        self.article_combo.setObjectName("articleCombo")
        article_font = QFont("Segoe UI", 10)
        article_font.setWeight(QFont.Weight.DemiBold if hasattr(QFont, "Weight") else QFont.DemiBold)
        self.article_combo.setFont(article_font)
        for key, fikra in self.crime_data["fikralar"].items():
            self.article_combo.addItem(fikra.get("ui_label", fikra["label"]), key)
        self.article_combo.currentTextChanged.connect(self.on_article_changed)
        self.article_combo.currentTextChanged.connect(self._emit_form_changed)
        self.article_combo.currentTextChanged.connect(self._update_dynamic_state)
        article_layout.addWidget(self.article_combo)
        parent_layout.addWidget(article_group)

    def create_qualified_circumstances(self, parent_layout):
        group = QGroupBox("Nitelikli Haller (TCK 82/1)")
        layout = QVBoxLayout(group)
        layout.setSpacing(8)

        for nitelik in self.crime_data.get("nitelikli_haller", []):
            code = str(nitelik.get("kod", ""))
            cb = QCheckBox(str(nitelik.get("label", code)))
            cb.stateChanged.connect(self._emit_form_changed)
            cb.stateChanged.connect(self._update_dynamic_state)
            layout.addWidget(cb)
            self.qualified_checkboxes[code] = cb
            self.qualified_ratios[code] = QLineEdit("0")
            self.qualified_ratios[code].hide()
            self.qualified_meta[code] = nitelik

            note_text = self._normalize_change_note(
                str(nitelik.get("degisiklik_notu", "") or nitelik.get("uyari_notu", "")).strip()
            )
            if note_text:
                note_label = QLabel(f"⚠️ {note_text}")
                note_label.setStyleSheet("color: #856404; font-size: 10px;")
                note_label.setWordWrap(True)
                note_label.setVisible(False)
                layout.addWidget(note_label)
                cb.toggled.connect(note_label.setVisible)
                self.qualified_notice_labels[code] = note_label

            if nitelik.get("secenekler"):
                sub_widget = QWidget()
                sub_layout = QVBoxLayout(sub_widget)
                sub_layout.setContentsMargins(28, 0, 0, 0)
                group_buttons = QButtonGroup(self)
                self.qualifier_groups[code] = group_buttons
                option_buttons = {}
                for idx, secenek in enumerate(nitelik.get("secenekler", [])):
                    rb = QRadioButton(secenek)
                    if idx == 0:
                        rb.setChecked(True)
                    rb.toggled.connect(self._emit_form_changed)
                    rb.toggled.connect(self._update_dynamic_state)
                    group_buttons.addButton(rb)
                    sub_layout.addWidget(rb)
                    option_buttons[secenek] = rb

                for secenek, uyari in nitelik.get("secenek_uyari_notlari", {}).items():
                    option_rb = option_buttons.get(secenek)
                    if option_rb is None:
                        continue
                    option_note = QLabel(f"⚠️ {self._normalize_change_note(str(uyari))}")
                    option_note.setStyleSheet("color: #856404; font-size: 10px;")
                    option_note.setWordWrap(True)
                    option_note.setVisible(False)
                    sub_layout.addWidget(option_note)
                    option_rb.toggled.connect(option_note.setVisible)
                sub_widget.setVisible(False)
                cb.toggled.connect(sub_widget.setVisible)
                layout.addWidget(sub_widget)
                self.qualified_sub_options[code] = group_buttons

        parent_layout.addWidget(group)

    def _make_term_inputs(self):
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(28, 0, 0, 0)
        layout.setSpacing(6)
        y = NumericLineEdit(0, 99)
        a = NumericLineEdit(0, 11)
        g = NumericLineEdit(0, 29)
        for w in (y, a, g):
            w.setMaximumWidth(58)
            w.valueChanged.connect(lambda _value, self=self: self.form_changed.emit())
        layout.addWidget(QLabel("Yıl:"))
        layout.addWidget(y)
        layout.addWidget(QLabel("Ay:"))
        layout.addWidget(a)
        layout.addWidget(QLabel("Gün:"))
        layout.addWidget(g)
        layout.addStretch()
        return widget, {"years": y, "months": a, "days": g}

    def create_common_provisions(self, parent_layout):
        intent_group = QGroupBox("Kast ve Taksir")
        intent_layout = QVBoxLayout(intent_group)
        intent_layout.setSpacing(10)

        self.olasi_kast_cb = QCheckBox("Olası Kast (TCK 21/2)")
        self.olasi_kast_cb.stateChanged.connect(self._emit_form_changed)
        self.olasi_kast_cb.stateChanged.connect(self._update_dynamic_state)
        intent_layout.addWidget(self.olasi_kast_cb)
        olasi_sub = QWidget()
        olasi_sub_l = QVBoxLayout(olasi_sub)
        olasi_sub_l.setContentsMargins(0, 0, 0, 0)
        self.olasi_note = QLabel("")
        self.olasi_note.setWordWrap(True)
        self.olasi_note.setStyleSheet("color: #475569; font-size: 11px;")
        olasi_sub_l.addWidget(self.olasi_note)
        self.olasi_term_widget, self.olasi_term_inputs = self._make_term_inputs()
        self.olasi_ratio_widget = QWidget()
        olasi_ratio_l = QHBoxLayout(self.olasi_ratio_widget)
        olasi_ratio_l.setContentsMargins(28, 0, 0, 0)
        olasi_ratio_l.addWidget(QLabel("Oran:"))
        self.olasi_ratio_edit = QLineEdit("1/3")
        self.olasi_ratio_edit.setMaximumWidth(60)
        self.olasi_ratio_edit.textChanged.connect(lambda _text, self=self: self.form_changed.emit())
        self.olasi_ratio_edit.textChanged.connect(self._update_dynamic_state)
        olasi_ratio_l.addWidget(self.olasi_ratio_edit)
        olasi_ratio_l.addWidget(QLabel("(1/3 - 1/2)"))
        olasi_ratio_l.addStretch()
        olasi_sub_l.addWidget(self.olasi_term_widget)
        olasi_sub_l.addWidget(self.olasi_ratio_widget)
        olasi_sub.setVisible(False)
        self.olasi_kast_cb.toggled.connect(olasi_sub.setVisible)
        intent_layout.addWidget(olasi_sub)
        parent_layout.addWidget(intent_group)

        group = QGroupBox("Ortak Hükümler")
        layout = QVBoxLayout(group)
        layout.setSpacing(10)

        self.tesebbus_cb = QCheckBox("Teşebbüs (TCK 35/2)")
        self.tesebbus_cb.stateChanged.connect(self._emit_form_changed)
        self.tesebbus_cb.stateChanged.connect(self._update_dynamic_state)
        layout.addWidget(self.tesebbus_cb)
        tes_sub = QWidget()
        tes_sub_l = QVBoxLayout(tes_sub)
        tes_sub_l.setContentsMargins(0, 0, 0, 0)
        self.tesebbus_note = QLabel("")
        self.tesebbus_note.setWordWrap(True)
        self.tesebbus_note.setStyleSheet("color: #475569; font-size: 11px;")
        tes_sub_l.addWidget(self.tesebbus_note)
        self.create_pre_penalty_controls(tes_sub_l)
        self.tesebbus_term_widget, self.tesebbus_term_inputs = self._make_term_inputs()
        self.tesebbus_ratio_widget = QWidget()
        tes_ratio_l = QHBoxLayout(self.tesebbus_ratio_widget)
        tes_ratio_l.setContentsMargins(28, 0, 0, 0)
        tes_ratio_l.addWidget(QLabel("Oran:"))
        self.tesebbus_ratio_edit = QLineEdit("1/4")
        self.tesebbus_ratio_edit.setMaximumWidth(60)
        self.tesebbus_ratio_edit.textChanged.connect(lambda _text, self=self: self.form_changed.emit())
        self.tesebbus_ratio_edit.textChanged.connect(self._update_dynamic_state)
        tes_ratio_l.addWidget(self.tesebbus_ratio_edit)
        tes_ratio_l.addWidget(QLabel("(1/4 - 3/4)"))
        tes_ratio_l.addStretch()
        tes_sub_l.addWidget(self.tesebbus_term_widget)
        tes_sub_l.addWidget(self.tesebbus_ratio_widget)
        tes_sub.setVisible(False)
        self.tesebbus_cb.toggled.connect(tes_sub.setVisible)
        layout.addWidget(tes_sub)

        self.haksiz_tahrik_cb = QCheckBox("Haksız Tahrik (TCK 29/1)")
        self.haksiz_tahrik_cb.stateChanged.connect(self._emit_form_changed)
        self.haksiz_tahrik_cb.stateChanged.connect(self._update_dynamic_state)
        layout.addWidget(self.haksiz_tahrik_cb)
        ht_sub = QWidget()
        ht_sub_l = QVBoxLayout(ht_sub)
        ht_sub_l.setContentsMargins(0, 0, 0, 0)
        self.haksiz_source_group = QButtonGroup(self)
        self.haksiz_magdur_rb = QRadioButton("İlk Haksız Hareket Mağdurdan Kaynaklandı")
        self.haksiz_belli_degil_rb = QRadioButton("İlk Haksız Hareket Belli Değilse")
        self.haksiz_magdur_rb.setChecked(True)
        self.haksiz_source_group.addButton(self.haksiz_magdur_rb)
        self.haksiz_source_group.addButton(self.haksiz_belli_degil_rb)
        haksiz_source_row = QWidget()
        haksiz_source_l = QVBoxLayout(haksiz_source_row)
        haksiz_source_l.setContentsMargins(28, 0, 0, 0)
        haksiz_source_l.addWidget(self.haksiz_magdur_rb)
        haksiz_source_l.addWidget(self.haksiz_belli_degil_rb)
        self.haksiz_magdur_rb.toggled.connect(self._emit_form_changed)
        self.haksiz_belli_degil_rb.toggled.connect(self._emit_form_changed)
        ht_sub_l.addWidget(haksiz_source_row)
        self.haksiz_note = QLabel("")
        self.haksiz_note.setWordWrap(True)
        self.haksiz_note.setStyleSheet("color: #475569; font-size: 11px;")
        ht_sub_l.addWidget(self.haksiz_note)
        self.haksiz_term_widget, self.haksiz_term_inputs = self._make_term_inputs()
        self.haksiz_ratio_widget = QWidget()
        ht_ratio_l = QHBoxLayout(self.haksiz_ratio_widget)
        ht_ratio_l.setContentsMargins(28, 0, 0, 0)
        ht_ratio_l.addWidget(QLabel("Oran:"))
        self.haksiz_ratio_edit = QLineEdit("1/4")
        self.haksiz_ratio_edit.setMaximumWidth(60)
        self.haksiz_ratio_edit.textChanged.connect(lambda _text, self=self: self.form_changed.emit())
        self.haksiz_ratio_edit.textChanged.connect(self._update_dynamic_state)
        ht_ratio_l.addWidget(self.haksiz_ratio_edit)
        ht_ratio_l.addWidget(QLabel("(1/4 - 3/4)"))
        ht_ratio_l.addStretch()
        ht_sub_l.addWidget(self.haksiz_term_widget)
        ht_sub_l.addWidget(self.haksiz_ratio_widget)
        ht_sub.setVisible(False)
        self.haksiz_tahrik_cb.toggled.connect(ht_sub.setVisible)
        layout.addWidget(ht_sub)

        self.yas_kucuklugu_cb = QCheckBox("Yaş Küçüklüğü (TCK 31)")
        self.yas_kucuklugu_cb.stateChanged.connect(self._emit_form_changed)
        self.yas_kucuklugu_cb.stateChanged.connect(self._update_dynamic_state)
        layout.addWidget(self.yas_kucuklugu_cb)
        yas_sub = QWidget()
        yas_sub_l = QVBoxLayout(yas_sub)
        yas_sub_l.setContentsMargins(0, 0, 0, 0)
        yas_sub_l.setSpacing(6)
        self.yas_law_date_group = QButtonGroup(self)
        self.yas_law_old_rb = QRadioButton("18.08.2026 öncesi")
        self.yas_law_new_rb = QRadioButton("18.08.2026 ve sonrası")
        self.yas_law_new_rb.setChecked(True)
        self.yas_law_date_group.addButton(self.yas_law_old_rb)
        self.yas_law_date_group.addButton(self.yas_law_new_rb)
        yas_date_group = QGroupBox("Suç Tarihi")
        yas_date_l = QHBoxLayout(yas_date_group)
        yas_date_l.setContentsMargins(8, 6, 8, 6)
        yas_date_l.setSpacing(10)
        yas_date_l.addWidget(self.yas_law_old_rb)
        yas_date_l.addWidget(self.yas_law_new_rb)
        yas_date_l.addStretch()
        yas_sub_l.addWidget(yas_date_group)
        self.yas_law_old_rb.toggled.connect(self._emit_form_changed)
        self.yas_law_new_rb.toggled.connect(self._emit_form_changed)
        self.yas_law_old_rb.toggled.connect(self._update_dynamic_state)
        self.yas_law_new_rb.toggled.connect(self._update_dynamic_state)

        yas_group = QButtonGroup(self)
        self.yas_312 = QRadioButton("TCK 31/2 (12-15)")
        self.yas_313 = QRadioButton("TCK 31/3 (15-18)")
        self.yas_313.setChecked(True)
        yas_group.addButton(self.yas_312)
        yas_group.addButton(self.yas_313)
        self.yas_312.toggled.connect(self._emit_form_changed)
        self.yas_313.toggled.connect(self._emit_form_changed)
        self.yas_312.toggled.connect(self._update_dynamic_state)
        self.yas_313.toggled.connect(self._update_dynamic_state)
        yas_age_group = QGroupBox("Yaş Grubu")
        yas_row_l = QHBoxLayout(yas_age_group)
        yas_row_l.setContentsMargins(8, 6, 8, 6)
        yas_row_l.setSpacing(10)
        yas_row_l.addWidget(self.yas_312)
        yas_row_l.addWidget(self.yas_313)
        yas_row_l.addStretch()
        yas_sub_l.addWidget(yas_age_group)
        self.yas_term_widget, self.yas_term_inputs = self._make_term_inputs()
        self.yas_ratio_widget = QWidget()
        yas_ratio_l = QHBoxLayout(self.yas_ratio_widget)
        yas_ratio_l.setContentsMargins(28, 0, 0, 0)
        yas_ratio_l.addWidget(QLabel("Oran:"))
        self.yas_ratio_edit = QLineEdit("1/3")
        self.yas_ratio_edit.setMaximumWidth(60)
        self.yas_ratio_edit.textChanged.connect(lambda _text, self=self: self.form_changed.emit())
        self.yas_ratio_edit.textChanged.connect(self._update_dynamic_state)
        yas_ratio_l.addWidget(self.yas_ratio_edit)
        yas_ratio_l.addStretch()
        self.yas_31_4_widget = QWidget()
        yas_31_4_l = QVBoxLayout(self.yas_31_4_widget)
        yas_31_4_l.setContentsMargins(40, 2, 0, 2)
        yas_31_4_l.setSpacing(4)
        self.yas_31_4_apply_313_cb = QCheckBox("TCK 31/4 uyarınca 31/2 yerine 31/3 hükümleri uygulansın")
        self.yas_31_4_no_313_cb = QCheckBox("TCK 31/4 uyarınca 31/3 hükümleri uygulanmasın")
        self.yas_31_4_apply_313_cb.setStyleSheet("QCheckBox { color:#334155; font-size:12px; }")
        self.yas_31_4_no_313_cb.setStyleSheet("QCheckBox { color:#334155; font-size:12px; }")
        self.yas_31_4_apply_313_cb.toggled.connect(self._emit_form_changed)
        self.yas_31_4_no_313_cb.toggled.connect(self._emit_form_changed)
        self.yas_31_4_apply_313_cb.toggled.connect(self._update_dynamic_state)
        self.yas_31_4_no_313_cb.toggled.connect(self._update_dynamic_state)
        self.yas_31_4_notice = QLabel("7593 s. Kanun - <b>RG. 18.08.2026</b>")
        self.yas_31_4_notice.setTextFormat(Qt.RichText)
        self.yas_31_4_notice.setStyleSheet("color: #92400e; font-size: 11px;")
        self.yas_31_4_notice.setVisible(False)
        yas_31_4_l.addWidget(self.yas_31_4_apply_313_cb)
        yas_31_4_l.addWidget(self.yas_31_4_no_313_cb)
        self.yas_31_4_widget.setVisible(False)
        yas_sub_l.addWidget(self.yas_31_4_widget)
        yas_sub_l.addWidget(self.yas_term_widget)
        yas_sub_l.addWidget(self.yas_ratio_widget)
        self.yas_note = QLabel("")
        self.yas_note.setWordWrap(True)
        self.yas_note.setStyleSheet("color: #475569; font-size: 11px; padding-left:28px;")
        yas_sub_l.addWidget(self.yas_note)
        self.yas_31_4_notice.setStyleSheet("color: #92400e; font-size: 11px; padding-left:28px;")
        yas_sub_l.addWidget(self.yas_31_4_notice)
        yas_sub.setVisible(False)
        self.yas_kucuklugu_cb.toggled.connect(yas_sub.setVisible)
        layout.addWidget(yas_sub)

        self.create_takdiri_indirim_item(layout)

        parent_layout.addWidget(group)

    def create_other_provisions(self, parent_layout):
        super().create_other_provisions(parent_layout)
        for key in ("secenek_yaptirim", "hagb", "erteleme"):
            checkbox = self.other_checkboxes.get(key)
            if checkbox is not None:
                checkbox.setChecked(False)
                checkbox.setEnabled(False)
                checkbox.setVisible(False)

    def get_form_data(self):
        return {
            "article": self.article_combo.currentData(),
            "crime_date_regime": "new" if self.is_new_date_regime() else "old",
            "penalty": {"years": 0, "months": 0, "days": 0, "fine": 0, "fine_daily_rate": 100},
            "threat": False,
            "joint_perpetration": False,
            "qualified_circumstances": self.get_qualified_circumstances(),
            "common_provisions": self.get_common_provisions(),
            "intent_provisions": [],
            "other_provisions": self.get_other_provisions(),
            "protective_measures": self.get_protective_measures(),
            "litigation_costs": self.get_litigation_costs(),
            "kanun_yollari": self.get_kanun_yollari(),
        }

    def get_qualified_circumstances(self):
        qualified = []
        for code, cb in self.qualified_checkboxes.items():
            if not cb.isChecked():
                continue
            sub_options = []
            group = self.qualified_sub_options.get(code)
            if isinstance(group, QButtonGroup):
                checked = group.checkedButton()
                if checked:
                    sub_options = [checked.text()]
            qualified.append({"code": code, "ratio": "0", "sub_options": sub_options})
        return qualified

    def get_common_provisions(self):
        provisions = []
        if self.olasi_kast_cb is not None and self.olasi_kast_cb.isChecked():
            mode = "term" if self._context_before_olasi_kast_kind() == "muebbet" else "fixed"
            if self._context_before_olasi_kast_kind() == "term":
                mode = "ratio"
            item = {"key": "olasi_kast", "mode": mode}
            if mode == "term":
                item["term"] = self._read_term_inputs(self.olasi_term_inputs)
            elif mode == "ratio":
                item["ratio"] = self.olasi_ratio_edit.text().strip() or "1/3"
            provisions.append(item)
        if self.tesebbus_cb.isChecked():
            mode = "term" if self._context_before_tesebbus_kind() != "term" else "ratio"
            item = {"key": "tesebbüs", "mode": mode}
            if mode == "term":
                item["term"] = self._read_term_inputs(self.tesebbus_term_inputs)
            else:
                item["ratio"] = self.tesebbus_ratio_edit.text().strip() or "1/4"
            provisions.append(item)
        if self.haksiz_tahrik_cb.isChecked():
            mode = "term" if self._context_before_haksiz_tahrik_kind() != "term" else "ratio"
            item = {"key": "haksiz_tahrik", "mode": mode}
            if self.haksiz_belli_degil_rb is not None and self.haksiz_belli_degil_rb.isChecked():
                item["sub_option"] = "İlk Haksız Hareket Belli Değilse"
            else:
                item["sub_option"] = "İlk Haksız Hareket Mağdurdan Kaynaklandı"
            if mode == "term":
                item["term"] = self._read_term_inputs(self.haksiz_term_inputs)
            else:
                item["ratio"] = self.haksiz_ratio_edit.text().strip() or "1/4"
            provisions.append(item)
        if self.yas_kucuklugu_cb.isChecked():
            madde = "31/2" if self.yas_312.isChecked() else "31/3"
            mode = "term" if self._context_before_yas_kucuklugu_kind() != "term" else "ratio"
            item = {
                "key": "yas_kucuklugu",
                "mode": mode,
                "sub_option": f"TCK {madde}",
                "yas_date_regime": "new" if self.is_yas_kucuklugu_new_regime() else "old",
            }
            if self._is_yas_31_4_apply_313_selected():
                item["tck_31_4_mode"] = "apply_31_3"
                item["effective_madde"] = "31/3"
            elif self._is_yas_31_4_no_313_selected():
                item["tck_31_4_mode"] = "no_31_3"
            if mode == "term":
                item["term"] = self._read_term_inputs(self.yas_term_inputs)
            else:
                item["ratio"] = "0" if item.get("tck_31_4_mode") == "no_31_3" else (
                    self.yas_ratio_edit.text().strip() or ("1/3" if item.get("effective_madde") == "31/3" else ("1/2" if madde == "31/2" else "1/3"))
                )
            provisions.append(item)
        takdiri_cb = self.common_checkboxes.get("takdiri_indirim")
        if takdiri_cb and takdiri_cb.isChecked():
            item = {
                "key": "takdiri_indirim",
                "ratio": self.common_ratios.get("takdiri_indirim").text().strip() or "1/6",
                "sub_option": "Takdiri İndirim Uygula",
            }
            group = self.common_sub_options.get("takdiri_indirim")
            if isinstance(group, QButtonGroup):
                checked = group.checkedButton()
                if checked:
                    item["sub_option"] = checked.text()
            provisions.append(item)
        return provisions

    def get_other_provisions(self):
        excluded = {"secenek_yaptirim", "hagb", "erteleme"}
        return [item for item in super().get_other_provisions() if str(item.get("key")) not in excluded]

    def _read_term_inputs(self, inputs):
        return {
            "years": int(inputs["years"].value()),
            "months": int(inputs["months"].value()),
            "days": int(inputs["days"].value()),
            "fine": 0,
        }

    def _term_to_days(self, penalty):
        return (
            int(penalty.get("years", 0) or 0) * self.calculator.DAYS_PER_YEAR
            + int(penalty.get("months", 0) or 0) * self.calculator.DAYS_PER_MONTH
            + int(penalty.get("days", 0) or 0)
        )

    def _clamp_term(self, penalty, min_years, max_years):
        days = self._term_to_days(penalty)
        min_days = int(min_years) * self.calculator.DAYS_PER_YEAR
        max_days = int(max_years) * self.calculator.DAYS_PER_YEAR
        if days < min_days:
            days = min_days
        if days > max_days:
            days = max_days
        result = self.calculator.days_to_years_months_days(days)
        return {"years": result["years"], "months": result["months"], "days": int(result["days"]), "fine": 0}

    def _term_without_limit(self, penalty):
        return {
            "years": int((penalty or {}).get("years", 0) or 0),
            "months": int((penalty or {}).get("months", 0) or 0),
            "days": int((penalty or {}).get("days", 0) or 0),
            "fine": 0,
        }

    def _set_term_inputs(self, inputs, penalty, force=False):
        for key, widget_key in (("years", "years"), ("months", "months"), ("days", "days")):
            widget = inputs.get(widget_key)
            if widget is None:
                continue
            target = int(penalty.get(key, 0) or 0)
            if int(widget.value()) == target and not force:
                continue
            widget.blockSignals(True)
            widget.setValue(target)
            widget.blockSignals(False)

    def _sync_term_inputs_to_limits(self, inputs, min_years, max_years, force=False):
        current = self._read_term_inputs(inputs)
        # Kasten öldürmeye özgü süre aralıklarında varsayılan olarak üst sınırı
        # kullan; kullanıcı sınır dışı değer girdiyse bunu otomatik olarak düzeltme.
        if force or self._term_to_days(current) == 0:
            self._set_term_inputs(inputs, {"years": int(max_years), "months": 0, "days": 0, "fine": 0}, force=force)

    def _sync_common_provision_defaults(self):
        base_kind = self._current_base_kind()
        use_new = self.is_new_date_regime()

        tes_base_kind = self._context_before_tesebbus_kind()
        if tes_base_kind == "agirlastirilmis_muebbet":
            tes_min, tes_max = (14, 21) if use_new else (13, 20)
        elif tes_base_kind == "muebbet":
            tes_min, tes_max = (10, 18) if use_new else (9, 15)
        else:
            tes_min, tes_max = (0, 0)
        tes_context = (tes_base_kind, use_new)
        if tes_base_kind in {"agirlastirilmis_muebbet", "muebbet"}:
            self._sync_term_inputs_to_limits(
                self.tesebbus_term_inputs,
                tes_min,
                tes_max,
                force=self._last_tesebbus_context != tes_context,
            )
        self._last_tesebbus_context = tes_context

        haksiz_context = self._context_before_haksiz_tahrik_kind()
        if haksiz_context == "agirlastirilmis_muebbet":
            self._sync_term_inputs_to_limits(
                self.haksiz_term_inputs,
                18,
                24,
                force=self._last_haksiz_context != haksiz_context,
            )
        elif haksiz_context == "muebbet":
            self._sync_term_inputs_to_limits(
                self.haksiz_term_inputs,
                12,
                18,
                force=self._last_haksiz_context != haksiz_context,
            )
        self._last_haksiz_context = haksiz_context

        olasi_context = self._context_before_olasi_kast_kind()
        if olasi_context == "muebbet":
            self._sync_term_inputs_to_limits(
                self.olasi_term_inputs,
                20,
                25,
                force=self._last_olasi_context != olasi_context,
            )
        self._last_olasi_context = olasi_context

        yas_context = self._context_before_yas_kucuklugu_kind()
        if yas_context in {"agirlastirilmis_muebbet", "muebbet"}:
            madde = self._effective_yas_madde()
            use_new_yas = self.is_yas_kucuklugu_new_regime()
            if yas_context == "agirlastirilmis_muebbet":
                if use_new_yas:
                    min_y, max_y = (13, 18) if madde == "31/2" else (19, 27)
                else:
                    min_y, max_y = (12, 15) if madde == "31/2" else (18, 24)
            else:
                if use_new_yas:
                    min_y, max_y = (10, 12) if madde == "31/2" else (15, 18)
                else:
                    min_y, max_y = (9, 11) if madde == "31/2" else (12, 15)
            yas_key = (yas_context, madde, use_new_yas)
            self._sync_term_inputs_to_limits(
                self.yas_term_inputs,
                min_y,
                max_y,
                force=self._last_yas_context != yas_key,
            )
            self._last_yas_context = yas_key
        else:
            self._last_yas_context = yas_context

    def _current_base_kind(self, form_data=None):
        if isinstance(form_data, dict):
            return "agirlastirilmis_muebbet" if form_data.get("qualified_circumstances") else "muebbet"
        for cb in self.qualified_checkboxes.values():
            if cb.isChecked():
                return "agirlastirilmis_muebbet"
        return "muebbet"

    def _special_penalty_text(self, value):
        if isinstance(value, dict):
            return self.calculator.format_penalty_text(value)
        if value == "agirlastirilmis_muebbet":
            return "ağırlaştırılmış müebbet hapis cezası"
        if value == "muebbet":
            return "müebbet hapis cezası"
        return "ceza"

    def _qualified_phrase_for(self, qual):
        code = str(qual.get("code", ""))
        sub_options = list(qual.get("sub_options", []) or [])
        if sub_options:
            return sub_options[0]
        for item in self.crime_data.get("nitelikli_haller", []):
            if str(item.get("kod", "")) == code:
                return str(item.get("text", "")).strip()
        return ""

    def _build_base_offense_phrase(self, form_data):
        qualifieds = list(form_data.get("qualified_circumstances", []) or [])
        if not qualifieds:
            return "kasten öldürme"
        phrases = []
        for qual in qualifieds:
            phrase = self._qualified_phrase_for(qual)
            if phrase:
                phrases.append(phrase)
        if not phrases:
            return "kasten öldürme"
        if len(phrases) >= 3:
            joined = ", ".join(phrases[:-1]) + " ve " + phrases[-1]
        elif len(phrases) == 2:
            joined = " ve ".join(phrases)
        else:
            joined = phrases[0]
        # "Silah kullanmak suretiyle" gibi yöntem bildiren nitelikten sonra
        # mağdur/saik niteliği doğrudan gelir; aradaki "ve" anlatımı bozar.
        joined = joined.replace(" suretiyle ve ", " suretiyle ")
        joined = joined.replace(" suretiyle, ", " suretiyle ")
        return f"{joined} kasten öldürme"

    def _build_base_code(self, form_data):
        qualifieds = list(form_data.get("qualified_circumstances", []) or [])
        if not qualifieds:
            return "81/1"
        suffixes = []
        for qual in qualifieds:
            code = str(qual.get("code", ""))
            if code.startswith("82/1-"):
                suffix = code.split("-", 1)[1]
                if suffix not in suffixes:
                    suffixes.append(suffix)
        return "82/1-" + ".".join(suffixes) if suffixes else "82/1"

    def _context_before_tesebbus_kind(self):
        current = self._current_base_kind()
        if self.olasi_kast_cb is not None and self.olasi_kast_cb.isChecked():
            if current == "agirlastirilmis_muebbet":
                current = "muebbet"
            elif current == "muebbet":
                current = "term"
        return current

    def _context_before_haksiz_tahrik_kind(self):
        current = self._context_before_tesebbus_kind()
        if self.tesebbus_cb.isChecked():
            current = "term"
        return current

    def _context_before_yas_kucuklugu_kind(self):
        current = self._context_before_tesebbus_kind()
        if self.tesebbus_cb.isChecked():
            current = "term"
        if self.haksiz_tahrik_cb.isChecked():
            current = "term"
        return current

    def _context_before_olasi_kast_kind(self):
        return self._current_base_kind()

    def _update_dynamic_state(self, *_args):
        self._sync_common_provision_defaults()
        base_kind = self._current_base_kind()
        if self.regime_label is not None:
            self.regime_label.setText(
                "Seçili haliyle temel yaptırım: ağırlaştırılmış müebbet hapis cezası"
                if base_kind == "agirlastirilmis_muebbet"
                else "Seçili haliyle temel yaptırım: müebbet hapis cezası"
            )

        if self.tesebbus_note is not None:
            context = self._context_before_tesebbus_kind()
            self.tesebbus_term_widget.setVisible(context != "term")
            self.tesebbus_ratio_widget.setVisible(context == "term")
            if context == "agirlastirilmis_muebbet":
                self.tesebbus_note.setText(
                    "TCK 35/2: Ağırlaştırılmış müebbet hapis cezası yerine 14 yıldan 21 yıla kadar hapis."
                    if self.is_new_date_regime()
                    else "7550 sayılı Kanun öncesi lehe rejim: Ağırlaştırılmış müebbet hapis cezası yerine 13 yıldan 20 yıla kadar hapis."
                )
            elif context == "muebbet":
                self.tesebbus_note.setText(
                    "TCK 35/2: Müebbet hapis cezası yerine 10 yıldan 18 yıla kadar hapis."
                    if self.is_new_date_regime()
                    else "7550 sayılı Kanun öncesi lehe rejim: Müebbet hapis cezası yerine 9 yıldan 15 yıla kadar hapis."
                )
            else:
                self.tesebbus_note.setText("TCK 35/2: Süreli hapis cezasında 1/4 ile 3/4 arasında indirim uygulanır.")

        if self.olasi_note is not None:
            context = self._context_before_olasi_kast_kind()
            self.olasi_term_widget.setVisible(context == "muebbet")
            self.olasi_ratio_widget.setVisible(context == "term")
            if context == "agirlastirilmis_muebbet":
                self.olasi_note.setText("TCK 21/2: Ağırlaştırılmış müebbet hapis cezası yerine müebbet hapis cezası.")
            elif context == "muebbet":
                self.olasi_note.setText("TCK 21/2: Müebbet hapis cezası yerine 20 yıldan 25 yıla kadar hapis.")
            else:
                self.olasi_note.setText("TCK 21/2: Süreli cezada 1/3 ile 1/2 arasında indirim uygulanır.")

        if self.haksiz_note is not None:
            context = self._context_before_haksiz_tahrik_kind()
            self.haksiz_term_widget.setVisible(context != "term")
            self.haksiz_ratio_widget.setVisible(context == "term")
            if context == "agirlastirilmis_muebbet":
                self.haksiz_note.setText("TCK 29/1: Ağırlaştırılmış müebbet hapis cezası yerine 18 yıldan 24 yıla kadar hapis.")
            elif context == "muebbet":
                self.haksiz_note.setText("TCK 29/1: Müebbet hapis cezası yerine 12 yıldan 18 yıla kadar hapis.")
            else:
                self.haksiz_note.setText("TCK 29/1: Süreli hapis cezasında 1/4 ile 3/4 arasında indirim uygulanır.")

        if self.yas_note is not None:
            self._update_yas_31_4_visibility()
            madde = self._effective_yas_madde()
            desired_ratio = "1/2" if madde == "31/2" else "1/3"
            if self.yas_ratio_edit.text() != desired_ratio:
                self.yas_ratio_edit.blockSignals(True)
                self.yas_ratio_edit.setText(desired_ratio)
                self.yas_ratio_edit.blockSignals(False)
            context = self._context_before_yas_kucuklugu_kind()
            if self._is_yas_31_4_no_313_selected():
                self.yas_term_widget.setVisible(False)
                self.yas_ratio_widget.setVisible(False)
                self.yas_note.setText("TCK 31/4: Bu suç yönünden 31/3 hükümleri uygulanmayabilir.")
                return
            self.yas_term_widget.setVisible(context != "term")
            self.yas_ratio_widget.setVisible(context == "term")
            if context == "agirlastirilmis_muebbet":
                if self.is_yas_kucuklugu_new_regime():
                    range_text = "13-18 yıl hapis" if madde == "31/2" else "19-27 yıl hapis"
                else:
                    range_text = "12-15 yıl hapis" if madde == "31/2" else "18-24 yıl hapis"
                self.yas_note.setText(
                    "TCK 31/%s: Ağırlaştırılmış müebbet hapis cezası yerine %s."
                    % ("2" if madde == "31/2" else "3", range_text)
                )
            elif context == "muebbet":
                if self.is_yas_kucuklugu_new_regime():
                    range_text = "10-12 yıl hapis" if madde == "31/2" else "15-18 yıl hapis"
                else:
                    range_text = "9-11 yıl hapis" if madde == "31/2" else "12-15 yıl hapis"
                self.yas_note.setText(
                    "TCK 31/%s: Müebbet hapis cezası yerine %s."
                    % ("2" if madde == "31/2" else "3", range_text)
                )
            else:
                cap_years = "9" if madde == "31/2" and self.is_yas_kucuklugu_new_regime() else "7" if madde == "31/2" else "15" if self.is_yas_kucuklugu_new_regime() else "12"
                self.yas_note.setText(
                    "TCK %s: Süreli cezaların %s indirilir; üst sınır %s yıldır."
                    % (madde, "yarısı" if madde == "31/2" else "üçte biri", cap_years)
                )

    def calculate_penalty(self):
        form_data = self.get_form_data()
        current_kind = self._current_base_kind(form_data)
        current_penalty = {"years": 0, "months": 0, "days": 0, "fine": 0, "special_kind": current_kind}
        steps = [{
            "step": "Temel Ceza",
            "description": "Başlangıç cezası",
            "penalty": dict(current_penalty),
            "special_kind": current_kind,
        }]

        for prov in self.get_common_provisions():
            key = prov.get("key")
            if key == "olasi_kast":
                prev_kind = current_kind
                if prev_kind == "agirlastirilmis_muebbet":
                    current_kind = "muebbet"
                    current_penalty = {"years": 0, "months": 0, "days": 0, "fine": 0, "special_kind": current_kind}
                    steps.append({
                        "step": "Decrease",
                        "description": "Olası Kast (TCK 21/2)",
                        "penalty": dict(current_penalty),
                        "previous_special_kind": prev_kind,
                        "special_kind": current_kind,
                    })
                elif prev_kind == "muebbet":
                    current_kind = "term"
                    new_penalty = self._term_without_limit(prov.get("term", {}))
                    new_penalty["special_kind"] = current_kind
                    current_penalty = new_penalty
                    steps.append({
                        "step": "Decrease",
                        "description": "Olası Kast (TCK 21/2)",
                        "penalty": dict(current_penalty),
                        "previous_special_kind": prev_kind,
                        "special_kind": current_kind,
                    })
                else:
                    ratio = prov.get("ratio", "1/3")
                    new_penalty = self.calculator.calculate_penalty(
                        current_penalty["years"],
                        current_penalty["months"],
                        current_penalty["days"],
                        0,
                        self.calculator.parse_ratio(ratio),
                        True,
                    )
                    new_penalty["special_kind"] = "term"
                    current_kind = "term"
                    current_penalty = new_penalty
                    steps.append({
                        "step": "Decrease",
                        "description": "Olası Kast (TCK 21/2)",
                        "penalty": dict(current_penalty),
                        "ratio_text": ratio,
                        "previous_special_kind": "term",
                        "special_kind": current_kind,
                    })
            elif key == "tesebbüs":
                prev_kind = current_kind
                if prov.get("mode") == "ratio":
                    ratio = prov.get("ratio", "1/4")
                    new_penalty = self.calculator.calculate_penalty(
                        current_penalty["years"],
                        current_penalty["months"],
                        current_penalty["days"],
                        0,
                        self.calculator.parse_ratio(ratio),
                        True,
                    )
                    current_kind = "term"
                    new_penalty["special_kind"] = current_kind
                    current_penalty = new_penalty
                    steps.append({
                        "step": "Decrease",
                        "description": "Teşebbüs (TCK 35/2)",
                        "penalty": dict(current_penalty),
                        "ratio_text": ratio,
                        "previous_special_kind": "term",
                        "special_kind": current_kind,
                        "crime_date_regime": form_data.get("crime_date_regime", "new"),
                    })
                else:
                    new_penalty = self._term_without_limit(prov.get("term", {}))
                    current_kind = "term"
                    new_penalty["special_kind"] = current_kind
                    current_penalty = new_penalty
                    steps.append({
                        "step": "Decrease",
                        "description": "Teşebbüs (TCK 35/2)",
                        "penalty": dict(current_penalty),
                        "previous_special_kind": prev_kind,
                        "special_kind": current_kind,
                        "crime_date_regime": form_data.get("crime_date_regime", "new"),
                    })
            elif key == "haksiz_tahrik":
                prev_kind = current_kind
                if prov.get("mode") == "term":
                    new_penalty = self._term_without_limit(prov.get("term", {}))
                    current_kind = "term"
                    new_penalty["special_kind"] = current_kind
                    current_penalty = new_penalty
                    steps.append({
                        "step": "Decrease",
                        "description": "Haksız Tahrik (TCK 29/1)",
                        "penalty": dict(current_penalty),
                        "previous_special_kind": prev_kind,
                        "special_kind": current_kind,
                        "sub_option": prov.get("sub_option", ""),
                    })
                else:
                    ratio = prov.get("ratio", "1/4")
                    new_penalty = self.calculator.calculate_penalty(
                        current_penalty["years"],
                        current_penalty["months"],
                        current_penalty["days"],
                        0,
                        self.calculator.parse_ratio(ratio),
                        True,
                    )
                    new_penalty["special_kind"] = "term"
                    current_penalty = new_penalty
                    steps.append({
                        "step": "Decrease",
                        "description": "Haksız Tahrik (TCK 29/1)",
                        "penalty": dict(current_penalty),
                        "ratio_text": ratio,
                        "previous_special_kind": "term",
                        "special_kind": current_kind,
                        "sub_option": prov.get("sub_option", ""),
                    })
            elif key == "yas_kucuklugu":
                prev_kind = current_kind
                base_madde = "31/2" if "31/2" in str(prov.get("sub_option", "")) else "31/3"
                madde = str(prov.get("effective_madde", "") or base_madde)
                tck_31_4_mode = str(prov.get("tck_31_4_mode", ""))
                if tck_31_4_mode == "no_31_3":
                    steps.append({
                        "step": "NoChange",
                        "description": "Yaş Küçüklüğü Uygulanmaması (TCK 31/4)",
                        "penalty": dict(current_penalty),
                        "previous_special_kind": current_kind,
                        "special_kind": current_kind,
                        "sub_option": base_madde,
                        "tck_31_4_mode": tck_31_4_mode,
                    })
                    continue
                if prov.get("mode") == "term":
                    new_penalty = self._term_without_limit(prov.get("term", {}))
                    current_kind = "term"
                    new_penalty["special_kind"] = current_kind
                    current_penalty = new_penalty
                    steps.append({
                        "step": "Decrease",
                        "description": f"Yaş Küçüklüğü (TCK {madde})",
                        "penalty": dict(current_penalty),
                        "previous_special_kind": prev_kind,
                        "special_kind": current_kind,
                        "sub_option": madde,
                        "base_madde": base_madde,
                        "tck_31_4_mode": tck_31_4_mode,
                        "yas_date_regime": prov.get("yas_date_regime", "new"),
                    })
                else:
                    ratio = prov.get("ratio", "1/2" if madde == "31/2" else "1/3")
                    new_penalty = self.calculator.calculate_penalty(
                        current_penalty["years"],
                        current_penalty["months"],
                        current_penalty["days"],
                        0,
                        self.calculator.parse_ratio(ratio),
                        True,
                    )
                    use_new_yas = str(prov.get("yas_date_regime", "new")) == "new"
                    cap_years = 9 if madde == "31/2" and use_new_yas else 7 if madde == "31/2" else 15 if use_new_yas else 12
                    max_days = cap_years * self.calculator.DAYS_PER_YEAR
                    if self._term_to_days(new_penalty) > max_days:
                        result = self.calculator.days_to_years_months_days(max_days)
                        new_penalty = {
                            "years": result["years"],
                            "months": result["months"],
                            "days": int(result["days"]),
                            "fine": 0,
                        }
                    new_penalty["special_kind"] = "term"
                    current_penalty = new_penalty
                    steps.append({
                        "step": "Decrease",
                        "description": f"Yaş Küçüklüğü (TCK {madde})",
                        "penalty": dict(current_penalty),
                        "ratio_text": ratio,
                        "sub_option": madde,
                        "base_madde": base_madde,
                        "tck_31_4_mode": tck_31_4_mode,
                        "yas_date_regime": prov.get("yas_date_regime", "new"),
                        "previous_special_kind": "term",
                        "special_kind": current_kind,
                    })

            elif key == "takdiri_indirim":
                if "Uygulanmasın" in str(prov.get("sub_option", "")):
                    steps.append({
                        "step": "NoChange",
                        "description": "Takdiri İndirim Uygulanmaması",
                        "penalty": dict(current_penalty),
                        "previous_special_kind": current_kind,
                        "special_kind": current_kind,
                    })
                    continue
                if current_kind == "agirlastirilmis_muebbet":
                    current_kind = "muebbet"
                    current_penalty = {"years": 0, "months": 0, "days": 0, "fine": 0, "special_kind": current_kind}
                    steps.append({
                        "step": "Decrease",
                        "description": "Takdiri İndirim (TCK 62/1)",
                        "penalty": dict(current_penalty),
                        "previous_special_kind": "agirlastirilmis_muebbet",
                        "special_kind": current_kind,
                    })
                elif current_kind == "muebbet":
                    current_kind = "term"
                    current_penalty = {"years": 25, "months": 0, "days": 0, "fine": 0, "special_kind": current_kind}
                    steps.append({
                        "step": "Decrease",
                        "description": "Takdiri İndirim (TCK 62/1)",
                        "penalty": dict(current_penalty),
                        "previous_special_kind": "muebbet",
                        "special_kind": current_kind,
                    })
                else:
                    ratio = prov.get("ratio", "1/6")
                    new_penalty = self.calculator.calculate_penalty(
                        current_penalty["years"],
                        current_penalty["months"],
                        current_penalty["days"],
                        0,
                        self.calculator.parse_ratio(ratio),
                        True,
                    )
                    new_penalty["special_kind"] = "term"
                    current_kind = "term"
                    current_penalty = new_penalty
                    steps.append({
                        "step": "Decrease",
                        "description": "Takdiri İndirim (TCK 62/1)",
                        "penalty": dict(current_penalty),
                        "ratio_text": ratio,
                        "previous_special_kind": "term",
                        "special_kind": current_kind,
                    })

        return {"final_penalty": dict(current_penalty), "calculation_steps": steps}

    def generate_base_sentence(self, form_data, penalty_result):
        roles = self.get_actor_roles(form_data)
        offense = self._build_base_offense_phrase(form_data)
        code = self._build_base_code(form_data)
        kind = penalty_result.get("final_penalty", {}).get("special_kind") or self._current_base_kind(form_data)
        ceza = self._special_penalty_text(kind)
        return self.render_form_template(
            self.BASE_TEMPLATE_ID,
            {
                "[Sanığın]": roles["Sanığın"],
                "[sanığın]": roles["sanığın"],
                "[SUC_IFADESI]": offense,
                "[MADDE_KODU]": code,
                "[CEZA_METNI]": ceza,
            },
            "[Sanığın] <b>[SUC_IFADESI]</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın [MADDE_KODU] maddesi uyarınca <b>[CEZA_METNI] ile cezalandırılmasına,</b>",
            group="Temel Suç",
            title="Temel Suç - 81/82",
            rules_ref="kasten_oldurme_base_81_82",
        )

    def _format_term_text(self, penalty):
        return self.calculator.format_penalty_text(penalty)

    def _yas_araligi_text(self, madde):
        return "12-15" if madde == "31/2" else "15-18"

    def _remove_common_offense_bold(self, text, offense):
        """Ortak hükümlerde suç adını eski şablonlardan gelse de normal yazı yap."""
        value = str(text or "")
        escaped = re.escape(str(offense or ""))
        if not escaped:
            return value
        return re.sub(
            rf"<(?:b|strong)>\s*({escaped})\s*</(?:b|strong)>",
            r"\1",
            value,
            flags=re.IGNORECASE,
        )

    def _generate_tesebbus_sentence(self, form_data, step):
        roles = self.get_actor_roles(form_data)
        offense = self._build_base_offense_phrase(form_data)
        ceza = self._format_term_text(step["penalty"])
        use_new = str(form_data.get("crime_date_regime", "new")).lower() == "new"
        madde_ref = "TCK'nın 35/2 maddesi uyarınca"
        if not use_new:
            prefix = self.template_registry.render(
                self.TES_OLDLAW_PREFIX_TEMPLATE_ID,
                {},
                fallback="7550 sayılı Kanun ile değişiklik öncesi lehe olan",
            ).strip()
            madde_ref = f"{prefix} TCK'nın 35/2 maddesi uyarınca"
        if step.get("ratio_text"):
            sentence = self.render_form_template(
                self.TES_TERM_TEMPLATE_ID,
                {
                    "[Sanığın]": roles["Sanığın"],
                    "[SUC_IFADESI]": offense,
                    "[MADDE_REF]": madde_ref,
                    "[ORAN]": self.format_ratio_with_kat(step.get("ratio_text", "1/4")),
                    "[CEZA_METNI]": ceza,
                },
                "[Sanığın] [SUC_IFADESI] suçuna teşebbüs ettiği sabit olmakla; meydana gelen zarar ve tehlikenin ağırlığı göz önüne alınarak cezasında [MADDE_REF] [ORAN] oranında indirim yapılarak <b>[CEZA_METNI] ile cezalandırılmasına,</b>",
                group="Ortak Hükümler",
                title="Teşebbüs (TCK 35/2) - Süreli Ceza",
                rules_ref="kasten_oldurme_tesebbus_35_2_term",
            )
            return self._remove_common_offense_bold(sentence, offense)
        sentence = self.render_form_template(
            self.TES_TEMPLATE_ID,
            {"[Sanığın]": roles["Sanığın"], "[SUC_IFADESI]": offense, "[MADDE_REF]": madde_ref, "[CEZA_METNI]": ceza},
            "[Sanığın] [SUC_IFADESI] suçuna teşebbüs ettiği sabit olmakla; meydana gelen zarar ve tehlikenin ağırlığı göz önüne alınarak [MADDE_REF] <b>[CEZA_METNI] ile cezalandırılmasına,</b>",
            group="Ortak Hükümler",
            title="Teşebbüs (TCK 35/2)",
            rules_ref="kasten_oldurme_tesebbus_35_2",
        )
        return self._remove_common_offense_bold(sentence, offense)

    def _generate_haksiz_tahrik_sentence(self, step):
        ceza = self._format_term_text(step["penalty"])
        prev_kind = step.get("previous_special_kind")
        unknown_source = "Belli Değilse" in str(step.get("sub_option", ""))
        form_data = self.get_form_data()
        roles = self.get_actor_roles(form_data)

        def render_with_roles(template_id, variables, fallback, **metadata):
            role_variables = {
                "[Sanığın]": roles["Sanığın"],
                "[Sanık]": roles["Sanık"],
                "[sanık]": roles["sanık"],
            }
            sentence = self.render_form_template(
                template_id,
                {**role_variables, **variables},
                fallback,
                **metadata,
            )
            return self.apply_child_actor_roles(sentence, form_data)

        if prev_kind in {"agirlastirilmis_muebbet", "muebbet"}:
            onceki = self._special_penalty_text(prev_kind)
            if unknown_source:
                return render_with_roles(
                    self.HT_UNKNOWN_SPECIAL_TEMPLATE_ID,
                    {"[ONCEKI_CEZA]": onceki, "[CEZA_METNI]": ceza},
                    "[Sanık] ile mağdur arasında gerçekleşen olayda, ilk haksız hareketin kimden kaynaklandığı tespit edilemediğinden, bu durum [sanık] lehine haksız tahrik nedeni kabul edilmekle; TCK'nın 29/1 maddesi uyarınca [ONCEKI_CEZA] yerine <b>[CEZA_METNI] ile cezalandırılmasına,</b>",
                    group="Ortak Hükümler",
                    title="Haksız Tahrik - İlk Haksız Hareket Belli Değilse",
                    rules_ref="kasten_oldurme_haksiz_tahrik_unknown_special_29_1",
                )
            return render_with_roles(
                self.HT_SPECIAL_TEMPLATE_ID,
                {"[ONCEKI_CEZA]": onceki, "[CEZA_METNI]": ceza},
                "[Sanığın] haksız bir fiilin meydana getirdiği hiddet ve şiddetli elemin etkisi altında suçu işlediği anlaşılmakla; TCK'nın 29/1 maddesi uyarınca [ONCEKI_CEZA] yerine <b>[CEZA_METNI] ile cezalandırılmasına,</b>",
                group="Ortak Hükümler",
                title="Haksız Tahrik (TCK 29/1)",
                rules_ref="kasten_oldurme_haksiz_tahrik_special_29_1",
            )
        if unknown_source:
            return render_with_roles(
                self.HT_UNKNOWN_TERM_TEMPLATE_ID,
                {"[ORAN]": self.format_ratio_with_kat(step.get("ratio_text", "1/4")), "[CEZA_METNI]": ceza},
                "[Sanık] ile mağdur arasında gerçekleşen olayda, ilk haksız hareketin kimden kaynaklandığı tespit edilemediğinden, bu durum [sanık] lehine haksız tahrik nedeni kabul edilmekle; cezasında TCK'nın 29/1 maddesi uyarınca [ORAN] oranında indirim yapılarak <b>[CEZA_METNI] ile cezalandırılmasına,</b>",
                group="Ortak Hükümler",
                title="Haksız Tahrik - İlk Haksız Hareket Belli Değilse - Süreli Ceza",
                rules_ref="kasten_oldurme_haksiz_tahrik_unknown_term_29_1",
            )
        return render_with_roles(
            self.HT_TERM_TEMPLATE_ID,
            {"[ORAN]": self.format_ratio_with_kat(step.get("ratio_text", "1/4")), "[CEZA_METNI]": ceza},
            "[Sanığın] haksız bir fiilin meydana getirdiği hiddet ve şiddetli elemin etkisi altında suçu işlediği anlaşılmakla; cezasında TCK'nın 29/1 maddesi uyarınca [ORAN] oranında indirim yapılarak <b>[CEZA_METNI] ile cezalandırılmasına,</b>",
            group="Ortak Hükümler",
            title="Haksız Tahrik (TCK 29/1) - Süreli Ceza",
            rules_ref="kasten_oldurme_haksiz_tahrik_term_29_1",
        )

    def _generate_olasi_kast_sentence(self, step):
        penalty = step.get("penalty", {})
        special_kind = penalty.get("special_kind") if isinstance(penalty, dict) else None
        ceza = self._special_penalty_text(special_kind) if special_kind in {"agirlastirilmis_muebbet", "muebbet"} else self._format_term_text(penalty)
        prev_kind = step.get("previous_special_kind")
        form_data = self.get_form_data()
        roles = self.get_actor_roles(form_data)
        if prev_kind in {"agirlastirilmis_muebbet", "muebbet"}:
            sentence = self.render_form_template(
                self.OLASI_SPECIAL_TEMPLATE_ID,
                {"[Sanığın]": roles["Sanığın"], "[ONCEKI_CEZA]": self._special_penalty_text(prev_kind), "[CEZA_METNI]": ceza},
                "[Sanığın] eylemini olası kastla gerçekleştirdiği anlaşılmakla; TCK'nın 21/2 maddesi uyarınca [ONCEKI_CEZA] yerine <b>[CEZA_METNI] ile cezalandırılmasına,</b>",
                group="Ortak Hükümler",
                title="Olası Kast (TCK 21/2)",
                rules_ref="kasten_oldurme_olasi_kast_special_21_2",
            )
            return self.apply_child_actor_roles(sentence, form_data)
        sentence = self.render_form_template(
            self.OLASI_TERM_TEMPLATE_ID,
            {"[Sanığın]": roles["Sanığın"], "[ORAN]": self.format_ratio_with_kat(step.get("ratio_text", "1/3")), "[CEZA_METNI]": ceza},
            "[Sanığın] eylemini olası kastla gerçekleştirdiği anlaşılmakla; cezasında TCK'nın 21/2 maddesi uyarınca [ORAN] oranında indirim yapılarak <b>[CEZA_METNI] ile cezalandırılmasına,</b>",
            group="Ortak Hükümler",
            title="Olası Kast (TCK 21/2) - Süreli Ceza",
            rules_ref="kasten_oldurme_olasi_kast_term_21_2",
        )
        return self.apply_child_actor_roles(sentence, form_data)

    def _generate_yas_sentence(self, form_data, step):
        roles = self.get_actor_roles(form_data)
        madde = str(step.get("sub_option", "31/3"))
        penalty = step.get("penalty", {})
        special_kind = penalty.get("special_kind") if isinstance(penalty, dict) else None
        ceza = self._special_penalty_text(special_kind) if special_kind in {"agirlastirilmis_muebbet", "muebbet"} else self._format_term_text(penalty)
        prev_kind = step.get("previous_special_kind")
        tck_31_4_mode = str(step.get("tck_31_4_mode", ""))
        if tck_31_4_mode == "no_31_3":
            sentence = self.render_form_template(
                self.YAS_31_4_NO_TEMPLATE_ID,
                {},
                "Somut olayda <span style=\"color:#2563eb;\">kasta dayalı kusurun ağırlığı, güdülen amaç ve saik, suçun işleniş şekli, daha önceden kasıtlı bir suçtan dolayı hapis cezasına mahkûm edilmiş olması</span> hususları göz önünde bulundurularak adli süreçteki çocuk hakkında TCK'nın 31/3. maddesinin <b>uygulanmasına yer olmadığına,</b>",
                group="Ortak Hükümler",
                title="Yaş Küçüklüğü (TCK 31/4) - 31/3 Uygulanmaması",
                rules_ref="kasten_oldurme_yas_kucuklugu_31_4_no_31_3",
            )
            return self.apply_child_actor_roles(sentence, form_data)
        if tck_31_4_mode == "apply_31_3":
            if prev_kind in {"agirlastirilmis_muebbet", "muebbet"}:
                return self.render_form_template(
                    self.YAS_31_4_APPLY_SPECIAL_TEMPLATE_ID,
                    {
                        "[YAS_ARALIGI]": self._yas_araligi_text(str(step.get("base_madde", "31/2"))),
                        "[sanık]": roles["sanık"],
                        "[ONCEKI_CEZA]": self._special_penalty_text(prev_kind),
                        "[CEZA_METNI]": ceza,
                    },
                    "Somut olayda <span style=\"color:#2563eb;\">kasta dayalı kusurun ağırlığı, güdülen amaç ve saik, suçun işleniş şekli, daha önceden kasıtlı bir suçtan dolayı hapis cezasına mahkûm edilmiş olması</span> hususları göz önünde bulundurularak fiili işlediği sırada [YAS_ARALIGI] yaş aralığında bulunan [sanık] hakkında TCK'nın 31/2. maddesi yerine TCK'nın 31/3. maddesi uygulanmak suretiyle, işlediği suç [ONCEKI_CEZA] gerektirdiğinden TCK'nın 31/4. maddesi delaletiyle TCK'nın 31/3. maddesi uyarınca <b>[CEZA_METNI] ile cezalandırılmasına,</b>",
                    group="Ortak Hükümler",
                    title="Yaş Küçüklüğü (TCK 31/4) - 31/3 Uygulama",
                    rules_ref="kasten_oldurme_yas_kucuklugu_31_4_apply_31_3_special",
                )
            return self.render_form_template(
                self.YAS_31_4_APPLY_TEMPLATE_ID,
                {
                    "[YAS_ARALIGI]": self._yas_araligi_text(str(step.get("base_madde", "31/2"))),
                    "[sanık]": roles["sanık"],
                    "[MADDE_REF]": "TCK'nın 31/4. maddesi delaletiyle TCK'nın 31/3. maddesi uyarınca",
                    "[ORAN]": self.format_ratio_with_kat(step.get("ratio_text", "1/3")),
                    "[CEZA_METNI]": ceza,
                },
                "Somut olayda <span style=\"color:#2563eb;\">kasta dayalı kusurun ağırlığı, güdülen amaç ve saik, suçun işleniş şekli, daha önceden kasıtlı bir suçtan dolayı hapis cezasına mahkûm edilmiş olması</span> hususları göz önünde bulundurularak fiili işlediği sırada [YAS_ARALIGI] yaş aralığında bulunan [sanık] hakkında TCK'nın 31/2. maddesi yerine TCK'nın 31/3. maddesi uygulanmak suretiyle cezasında [MADDE_REF] [ORAN] oranında indirim yapılarak <b>[CEZA_METNI] ile cezalandırılmasına,</b>",
                group="Ortak Hükümler",
                title="Yaş Küçüklüğü (TCK 31/4) - 31/3 Uygulama",
                rules_ref="kasten_oldurme_yas_kucuklugu_31_4_apply_31_3",
            )
        if prev_kind in {"agirlastirilmis_muebbet", "muebbet"}:
            return self.render_form_template(
                self.YAS_SPECIAL_TEMPLATE_ID,
                {
                    "[YAS_ARALIGI]": self._yas_araligi_text(madde),
                    "[sanığın]": roles["sanığın"],
                    "[ONCEKI_CEZA]": self._special_penalty_text(prev_kind),
                    "[MADDE_KODU]": madde,
                    "[CEZA_METNI]": ceza,
                },
                "Fiili işlediği sırada [YAS_ARALIGI] yaş aralığında bulunan [sanığın], işlediği suç [ONCEKI_CEZA] gerektirdiğinden, TCK'nın [MADDE_KODU] maddesi uyarınca <b>[CEZA_METNI] ile cezalandırılmasına,</b>",
                group="Ortak Hükümler",
                title="Yaş Küçüklüğü (TCK 31)",
                rules_ref="kasten_oldurme_yas_kucuklugu_special_31",
            )
        return self.render_form_template(
            self.YAS_TERM_TEMPLATE_ID,
            {
                "[YAS_ARALIGI]": self._yas_araligi_text(madde),
                "[sanığın]": roles["sanığın"],
                "[MADDE_KODU]": madde,
                "[ORAN]": self.format_ratio_with_kat(step.get("ratio_text", "1/3")),
                "[CEZA_METNI]": ceza,
            },
            "Fiili işlediği sırada [YAS_ARALIGI] yaş aralığında bulunan [sanığın] hakkında, cezasında TCK'nın [MADDE_KODU] maddesi uyarınca [ORAN] oranında indirim yapılarak <b>[CEZA_METNI] ile cezalandırılmasına,</b>",
            group="Ortak Hükümler",
            title="Yaş Küçüklüğü (TCK 31) - Süreli Ceza",
            rules_ref="kasten_oldurme_yas_kucuklugu_term_31",
        )

    def _generate_takdiri_sentence(self, step):
        roles = self.get_actor_roles(self.get_form_data())
        current_kind = step.get("penalty", {}).get("special_kind")
        ceza = self._format_term_text(step["penalty"]) if current_kind == "term" else self._special_penalty_text(current_kind)
        prev_kind = step.get("previous_special_kind")
        if prev_kind in {"agirlastirilmis_muebbet", "muebbet"}:
            return self.render_form_template(
                self.TAKDIRI_SPECIAL_TEMPLATE_ID,
                {"[Sanığın]": roles["Sanığın"], "[ONCEKI_CEZA]": self._special_penalty_text(prev_kind), "[CEZA_METNI]": ceza},
                "[Sanığın] geçmişi, sosyal ilişkileri, fiilden sonraki ve yargılama sürecindeki davranışları ile cezanın geleceği üzerindeki olası etkileri lehine takdiri indirim nedeni kabul edilerek, TCK'nın 62/1 maddesi uyarınca [ONCEKI_CEZA] yerine <b>[CEZA_METNI] ile cezalandırılmasına,</b>",
                group="Ortak Hükümler",
                title="Takdiri İndirim (TCK 62/1)",
                rules_ref="kasten_oldurme_takdiri_indirim_special_62_1",
            )
        return self.render_form_template(
            self.TAKDIRI_TERM_TEMPLATE_ID,
            {"[Sanığın]": roles["Sanığın"], "[ORAN]": self.format_ratio_with_kat(step.get("ratio_text", "1/6")), "[CEZA_METNI]": ceza},
            "[Sanığın] geçmişi, sosyal ilişkileri, fiilden sonraki ve yargılama sürecindeki davranışları ile cezanın geleceği üzerindeki olası etkileri lehine takdiri indirim nedeni kabul edilerek, cezasında TCK'nın 62/1 maddesi uyarınca [ORAN] oranında indirim yapılarak <b>[CEZA_METNI] ile cezalandırılmasına,</b>",
            group="Ortak Hükümler",
            title="Takdiri İndirim (TCK 62/1) - Süreli Ceza",
            rules_ref="kasten_oldurme_takdiri_indirim_term_62_1",
        )

    def _generate_takdiri_red_sentence(self):
        roles = self.get_actor_roles(self.get_form_data())
        return self.render_form_template(
            self.TAKDIRI_RED_TEMPLATE_ID,
            {"[Sanığın]": roles["Sanığın"], "[sanık]": roles["sanık"]},
            "[Sanığın] geçmişi ve sosyal ilişkileri, fiilden sonraki ve yargılama sürecindeki davranışları ile pişmanlığını ortaya koyar tavır ve davranışlar sergilememesi gözetilerek [sanık] hakkında TCK'nın 62/1 maddesinin <b>uygulanmasına yer olmadığına,</b>",
            group="Ortak Hükümler",
            title="Takdiri İndirim Uygulanmaması",
            rules_ref="kasten_oldurme_takdiri_indirim_red_62_1",
        )

    def generate_sentence_parts(self, form_data, penalty_result):
        parts = []
        steps = list(penalty_result.get("calculation_steps", []) or [])
        if not steps:
            return parts

        parts.append({
            "type": "base_crime",
            "text": self.generate_base_sentence(form_data, {"final_penalty": steps[0]["penalty"]}),
            "description": "Temel Suç",
            "penalty": dict(steps[0]["penalty"]),
        })

        for step in steps[1:]:
            desc = str(step.get("description", ""))
            if self._append_yas_kucuklugu_cap_part(parts, desc, dict(step.get("penalty", {}))):
                continue
            if desc == "Olası Kast (TCK 21/2)":
                text = self._generate_olasi_kast_sentence(step)
            elif desc == "Teşebbüs (TCK 35/2)":
                text = self._generate_tesebbus_sentence(form_data, step)
            elif desc == "Haksız Tahrik (TCK 29/1)":
                text = self._generate_haksiz_tahrik_sentence(step)
            elif desc.startswith("Yaş Küçüklüğü (TCK ") or desc == "Yaş Küçüklüğü Uygulanmaması (TCK 31/4)":
                text = self._generate_yas_sentence(form_data, step)
            elif desc == "Takdiri İndirim (TCK 62/1)":
                text = self._generate_takdiri_sentence(step)
            elif desc == "Takdiri İndirim Uygulanmaması":
                text = self._generate_takdiri_red_sentence()
            else:
                continue
            parts.append({
                "type": "provision",
                "text": text,
                "description": desc,
                "penalty": dict(step.get("penalty", {})),
            })
        self.append_shared_tail_parts(parts, form_data, penalty_result, include_auto_adli=False)
        return parts




