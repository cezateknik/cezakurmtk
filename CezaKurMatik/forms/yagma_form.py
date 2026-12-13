#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import re
from qt_compat import QCheckBox, QGroupBox, QLabel, QVBoxLayout
from data.suc_tanimlari import ORTAK_HUKUMLER
from forms.base_form import BaseCrimeForm


class YagmaForm(BaseCrimeForm):
    def __init__(self, crime_data, calculator, parent=None):
        self.yagma_148_method = {}
        self.yagma_149_bentler = {}
        self.yagma_149_notice = None
        super().__init__(crime_data, calculator, parent)
        self._normalize_148_1_template_persist()
        self._normalize_148_2_template_persist()
        self._normalize_149_1_template_persist()
        # Form ilk açılışında seçili fıkranın alt seçeneklerini hemen göster
        self.update_special_conditions()
        try:
            self.special_conditions_widget.setVisible(self.special_conditions_layout.count() > 0)
        except Exception:
            pass

    def _normalize_148_1_template_text(self, text):
        return (
            "[SANIGIN_U] [SUC_IFADESI] suçunu işlediği sabit olmakla; "
            "suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, [SANIGIN_L] amaç ve saiki göz önüne alınarak "
            "eylemine uyan TCK'nın [KANUN] maddesi uyarınca [TESDIT][CEZA_METNI]"
        )

    def _normalize_148_1_template_persist(self):
        self._persist_template_normalization("yagma/base_crime/148_1/v1", self._normalize_148_1_template_text)

    def _normalize_148_2_template_text(self, text):
        return (
            "[SANIGIN_U] <b>yağma</b> suçunu işlediği sabit olmakla; "
            "suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, [SANIGIN_L] amaç ve saiki göz önüne alınarak "
            "eylemine uyan TCK'nın 148/2 maddesi delaletiyle TCK'nın 148/1 maddesi uyarınca [TESDIT][CEZA_METNI]"
        )

    def _normalize_148_2_template_persist(self):
        self._persist_template_normalization("yagma/base_crime/148_2/v1", self._normalize_148_2_template_text)

    def _normalize_149_1_template_text(self, text):
        return (
            "[SANIGIN_U] [SUC_IFADESI] suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, "
            "[BIRDEN_FAZLA_NITELIKLI][SANIGIN_L] amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın [KOD] maddesi uyarınca [TESDIT][CEZA_METNI]"
        )

    def _normalize_149_1_template_persist(self):
        self._persist_template_normalization("yagma/base_crime/149_1/v1", self._normalize_149_1_template_text)

    def update_special_conditions(self):
        while self.special_conditions_layout.count():
            child = self.special_conditions_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        self.yagma_148_method = {}
        self.yagma_149_bentler = {}
        self.yagma_149_notice = None

        article = self.article_combo.currentData()
        if article == "148/1":
            grp = QGroupBox("İşleniş Şekli")
            lay = QVBoxLayout(grp)
            for key, text in [
                ("h145", "148/3 (mağduru kendini bilmeyecek/savunamayacak hale getirme)"),
            ]:
                cb = QCheckBox(text)
                cb.stateChanged.connect(self._emit_form_changed)
                lay.addWidget(cb)
                self.yagma_148_method[key] = cb
            self.special_conditions_layout.addWidget(grp)
        elif article == "149/1":
            grp = QGroupBox("149/1 Bentleri")
            lay = QVBoxLayout(grp)
            bentler = [
                ("a", "silahla"),
                ("b", "kişinin kendisini tanınmayacak bir hale koyması suretiyle"),
                ("c", "birden fazla kişi tarafından birlikte"),
                ("d", "yol kesmek suretiyle ya da konutta, işyerinde veya bunların eklentilerinde"),
                ("e", "beden veya ruh bakımından kendisini savunamayacak durumda bulunan kişiye karşı"),
                ("f", "var olan veya var sayılan suç örgütlerinin oluşturdukları korkutucu güçten yararlanılarak"),
                ("g", "suç örgütüne yarar sağlamak maksadıyla"),
                ("h", "gece vaktinde"),
            ]
            for key, text in bentler:
                cb = QCheckBox(f"{text} (149/1-{key})")
                cb.stateChanged.connect(self._emit_form_changed)
                lay.addWidget(cb)
                self.yagma_149_bentler[key] = cb
            self.yagma_149_notice = QLabel("⚠️ Değişiklik bendi: 18/6/2014-6545 s. Kanun 64 md.")
            self.yagma_149_notice.setStyleSheet("color: #856404; font-size: 10px;")
            self.yagma_149_notice.setWordWrap(True)
            lay.addWidget(self.yagma_149_notice)
            self.special_conditions_layout.addWidget(grp)

    def get_form_data(self):
        data = super().get_form_data()
        data["yagma_148_methods"] = [k for k, cb in self.yagma_148_method.items() if cb.isChecked()]
        data["yagma_149_bentler"] = [k for k, cb in self.yagma_149_bentler.items() if cb.isChecked()]
        return data

    def calculate_penalty(self):
        try:
            form_data = self.get_form_data()
            base_penalty = form_data["penalty"]
            takdiri_selected = any(
                str(prov.get("key")) == "takdiri_indirim"
                for prov in form_data.get("common_provisions", [])
            )
            adjustments = []

            for intent in form_data.get("intent_provisions", []):
                adjustments.append({
                    "type": "decrease" if intent.get("adjustment_type") == "indirim" else "increase",
                    "ratio": intent.get("ratio", "0"),
                    "description": "Olası Kast" if intent.get("type") == "olasi_kast" else "Bilinçli Taksir",
                })

            adjustments.extend(self.get_ordered_qualified_adjustments(form_data.get("qualified_circumstances", [])))

            for prov in self.get_ordered_common_provisions(form_data.get("common_provisions", [])):
                if prov.get("key") == "basit_yargilama_usulu":
                    adjustments.append({
                        "type": "decrease",
                        "ratio": prov.get("ratio", "1/4"),
                        "description": "Basit Yargılama Usulü (CMK 251/3)",
                    })
                    continue

                prov_data = ORTAK_HUKUMLER.get(prov.get("key"), {})
                if not prov_data:
                    continue

                if prov.get("key") == "takdiri_indirim":
                    if "Uygulanmasın" in str(prov.get("sub_option", "")):
                        continue
                    adjustments.append({
                        "type": "decrease",
                        "ratio": prov.get("ratio", self.get_ratio_default("common:takdiri_indirim", "1/6")),
                        "description": "Takdiri İndirim (TCK 62/1)",
                    })
                else:
                    adjustments.append(self.resolve_common_provision_adjustment(prov, prov_data))
                    if prov.get("key") == "yas_kucuklugu":
                        cap_adjustment = self._get_yas_kucuklugu_cap_adjustment(prov)
                        if cap_adjustment:
                            adjustments.append(cap_adjustment)

            return self.calculator.calculate_penalty_with_steps(
                base_penalty,
                adjustments,
                include_auto_cap=takdiri_selected
            )
        except Exception as e:
            print(f"Hata: {e}")
            return {"final_penalty": {"years": 0, "months": 0, "days": 0, "fine": 0}, "calculation_steps": []}

    def _roles(self):
        roles = self.get_actor_roles()
        return {
            "Sanığın": roles["Sanığın"],
            "sanığın": roles["sanığın"],
        }

    def _render_dynamic_template(self, template_id, variables, fallback, required_tokens):
        """Eski/statik şablon kilitlenmesini önlemek için güvenli render."""
        text = self.template_registry.render(template_id, variables, fallback=fallback)
        current_tpl = self.template_registry.get_text(template_id, fallback=fallback)
        if any(tok not in current_tpl for tok in required_tokens):
            text = fallback
            for key, value in variables.items():
                text = text.replace(key, str(value))
        return text

    def _join_with_and(self, texts):
        values = [t for t in texts if t]
        if len(values) >= 3:
            return ", ".join(values[:-1]) + " ve " + values[-1]
        if len(values) == 2:
            return " ve ".join(values)
        if len(values) == 1:
            return values[0]
        return ""

    def _format_148_methods(self, selected_methods):
        keys = [k for k in (selected_methods or []) if k]
        if not keys:
            return ""
        if keys == ["cebir"]:
            return "<b>cebir suretiyle yağma</b>"
        if keys == ["tehdit"]:
            return "<b>tehdit suretiyle yağma</b>"
        if keys == ["h145"]:
            return "<b>mağduru kendisini bilmeyecek ve savunamayacak hale getirerek yağma</b>"
        if set(keys) == {"cebir", "tehdit"} and len(keys) == 2:
            return "<b>cebir ve tehdit suretiyle yağma</b>"
        if set(keys) == {"cebir", "tehdit", "h145"} and len(keys) == 3:
            return (
                "<b>cebir ve tehdit suretiyle ve mağduru kendisini bilmeyecek "
                "ve savunamayacak hale getirerek yağma</b>"
            )

        method_map = {
            "cebir": "cebir suretiyle",
            "tehdit": "tehdit suretiyle",
            "h145": "mağduru kendisini bilmeyecek ve savunamayacak hale getirerek",
        }
        method_text = self._join_with_and([method_map[k] for k in keys if k in method_map])
        return f"<b>{method_text} yağma</b>" if method_text else ""

    def _format_149_bent_phrase(self, selected_bentler):
        phrase_map = {
            "a": "silahla",
            "b": "kişinin kendisini tanınmayacak bir hale koyması suretiyle",
            "c": "birden fazla kişiyle birlikte",
            "d": "yol kesmek suretiyle ya da konutta, işyerinde veya bunların eklentilerinde",
            "e": "beden veya ruh bakımından kendisini savunamayacak durumda bulunan kişiye karşı",
            "f": "var olan veya var sayılan suç örgütlerinin oluşturdukları korkutucu güçten yararlanılarak",
            "g": "suç örgütüne yarar sağlamak maksadıyla",
            "h": "gece vaktinde",
        }
        parts = [phrase_map[k] for k in (selected_bentler or []) if k in phrase_map]
        phrase = " ".join(parts)
        return f"<b>{phrase} yağma</b>" if phrase else "<b>nitelikli yağma</b>"

    def generate_base_sentence(self, form_data, penalty_result):
        article = form_data.get("article", "148/1")
        roles = self._roles()
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        tesdit = self.get_tesdit_or_takdiren(form_data)
        ceza_metni = f"<b>{penalty_text} ile cezalandırılmasına,</b>"

        if article == "148/2":
            return self._render_dynamic_template(
                "yagma/base_crime/148_2/v1",
                {
                    "[SANIGIN_U]": roles["Sanığın"],
                    "[SANIGIN_L]": roles["sanığın"],
                    "[TESDIT]": tesdit,
                    "[CEZA_METNI]": ceza_metni,
                },
                (
                    "[SANIGIN_U] <b>yağma</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, "
                    "suçun konusu ve önemi, [SANIGIN_L] amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 148/2 maddesi delaletiyle TCK'nın 148/1 maddesi uyarınca [TESDIT][CEZA_METNI]"
                ),
                ["[SANIGIN_U]", "[SANIGIN_L]", "[TESDIT]", "[CEZA_METNI]"],
            )

        if article == "149/1":
            bent_map = {
                "a": "silahla",
                "b": "kişinin kendisini tanınmayacak bir hale koyması suretiyle",
                "c": "birden fazla kişi tarafından birlikte",
                "d": "yol kesmek suretiyle ya da konutta, işyerinde veya bunların eklentilerinde",
                "e": "beden veya ruh bakımından kendisini savunamayacak durumda bulunan kişiye karşı",
                "f": "var olan veya var sayılan suç örgütlerinin oluşturdukları korkutucu güçten yararlanılarak",
                "g": "suç örgütüne yarar sağlamak maksadıyla",
                "h": "gece vaktinde",
            }
            selected_bentler = [k for k in form_data.get("yagma_149_bentler", []) if k in bent_map]
            picks = [bent_map[k] for k in selected_bentler]
            bent_text = " ".join(picks)
            kod_text = "149/1-" + ".".join(selected_bentler) if selected_bentler else "149/1"
            birden_fazla_nitelikli = "kanunda öngörülen nitelikli hallerden birden fazlasının birlikte bulunması, " if len(selected_bentler) > 1 else ""
            if selected_bentler:
                suc_ifadesi = self._format_149_bent_phrase(selected_bentler)
            else:
                suc_ifadesi = "<b>nitelikli yağma</b>"
            return self._render_dynamic_template(
                "yagma/base_crime/149_1/v1",
                {
                    "[SANIGIN_U]": roles["Sanığın"],
                    "[BENTLER]": bent_text,
                    "[SUC_IFADESI]": suc_ifadesi,
                    "[SANIGIN_L]": roles["sanığın"],
                    "[BIRDEN_FAZLA_NITELIKLI]": birden_fazla_nitelikli,
                    "[KOD]": kod_text,
                    "[TESDIT]": tesdit,
                    "[CEZA_METNI]": ceza_metni,
                },
                "[SANIGIN_U] [SUC_IFADESI] suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, [BIRDEN_FAZLA_NITELIKLI][SANIGIN_L] amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın [KOD] maddesi uyarınca [TESDIT][CEZA_METNI]",
                ["[SANIGIN_U]", "[SUC_IFADESI]", "[SANIGIN_L]", "[BIRDEN_FAZLA_NITELIKLI]", "[KOD]", "[TESDIT]", "[CEZA_METNI]"],
            )

        selected_methods = form_data.get("yagma_148_methods", [])
        method = self._format_148_methods(selected_methods)
        kanun_maddesi = "148/3 ve 148/1" if selected_methods == ["h145"] else "148/1"

        return self._render_dynamic_template(
            "yagma/base_crime/148_1/v1",
            {
                "[SANIGIN_U]": roles["Sanığın"],
                "[SUC_IFADESI]": method or "<b>yağma</b>",
                "[KANUN]": kanun_maddesi,
                "[SANIGIN_L]": roles["sanığın"],
                "[TESDIT]": tesdit,
                "[CEZA_METNI]": ceza_metni,
            },
            "[SANIGIN_U] [SUC_IFADESI] suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, [SANIGIN_L] amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın [KANUN] maddesi uyarınca [TESDIT][CEZA_METNI]",
            ["[SANIGIN_U]", "[SUC_IFADESI]", "[KANUN]", "[SANIGIN_L]", "[TESDIT]", "[CEZA_METNI]"],
        )

    def generate_qualified_sentence(self, qualified_data, penalty_result):
        code = qualified_data.get("code", "")
        ratio = self.format_ratio_with_kat(qualified_data.get("ratio", "1/3"))
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        ceza_metni = f"<b>{penalty_text} ile cezalandırılmasına,</b>"

        if code == "150/2":
            return self._render_dynamic_template(
                "yagma/qualified/150_2/v1",
                {"[ORAN]": ratio, "[CEZA_METNI]": ceza_metni},
                (
                    "Yağma suçunun konusunu oluşturan malın değerinin azlığı gözetilerek; cezasında TCK'nın 150/2 maddesi uyarınca "
                    "[ORAN] oranında indirim yapılarak [CEZA_METNI]"
                ),
                ["[ORAN]", "[CEZA_METNI]"],
            )
        return self.render_form_template(
            template_id="yagma/qualified/fallback/v1",
            variables={
                "{kod}": code,
                "{ceza_metni}": ceza_metni,
            },
            fallback="Nitelikli hal ({kod}) uygulanarak {ceza_metni}",
            group="Nitelikli Haller",
            title="Fallback",
            rules_ref="yagma_qualified_fallback",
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
                base_sentence = self.generate_base_sentence(form_data, {"final_penalty": base_penalty})
                base_sentence = self._apply_joint_perpetration_delalet(base_sentence, form_data)
                if base_sentence:
                    parts.append({
                        "type": "base_crime",
                        "text": base_sentence,
                        "description": "Temel Suç",
                        "penalty": base_penalty.copy(),
                    })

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
                            parts.append({
                                "type": "takdiri_indirim_red",
                                "text": txt,
                                "description": "Takdiri İndirim Uygulanmaması",
                                "penalty": step_penalty.copy(),
                            })
                        else:
                            txt = self.generate_takdiri_indirim_sentence({"final_penalty": step_penalty})
                            parts.append({
                                "type": "takdiri_indirim",
                                "text": txt,
                                "description": "Takdiri İndirim",
                                "penalty": step_penalty.copy(),
                            })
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






