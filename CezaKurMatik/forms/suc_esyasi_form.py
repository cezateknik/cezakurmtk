#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from forms.base_form import BaseCrimeForm


class SucEsyasiForm(BaseCrimeForm):
    def _roles(self):
        is_child = self.is_child_crime()
        return {
            "Sanığın": "Sanığın" if not is_child else "Adli süreçteki çocuğun",
            "sanığın": "sanığın" if not is_child else "adli süreçteki çocuğun",
        }

    def generate_base_sentence(self, form_data, penalty_result):
        roles = self._roles()
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        tesdit = self.get_tesdit_or_takdiren(form_data)
        ceza_metni = f"<b>{penalty_text} ile cezalandırılmasına,</b>"

        fallback = (
            "[Sanığın] suç eşyasının satın alınması veya kabul edilmesi suçunu işlediği sabit olmakla; "
            "suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak "
            "eylemine uyan TCK'nın 165/1 maddesi uyarınca [TEŞDİT][CEZA_METNI]"
        )
        return self.render_form_template(
            "suc_esyasi/base_crime/165_1/v1",
            {
                "[Sanığın]": roles["Sanığın"],
                "[sanığın]": roles["sanığın"],
                "[TEŞDİT]": tesdit,
                "[CEZA_METNI]": ceza_metni,
            },
            fallback,
            group="Temel Suç",
            title="Temel Suç - 165/1",
            rules_ref="suc_esyasi_base_sentence",
        )

