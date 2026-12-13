#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from forms.base_form import BaseCrimeForm


class GoreviYaptirmamakIcinDirenmeForm(BaseCrimeForm):
    def _roles(self):
        is_child = self.is_child_crime()
        return {
            "Sanığın": "Sanığın" if not is_child else "Adli süreçteki çocuğun",
            "sanığın": "sanığın" if not is_child else "adli süreçteki çocuğun",
        }

    def _selected_qualified(self, form_data, codes):
        selected = []
        wanted = set(codes)
        for qual in form_data.get("qualified_circumstances", []) or []:
            if str(qual.get("code", "")) in wanted:
                selected.append(qual)
        return selected

    def _should_include_multi_qualified_clause(self, form_data):
        selected_codes = {
            str(qual.get("code", ""))
            for qual in (form_data.get("qualified_circumstances", []) or [])
        }
        has_265_3 = bool(selected_codes & {"265/3-1", "265/3-2"})
        has_265_4 = bool(selected_codes & {"265/4-1", "265/4-2"})
        return has_265_3 and has_265_4

    def get_ordered_qualified_adjustments(self, qualified_circumstances):
        selected = list(qualified_circumstances or [])
        out = []
        handled = set()

        for paragraph, codes, default_ratio in [
            ("265/3", {"265/3-1", "265/3-2"}, "1/3"),
            ("265/4", {"265/4-1", "265/4-2"}, "1/2"),
        ]:
            matches = [q for q in selected if str(q.get("code", "")) in codes]
            if not matches:
                continue
            handled.update(str(q.get("code", "")) for q in matches)
            ratio_candidates = []
            for qual in matches:
                ratio_text = str(qual.get("ratio", default_ratio)).strip() or default_ratio
                ratio_candidates.append((self.calculator.parse_ratio(ratio_text), ratio_text))
            merged_ratio = max(ratio_candidates, key=lambda item: item[0])[1] if ratio_candidates else default_ratio
            out.append({
                "type": "increase",
                "ratio": merged_ratio,
                "description": f"Nitelikli hal ({paragraph})",
            })

        rest = [q for q in selected if str(q.get("code", "")) not in handled]
        return out + super().get_ordered_qualified_adjustments(rest)

    def generate_base_sentence(self, form_data, penalty_result):
        roles = self._roles()
        article = form_data.get("article", "265/1")
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        ceza_metni = f"<b>{penalty_text} ile cezalandırılmasına,</b>"
        tesdit = self.get_tesdit_or_takdiren(form_data)
        multi = "kanunda öngörülen nitelikli hallerden birden fazlasının birlikte bulunması, " if self._should_include_multi_qualified_clause(form_data) else ""

        if article == "265/2":
            return self.render_form_template(
                template_id="gorevi_yaptirmamak_icin_direnme/base_crime/265_2/v2",
                variables={
                    "{Sanığın}": roles["Sanığın"],
                    "{sanığın}": roles["sanığın"],
                    "{birden_fazla_nitelikli_hal}": multi,
                    "{teşdit_varsa}": tesdit,
                    "{ceza_metni}": ceza_metni,
                },
                fallback=(
                    "{Sanığın} <b>yargı görevi yapan kişiye karşı görevi yaptırmamak için direnme</b> suçunu işlediği sabit olmakla, "
                    "suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, {birden_fazla_nitelikli_hal}{sanığın} amaç ve saiki "
                    "göz önüne alınarak eylemine uyan TCK'nın 265/2 maddesi uyarınca {teşdit_varsa}{ceza_metni}"
                ),
                group="Temel Suç",
                title="265/2",
                rules_ref="gorevi_yaptirmamak_icin_direnme_265_2_base",
            )

        return self.render_form_template(
            template_id="gorevi_yaptirmamak_icin_direnme/base_crime/265_1/v2",
            variables={
                "{Sanığın}": roles["Sanığın"],
                "{sanığın}": roles["sanığın"],
                "{birden_fazla_nitelikli_hal}": multi,
                "{teşdit_varsa}": tesdit,
                "{ceza_metni}": ceza_metni,
            },
            fallback=(
                "{Sanığın} <b>görevi yaptırmamak için direnme</b> suçunu işlediği sabit olmakla, "
                "suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, {birden_fazla_nitelikli_hal}{sanığın} amaç ve saiki "
                "göz önüne alınarak eylemine uyan TCK'nın 265/1 maddesi uyarınca {teşdit_varsa}{ceza_metni}"
            ),
            group="Temel Suç",
            title="265/1",
            rules_ref="gorevi_yaptirmamak_icin_direnme_265_1_base",
        )

    def generate_combined_qualified_sentence(self, qualified_circumstances, penalty_result, form_data=None):
        selected = list(qualified_circumstances or [])
        code_set = {str(q.get("code", "")) for q in selected}

        if code_set and code_set.issubset({"265/3-1", "265/3-2"}):
            return self.generate_265_3_sentence(selected, penalty_result)
        if code_set and code_set.issubset({"265/4-1", "265/4-2"}):
            return self.generate_265_4_sentence(selected, penalty_result)
        return super().generate_combined_qualified_sentence(qualified_circumstances, penalty_result)

    def _merged_ratio(self, qualified_items, default_ratio):
        ratio_candidates = []
        for qual in qualified_items:
            ratio_text = str(qual.get("ratio", default_ratio)).strip() or default_ratio
            ratio_candidates.append((self.calculator.parse_ratio(ratio_text), ratio_text))
        return max(ratio_candidates, key=lambda item: item[0])[1] if ratio_candidates else default_ratio

    def generate_265_3_sentence(self, qualified_items, penalty_result):
        codes = {str(q.get("code", "")) for q in qualified_items}
        if {"265/3-1", "265/3-2"}.issubset(codes):
            nitelik = "kişinin kendisini tanınmayacak bir hale koyması suretiyle ve birden fazla kişi tarafından birlikte işlendiği"
            title = "265/3"
        elif "265/3-1" in codes:
            nitelik = "kişinin kendisini tanınmayacak bir hale koyması suretiyle işlendiği"
            title = "265/3 - Tanınmayacak Hal"
        else:
            nitelik = "birden fazla kişi tarafından birlikte işlendiği"
            title = "265/3 - Birlikte"

        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        ratio = self.format_ratio_with_kat(self._merged_ratio(qualified_items, "1/3"))
        return self.render_form_template(
            template_id=f"gorevi_yaptirmamak_icin_direnme/qualified/{title.replace(' ', '_').replace('/', '_')}/v2",
            variables={
                "{nitelik}": nitelik,
                "{oran}": ratio,
                "{ceza_metni}": f"<b>{penalty_text} ile cezalandırılmasına,</b>",
            },
            fallback=(
                "Suçun {nitelik} anlaşıldığından; TCK'nın 265/3 maddesi uyarınca cezasında {oran} oranında "
                "artırım yapılarak {ceza_metni}"
            ),
            group="Nitelikli Haller",
            title=title,
            rules_ref="gorevi_yaptirmamak_icin_direnme_265_3",
        )

    def generate_265_4_sentence(self, qualified_items, penalty_result):
        codes = {str(q.get("code", "")) for q in qualified_items}
        if {"265/4-1", "265/4-2"}.issubset(codes):
            nitelik = "silahla ve var olan veya var sayılan suç örgütlerinin oluşturdukları korkutucu güçten yararlanılarak işlendiği"
            title = "265/4"
        elif "265/4-1" in codes:
            nitelik = "silahla işlendiği"
            title = "265/4 - Silah"
        else:
            nitelik = "var olan veya var sayılan suç örgütlerinin oluşturdukları korkutucu güçten yararlanılarak işlendiği"
            title = "265/4 - Örgüt Korkutucu Gücü"

        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        ratio = self.format_ratio_with_kat(self._merged_ratio(qualified_items, "1/2"))
        return self.render_form_template(
            template_id=f"gorevi_yaptirmamak_icin_direnme/qualified/{title.replace(' ', '_').replace('/', '_')}/v2",
            variables={
                "{nitelik}": nitelik,
                "{oran}": ratio,
                "{ceza_metni}": f"<b>{penalty_text} ile cezalandırılmasına,</b>",
            },
            fallback=(
                "Suçun {nitelik} anlaşıldığından; TCK'nın 265/4 maddesi uyarınca cezasında {oran} oranında "
                "artırım yapılarak {ceza_metni}"
            ),
            group="Nitelikli Haller",
            title=title,
            rules_ref="gorevi_yaptirmamak_icin_direnme_265_4",
        )
