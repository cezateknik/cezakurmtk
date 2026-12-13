#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import re
from qt_compat import *
from forms.base_form import BaseCrimeForm


class TehditForm(BaseCrimeForm):
    def __init__(self, crime_data, calculator, parent=None):
        # Widget referanslarını başlat
        self.life_threat_radio = None
        self.property_threat_radio = None
        self.kadina_karsi_cb = None
        self.threat_type_group = None
        self.kadina_container = None
        self.property_subtype_container = None
        self.property_subtype_group = None
        self.property_damage_radio = None
        self.other_evil_radio = None
        self.property_change_note = None
        self.qualified_threat_group = None
        super().__init__(crime_data, calculator, parent)
        self._ensure_base_sentence_templates()
        self._normalize_1062_template_persist()
        self._normalize_1061_hayat_template_persist()
        self._normalize_1061_kadina_template_persist()
        self._normalize_1061_malvarligi_template_persist()

    def _ensure_base_sentence_templates(self):
        common_tail = (
            "suçun işlendiği yer ve zaman, suçun konusu ve önemi, {birden_fazla_nitelikli_hal} "
            "{sanığın} amaç ve saiki göz önüne alınarak eylemine uyan {madde_metni} "
            "uyarınca {teşdit_varsa}{ceza_metni}"
        )
        self.template_registry.ensure_template(
            "tehdit/temel_suc/106_1_hayat_vucut/v1",
            "{Sanığın}, {hukuki_alacak_amaci}tehdit suçunu işlediği sabit olmakla; suçun işleniş biçimi, "
            + common_tail.replace("{madde_metni}", "TCK'nın 106/1-1.cümle"),
            module="Tehdit",
            group="Temel Suç",
            title="106/1 Hayat, Vücut veya Cinsel Dokunulmazlığa Yönelik Tehdit",
            format_hint="html",
            rules_ref="tehdit_106_1_hayat_vucut",
        )
        self.template_registry.ensure_template(
            "tehdit/temel_suc/106_1_kadina/v1",
            "{Sanığın}, {hukuki_alacak_amaci}<b>kadına karşı tehdit</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, "
            + common_tail.replace("{madde_metni}", "TCK'nın 106/1-2.cümle"),
            module="Tehdit",
            group="Temel Suç",
            title="106/1 Kadına Karşı Tehdit",
            format_hint="html",
            rules_ref="tehdit_106_1_kadina",
        )
        self.template_registry.ensure_template(
            "tehdit/temel_suc/106_1_malvarligi/v1",
            "{Sanığın}, {malvarligi_sair_tehdit_ifadesi} {hukuki_alacak_amaci}tehdit suçunu işlediği sabit olmakla; suçun işleniş biçimi, "
            + common_tail.replace("{madde_metni}", "TCK'nın 106/1-3.cümle"),
            module="Tehdit",
            group="Temel Suç",
            title="106/1 Malvarlığı veya Sair Kötülük Tehdidi",
            format_hint="html",
            rules_ref="tehdit_106_1_malvarligi",
        )
        self.template_registry.ensure_template(
            "tehdit/temel_suc/106_2_nitelikli/v1",
            "{Sanığın}, {hukuki_alacak_amaci}{nitelikli_suc_ifadesi} suçunu işlediği sabit olmakla; suçun işleniş biçimi, "
            + common_tail.replace("{madde_metni}", "TCK'nın {kod} maddesi"),
            module="Tehdit",
            group="Temel Suç",
            title="106/2 Nitelikli Tehdit",
            format_hint="html",
            rules_ref="tehdit_106_2",
        )

    def _normalize_1062_template_text(self, text):
        s = str(text or "")
        s = s.replace("{SanÄ±ÄŸÄ±n}", "{Sanığın}")
        s = s.replace("{sanÄ±ÄŸÄ±n}", "{sanığın}")
        s = s.replace("{teÅŸdit_varsa}", "{teşdit_varsa}")
        s = s.replace("Sanığın, ", "{Sanığın}, ")
        s = s.replace(" sanığın amaç ve saiki", " {sanığın} amaç ve saiki")
        s = s.replace("{nitelikli_tehditler} tehdit suçunu", "{nitelikli_suc_ifadesi} suçunu")
        s = s.replace("{nitelikli_tehditler} <b>tehdit</b> suçunu", "{nitelikli_suc_ifadesi} suçunu")
        s = s.replace("{Sanığın}, {nitelikli_suc_ifadesi} suçunu", "{Sanığın}, {hukuki_alacak_amaci}{nitelikli_suc_ifadesi} suçunu")
        return s

    def _normalize_1062_template_persist(self):
        self._persist_template_normalization("tehdit/temel_suc/106_2_nitelikli/v1", self._normalize_1062_template_text)

    def _normalize_1061_hayat_template_text(self, text):
        s = str(text or "")
        s = s.replace("{SanÄ±ÄŸÄ±n}", "{Sanığın}")
        s = s.replace("{sanÄ±ÄŸÄ±n}", "{sanığın}")
        s = s.replace("{teÅŸdit_varsa}", "{teşdit_varsa}")
        s = s.replace("Sanığın, ", "{Sanığın}, ")
        s = s.replace(" sanığın amaç ve saiki", " {sanığın} amaç ve saiki")
        s = s.replace("{tehdit_tipi} tehdit suçunu", "tehdit suçunu")
        s = s.replace("hayat, vücut veya cinsel dokunulmazlığına yönelik tehdit suçunu", "tehdit suçunu")
        s = s.replace("{Sanığın}, tehdit suçunu", "{Sanığın}, {hukuki_alacak_amaci}tehdit suçunu")
        return s

    def _normalize_1061_hayat_template_persist(self):
        self._persist_template_normalization("tehdit/temel_suc/106_1_hayat_vucut/v1", self._normalize_1061_hayat_template_text)

    def _normalize_1061_kadina_template_text(self, text):
        s = str(text or "")
        s = s.replace("{SanÄ±ÄŸÄ±n}", "{Sanığın}")
        s = s.replace("{sanÄ±ÄŸÄ±n}", "{sanığın}")
        s = s.replace("{teÅŸdit_varsa}", "{teşdit_varsa}")
        s = s.replace("Sanığın, ", "{Sanığın}, ")
        s = s.replace(" sanığın amaç ve saiki", " {sanığın} amaç ve saiki")
        s = s.replace("{Sanığın}, <b>kadına karşı tehdit</b> suçunu", "{Sanığın}, {hukuki_alacak_amaci}<b>kadına karşı tehdit</b> suçunu")
        s = s.replace("kadına karşı tehdit suçunu", "<b>kadına karşı tehdit</b> suçunu")
        s = s.replace("<b><b>kadına karşı tehdit</b></b>", "<b>kadına karşı tehdit</b>")
        return s

    def supports_legal_claim_purpose(self):
        return True

    def _normalize_1061_kadina_template_persist(self):
        self._persist_template_normalization("tehdit/temel_suc/106_1_kadina/v1", self._normalize_1061_kadina_template_text)

    def _normalize_1061_malvarligi_template_text(self, text):
        s = str(text or "")
        s = s.replace("{SanÄ±ÄŸÄ±n}", "{Sanığın}")
        s = s.replace("{sanÄ±ÄŸÄ±n}", "{sanığın}")
        s = s.replace("{teÅŸdit_varsa}", "{teşdit_varsa}")
        s = s.replace("Sanığın, ", "{Sanığın}, ")
        s = s.replace(" sanığın amaç ve saiki", " {sanığın} amaç ve saiki")
        s = s.replace(
            "{Sanığın}, mağduru malvarlığı itibarıyla",
            "{Sanığın}, {hukuki_alacak_amaci}mağduru malvarlığı itibarıyla",
        )
        s = s.replace(
            "{Sanığın}, {hukuki_alacak_amaci}mağduru malvarlığı itibarıyla büyük bir zarara uğratacağından veya "
            "sair bir kötülük edeceğinden bahisle tehdit suçunu",
            "{Sanığın}, {malvarligi_sair_tehdit_ifadesi} {hukuki_alacak_amaci}tehdit suçunu",
        )
        s = s.replace(
            "{Sanığın}, mağduru malvarlığı itibarıyla büyük bir zarara uğratacağından veya "
            "sair bir kötülük edeceğinden bahisle tehdit suçunu",
            "{Sanığın}, {malvarligi_sair_tehdit_ifadesi} {hukuki_alacak_amaci}tehdit suçunu",
        )
        s = s.replace(
            "{Sanığın}, {hukuki_alacak_amaci}{malvarligi_sair_tehdit_ifadesi} tehdit suçunu",
            "{Sanığın}, {malvarligi_sair_tehdit_ifadesi} {hukuki_alacak_amaci}tehdit suçunu",
        )
        return s

    def _normalize_1061_malvarligi_template_persist(self):
        self._persist_template_normalization("tehdit/temel_suc/106_1_malvarligi/v1", self._normalize_1061_malvarligi_template_text)

    def init_ui(self):
        """Base form akışını kullan; tehdit özel alt seçeneklerini gecikmeli aç."""
        super().init_ui()
        QTimer.singleShot(50, self.force_show_special_conditions)

    def force_show_special_conditions(self):
        """Alt seçenekleri zorla göster."""
        try:
            # İlk açılışta currentTextChanged tetiklenmeyebildiği için
            # normal fıkra değişim akışını manuel çalıştır.
            self.on_article_changed()
            has_special = self.special_conditions_layout.count() > 0
            self.special_conditions_widget.setVisible(has_special)
        except Exception as e:
            print(f"Force show error: {e}")

    def create_qualified_circumstances(self, parent_layout):
        """Nitelikli haller - Tehdit için özel."""
        if not self.crime_data.get("nitelikli_haller"):
            return

        qualified_group = QGroupBox("Nitelikli Tehdit (TCK 106/2)")
        self.qualified_threat_group = qualified_group
        qualified_layout = QVBoxLayout(qualified_group)
        qualified_layout.setSpacing(8)

        # Tehdit için nitelikli haller oran gerektirmez, sadece checkbox
        for nitelik in self.crime_data["nitelikli_haller"]:
            row_widget = QWidget()
            row_layout = QVBoxLayout(row_widget)
            row_layout.setContentsMargins(0, 0, 0, 0)
            row_layout.setSpacing(0)

            cb = QCheckBox(nitelik["label"])
            cb.stateChanged.connect(self.on_qualified_changed)
            cb.stateChanged.connect(self._emit_form_changed)

            row_layout.addWidget(cb)
            self.qualified_checkboxes[nitelik["kod"]] = cb
            self.qualified_ratios[nitelik["kod"]] = QLineEdit("")
            self.qualified_meta[nitelik["kod"]] = nitelik
            self.qualified_row_widgets[nitelik["kod"]] = row_widget
            qualified_layout.addWidget(row_widget)

        parent_layout.addWidget(qualified_group)
        self.update_qualified_visibility()

    def update_qualified_visibility(self):
        """Nitelikli tehdit bölümünü yalnızca TCK 106/2 için göster."""
        super().update_qualified_visibility()
        current_article = self.article_combo.currentData() if hasattr(self, "article_combo") else None
        is_qualified_article = current_article == "106/2"

        if self.qualified_threat_group is not None:
            self.qualified_threat_group.setVisible(is_qualified_article)

        if not is_qualified_article:
            for cb in self.qualified_checkboxes.values():
                if cb.isChecked():
                    previous = cb.blockSignals(True)
                    cb.setChecked(False)
                    cb.blockSignals(previous)

    def on_qualified_changed(self):
        """Nitelikli hal değiştiğinde fıkrayı otomatik güncelle."""
        any_qualified = any(cb.isChecked() for cb in self.qualified_checkboxes.values())

        if any_qualified:
            for i in range(self.article_combo.count()):
                if self.article_combo.itemData(i) == "106/2":
                    self.article_combo.setCurrentIndex(i)
                    break
        else:
            for i in range(self.article_combo.count()):
                if self.article_combo.itemData(i) == "106/1":
                    self.article_combo.setCurrentIndex(i)
                    break

        self.on_penalty_adjustment_changed()

    def update_special_conditions(self):
        """Tehdit için özel durumlar."""
        while self.special_conditions_layout.count():
            child = self.special_conditions_layout.takeAt(0)
            if child.widget():
                widget = child.widget()
                widget.setParent(None)
                widget.deleteLater()

        self.life_threat_radio = None
        self.property_threat_radio = None
        self.kadina_karsi_cb = None
        self.threat_type_group = None
        self.kadina_container = None
        self.property_subtype_container = None
        self.property_subtype_group = None
        self.property_damage_radio = None
        self.other_evil_radio = None
        self.property_change_note = None

        current_article = self.article_combo.currentData()
        if current_article != "106/1":
            return

        threat_type_label = QLabel("Tehdit Türü:")
        self.special_conditions_layout.addWidget(threat_type_label)

        self.threat_type_group = QButtonGroup(self)

        self.life_threat_radio = QRadioButton("Hayat, vücut veya cinsel dokunulmazlığa yönelik tehdit")
        self.life_threat_radio.setChecked(True)
        self.life_threat_radio.toggled.connect(self.on_threat_type_changed)
        self.life_threat_radio.toggled.connect(self.on_radio_changed)
        self.threat_type_group.addButton(self.life_threat_radio)
        self.special_conditions_layout.addWidget(self.life_threat_radio)

        self.kadina_karsi_cb = QCheckBox("Kadına Karşı (9 ay alt sınır)")
        self.kadina_karsi_cb.stateChanged.connect(self.on_kadina_karsi_changed)
        self.kadina_karsi_cb.stateChanged.connect(self._emit_form_changed)

        self.kadina_container = QWidget()
        kadina_layout = QHBoxLayout(self.kadina_container)
        kadina_layout.setContentsMargins(30, 0, 0, 0)
        kadina_layout.addWidget(self.kadina_karsi_cb)
        kadina_layout.addStretch()
        self.special_conditions_layout.addWidget(self.kadina_container)

        self.property_threat_radio = QRadioButton("Malvarlığı veya sair kötülük tehdidi")
        self.property_threat_radio.toggled.connect(self.on_threat_type_changed)
        self.property_threat_radio.toggled.connect(self.on_radio_changed)
        self.threat_type_group.addButton(self.property_threat_radio)
        self.special_conditions_layout.addWidget(self.property_threat_radio)

        self.property_subtype_container = QWidget()
        property_subtype_layout = QVBoxLayout(self.property_subtype_container)
        property_subtype_layout.setContentsMargins(30, 0, 0, 0)
        property_subtype_layout.setSpacing(4)
        self.property_subtype_group = QButtonGroup(self)
        self.other_evil_radio = QRadioButton("Sair kötülük tehdidi")
        self.other_evil_radio.setChecked(True)
        self.property_damage_radio = QRadioButton("Malvarlığı itibarıyla büyük zarara uğratma tehdidi")
        for rb in (self.other_evil_radio, self.property_damage_radio):
            rb.toggled.connect(self._emit_form_changed)
            rb.toggled.connect(self.on_threat_type_changed)
            self.property_subtype_group.addButton(rb)
            property_subtype_layout.addWidget(rb)
        self.special_conditions_layout.addWidget(self.property_subtype_container)
        self.property_subtype_container.setVisible(False)

        note_text = self._normalize_change_note("Değişik fıkra: 4/06/2025 t. 7550 s. K. m.11")
        self.property_change_note = QLabel(f"⚠️ {note_text}")
        self.property_change_note.setStyleSheet("color: #856404; font-size: 10px;")
        self.property_change_note.setWordWrap(True)
        self.property_change_note.setVisible(False)
        self.special_conditions_layout.addWidget(self.property_change_note)

        self.kadina_container.setVisible(True)
        self.special_conditions_widget.update()
        self.kadina_container.update()

    def on_radio_changed(self):
        """Radio button değiştiğinde alt seçenekleri göster/gizle."""
        if not self.kadina_container:
            return

        if self.life_threat_radio and self.life_threat_radio.isChecked():
            self.kadina_container.setVisible(True)
            if self.property_subtype_container:
                self.property_subtype_container.setVisible(False)
            if self.property_change_note:
                self.property_change_note.setVisible(False)
        else:
            self.kadina_container.setVisible(False)
            if self.kadina_karsi_cb:
                self.kadina_karsi_cb.setChecked(False)
            if self.property_subtype_container:
                self.property_subtype_container.setVisible(bool(self.property_threat_radio and self.property_threat_radio.isChecked()))
            if self.property_change_note:
                self.property_change_note.setVisible(bool(self.property_threat_radio and self.property_threat_radio.isChecked()))

    def on_threat_type_changed(self):
        """Tehdit türü değiştiğinde alt sınırı güncelle."""
        try:
            if self.life_threat_radio and self.life_threat_radio.isChecked():
                if self.kadina_karsi_cb and self.kadina_karsi_cb.isChecked():
                    kadina_sinir = self.penalty_duration_registry.get_duration(
                        self.crime_name, "106/1__kadina_karsi_alt_sinir"
                    )
                    self._set_numeric_input(self.year_spin, kadina_sinir["yil"])
                    self._set_numeric_input(self.month_spin, kadina_sinir["ay"])
                    self._set_numeric_input(self.day_spin, kadina_sinir["gun"])
                else:
                    normal_sinir = self.crime_data["fikralar"]["106/1"]["alt_sinir"]
                    self._set_numeric_input(self.year_spin, normal_sinir["yil"])
                    self._set_numeric_input(self.month_spin, normal_sinir["ay"])
                    self._set_numeric_input(self.day_spin, normal_sinir["gun"])
            elif self.property_threat_radio and self.property_threat_radio.isChecked():
                try:
                    mal_sinir = self.penalty_duration_registry.get_duration(
                        self.crime_name, "106/1__malvarlik_alt_sinir"
                    )
                    self._set_numeric_input(self.year_spin, mal_sinir["yil"])
                    self._set_numeric_input(self.month_spin, mal_sinir["ay"])
                    self._set_numeric_input(self.day_spin, mal_sinir["gun"])
                except KeyError:
                    normal_sinir = self.crime_data["fikralar"]["106/1"]["alt_sinir"]
                    self._set_numeric_input(self.year_spin, normal_sinir["yil"])
                    self._set_numeric_input(self.month_spin, normal_sinir["ay"])
                    self._set_numeric_input(self.day_spin, normal_sinir["gun"])
            self.sync_apc_choice_visibility()
            self.form_changed.emit()
        except Exception as e:
            print(f"Hata: {e}")

    def on_kadina_karsi_changed(self):
        """Kadına karşı seçimi değiştiğinde."""
        try:
            if self.life_threat_radio and self.life_threat_radio.isChecked():
                self.on_threat_type_changed()
        except Exception as e:
            print(f"Hata: {e}")

    def get_form_data(self):
        """Form verilerini al (override)."""
        try:
            data = super().get_form_data()
            if self.property_threat_radio and self.property_threat_radio.isChecked():
                data["threat_type"] = "property_threat"
                if self.property_damage_radio and self.property_damage_radio.isChecked():
                    data["property_threat_kind"] = "malvarligi"
                else:
                    data["property_threat_kind"] = "sair_kotuluk"
            elif self.life_threat_radio and self.life_threat_radio.isChecked():
                if self.kadina_karsi_cb and self.kadina_karsi_cb.isChecked():
                    data["threat_type"] = "kadina_karsi_threat"
                else:
                    data["threat_type"] = "life_body_sexual_threat"
            else:
                data["threat_type"] = "basic_threat"
            if self.kadina_karsi_cb:
                data["kadina_karsi"] = self.kadina_karsi_cb.isChecked()
            return data
        except Exception as e:
            print(f"Hata: {e}")
            return super().get_form_data()

    def supports_apc_choice(self):
        return bool(
            self.article_combo.currentData() == "106/1"
            and self.property_threat_radio
            and self.property_threat_radio.isChecked()
        )

    def get_property_threat_phrase(self, form_data=None):
        kind = str((form_data or {}).get("property_threat_kind", "")).strip()
        if not kind and self.property_damage_radio and self.property_damage_radio.isChecked():
            kind = "malvarligi"
        if kind == "malvarligi":
            return "mağduru malvarlığı itibarıyla büyük bir zarara uğratacağından bahisle"
        return "sair bir kötülük edeceğinden bahisle"

    def generate_base_sentence(self, form_data, penalty_result):
        """Temel tehdit cümlesini oluştur."""
        article = form_data.get("article", "106/1")
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        is_child = self.is_child_crime()

        variables = {
            "Sanığın": "Sanığın" if not is_child else "Adli süreçteki çocuğun",
            "sanığın": "sanığın" if not is_child else "adli süreçteki çocuğun",
            "teşdit_varsa": self.get_tesdit_or_takdiren(form_data),
            "Sanığın": "Sanığın" if not is_child else "Adli süreçteki çocuğun",
            "sanığın": "sanığın" if not is_child else "adli süreçteki çocuğun",
            "ceza_metni": f"<b>{penalty_text} ile cezalandırılmasına,</b>",
            "teşdit_varsa": self.get_tesdit_or_takdiren(form_data),
            "birden_fazla_nitelikli_hal": self.get_multiple_qualified_text(form_data),
            "hukuki_alacak_amaci": self.get_legal_claim_purpose_text(form_data),
            "malvarligi_sair_tehdit_ifadesi": self.get_property_threat_phrase(form_data),
            # Eski/bozuk şablon tokenları için geriye uyumluluk
            "Sanığın": "Sanığın" if not is_child else "Adli süreçteki çocuğun",
            "sanığın": "sanığın" if not is_child else "adli süreçteki çocuğun",
            "teşdit_varsa": self.get_tesdit_or_takdiren(form_data),
        }

        if article == "106/1":
            if form_data.get("kadina_karsi", False):
                template = self.template_registry.get_text(
                    "tehdit/temel_suc/106_1_kadina/v1",
                    fallback=(
                        "{Sanığın}, {hukuki_alacak_amaci}<b>kadına karşı tehdit</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, "
                        "suçun işlendiği yer ve zaman, suçun konusu ve önemi, {birden_fazla_nitelikli_hal} "
                        "{sanığın} amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 106/1-2.cümle "
                        "uyarınca {teşdit_varsa}{ceza_metni}"
                    ),
                )
            elif self.property_threat_radio and self.property_threat_radio.isChecked():
                template = self.template_registry.get_text(
                    "tehdit/temel_suc/106_1_malvarligi/v1",
                    fallback=(
                    "{Sanığın}, {malvarligi_sair_tehdit_ifadesi} {hukuki_alacak_amaci}tehdit suçunu işlediği sabit olmakla; suçun işleniş biçimi, "
                    "suçun işlendiği yer ve zaman, suçun konusu ve önemi, {birden_fazla_nitelikli_hal} "
                    "{sanığın} amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 106/1-3.cümle "
                        "uyarınca {teşdit_varsa}{ceza_metni}"
                    ),
                )
            else:
                template = self.template_registry.get_text(
                    "tehdit/temel_suc/106_1_hayat_vucut/v1",
                    fallback=(
                        "{Sanığın}, {hukuki_alacak_amaci}tehdit suçunu işlediği sabit olmakla; suçun işleniş biçimi, "
                        "suçun işlendiği yer ve zaman, suçun konusu ve önemi, {birden_fazla_nitelikli_hal} "
                        "{sanığın} amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 106/1-1.cümle "
                        "uyarınca {teşdit_varsa}{ceza_metni}"
                    ),
                )
        elif article == "106/2":
            variables.update({
                "nitelikli_tehditler": self.get_selected_qualified_threats(form_data),
                "nitelikli_suc_ifadesi": self.get_selected_qualified_offense_phrase(form_data),
                "kod": self.get_selected_qualified_codes(form_data),
            })
            template = self.template_registry.get_text(
                "tehdit/temel_suc/106_2_nitelikli/v1",
                fallback=(
                    "{Sanığın}, {hukuki_alacak_amaci}{nitelikli_suc_ifadesi} suçunu işlediği sabit olmakla; suçun işleniş biçimi, "
                    "suçun işlendiği yer ve zaman, suçun konusu ve önemi, {birden_fazla_nitelikli_hal} "
                    "{sanığın} amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın {kod} maddesi uyarınca "
                    "{teşdit_varsa}{ceza_metni}"
                ),
            )
        else:
            template = "Geçersiz tehdit maddesi: {article}"
        rendered = self.safe_format(template, variables)
        rendered = self.apply_legal_claim_purpose_to_sentence(rendered, form_data)
        if article == "106/1" and form_data.get("threat_type") == "property_threat":
            rendered = rendered.replace(
                "mağduru malvarlığı itibarıyla büyük bir zarara uğratacağından veya sair bir kötülük edeceğinden bahisle",
                self.get_property_threat_phrase(form_data),
            )
            purpose = self.get_legal_claim_purpose_text(form_data).strip()
            if purpose:
                phrase = self.get_property_threat_phrase(form_data)
                rendered = rendered.replace(
                    f"{purpose} {phrase} tehdit suçunu",
                    f"{phrase} {purpose} tehdit suçunu",
                    1,
                )
                rendered = rendered.replace(
                    f"{phrase}  {purpose} tehdit suçunu",
                    f"{phrase} {purpose} tehdit suçunu",
                    1,
                )

        # Güvenli normalizasyon:
        # Eski şablon/override kaynaklı "106/2-nitelikli" gibi hatalı kodlar çıksa da
        # seçili bent kodunu zorunlu olarak uygula.
        if article == "106/2":
            resolved_code = self.get_selected_qualified_codes(form_data)
            desired_phrase = variables.get("nitelikli_suc_ifadesi", "<b>nitelikli tehdit</b>")
            src_plain = variables.get("nitelikli_tehditler", "nitelikli")
            rendered = rendered.replace(
                f"{src_plain} tehdit suçunu",
                f"{desired_phrase} suçunu",
                1,
            )
            rendered = rendered.replace(
                f"{src_plain} <b>tehdit</b> suçunu",
                f"{desired_phrase} suçunu",
                1,
            )
            rendered = re.sub(
                r"106/2-nitelikli(?:-[a-z,.]+)?",
                resolved_code,
                rendered,
                flags=re.IGNORECASE,
            )
            rendered = re.sub(
                r"TCK'nın\s+106/2(?:-[a-z,.]+)?\s+maddesi\s+uyarınca",
                f"TCK'nın {resolved_code} maddesi uyarınca",
                rendered,
                flags=re.IGNORECASE,
            )

        return rendered

    def get_selected_qualified_offense_phrase(self, form_data):
        selected = self.get_selected_qualified_threats(form_data)
        if not selected or selected == "nitelikli":
            return "<b>nitelikli tehdit</b>"
        return f"<b>{selected} tehdit</b>"

    def get_selected_qualified_codes(self, form_data):
        """Seçili nitelikli bentlere göre 106/2 kodunu üret."""
        def _normalize(code_text):
            c = str(code_text or "").strip()
            if not c.startswith("106/2"):
                return c
            if c == "106/2":
                return c

            # 106/2-... sonrasında sadece bent harflerini (a,b,c,d) topla.
            suffix = c.split("106/2-", 1)[1] if "106/2-" in c else ""
            parts = re.split(r"[^a-zA-Z]+", suffix)
            letters = []
            for p in parts:
                low = p.lower().strip()
                if low in {"a", "b", "c", "d"} and low not in letters:
                    letters.append(low)
            if letters:
                return f"106/2-{'.'.join(letters)}"
            return "106/2"

        selected_codes = [
            _normalize(qual.get("code", ""))
            for qual in form_data.get("qualified_circumstances", [])
            if _normalize(qual.get("code", "")).startswith("106/2-")
        ]
        if not selected_codes:
            return "106/2"
        if len(selected_codes) == 1:
            return selected_codes[0]

        suffixes = []
        for code in selected_codes:
            part = code.split("106/2-", 1)[1] if "106/2-" in code else code
            if part and part not in suffixes:
                suffixes.append(part)
        if not suffixes:
            return "106/2"
        return f"106/2-{'.'.join(suffixes)}"

    def get_selected_qualified_threats(self, form_data):
        """Seçilen nitelikli tehditleri al."""
        selected = []
        for qual in form_data.get("qualified_circumstances", []):
            for n in self.crime_data["nitelikli_haller"]:
                if n["kod"] == qual["code"]:
                    selected.append(n["text"])
                    break

        if len(selected) > 1:
            return " ve ".join(selected)
        if len(selected) == 1:
            return selected[0]
        return "nitelikli"

    def get_multiple_qualified_text(self, form_data):
        """Birden fazla nitelikli hal kontrolü - sadece nitelikli haller."""
        qualified_count = len(form_data.get("qualified_circumstances", []))
        if qualified_count > 1:
            return "kanunda öngörülen nitelikli hallerden birden fazlasının birlikte bulunması, "
        return ""

    def clear_form(self):
        """Formu temizle (override)."""
        super().clear_form()
        if self.life_threat_radio:
            self.life_threat_radio.setChecked(True)
        if self.kadina_karsi_cb:
            self.kadina_karsi_cb.setChecked(False)
        if self.kadina_container:
            self.kadina_container.setVisible(True)



