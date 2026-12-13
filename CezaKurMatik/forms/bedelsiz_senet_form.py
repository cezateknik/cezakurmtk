#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from forms.base_form import BaseCrimeForm


class BedelsizSenetForm(BaseCrimeForm):
    def __init__(self, crime_data, calculator, parent=None):
        super().__init__(crime_data, calculator, parent)
        self._normalize_base_template_persist()

    def _normalize_base_template_text(self, text):
        return str(text or "").replace(
            "[Sanığın] bedelsiz kalmış bir senedi kullanmak suretiyle bedelsiz senedi kullanma suçunu işlediği sabit olmakla;",
            "[Sanığın] bedelsiz senedi kullanma suçunu işlediği sabit olmakla;",
        )

    def _normalize_base_template_persist(self):
        self._persist_template_normalization(
            "bedelsiz_senet/base_crime/156_1/v1",
            self._normalize_base_template_text,
        )

    def _roles(self):
        is_child = self.is_child_crime()
        return {
            "Sanığın": "Sanığın" if not is_child else "Adli süreçteki çocuğun",
            "sanığın": "sanığın" if not is_child else "adli süreçteki çocuğun",
        }

    def generate_base_sentence(self, form_data, penalty_result):
        roles = self._roles()
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        ceza_metni = f"<b>{penalty_text} ile cezalandırılmasına,</b>"
        tesdit = self.get_tesdit_or_takdiren(form_data)
        fallback = (
            "[Sanığın] bedelsiz senedi kullanma suçunu işlediği sabit olmakla; "
            "suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak "
            "eylemine uyan TCK'nın 156/1 maddesi uyarınca [TEŞDİT][CEZA_METNI]"
        )
        return self.render_form_template(
            "bedelsiz_senet/base_crime/156_1/v1",
            {
                "[Sanığın]": roles["Sanığın"],
                "[sanığın]": roles["sanığın"],
                "[TEŞDİT]": tesdit,
                "[CEZA_METNI]": ceza_metni,
            },
            fallback,
            group="Temel Suç",
            title="Temel Suç - 156/1",
            rules_ref="bedelsiz_senet_base_sentence",
        )

