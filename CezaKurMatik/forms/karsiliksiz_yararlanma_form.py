#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from forms.base_form import BaseCrimeForm


class KarsiliksizYararlanmaForm(BaseCrimeForm):
    def __init__(self, crime_data, calculator, parent=None):
        super().__init__(crime_data, calculator, parent)
        self._normalize_163_2_template_persist()
        self._normalize_163_3_template_persist()

    def _roles(self):
        is_child = self.is_child_crime()
        return {
            "Sanığın": "Sanığın" if not is_child else "Adli süreçteki çocuğun",
            "sanığın": "sanığın" if not is_child else "adli süreçteki çocuğun",
        }

    def _normalize_163_2_template_text(self, text):
        s = str(text or "")
        old_starts = (
            "{Sanığın} telefon hatları/frekansları veya elektromanyetik dalgalarla yapılan şifreli ya da şifresiz yayınlardan sahibinin veya zilyedinin rızası olmadan yararlanmak suretiyle karşılıksız yararlanma suçunu işlediği sabit olmakla;",
            "{Sanığın} telefon hatları ile frekanslarından veya elektromanyetik dalgalarla yapılan şifreli veya şifresiz yayınlardan sahibinin veya zilyedinin rızası olmadan yararlanmak suretiyle karşılıksız yararlanma suçunu işlediği sabit olmakla;",
        )
        for old_start in old_starts:
            s = s.replace(
                old_start,
                "{Sanığın} <b>karşılıksız yararlanma</b> suçunu işlediği sabit olmakla;",
            )
        return s

    def _normalize_163_2_template_persist(self):
        self._persist_template_normalization(
            "karsiliksiz_yararlanma/base_crime/163_2/v1",
            self._normalize_163_2_template_text,
        )

    def _normalize_163_3_template_text(self, text):
        s = str(text or "")
        old_starts = (
            "{Sanığın} abonelik esasına göre yararlanılabilen elektrik enerjisi/su/doğal gazı, sahibinin rızası olmaksızın ve tüketim miktarının belirlenmesini engelleyecek şekilde tüketmek suretiyle karşılıksız yararlanma suçunu işlediği sabit olmakla;",
            "{Sanığın} abonelik esasına göre yararlanılabilen elektrik enerjisinin, suyun veya doğal gazın sahibinin rızası olmaksızın ve tüketim miktarının belirlenmesini engelleyecek şekilde tüketilmesi suretiyle karşılıksız yararlanma suçunu işlediği sabit olmakla;",
        )
        for old_start in old_starts:
            s = s.replace(
                old_start,
                "{Sanığın} <b>karşılıksız yararlanma</b> suçunu işlediği sabit olmakla;",
            )
        return s

    def _normalize_163_3_template_persist(self):
        self._persist_template_normalization(
            "karsiliksiz_yararlanma/base_crime/163_3/v1",
            self._normalize_163_3_template_text,
        )

    def supports_apc_choice(self):
        return bool(self.article_combo.currentData() in {"163/1", "163/2"})

    def _crime_label(self):
        return "karşılıksız yararlanma"

    def generate_base_sentence(self, form_data, penalty_result):
        article = form_data.get("article", "163/1")
        roles = self._roles()
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        tesdit = self.get_tesdit_or_takdiren(form_data)
        ceza_metni = f"<b>{penalty_text} ile cezalandırılmasına,</b>"

        if article == "163/2":
            template_id = "karsiliksiz_yararlanma/base_crime/163_2/v1"
            title = "Temel Suç - 163/2"
            fallback = (
                "{Sanığın} <b>karşılıksız yararlanma</b> suçunu işlediği sabit olmakla; "
                "suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, {sanığın} amaç ve saiki göz önüne alınarak "
                "eylemine uyan TCK'nın 163/2 maddesi uyarınca {teşdit_varsa}{ceza_metni}"
            )
        elif article == "163/3":
            template_id = "karsiliksiz_yararlanma/base_crime/163_3/v1"
            title = "Temel Suç - 163/3"
            fallback = (
                "{Sanığın} <b>karşılıksız yararlanma</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, "
                "suçun işlendiği yer ve zaman, suçun konusu ve önemi, {sanığın} amaç ve saiki göz önüne alınarak eylemine uyan "
                "TCK'nın 163/3 maddesi uyarınca {teşdit_varsa}{ceza_metni}"
            )
        else:
            template_id = "karsiliksiz_yararlanma/base_crime/163_1/v1"
            title = "Temel Suç - 163/1"
            fallback = (
                "{Sanığın} otomatlar aracılığı ile sunulan ve bedeli ödendiği takdirde yararlanılabilen bir hizmetten ödeme yapmadan "
                "yararlanmak suretiyle karşılıksız yararlanma suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, "
                "suçun konusu ve önemi, {sanığın} amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 163/1 maddesi uyarınca "
                "{teşdit_varsa}{ceza_metni}"
            )

        return self.render_form_template(
            template_id,
            {
                "{Sanığın}": roles["Sanığın"],
                "{sanığın}": roles["sanığın"],
                "{suc_adi}": self._crime_label(),
                "{kanun_maddesi}": article,
                "{teşdit_varsa}": tesdit,
                "{ceza_metni}": ceza_metni,
            },
            fallback,
            group="Temel Suç",
            title=title,
            rules_ref="karsiliksiz_yararlanma_base_sentence",
        )


