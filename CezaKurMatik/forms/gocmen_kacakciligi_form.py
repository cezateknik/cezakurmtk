#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from data.suc_tanimlari import ORTAK_HUKUMLER
from forms.base_form import BaseCrimeForm


class GocmenKacakciligiForm(BaseCrimeForm):
    BASE_CONFIG = {
        "79/1-a": {
            "template_id": "gocmen_kacakciligi/base_crime/79_1_a/v1",
            "title": "Temel Suç - 79/1-a",
            "rules_ref": "gocmen_kacakciligi_base_79_1_a",
            "fallback": (
                "[Sanığın] <b>göçmen kaçakçılığı</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, "
                "suçun işlendiği yer ve zaman, suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak "
                "eylemine uyan TCK'nın 79/1-a maddesi uyarınca [TEŞDİT][CEZA_METNI]"
            ),
        },
        "79/1-b": {
            "template_id": "gocmen_kacakciligi/base_crime/79_1_b/v1",
            "title": "Temel Suç - 79/1-b",
            "rules_ref": "gocmen_kacakciligi_base_79_1_b",
            "fallback": (
                "[Sanığın] <b>göçmen kaçakçılığı</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, "
                "suçun işlendiği yer ve zaman, suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak "
                "eylemine uyan TCK'nın 79/1-b maddesi uyarınca [TEŞDİT][CEZA_METNI]"
            ),
        },
    }

    QUALIFIED_CONFIG = {
        "79/2-a": {
            "template_id": "gocmen_kacakciligi/qualified/79_2_a/v1",
            "title": "Nitelikli Hal - 79/2-a",
            "rules_ref": "gocmen_kacakciligi_qualified_79_2_a",
            "fallback": (
                "Suçun mağdurların hayatı bakımından bir tehlike oluşturduğu anlaşılmakla; "
                "cezasında TCK'nın 79/2-a maddesi uyarınca [ORAN] oranında artırım yapılarak [CEZA_METNI]"
            ),
        },
        "79/2-b": {
            "template_id": "gocmen_kacakciligi/qualified/79_2_b/v1",
            "title": "Nitelikli Hal - 79/2-b",
            "rules_ref": "gocmen_kacakciligi_qualified_79_2_b",
            "fallback": (
                "Suçun mağdurların onur kırıcı bir muameleye maruz bırakılarak işlendiği anlaşılmakla; "
                "cezasında TCK'nın 79/2-b maddesi uyarınca [ORAN] oranında artırım yapılarak [CEZA_METNI]"
            ),
        },
        "79/3-1.cümle": {
            "template_id": "gocmen_kacakciligi/qualified/79_3_1_cumle/v1",
            "title": "Nitelikli Hal - 79/3-1.cümle",
            "rules_ref": "gocmen_kacakciligi_qualified_79_3_1_cumle",
            "fallback": (
                "Suçun birden fazla kişi tarafından birlikte işlendiği anlaşılmakla; cezasında TCK'nın 79/3-1.cümle "
                "uyarınca [ORAN] oranında artırım yapılarak [CEZA_METNI]"
            ),
        },
        "79/3-2.cümle": {
            "template_id": "gocmen_kacakciligi/qualified/79_3_2_cumle/v1",
            "title": "Nitelikli Hal - 79/3-2.cümle",
            "rules_ref": "gocmen_kacakciligi_qualified_79_3_2_cumle",
            "fallback": (
                "Suçun bir örgütün faaliyeti çerçevesinde işlendiği anlaşılmakla; cezasında TCK'nın 79/3-2.cümle "
                "uyarınca [ORAN] oranında artırım yapılarak [CEZA_METNI]"
            ),
        },
    }

    def generate_base_sentence(self, form_data, penalty_result):
        article = str(form_data.get("article", "")).strip()
        config = self.BASE_CONFIG.get(article)
        if not config:
            return super().generate_base_sentence(form_data, penalty_result)

        roles = self.get_actor_roles(form_data)
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        return self.render_form_template(
            config["template_id"],
            {
                "[Sanığın]": roles["Sanığın"],
                "[sanığın]": roles["sanığın"],
                "[TEŞDİT]": self.get_tesdit_or_takdiren(form_data),
                "[CEZA_METNI]": f"<b>{penalty_text} ile cezalandırılmasına,</b>",
            },
            config["fallback"],
            group="Temel Suç",
            title=config["title"],
            rules_ref=config["rules_ref"],
        )

    def generate_qualified_sentence(self, qualified_data, penalty_result):
        code = str(qualified_data.get("code", "")).strip()
        config = self.QUALIFIED_CONFIG.get(code)
        if not config:
            return super().generate_qualified_sentence(qualified_data, penalty_result)

        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        return self.render_form_template(
            config["template_id"],
            {
                "[ORAN]": self.format_ratio_with_kat(qualified_data.get("ratio", "1/2")),
                "[CEZA_METNI]": f"<b>{penalty_text} ile cezalandırılmasına,</b>",
            },
            config["fallback"],
            group="Nitelikli Haller",
            title=config["title"],
            rules_ref=config["rules_ref"],
        )

    def get_ordered_qualified_adjustments(self, qualified_circumstances):
        merged = []
        q79_2 = []
        others = []
        for qual in qualified_circumstances or []:
            code = str(qual.get("code", "")).strip()
            if code.startswith("79/2-"):
                q79_2.append(qual)
            else:
                others.append(qual)

        if q79_2:
            ratio_candidates = []
            suffixes = []
            for qual in q79_2:
                ratio_txt = str(qual.get("ratio", "1/2")).strip() or "1/2"
                ratio_candidates.append((self.calculator.parse_ratio(ratio_txt), ratio_txt))
                _, _, suffix = str(qual.get("code", "")).partition("-")
                if suffix and suffix not in suffixes:
                    suffixes.append(suffix)
            merged_ratio = max(ratio_candidates, key=lambda t: t[0])[1] if ratio_candidates else "1/2"
            merged_code = "79/2-" + ".".join(suffixes) if suffixes else "79/2"
            merged.append(
                {
                    "type": "increase",
                    "ratio": merged_ratio,
                    "description": f"Nitelikli hal ({merged_code})",
                }
            )

        for qual in others:
            ratio_text = str(qual.get("ratio", "")).strip()
            if self.calculator.parse_ratio(ratio_text) <= 0:
                continue
            merged.append(
                {
                    "type": "increase",
                    "ratio": ratio_text,
                    "description": f"Nitelikli hal ({qual.get('code', '')})",
                }
            )
        return merged

    def generate_combined_qualified_sentence(self, qualified_circumstances, penalty_result):
        try:
            if not qualified_circumstances:
                return super().generate_combined_qualified_sentence(qualified_circumstances, penalty_result)

            texts = []
            codes = []
            max_ratio = "1/2"
            max_ratio_value = 0
            for qual in qualified_circumstances:
                code = str(qual.get("code", "")).strip()
                codes.append(code)
                ratio_text = str(qual.get("ratio", "1/2")).strip()
                ratio_value = self.calculator.parse_ratio(ratio_text)
                if ratio_value > max_ratio_value:
                    max_ratio_value = ratio_value
                    max_ratio = ratio_text
                for item in self.crime_data.get("nitelikli_haller", []):
                    if str(item.get("kod", "")).strip() == code:
                        texts.append(str(item.get("text", "")).strip())
                        break

            if len(texts) >= 3:
                combined_text = ", ".join(texts[:-1]) + " ve " + texts[-1]
            elif len(texts) == 2:
                combined_text = " ve ".join(texts)
            else:
                combined_text = texts[0] if texts else "nitelikli hallerle"

            madde_kodu = codes[0] if codes else "79/2"
            if len(codes) >= 2:
                first_root, first_sep, _ = codes[0].partition("-")
                if first_sep and all(code.startswith(first_root + "-") for code in codes):
                    suffixes = []
                    for code in codes:
                        _, _, suffix = code.partition("-")
                        if suffix and suffix not in suffixes:
                            suffixes.append(suffix)
                    if suffixes:
                        madde_kodu = f"{first_root}-" + ".".join(suffixes)
                else:
                    madde_kodu = " ve ".join(codes)

            penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
            return (
                "Suçun <b>{metin}</b> anlaşılmakla; cezasında TCK'nın {kod} uyarınca {oran} oranında "
                "artırım yapılarak <b>{ceza} ile cezalandırılmasına,</b>"
            ).format(
                metin=combined_text,
                kod=madde_kodu,
                oran=self.format_ratio_with_kat(max_ratio),
                ceza=penalty_text,
            )
        except Exception:
            return super().generate_combined_qualified_sentence(qualified_circumstances, penalty_result)

    def generate_sentence_parts(self, form_data, penalty_result):
        parts = []
        calculation_steps = penalty_result.get("calculation_steps", [])

        if calculation_steps:
            base_penalty = calculation_steps[0]["penalty"]
            base_sentence = self.generate_base_sentence(form_data, {"final_penalty": base_penalty})
            base_sentence = self._apply_joint_perpetration_delalet(base_sentence, form_data)
            if base_sentence:
                parts.append({
                    "type": "base_crime",
                    "text": base_sentence,
                    "description": "Temel Suç",
                    "penalty": base_penalty.copy()
                })

        for step in calculation_steps[1:]:
            step_penalty = step["penalty"]
            step_description = step["description"]

            if self._append_yas_kucuklugu_cap_part(parts, step_description, step_penalty):
                continue

            if "Nitelikli hal" in step_description:
                step_code = ""
                try:
                    if "(" in step_description and ")" in step_description:
                        step_code = step_description.split("(", 1)[1].split(")", 1)[0].strip()
                except Exception:
                    step_code = ""

                if step_code.startswith("79/2-") and "." in step_code:
                    scoped_quals = [
                        q for q in form_data.get("qualified_circumstances", [])
                        if str(q.get("code", "")).startswith("79/2-")
                    ]
                elif step_code:
                    scoped_quals = [
                        q for q in form_data.get("qualified_circumstances", [])
                        if str(q.get("code", "")) == step_code
                    ]
                else:
                    scoped_quals = list(form_data.get("qualified_circumstances", []))

                qualified_sentence = self.generate_combined_qualified_sentence(
                    scoped_quals,
                    {"final_penalty": step_penalty},
                )
                if qualified_sentence:
                    parts.append({
                        "type": "qualified",
                        "text": qualified_sentence,
                        "description": step_description,
                        "penalty": step_penalty.copy()
                    })
                continue

            if "Basit Yargılama Usulü" in step_description:
                sentence = self.generate_provision_sentence(
                    {"key": "basit_yargilama_usulu", "ratio": step.get("ratio", "1/4")},
                    {"final_penalty": step_penalty}
                )
                if sentence:
                    parts.append({
                        "type": "provision",
                        "text": sentence,
                        "description": step_description,
                        "penalty": step_penalty.copy()
                    })
                continue

            if "Olası Kast" in step_description or "Bilinçli Taksir" in step_description:
                intent_data = {
                    "type": "olasi_kast" if "Olası Kast" in step_description else "bilinçli_taksir",
                    "ratio": step.get("ratio", "1/4")
                }
                sentence = self.generate_intent_sentence(intent_data, {"final_penalty": step_penalty})
                if sentence:
                    parts.append({
                        "type": "intent",
                        "text": sentence,
                        "description": step_description,
                        "penalty": step_penalty.copy()
                    })
                continue

            handled = False
            for prov in self.get_ordered_common_provisions(form_data.get("common_provisions", [])):
                if prov.get("key") == "takdiri_indirim":
                    if "Takdiri İndirim" in step_description:
                        sentence = self.generate_takdiri_indirim_sentence({"final_penalty": step_penalty})
                        if sentence:
                            parts.append({
                                "type": "takdiri_indirim",
                                "text": sentence,
                                "description": "Takdiri İndirim",
                                "penalty": step_penalty.copy()
                            })
                        handled = True
                        break
                elif prov.get("key") and prov.get("key") in str(step_description):
                    sentence = self.generate_provision_sentence(prov, {"final_penalty": step_penalty})
                    if sentence:
                        parts.append({
                            "type": "provision",
                            "text": sentence,
                            "description": step_description,
                            "penalty": step_penalty.copy()
                        })
                    handled = True
                    break

            if not handled:
                for prov in form_data.get("common_provisions", []):
                    label = ORTAK_HUKUMLER.get(prov.get("key"), {}).get("label", "")
                    if label and label in step_description:
                        sentence = self.generate_provision_sentence(prov, {"final_penalty": step_penalty})
                        if sentence:
                            parts.append({
                                "type": "provision",
                                "text": sentence,
                                "description": step_description,
                                "penalty": step_penalty.copy()
                            })
                        handled = True
                        break

        has_takdiri_red = any(p.get("type") == "takdiri_indirim_red" for p in parts)
        if not has_takdiri_red:
            for prov in form_data.get("common_provisions", []):
                if prov.get("key") == "takdiri_indirim" and "Uygulanmasın" in str(prov.get("sub_option", "")):
                    final_penalty = penalty_result.get("final_penalty", {}) or {}
                    sentence = self.generate_takdiri_indirim_red_sentence({"final_penalty": final_penalty})
                    if sentence:
                        parts.append({
                            "type": "takdiri_indirim_red",
                            "text": sentence,
                            "description": "Takdiri İndirim Uygulanmaması",
                            "penalty": final_penalty.copy() if isinstance(final_penalty, dict) else {},
                        })
                    break

        self.append_shared_tail_parts(parts, form_data, penalty_result, include_auto_adli=True)
        return parts
