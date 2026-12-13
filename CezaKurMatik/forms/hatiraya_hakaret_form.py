#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from qt_compat import QCheckBox, QComboBox, QLabel
from forms.base_form import BaseCrimeForm, NoWheelComboBox


class HatirayaHakaretForm(BaseCrimeForm):
    def __init__(self, crime_data, calculator, parent=None):
        self.ihtilat_cb = None
        self.fiil_combo = None
        super().__init__(crime_data, calculator, parent)
        self._normalize_130_templates_persist()

    def _normalize_130_template_text(self, template_id, text):
        s = str(text or "")
        if template_id == "hatiraya_hakaret/base_crime/130_1/v1":
            s = s.replace(
                "[Sanığın] [FIIL] sabit olmakla;",
                "[Sanığın] kişinin hatırasına hakaret suçunu işlediği sabit olmakla;",
            )
        elif template_id == "hatiraya_hakaret/base_crime/130_2/v1":
            s = s.replace(
                "[Sanığın] [FIIL] sabit olmakla;",
                "[Sanığın] [FIIL] suretiyle kişinin hatırasına hakaret suçunu işlediği sabit olmakla;",
            )
        return s

    def _normalize_130_templates_persist(self):
        self._persist_template_normalization(
            [
                "hatiraya_hakaret/base_crime/130_1/v1",
                "hatiraya_hakaret/base_crime/130_2/v1",
            ],
            self._normalize_130_template_text,
        )

    def supports_apc_choice(self):
        return bool(self.article_combo.currentData() == "130/1")

    def update_special_conditions(self):
        while self.special_conditions_layout.count():
            child = self.special_conditions_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        self.ihtilat_cb = None
        self.fiil_combo = None

        article = self.article_combo.currentData()
        if article == "130/1":
            self.ihtilat_cb = QCheckBox("En az üç kişiyle ihtilat ederek işlenme")
            self.ihtilat_cb.setChecked(True)
            self.ihtilat_cb.stateChanged.connect(self._emit_form_changed)
            self.special_conditions_layout.addWidget(self.ihtilat_cb)
        elif article == "130/2":
            self.special_conditions_layout.addWidget(QLabel("Fiil Türü:"))
            self.fiil_combo = NoWheelComboBox()
            self.fiil_combo.addItem("Ölünün ceset veya kemiklerini almak", "alma")
            self.fiil_combo.addItem("Ceset veya kemikler hakkında tahkir edici fiil", "tahkir")
            self.fiil_combo.currentTextChanged.connect(self._emit_form_changed)
            self.special_conditions_layout.addWidget(self.fiil_combo)

    def get_form_data(self):
        data = super().get_form_data()
        data["ihtilat"] = bool(self.ihtilat_cb and self.ihtilat_cb.isChecked())
        data["fiil_turu"] = self.fiil_combo.currentData() if isinstance(self.fiil_combo, QComboBox) else None
        if data.get("article") != "130/1":
            data["qualified_circumstances"] = []
        return data

    def generate_base_sentence(self, form_data, penalty_result):
        article = form_data.get("article")
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        is_child = self.is_child_crime()
        sanigin_u = "Sanığın" if not is_child else "Adli süreçteki çocuğun"
        sanigin_l = "sanığın" if not is_child else "adli süreçteki çocuğun"
        ceza_metni = f"<b>{penalty_text} ile cezalandırılmasına,</b>"
        tesdit = self.get_tesdit_or_takdiren(form_data)

        if article == "130/1":
            return self.render_form_template(
                "hatiraya_hakaret/base_crime/130_1/v1",
                {
                    "[Sanığın]": sanigin_u,
                    "[sanığın]": sanigin_l,
                    "[TEŞDİT]": tesdit,
                    "[CEZA_METNI]": ceza_metni,
                },
                (
                    "[Sanığın] kişinin hatırasına hakaret suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, "
                    "[sanığın] amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 130/1 maddesi uyarınca [TEŞDİT][CEZA_METNI]"
                ),
                group="Temel Suç",
                title="Temel Suç - 130/1",
                rules_ref="hatiraya_hakaret_base_130_1",
            )

        fiil_turu = form_data.get("fiil_turu")
        if fiil_turu == "tahkir":
            fiil_metin = "ölünün ceset veya kemikleri hakkında tahkir edici fiilde bulunmak"
        else:
            fiil_metin = "ölünün ceset veya kemiklerini almak"

        return self.render_form_template(
            "hatiraya_hakaret/base_crime/130_2/v1",
            {
                "[Sanığın]": sanigin_u,
                "[FIIL]": fiil_metin,
                "[sanığın]": sanigin_l,
                "[TEŞDİT]": tesdit,
                "[CEZA_METNI]": ceza_metni,
            },
            (
                "[Sanığın] [FIIL] suretiyle kişinin hatırasına hakaret suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, "
                "[sanığın] amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 130/2 maddesi uyarınca [TEŞDİT][CEZA_METNI]"
            ),
            group="Temel Suç",
            title="Temel Suç - 130/2",
            rules_ref="hatiraya_hakaret_base_130_2",
        )

    def generate_sentence_parts(self, form_data, penalty_result):
        parts = super().generate_sentence_parts(form_data, penalty_result)
        return parts



