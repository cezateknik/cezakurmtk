#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from qt_compat import QButtonGroup, QGroupBox, QRadioButton, QVBoxLayout
from forms.base_form import BaseCrimeForm


class TaksirleOldurmeForm(BaseCrimeForm):
    TEMPLATE_85_2_COK_OLUM = "taksirle_oldurme/base_crime/85_2_cok_olum/v1"
    TEMPLATE_85_2_OLUM_YARALANMA = "taksirle_oldurme/base_crime/85_2_olum_yaralanma/v1"

    FALLBACK_85_2_COK_OLUM = (
        "[Sanığın] birden fazla insanın ölümüne neden olacak şekilde taksirle öldürme suçunu işlediği sabit olmakla; "
        "suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, meydana gelen zararın ve taksire dayalı kusurunun "
        "ağırlığı göz önüne alınarak eylemine uyan TCK'nın 85/2 maddesi uyarınca [TEŞDİT][CEZA_METNI]"
    )
    FALLBACK_85_2_OLUM_YARALANMA = (
        "[Sanığın] [BIRDEN_FAZLA] kişinin ölümü ve [BIRDEN_FAZLA] kişinin yaralanmasına neden olacak şekilde "
        "<b>taksirle ölüme ve yaralanmaya neden olma</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, "
        "suçun konusu ve önemi, meydana gelen zararın ve taksire dayalı kusurunun ağırlığı göz önüne alınarak eylemine uyan "
        "TCK'nın 85/2 maddesi uyarınca [TEŞDİT][CEZA_METNI]"
    )

    def __init__(self, crime_data, calculator, parent=None):
        self._secenek_group = None
        self._rb_cok_olum = None
        self._rb_olum_yaralanma = None
        super().__init__(crime_data, calculator, parent)
        self.update_special_conditions()
        try:
            self.special_conditions_widget.setVisible(self.special_conditions_layout.count() > 0)
        except Exception:
            pass

    def _roles(self):
        roles = self.get_actor_roles()
        return {
            "Sanığın": roles["Sanığın"],
            "sanığın": roles["sanığın"],
        }

    def update_special_conditions(self):
        while self.special_conditions_layout.count():
            child = self.special_conditions_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        self._secenek_group = None
        self._rb_cok_olum = None
        self._rb_olum_yaralanma = None

        if self.article_combo.currentData() != "85/2":
            return

        group = QGroupBox("85/2 Seçenekleri")
        layout = QVBoxLayout(group)
        layout.setContentsMargins(8, 6, 8, 6)
        layout.setSpacing(6)

        self._secenek_group = QButtonGroup(self)
        self._rb_cok_olum = QRadioButton("Birden fazla insanın ölümüne neden olma")
        self._rb_olum_yaralanma = QRadioButton("Bir/birden fazla kişinin ölümü ve bir/birden fazla kişinin yaralanmasına neden olma")
        self._rb_cok_olum.setChecked(True)

        self._secenek_group.addButton(self._rb_cok_olum)
        self._secenek_group.addButton(self._rb_olum_yaralanma)

        self._rb_cok_olum.toggled.connect(self._emit_form_changed)
        self._rb_olum_yaralanma.toggled.connect(self._emit_form_changed)

        layout.addWidget(self._rb_cok_olum)
        layout.addWidget(self._rb_olum_yaralanma)
        self.special_conditions_layout.addWidget(group)

    def get_form_data(self):
        data = super().get_form_data()
        secenek = ""
        if self._rb_olum_yaralanma and self._rb_olum_yaralanma.isChecked():
            secenek = "olum_yaralanma"
        elif self._rb_cok_olum and self._rb_cok_olum.isChecked():
            secenek = "cok_olum"
        data["taksir_85_2_secenek"] = secenek
        return data

    def generate_base_sentence(self, form_data, penalty_result):
        article = str(form_data.get("article", ""))
        if article != "85/2":
            return super().generate_base_sentence(form_data, penalty_result)

        roles = self._roles()
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        tesdit = self.get_tesdit_or_takdiren(form_data)
        ceza_metni = f"<b>{penalty_text} ile cezalandırılmasına,</b>"

        secenek = str(form_data.get("taksir_85_2_secenek", "")).strip()
        if secenek == "olum_yaralanma":
            template_id = self.TEMPLATE_85_2_OLUM_YARALANMA
            fallback = self.FALLBACK_85_2_OLUM_YARALANMA
        else:
            template_id = self.TEMPLATE_85_2_COK_OLUM
            fallback = self.FALLBACK_85_2_COK_OLUM

        return self.template_registry.render(
            template_id,
            {
                "[Sanığın]": roles["Sanığın"],
                "[BIRDEN_FAZLA]": '<span style="color:#2563eb;">bir/birden fazla</span>',
                "[TEŞDİT]": tesdit,
                "[CEZA_METNI]": ceza_metni,
            },
            fallback=fallback,
        )



