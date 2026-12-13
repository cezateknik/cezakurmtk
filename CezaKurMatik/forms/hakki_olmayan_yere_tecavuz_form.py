#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from forms.base_form import BaseCrimeForm


class HakkiOlmayanYereTecavuzForm(BaseCrimeForm):
    def __init__(self, crime_data, calculator, parent=None):
        super().__init__(crime_data, calculator, parent)
        self._normalize_154_templates_persist()

    def _roles(self):
        is_child = self.is_child_crime()
        return {
            "Sanığın": "Sanığın" if not is_child else "Adli süreçteki çocuğun",
            "sanığın": "sanığın" if not is_child else "adli süreçteki çocuğun",
        }

    def _normalize_154_template_text(self, text):
        s = str(text or "")
        long_starts = (
            "[Sanığın] bir hakka dayanmaksızın başkasına ait taşınmaz mal veya eklentilerini işgal etmek/sınırlarını değiştirmek-bozmak veya hak sahibinin yararlanmasına engel olmak suretiyle hakkı olmayan yere tecavüz suçunu işlediği sabit olmakla;",
            "[Sanığın] köy tüzel kişiliğine ait olduğunu veya öteden beri köylünün ortak yararlanmasına terk edilmiş bulunduğunu bilerek mera, harman yeri, yol ve sulak gibi taşınmaz malları kısmen veya tamamen zapt etmek, bunlar üzerinde tasarrufta bulunmak veya sürüp ekmek suretiyle hakkı olmayan yere tecavüz suçunu işlediği sabit olmakla;",
            "[Sanığın] kamuya veya özel kişilere ait suların mecrasını değiştirmek suretiyle hakkı olmayan yere tecavüz suçunu işlediği sabit olmakla;",
        )
        for long_start in long_starts:
            s = s.replace(
                long_start,
                "[Sanığın] hakkı olmayan yere tecavüz suçunu işlediği sabit olmakla;",
            )
        return s

    def _normalize_154_templates_persist(self):
        self._persist_template_normalization(
            [
                "hakki_olmayan_yere_tecavuz/base_crime/154_1/v1",
                "hakki_olmayan_yere_tecavuz/base_crime/154_2/v1",
                "hakki_olmayan_yere_tecavuz/base_crime/154_3/v1",
            ],
            self._normalize_154_template_text,
        )

    def generate_base_sentence(self, form_data, penalty_result):
        roles = self._roles()
        article = form_data.get("article", "154/1")
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        ceza_metni = f"<b>{penalty_text} ile cezalandırılmasına,</b>"
        tesdit = self.get_tesdit_or_takdiren(form_data)

        if article == "154/2":
            template_id = "hakki_olmayan_yere_tecavuz/base_crime/154_2/v1"
            title = "Temel Suç - 154/2"
            fallback = (
                "[Sanığın] hakkı olmayan yere tecavüz suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, "
                "suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 154/2 maddesi delaleti ile "
                "TCK'nın 154/1 maddesi uyarınca [TEŞDİT][CEZA_METNI]"
            )
        elif article == "154/3":
            template_id = "hakki_olmayan_yere_tecavuz/base_crime/154_3/v1"
            title = "Temel Suç - 154/3"
            fallback = (
                "[Sanığın] hakkı olmayan yere tecavüz suçunu işlediği sabit olmakla; "
                "suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak "
                "eylemine uyan TCK'nın 154/3 maddesi delaleti ile TCK'nın 154/1 maddesi uyarınca [TEŞDİT][CEZA_METNI]"
            )
        else:
            template_id = "hakki_olmayan_yere_tecavuz/base_crime/154_1/v1"
            title = "Temel Suç - 154/1"
            fallback = (
                "[Sanığın] hakkı olmayan yere tecavüz suçunu işlediği sabit olmakla; suçun işleniş biçimi, "
                "suçun işlendiği yer ve zaman, suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak eylemine uyan "
                "TCK'nın 154/1 maddesi uyarınca [TEŞDİT][CEZA_METNI]"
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
            rules_ref="hakki_olmayan_yere_tecavuz_base_sentence",
        )

