#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import re
from data.suc_tanimlari import ORTAK_HUKUMLER
from forms.base_form import BaseCrimeForm


class GuveniKotuyeKullanmaForm(BaseCrimeForm):
    def __init__(self, crime_data, calculator, parent=None):
        super().__init__(crime_data, calculator, parent)
        self._normalize_155_1_template_persist()
        self._normalize_155_2_template_persist()

    def _roles(self):
        is_child = self.is_child_crime()
        return {
            "Sanığın": "Sanığın" if not is_child else "Adli süreçteki çocuğun",
            "sanığın": "sanığın" if not is_child else "adli süreçteki çocuğun",
        }

    def _normalize_155_2_template_text(self, text):
        s = str(text or "")
        s = s.replace(
            "[Sanığın] güveni kötüye kullanma suçunu meslek ve sanat, ticaret veya hizmet ilişkisinin ya da başkasının mallarını idare etmek yetkisinin gereği olarak tevdi ve teslim edilmiş eşya hakkında işlediği sabit olmakla;",
            "[Sanığın] <b>hizmet nedeniyle güveni kötüye kullanma</b> suçunu işlediği sabit olmakla;",
        )
        return s

    def _normalize_155_1_template_text(self, text):
        s = str(text or "")
        s = s.replace(
            "[Sanığın] başkasına ait olup muhafaza etmek veya belirli bir şekilde kullanmak üzere zilyedliği kendisine devredilmiş mal üzerinde, zilyedliğin devri amacı dışında tasarrufta bulunmak veya devir olgusunu inkar etmek suretiyle güveni kötüye kullanma suçunu işlediği sabit olmakla;",
            "[Sanığın] güveni kötüye kullanma suçunu işlediği sabit olmakla;",
        )
        return s

    def _normalize_155_1_template_persist(self):
        self._persist_template_normalization(
            "guveni_kotuye_kullanma/base_crime/155_1/v1",
            self._normalize_155_1_template_text,
        )

    def _normalize_155_2_template_persist(self):
        self._persist_template_normalization(
            "guveni_kotuye_kullanma/base_crime/155_2/v1",
            self._normalize_155_2_template_text,
        )

    def generate_base_sentence(self, form_data, penalty_result):
        roles = self._roles()
        article = form_data.get("article", "155/1")
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        ceza_metni = f"<b>{penalty_text} ile cezalandırılmasına,</b>"
        tesdit = self.get_tesdit_or_takdiren(form_data)

        if article == "155/2":
            template_id = "guveni_kotuye_kullanma/base_crime/155_2/v1"
            title = "Temel Suç - 155/2"
            fallback = (
                "[Sanığın] <b>hizmet nedeniyle güveni kötüye kullanma</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, "
                "suçun işlendiği yer ve zaman, suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak "
                "eylemine uyan TCK'nın 155/2 maddesi uyarınca [TEŞDİT][CEZA_METNI]"
            )
        else:
            template_id = "guveni_kotuye_kullanma/base_crime/155_1/v1"
            title = "Temel Suç - 155/1"
            fallback = (
                "[Sanığın] güveni kötüye kullanma suçunu işlediği sabit olmakla; "
                "suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak "
                "eylemine uyan TCK'nın 155/1 maddesi uyarınca [TEŞDİT][CEZA_METNI]"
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
            rules_ref="guveni_kotuye_kullanma_base_sentence",
        )

    def generate_qualified_sentence(self, qualified_data, penalty_result):
        code = qualified_data.get("code", "")
        ratio = self.format_ratio_with_kat(qualified_data.get("ratio", "1"))
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        ceza_metni = f"<b>{penalty_text} ile cezalandırılmasına,</b>"

        if code == "155/3":
            return self.render_form_template(
                "guveni_kotuye_kullanma/qualified/155_3/v1",
                {
                    "[ORAN]": ratio,
                    "[CEZA_METNI]": ceza_metni,
                },
                (
                    "Suçun konusunun motorlu kara, deniz veya hava taşıtı olması nedeniyle; cezada TCK'nın 155/3 maddesi uyarınca "
                    "[ORAN] oranında artırım yapılarak [CEZA_METNI]"
                ),
                group="Nitelikli Haller",
                title="Nitelikli Hal - 155/3",
                rules_ref="guveni_kotuye_kullanma_qualified_155_3",
            )
        return self.render_form_template(
            template_id="guveni_kotuye_kullanma/qualified/fallback/v1",
            variables={
                "{kod}": code,
                "{ceza_metni}": ceza_metni,
            },
            fallback="Nitelikli hal ({kod}) uygulanarak {ceza_metni}",
            group="Nitelikli Haller",
            title="Fallback",
            rules_ref="guveni_kotuye_kullanma_qualified_fallback",
        )

    def _find_qualified(self, form_data, code):
        for qual in form_data.get("qualified_circumstances", []):
            if qual.get("code") == code:
                return qual
        return None

    def generate_sentence_parts(self, form_data, penalty_result):
        try:
            parts = []
            steps = penalty_result.get("calculation_steps", [])

            if steps:
                base_penalty = steps[0]["penalty"]
                base_text = self.generate_base_sentence(form_data, {"final_penalty": base_penalty})
                base_text = self._apply_joint_perpetration_delalet(base_text, form_data)
                if base_text:
                    parts.append({"type": "base_crime", "text": base_text, "description": "Temel Suç", "penalty": base_penalty.copy()})

            for step in steps[1:]:
                step_penalty = step["penalty"]
                desc = step.get("description", "")

                if self._append_yas_kucuklugu_cap_part(parts, desc, step_penalty):
                    continue

                if "Olası Kast" in desc or "Bilinçli Taksir" in desc:
                    intent_data = {
                        "type": "olasi_kast" if "Olası Kast" in desc else "bilinçli_taksir",
                        "ratio": step.get("ratio", "1/4"),
                    }
                    txt = self.generate_intent_sentence(intent_data, {"final_penalty": step_penalty})
                    if txt:
                        parts.append({"type": "intent", "text": txt, "description": desc, "penalty": step_penalty.copy()})
                    continue

                m = re.search(r"Nitelikli hal \(([^)]+)\)", desc)
                if m:
                    code = m.group(1)
                    qual = self._find_qualified(form_data, code)
                    if qual:
                        txt = self.generate_qualified_sentence(qual, {"final_penalty": step_penalty})
                        parts.append({"type": "qualified", "text": txt, "description": desc, "penalty": step_penalty.copy()})
                    continue

                if "Basit Yargılama Usulü" in desc:
                    txt = self.generate_provision_sentence(
                        {"key": "basit_yargilama_usulu", "ratio": step.get("ratio", "1/4")},
                        {"final_penalty": step_penalty},
                    )
                    if txt:
                        parts.append({"type": "provision", "text": txt, "description": desc, "penalty": step_penalty.copy()})
                    continue

                for prov in self.get_ordered_common_provisions(form_data.get("common_provisions", [])):
                    prov_data = ORTAK_HUKUMLER.get(prov.get("key"), {})
                    if not self._is_matching_common_provision_step(prov, prov_data, desc):
                        continue
                    if prov.get("key") == "takdiri_indirim":
                        if "Uygulanmasın" in str(prov.get("sub_option", "")):
                            txt = self.generate_takdiri_indirim_red_sentence({"final_penalty": step_penalty})
                            parts.append({"type": "takdiri_indirim_red", "text": txt, "description": "Takdiri İndirim Uygulanmaması", "penalty": step_penalty.copy()})
                        else:
                            txt = self.generate_takdiri_indirim_sentence({"final_penalty": step_penalty})
                            parts.append({"type": "takdiri_indirim", "text": txt, "description": "Takdiri İndirim", "penalty": step_penalty.copy()})
                    else:
                        txt = self.generate_provision_sentence(prov, {"final_penalty": step_penalty})
                        if txt:
                            parts.append({"type": "provision", "text": txt, "description": desc, "penalty": step_penalty.copy()})
                    break

            has_takdiri_red = any(p.get("type") == "takdiri_indirim_red" for p in parts)
            if not has_takdiri_red:
                for prov in form_data.get("common_provisions", []):
                    if prov.get("key") == "takdiri_indirim" and "Uygulanmasın" in str(prov.get("sub_option", "")):
                        txt = self.generate_takdiri_indirim_red_sentence({"final_penalty": penalty_result.get("final_penalty", {})})
                        parts.append({
                            "type": "takdiri_indirim_red",
                            "text": txt,
                            "description": "Takdiri İndirim Uygulanmaması",
                            "penalty": penalty_result.get("final_penalty", {}).copy() if isinstance(penalty_result.get("final_penalty", {}), dict) else {},
                        })
                        break

            self.append_shared_tail_parts(parts, form_data, penalty_result, include_auto_adli=True)
            return parts
        except Exception as e:
            print(f"Hata: {e}")
            return []




