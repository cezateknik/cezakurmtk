#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from qt_compat import QCheckBox, QGroupBox, QHBoxLayout, QLabel, QLineEdit, QVBoxLayout, QWidget
from data.suc_tanimlari import ORTAK_HUKUMLER
from forms.base_form import BaseCrimeForm


class HakaretForm(BaseCrimeForm):
    def __init__(self, crime_data, calculator, parent=None):
        self.giyap_ihtilat_cb = None
        self.fikra_125_3_options = {}
        super().__init__(crime_data, calculator, parent)
        self._normalize_125_templates_persist()

    def _normalize_125_template_text(self, template_id, text):
        s = str(text or "")
        if template_id == "hakaret/base_crime/125_1/v1":
            s = s.replace("{Sanigin} {fiil} hakaret suçunu işlediği sabit olmakla;", "{Sanigin} hakaret suçunu işlediği sabit olmakla;")
            s = s.replace("somut fiil/olgu isnadı veya sövme suretiyle hakaret suçunu işlediği sabit olmakla;", "hakaret suçunu işlediği sabit olmakla;")
        elif template_id == "hakaret/base_crime/125_2/v1":
            s = s.replace(
                "mağduru muhatap alan sesli, yazılı veya görüntülü ileti ile hakaret suçunu",
                "<b>mağduru muhatap alan sesli, yazılı veya görüntülü ileti ile hakaret</b> suçunu",
            )
            s = s.replace(
                "<b><b>mağduru muhatap alan sesli, yazılı veya görüntülü ileti ile hakaret</b></b> suçunu",
                "<b>mağduru muhatap alan sesli, yazılı veya görüntülü ileti ile hakaret</b> suçunu",
            )
            s = s.replace(
                "TCK'nın 125/2 maddesi delaletiyle 125/1 maddesi",
                "TCK'nın 125/2 maddesi delaletiyle TCK'nın 125/1 maddesi",
            )
        elif template_id == "hakaret/base_crime/125_3/v1":
            old_bent = "dini, siyasi, sosyal, felsefi inanç, düşünce ve kanaatlerini açıklamasından/değiştirmesinden/yaymasından dolayı"
            new_bent = "dini, siyasi, sosyal, felsefi inanç, düşünce ve kanaatlerini açıklamasından, değiştirmesinden, yaymaya çalışmasından, mensup olduğu dinin emir ve yasaklarına uygun davranmasından dolayı"
            s = s.replace(old_bent, new_bent)
            s = s.replace(
                "{Sanigin} hakaret suçunu {bent} işlediği sabit olmakla;",
                "{Sanigin} <b>{bent} hakaret</b> suçunu işlediği sabit olmakla;",
            )
            s = s.replace(
                "cezanın alt sınırının bir yıldan az olamayacağı gözetilerek eylemine uyan",
                "suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, "
                "{sanigin} amaç ve saiki göz önüne alınarak eylemine uyan",
            )
            s = s.replace(
                "TCK'nın 125/3 maddesi uyarınca",
                "TCK'nın {madde_kodu} maddesi uyarınca",
            )
        elif template_id == "hakaret/qualified/129_3/v1":
            s = s.replace("hakaret suçunu karşılıklı olarak işlediği değerlendirilerek;", "hakaret suçunu karşılıklı olarak işlediği anlaşılmakla;")
        return s

    def _normalize_125_templates_persist(self):
        self._persist_template_normalization(
            [
                "hakaret/base_crime/125_1/v1",
                "hakaret/base_crime/125_2/v1",
                "hakaret/base_crime/125_3/v1",
                "hakaret/qualified/129_3/v1",
            ],
            self._normalize_125_template_text,
        )

    def supports_apc_choice(self):
        return bool(self.article_combo.currentData() in {"125/1", "125/2", "125/3"})

    def update_special_conditions(self):
        while self.special_conditions_layout.count():
            child = self.special_conditions_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        self.giyap_ihtilat_cb = None
        self.fikra_125_3_options = {}

        article = self.article_combo.currentData()
        if article == "125/1":
            self.giyap_ihtilat_cb = QCheckBox("Mağdurun gıyabında (en az üç kişiyle ihtilat)")
            self.giyap_ihtilat_cb.stateChanged.connect(self._emit_form_changed)
            self.special_conditions_layout.addWidget(self.giyap_ihtilat_cb)
        elif article == "125/2":
            info = QLabel("Sesli, yazılı veya görüntülü bir iletiyle işlenme hali.")
            info.setStyleSheet("color:#64748b; font-size:11px;")
            self.special_conditions_layout.addWidget(info)
        elif article == "125/3":
            group = QGroupBox("125/3 Bentleri")
            layout = QVBoxLayout(group)
            mapping = [
                ("a", "Kamu görevlisine karşı görevinden dolayı"),
                ("b", "İnanç/düşünce/kanaat açıklamasından dolayı"),
                ("c", "Kutsal sayılan değerlerden bahisle"),
            ]
            for key, text in mapping:
                cb = QCheckBox(text)
                cb.stateChanged.connect(self._emit_form_changed)
                layout.addWidget(cb)
                self.fikra_125_3_options[key] = cb
            self.special_conditions_layout.addWidget(group)

    def create_qualified_circumstances(self, parent_layout):
        qualified_group = QGroupBox("Nitelikli Haller (TCK 125/4, 129)")
        qualified_layout = QVBoxLayout(qualified_group)
        qualified_layout.setSpacing(8)

        for nitelik in self.crime_data.get("nitelikli_haller", []):
            row_widget = QWidget()
            row_layout = QVBoxLayout(row_widget)
            row_layout.setContentsMargins(0, 0, 0, 0)
            row_layout.setSpacing(4)

            cb = QCheckBox(nitelik["label"])
            cb.stateChanged.connect(self.on_penalty_adjustment_changed)
            ratio_edit = QLineEdit(nitelik.get("varsayilan_oran", "1/6"))
            ratio_edit.setMaximumWidth(60)
            ratio_edit.textChanged.connect(self.on_penalty_adjustment_changed)
            tip_text = str(nitelik.get("tip", "artırım")).strip() or "artırım"
            row = QHBoxLayout()
            row.addWidget(cb)
            row.addStretch()
            row.addWidget(QLabel("Oran:"))
            row.addWidget(ratio_edit)
            row.addWidget(QLabel(f"({tip_text})"))
            row_layout.addLayout(row)
            self.qualified_checkboxes[nitelik["kod"]] = cb
            self.qualified_ratios[nitelik["kod"]] = ratio_edit
            self.qualified_meta[nitelik["kod"]] = nitelik
            self.qualified_row_widgets[nitelik["kod"]] = row_widget
            qualified_layout.addWidget(row_widget)

        parent_layout.addWidget(qualified_group)
        self.update_qualified_visibility()

    def get_form_data(self):
        data = super().get_form_data()
        data["giyap_ihtilat"] = bool(self.giyap_ihtilat_cb and self.giyap_ihtilat_cb.isChecked())
        data["fikra_125_3_bentler"] = [k for k, cb in self.fikra_125_3_options.items() if cb.isChecked()]
        return data

    def _apply_adjustment_step(self, current_penalty, adjustment):
        ratio_value = self.calculator.parse_ratio(str(adjustment.get("ratio", "0")))
        is_reduction = adjustment.get("type") == "decrease"
        next_penalty = self.calculator.calculate_penalty(
            int(current_penalty.get("years", 0)),
            int(current_penalty.get("months", 0)),
            int(current_penalty.get("days", 0)),
            int(current_penalty.get("fine", 0)),
            ratio_value,
            is_reduction,
        )
        return next_penalty, ratio_value

    def calculate_penalty(self):
        try:
            form_data = self.get_form_data()
            base_penalty = form_data["penalty"]
            adjustments = []

            takdiri_selected = any(
                str(prov.get("key")) == "takdiri_indirim"
                and "Uygulanmasın" not in str(prov.get("sub_option", ""))
                for prov in form_data.get("common_provisions", [])
            )

            for intent in form_data.get("intent_provisions", []):
                adjustments.append({
                    "type": "decrease" if intent.get("adjustment_type") == "indirim" else "increase",
                    "ratio": intent.get("ratio", "0"),
                    "description": "Olası Kast" if intent.get("type") == "olasi_kast" else "Bilinçli Taksir",
                })

            qual_codes = {str(q.get("code", "")): q for q in form_data.get("qualified_circumstances", [])}

            if "125/4" in qual_codes:
                adjustments.append({
                    "type": "increase",
                    "ratio": qual_codes["125/4"].get("ratio", "1/6"),
                    "description": "Nitelikli hal (125/4)",
                })

            if "129/1" in qual_codes:
                adjustments.append({
                    "type": "decrease",
                    "ratio": qual_codes["129/1"].get("ratio", "1/3"),
                    "description": "Nitelikli hal (129/1)",
                })

            if "129/3" in qual_codes:
                adjustments.append({
                    "type": "decrease",
                    "ratio": qual_codes["129/3"].get("ratio", "1/3"),
                    "description": "Nitelikli hal (129/3)",
                })

            for prov in self.get_ordered_common_provisions(form_data.get("common_provisions", [])):
                if prov.get("key") == "basit_yargilama_usulu":
                    adjustments.append({
                        "type": "decrease",
                        "ratio": prov.get("ratio", "1/4"),
                        "description": "Basit Yargılama Usulü (CMK 251/3)",
                    })
                elif prov.get("key") == "takdiri_indirim":
                    if "Uygulanmasın" in str(prov.get("sub_option", "")):
                        continue
                    adjustments.append({
                        "type": "decrease",
                        "ratio": prov.get("ratio", self.get_ratio_default("common:takdiri_indirim", "1/6")),
                        "description": "Takdiri İndirim (TCK 62/1)",
                    })
                else:
                    prov_data = ORTAK_HUKUMLER.get(prov.get("key"), {})
                    if not prov_data:
                        continue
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
            return {
                "final_penalty": {"years": 0, "months": 0, "days": 0, "fine": 0},
                "calculation_steps": [],
            }

    def _role_tokens(self):
        is_child = self.is_child_crime()
        return {
            "Sanigin": "Sanığın" if not is_child else "Adli süreçteki çocuğun",
            "sanigin": "sanığın" if not is_child else "adli süreçteki çocuğun",
        }

    def _format_ceza(self, penalty_result):
        return f"<b>{self.calculator.format_penalty_text(penalty_result['final_penalty'])} ile cezalandırılmasına,</b>"

    def _fikra_125_3_text(self, bentler):
        mapping = {
            "a": "kamu görevlisine karşı görevinden dolayı",
            "b": "dini, siyasi, sosyal, felsefi inanç, düşünce ve kanaatlerini açıklamasından, değiştirmesinden, yaymaya çalışmasından, mensup olduğu dinin emir ve yasaklarına uygun davranmasından dolayı",
            "c": "kişinin mensup bulunduğu dine göre kutsal sayılan değerlerden bahisle",
        }
        picked = [mapping[k] for k in bentler if k in mapping]
        if len(picked) >= 3:
            return ", ".join(picked[:-1]) + " ve " + picked[-1]
        if len(picked) == 2:
            return " ve ".join(picked)
        if len(picked) == 1:
            return picked[0]
        return "nitelikli"

    def _fikra_125_3_code(self, bentler):
        selected = [code for code in ("a", "b", "c") if code in set(bentler or [])]
        return "125/3-" + ".".join(selected) if selected else "125/3"

    def generate_base_sentence(self, form_data, penalty_result):
        article = form_data.get("article", "125/1")
        roles = self._role_tokens()
        ceza_metni = self._format_ceza(penalty_result)
        tesdit = self.get_tesdit_or_takdiren(form_data)

        if article == "125/2":
            return self.render_form_template(
                template_id="hakaret/base_crime/125_2/v1",
                variables={
                    "{Sanigin}": roles["Sanigin"],
                    "{sanigin}": roles["sanigin"],
                    "{teşdit_varsa}": tesdit,
                    "{ceza_metni}": ceza_metni,
                },
                fallback=(
                    "{Sanigin} <b>mağduru muhatap alan sesli, yazılı veya görüntülü ileti ile hakaret</b> suçunu işlediği sabit olmakla; "
                    "suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, {sanigin} amaç ve saiki göz önüne alınarak "
                    "eylemine uyan TCK'nın 125/2 maddesi delaletiyle TCK'nın 125/1 maddesi uyarınca {teşdit_varsa}{ceza_metni}"
                ),
                group="Temel Suç",
                title="125/2",
                rules_ref="hakaret_125_2_base",
            )
        if article == "125/3":
            selected_bentler = form_data.get("fikra_125_3_bentler", [])
            bent = self._fikra_125_3_text(selected_bentler)
            madde_kodu = self._fikra_125_3_code(selected_bentler)
            return self.render_form_template(
                template_id="hakaret/base_crime/125_3/v1",
                variables={
                    "{Sanigin}": roles["Sanigin"],
                    "{sanigin}": roles["sanigin"],
                    "{bent}": bent,
                    "{madde_kodu}": madde_kodu,
                    "{teşdit_varsa}": tesdit,
                    "{ceza_metni}": ceza_metni,
                },
                fallback=(
                    "{Sanigin} <b>{bent} hakaret</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, "
                    "suçun işlendiği yer ve zaman, suçun konusu ve önemi, {sanigin} amaç ve saiki göz önüne alınarak "
                    "eylemine uyan TCK'nın {madde_kodu} maddesi uyarınca {teşdit_varsa}{ceza_metni}"
                ),
                group="Temel Suç",
                title="125/3",
                rules_ref="hakaret_125_3_base",
            )

        return self.render_form_template(
            template_id="hakaret/base_crime/125_1/v1",
            variables={
                "{Sanigin}": roles["Sanigin"],
                "{sanigin}": roles["sanigin"],
                "{teşdit_varsa}": tesdit,
                "{ceza_metni}": ceza_metni,
            },
            fallback=(
                "{Sanigin} hakaret suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, "
                "{sanigin} amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 125/1 maddesi uyarınca {teşdit_varsa}{ceza_metni}"
            ),
            group="Temel Suç",
            title="125/1",
            rules_ref="hakaret_125_1_base",
        )

    def generate_125_4_sentence(self, penalty_result):
        roles = self._role_tokens()
        ceza_metni = self._format_ceza(penalty_result)
        return self.render_form_template(
            template_id="hakaret/qualified/125_4/v1",
            variables={
                "{Sanigin}": roles["Sanigin"],
                "{ceza_metni}": ceza_metni,
            },
            fallback=(
                "{Sanigin} hakaret suçunu alenen işlediği anlaşılmakla; cezasında TCK'nın 125/4 maddesi uyarınca "
                "takdiren 1/6 oranında artırım yapılarak {ceza_metni}"
            ),
            group="Nitelikli Haller",
            title="125/4",
            rules_ref="hakaret_125_4_qualified",
        )

    def generate_129_1_sentence(self, penalty_result):
        roles = self._role_tokens()
        ceza_metni = self._format_ceza(penalty_result)
        return self.render_form_template(
            template_id="hakaret/qualified/129_1/v1",
            variables={
                "{Sanigin}": roles["Sanigin"],
                "{ceza_metni}": ceza_metni,
            },
            fallback=(
                "{Sanigin} hakaret suçunu haksız bir fiile tepki olarak işlediği anlaşılmakla; "
                "cezasında TCK'nın 129/1 maddesi uyarınca takdiren 1/3 oranında indirim yapılarak {ceza_metni}"
            ),
            group="Nitelikli Haller",
            title="129/1",
            rules_ref="hakaret_129_1_qualified",
        )

    def generate_129_3_sentence(self, penalty_result):
        roles = self._role_tokens()
        ceza_metni = self._format_ceza(penalty_result)
        return self.render_form_template(
            template_id="hakaret/qualified/129_3/v1",
            variables={
                "{Sanigin}": roles["Sanigin"],
                "{ceza_metni}": ceza_metni,
            },
            fallback=(
                "{Sanigin} hakaret suçunu karşılıklı olarak işlediği anlaşılmakla; "
                "cezasında TCK'nın 129/3 maddesi uyarınca takdiren 1/3 oranında indirim yapılarak {ceza_metni}"
            ),
            group="Nitelikli Haller",
            title="129/3",
            rules_ref="hakaret_129_3_qualified",
        )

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
                elif desc == "Nitelikli hal (125/4)":
                    parts.append({
                        "type": "qualified",
                        "text": self.generate_125_4_sentence({"final_penalty": step_penalty}),
                        "description": desc,
                        "penalty": step_penalty.copy(),
                    })
                elif desc == "Nitelikli hal (129/1)":
                    parts.append({
                        "type": "qualified",
                        "text": self.generate_129_1_sentence({"final_penalty": step_penalty}),
                        "description": desc,
                        "penalty": step_penalty.copy(),
                    })
                elif desc == "Nitelikli hal (129/3)":
                    parts.append({
                        "type": "qualified",
                        "text": self.generate_129_3_sentence({"final_penalty": step_penalty}),
                        "description": desc,
                        "penalty": step_penalty.copy(),
                    })
                elif "Basit Yargılama Usulü" in desc:
                    txt = self.generate_provision_sentence(
                        {"key": "basit_yargilama_usulu", "ratio": step.get("ratio", "1/4")},
                        {"final_penalty": step_penalty},
                    )
                    if txt:
                        parts.append({"type": "provision", "text": txt, "description": desc, "penalty": step_penalty.copy()})
                else:
                    for prov in self.get_ordered_common_provisions(form_data.get("common_provisions", [])):
                        prov_data = ORTAK_HUKUMLER.get(prov.get("key"), {})
                        if self._is_matching_common_provision_step(prov, prov_data, desc):
                            if prov.get("key") == "takdiri_indirim":
                                if "Uygulanmasın" in str(prov.get("sub_option", "")):
                                    red_txt = self.generate_takdiri_indirim_red_sentence({"final_penalty": step_penalty})
                                    parts.append({
                                        "type": "takdiri_indirim_red",
                                        "text": red_txt,
                                        "description": "Takdiri İndirim Uygulanmaması",
                                        "penalty": step_penalty.copy(),
                                    })
                                else:
                                    ind_txt = self.generate_takdiri_indirim_sentence({"final_penalty": step_penalty})
                                    parts.append({
                                        "type": "takdiri_indirim",
                                        "text": ind_txt,
                                        "description": "Takdiri İndirim",
                                        "penalty": step_penalty.copy(),
                                    })
                            else:
                                ptxt = self.generate_provision_sentence(prov, {"final_penalty": step_penalty})
                                if ptxt:
                                    parts.append({"type": "provision", "text": ptxt, "description": desc, "penalty": step_penalty.copy()})
                            break

            has_takdiri_red = any(p.get("type") == "takdiri_indirim_red" for p in parts)
            if not has_takdiri_red:
                for prov in form_data.get("common_provisions", []):
                    if prov.get("key") == "takdiri_indirim" and "Uygulanmasın" in str(prov.get("sub_option", "")):
                        red_txt = self.generate_takdiri_indirim_red_sentence({"final_penalty": penalty_result.get("final_penalty", {})})
                        parts.append({
                            "type": "takdiri_indirim_red",
                            "text": red_txt,
                            "description": "Takdiri İndirim Uygulanmaması",
                            "penalty": penalty_result.get("final_penalty", {}).copy() if isinstance(penalty_result.get("final_penalty", {}), dict) else {},
                        })
                        break

            self.append_shared_tail_parts(parts, form_data, penalty_result, include_auto_adli=True)
            return parts
        except Exception as e:
            print(f"Hata: {e}")
            return []






