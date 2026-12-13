#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from forms.base_form import BaseCrimeForm


class ImarKirliligiForm(BaseCrimeForm):
    def _roles(self):
        is_child = self.is_child_crime()
        return {
            "Sanığın": "Sanığın" if not is_child else "Adli süreçteki çocuğun",
            "sanığın": "sanığın" if not is_child else "adli süreçteki çocuğun",
        }

    def generate_base_sentence(self, form_data, penalty_result):
        article = form_data.get("article", "184/1")
        roles = self._roles()
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        tesdit = self.get_tesdit_or_takdiren(form_data)
        ceza_metni = f"<b>{penalty_text} ile cezalandırılmasına,</b>"

        if article == "184/2":
            template_id = "imar_kirliligi/base_crime/184_2/v1"
            title = "Temel Suç - 184/2"
            fallback = (
                "[Sanığın] <b>imar kirliliğine neden olma</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, "
                "suçun işlendiği yer ve zaman, suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak eylemine uyan "
                "TCK'nın 184/2 maddesi delaleti ile TCK'nın 184/1 maddesi uyarınca [TEŞDİT][CEZA_METNI]"
            )
        elif article == "184/3":
            template_id = "imar_kirliligi/base_crime/184_3/v1"
            title = "Temel Suç - 184/3"
            fallback = (
                "[Sanığın] yapı kullanma izni alınmamış binalarda sınai faaliyetin icrasına müsaade ederek <b>imar kirliliğine neden olma</b> "
                "suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, "
                "[sanığın] amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 184/3 maddesi uyarınca [TEŞDİT][CEZA_METNI]"
            )
        else:
            template_id = "imar_kirliligi/base_crime/184_1/v1"
            title = "Temel Suç - 184/1"
            fallback = (
                "[Sanığın] <b>imar kirliliğine neden olma</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, "
                "suçun işlendiği yer ve zaman, suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak "
                "eylemine uyan TCK'nın 184/1 maddesi uyarınca [TEŞDİT][CEZA_METNI]"
            )

        return self.render_form_template(
            template_id,
            {
                "[Sanığın]": roles["Sanığın"],
                "[sanığın]": roles["sanığın"],
                "[TEŞDİT]": tesdit,
                "[CEZA_METNI]": ceza_metni,
            },
            fallback,
            group="Temel Suç",
            title=title,
            rules_ref="imar_kirliligi_base_sentence",
        )

