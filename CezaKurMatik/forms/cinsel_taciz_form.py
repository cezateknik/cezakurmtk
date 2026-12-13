#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from qt_compat import QCheckBox, QGroupBox, QLabel, QVBoxLayout

from data.suc_tanimlari import ORTAK_HUKUMLER
from forms.base_form import BaseCrimeForm


class CinselTacizForm(BaseCrimeForm):
    def __init__(self, crime_data, calculator, parent=None):
        self.aggravated_1052son_checks = {}
        self.aggravated_1052son_group = None
        self.qualified_1052_notice = None
        super().__init__(crime_data, calculator, parent)
        self._ensure_1052son_templates()
        self._normalize_1052son_templates_persist()
        self._update_1052son_enabled_state()

    def _ensure_1052son_templates(self):
        self.template_registry.ensure_template(
            template_id="cinsel_taciz/aggravated/105_2_son/v1",
            fallback_text=(
                "Bu fiil nedeniyle mağdur {secilen_durum} zorunda kaldığı anlaşılmakla, "
                "TCK'nın 105/2-son cümlesi uyarınca verilecek ceza 1 yıldan az olamayacağından "
                "{sanigin} {ceza_metni}"
            ),
            module="Cinsel Taciz",
            group="Nitelikli Haller",
            title="Ağırlaşmış Nitelikli Hal (TCK 105/2-son)",
            format_hint="rich",
            rules_ref="cinsel_taciz_105_2_son",
        )
        self.template_registry.ensure_template(
            template_id="cinsel_taciz/provision/zincirleme_43_1_105_2_son/v1",
            fallback_text=(
                "Bir suç işleme kararının icrası kapsamında, sanığın değişik zamanlarda aynı suçu birden fazla işlediği "
                "anlaşılmakla, yargı kararları kapsamında TCK 105/2-son maddesinin uygulanmasından önceki ceza miktarı "
                "üzerinden, cezasında TCK'nın 43/1 maddesi uyarınca takdiren {oran} oranında artırım yapılarak, bu "
                "miktarın 105/2-son maddesiyle belirlenen cezaya eklenmesi suretiyle {ceza_metni}"
            ),
            module="Cinsel Taciz",
            group="Ortak Hükümler",
            title="Zincirleme Suç (TCK 43/1) - 105/2-son İstisnası",
            format_hint="rich",
            rules_ref="cinsel_taciz_zincirleme_105_2_son",
        )
        self.template_registry.ensure_template(
            template_id="cinsel_taciz/provision/zincirleme_43_2_105_2_son/v1",
            fallback_text=(
                "Aynı suçun birden fazla kişiye karşı tek bir fiille işlendiği anlaşılmakla, yargı kararları kapsamında "
                "TCK 105/2-son maddesinin uygulanmasından önceki ceza miktarı üzerinden, TCK'nın 43/2 delaletiyle "
                "TCK'nın 43/1 maddesi uyarınca cezasında takdiren {oran} oranında artırım yapılarak, bu miktarın "
                "105/2-son maddesiyle belirlenen cezaya eklenmesi suretiyle {ceza_metni}"
            ),
            module="Cinsel Taciz",
            group="Ortak Hükümler",
            title="Zincirleme Suç (TCK 43/2) - 105/2-son İstisnası",
            format_hint="rich",
            rules_ref="cinsel_taciz_zincirleme_105_2_son_43_2",
        )

    def _normalize_1052son_template_text(self, template_id, text):
        s = str(text or "")
        if template_id == "cinsel_taciz/aggravated/105_2_son/v1":
            s = s.replace("Bu fiil nedeniyle mağdur; {secilen_durum}", "Bu fiil nedeniyle mağdur {secilen_durum}")
            s = s.replace(
                "TCK'nın 105/2-son cümlesi uyarınca verilecek cezanın 1 yıldan az olamayacağından",
                "TCK'nın 105/2-son cümlesi uyarınca verilecek ceza 1 yıldan az olamayacağından",
            )
            tail = "TCK'nın 105/2-son cümlesi uyarınca verilecek ceza 1 yıldan az olamayacağından"
            s = s.replace(
                tail + " {ceza_metni}",
                tail + " {sanigin} {ceza_metni}",
            )
            s = s.replace(
                tail + " {sanığın} {ceza_metni}",
                tail + " {sanigin} {ceza_metni}",
            )
            if "{sanigin}" not in s and "{sanığın}" not in s:
                s = s.replace(tail, tail + " {sanigin}")
        return s

    def _normalize_1052son_templates_persist(self):
        self._persist_template_normalization(
            "cinsel_taciz/aggravated/105_2_son/v1",
            self._normalize_1052son_template_text,
        )

    def supports_apc_choice(self):
        return bool(self.article_combo.currentData() == "105/1")

    def create_qualified_circumstances(self, parent_layout):
        super().create_qualified_circumstances(parent_layout)

        first_row = next(iter(self.qualified_row_widgets.values()), None)
        qualified_group = first_row.parentWidget() if first_row is not None else None
        if qualified_group is not None and qualified_group.layout() is not None:
            note_text = self._normalize_change_note("Değişik fıkra: 18/6/2014-6545 s. Kanun 61 md.")
            self.qualified_1052_notice = QLabel(f"⚠️ {note_text}")
            self.qualified_1052_notice.setStyleSheet("color: #856404; font-size: 10px;")
            self.qualified_1052_notice.setWordWrap(True)
            self.qualified_1052_notice.setVisible(False)
            qualified_group.layout().addWidget(self.qualified_1052_notice)
            for cb in self.qualified_checkboxes.values():
                cb.toggled.connect(self._update_1052_notice_visibility)

        config = self.crime_data.get("agirlasmis_nitelikli_hal_105_2_son") or {}
        label = str(config.get("label") or "Ağırlaşmış Nitelikli Hal (TCK 105/2-son)")

        group = QGroupBox(label)
        layout = QVBoxLayout(group)
        layout.setSpacing(6)

        self.aggravated_1052son_checks = {}
        for option in config.get("secenekler", []):
            cb = QCheckBox(option)
            cb.stateChanged.connect(self._emit_form_changed)
            layout.addWidget(cb)
            self.aggravated_1052son_checks[option] = cb

        self.aggravated_1052son_group = group
        parent_layout.addWidget(group)

        for cb in self.qualified_checkboxes.values():
            cb.stateChanged.connect(self._update_1052son_enabled_state)

        self._update_1052son_enabled_state()

    def _update_1052_notice_visibility(self, *_args):
        if self.qualified_1052_notice is not None:
            self.qualified_1052_notice.setVisible(
                any(cb.isChecked() for cb in self.qualified_checkboxes.values())
            )

    def _update_1052son_enabled_state(self, *_args):
        enabled = True
        if self.aggravated_1052son_group is not None:
            self.aggravated_1052son_group.setEnabled(enabled)

    def _get_1052son_selected_labels(self):
        return [label for label, cb in self.aggravated_1052son_checks.items() if cb.isChecked()]

    def _format_1052son_reason_text(self, selected_labels):
        mapping = {
            "Mağdur işi bıraktı": "işi bırakmak",
            "Mağdur okuldan ayrıldı": "okuldan ayrılmak",
            "Mağdur ailesinden ayrıldı": "ailesinden ayrılmak",
        }
        parts = [mapping.get(label, label) for label in selected_labels]
        if len(parts) >= 3:
            return ", ".join(parts[:-1]) + " ve " + parts[-1]
        if len(parts) == 2:
            return " ve ".join(parts)
        return parts[0] if parts else ""

    def get_form_data(self):
        data = super().get_form_data()
        selected = self._get_1052son_selected_labels()
        data["aggravated_1052son"] = {
            "selected": bool(selected),
            "labels": selected,
        }
        return data

    def _total_prison_days(self, penalty):
        return (
            int(penalty.get("years", 0) or 0) * self.calculator.DAYS_PER_YEAR
            + int(penalty.get("months", 0) or 0) * self.calculator.DAYS_PER_MONTH
            + int(penalty.get("days", 0) or 0)
        )

    def _apply_adjustment_step(self, current_penalty, adjustment):
        ratio_text = str(adjustment.get("ratio", "")).strip()
        ratio = self.calculator.parse_ratio(ratio_text)
        is_reduction = adjustment.get("type") == "decrease"
        new_penalty = self.calculator.calculate_penalty(
            current_penalty.get("years", 0),
            current_penalty.get("months", 0),
            current_penalty.get("days", 0),
            current_penalty.get("fine", 0),
            ratio,
            is_reduction,
        )
        return {
            "step": adjustment.get("type", "").title(),
            "description": adjustment.get("description", ""),
            "penalty": new_penalty.copy(),
            "ratio": ratio,
            "ratio_text": ratio_text,
        }

    def _apply_1052son_floor(self, penalty):
        new_penalty = dict(penalty or {})
        prison_days = self._total_prison_days(new_penalty)
        has_prison = prison_days > 0
        fine_days = int(new_penalty.get("fine", 0) or 0)

        if has_prison and prison_days < self.calculator.DAYS_PER_YEAR:
            new_penalty["years"] = 1
            new_penalty["months"] = 0
            new_penalty["days"] = 0
            return new_penalty, True, "hapis"

        if (not has_prison) and fine_days > 0 and fine_days < 365:
            new_penalty["fine"] = 365
            return new_penalty, True, "fine"

        return new_penalty, False, ""

    def _calculate_ratio_increment(self, penalty, ratio_text):
        ratio = self.calculator.parse_ratio(str(ratio_text or "0"))
        prison_days = self._total_prison_days(penalty)
        fine_days = int(penalty.get("fine", 0) or 0)
        inc_prison = self.calculator.days_to_years_months_days(prison_days * ratio)
        return {
            "years": int(inc_prison.get("years", 0) or 0),
            "months": int(inc_prison.get("months", 0) or 0),
            "days": int(inc_prison.get("days", 0) or 0),
            "fine": int(fine_days * ratio) if fine_days > 0 else 0,
        }

    def _add_penalties(self, base_penalty, increment_penalty):
        years = int(base_penalty.get("years", 0) or 0) + int(increment_penalty.get("years", 0) or 0)
        months = int(base_penalty.get("months", 0) or 0) + int(increment_penalty.get("months", 0) or 0)
        days = int(base_penalty.get("days", 0) or 0) + int(increment_penalty.get("days", 0) or 0)
        extra_months, days = self.calculator.convert_days_to_months_days(days)
        months += extra_months
        return {
            "years": years,
            "months": months,
            "days": int(days),
            "fine": int(base_penalty.get("fine", 0) or 0) + int(increment_penalty.get("fine", 0) or 0),
        }

    def _apply_cap_prison_step(self, current_penalty, description, max_penalty):
        max_days = self._total_prison_days(max_penalty)
        current_days = self._total_prison_days(current_penalty)
        if max_days > 0 and current_days > max_days:
            new_penalty = current_penalty.copy()
            new_penalty["years"] = int(max_penalty.get("years", 0) or 0)
            new_penalty["months"] = int(max_penalty.get("months", 0) or 0)
            new_penalty["days"] = int(max_penalty.get("days", 0) or 0)
            return {
                "step": "Cap",
                "description": description,
                "penalty": new_penalty.copy(),
                "ratio": None,
            }
        return None

    def calculate_penalty(self):
        form_data = self.get_form_data()
        if not form_data.get("aggravated_1052son", {}).get("selected"):
            return super().calculate_penalty()

        try:
            base_penalty = form_data["penalty"].copy()
            current_penalty = base_penalty.copy()
            calculation_steps = [{
                "step": "Temel Ceza",
                "description": "Başlangıç cezası",
                "penalty": current_penalty.copy(),
                "ratio": None,
            }]

            # 1) Olası kast / bilinçli taksir
            for intent in form_data.get("intent_provisions", []):
                adjustment = {
                    "type": "decrease" if intent.get("adjustment_type") == "indirim" else "increase",
                    "ratio": intent.get("ratio", ""),
                    "description": "Olası Kast" if intent.get("type") == "olasi_kast" else "Bilinçli Taksir",
                }
                step = self._apply_adjustment_step(current_penalty, adjustment)
                calculation_steps.append(step)
                current_penalty = step["penalty"].copy()

            # 2) 105/2 nitelikli hal
            for adjustment in self.get_ordered_qualified_adjustments(form_data.get("qualified_circumstances", [])):
                step = self._apply_adjustment_step(current_penalty, adjustment)
                calculation_steps.append(step)
                current_penalty = step["penalty"].copy()

            pre_1052son_penalty = current_penalty.copy()

            # 3) 105/2-son alt sınır denetimi
            floor_penalty, floor_applied, floor_kind = self._apply_1052son_floor(current_penalty)
            if floor_applied:
                calculation_steps.append({
                    "step": "Cap",
                    "description": "Ağırlaşmış Nitelikli Hal (TCK 105/2-son)",
                    "penalty": floor_penalty.copy(),
                    "ratio": None,
                    "selected_labels": form_data.get("aggravated_1052son", {}).get("labels", []),
                    "floor_kind": floor_kind,
                })
                current_penalty = floor_penalty.copy()

            takdiri_selected = any(
                str(prov.get("key")) == "takdiri_indirim"
                for prov in form_data.get("common_provisions", [])
            )
            tck_61_7_inserted = False

            # 4) Ortak hükümler
            for prov in self.get_ordered_common_provisions(form_data.get("common_provisions", [])):
                key = str(prov.get("key", ""))

                sub_option = str(prov.get("sub_option", "TCK 43/1"))
                if key == "zincirleme_suc" and floor_applied and sub_option in {"TCK 43/1", "TCK 43/2"}:
                    ratio_text = str(prov.get("ratio", ORTAK_HUKUMLER["zincirleme_suc"].get("varsayilan_oran", "1/4"))).strip() or "1/4"
                    increment_penalty = self._calculate_ratio_increment(pre_1052son_penalty, ratio_text)
                    current_penalty = self._add_penalties(current_penalty, increment_penalty)
                    calculation_steps.append({
                        "step": "Increase",
                        "description": ORTAK_HUKUMLER["zincirleme_suc"]["label"],
                        "penalty": current_penalty.copy(),
                        "ratio": self.calculator.parse_ratio(ratio_text),
                        "ratio_text": ratio_text,
                        "special_1052son_chain": True,
                        "sub_option": sub_option,
                    })
                    continue

                if key == "basit_yargilama_usulu":
                    adjustment = {
                        "type": "decrease",
                        "ratio": prov.get("ratio", "1/4"),
                        "description": "Basit Yargılama Usulü (CMK 251/3)",
                    }
                    step = self._apply_adjustment_step(current_penalty, adjustment)
                    calculation_steps.append(step)
                    current_penalty = step["penalty"].copy()
                    continue

                prov_data = ORTAK_HUKUMLER.get(key, {})
                if not prov_data:
                    continue

                if key == "takdiri_indirim":
                    sub_option = str(prov.get("sub_option", ""))
                    if "Uygulanmasın" in sub_option:
                        if takdiri_selected and not tck_61_7_inserted:
                            cap_step = self._apply_cap_prison_step(
                                current_penalty,
                                "Üst Sınır Denetimi (TCK 61/7)",
                                {"years": 30, "months": 0, "days": 0},
                            )
                            if cap_step:
                                calculation_steps.append(cap_step)
                                current_penalty = cap_step["penalty"].copy()
                            tck_61_7_inserted = True
                        continue

                    adjustment = {
                        "type": "decrease",
                        "ratio": prov.get("ratio", self.get_ratio_default("common:takdiri_indirim", "1/6")),
                        "description": "Takdiri İndirim (TCK 62/1)",
                    }
                    step = self._apply_adjustment_step(current_penalty, adjustment)
                    calculation_steps.append(step)
                    current_penalty = step["penalty"].copy()
                    if takdiri_selected and not tck_61_7_inserted:
                        cap_step = self._apply_cap_prison_step(
                            current_penalty,
                            "Üst Sınır Denetimi (TCK 61/7)",
                            {"years": 30, "months": 0, "days": 0},
                        )
                        if cap_step:
                            calculation_steps.append(cap_step)
                            current_penalty = cap_step["penalty"].copy()
                        tck_61_7_inserted = True
                    continue

                adjustment = self.resolve_common_provision_adjustment(prov, prov_data)
                step = self._apply_adjustment_step(current_penalty, adjustment)
                calculation_steps.append(step)
                current_penalty = step["penalty"].copy()

                if key == "yas_kucuklugu":
                    cap_adjustment = self._get_yas_kucuklugu_cap_adjustment(prov)
                    if cap_adjustment:
                        cap_step = self._apply_cap_prison_step(
                            current_penalty,
                            cap_adjustment.get("description", ""),
                            cap_adjustment.get("max_penalty", {}),
                        )
                        if cap_step:
                            calculation_steps.append(cap_step)
                            current_penalty = cap_step["penalty"].copy()

            return {
                "final_penalty": current_penalty.copy(),
                "calculation_steps": calculation_steps,
            }
        except Exception as e:
            print(f"Hata: {e}")
            return {
                "final_penalty": {"years": 0, "months": 0, "days": 0, "fine": 0},
                "calculation_steps": [],
            }

    def generate_1052son_sentence(self, step_penalty, selected_labels):
        is_child = self.is_child_crime()
        penalty_text = self.calculator.format_penalty_display(step_penalty)
        secilen_durum = self._format_1052son_reason_text(selected_labels)
        return self.render_form_template(
            template_id="cinsel_taciz/aggravated/105_2_son/v1",
            variables={
                "{secilen_durum}": secilen_durum,
                "{sanigin}": "sanığın" if not is_child else "adli süreçteki çocuğun",
                "{ceza_metni}": f"<b>{penalty_text} ile cezalandırılmasına,</b>",
            },
            fallback=(
                "Bu fiil nedeniyle mağdur {secilen_durum} zorunda kaldığı anlaşılmakla, "
                "TCK'nın 105/2-son cümlesi uyarınca verilecek ceza 1 yıldan az olamayacağından "
                "{sanigin} {ceza_metni}"
            ),
            group="Nitelikli Haller",
            title="Ağırlaşmış Nitelikli Hal (TCK 105/2-son)",
            rules_ref="cinsel_taciz_105_2_son",
        )

    def generate_provision_sentence(self, provision_data, penalty_result):
        if provision_data.get("key") == "zincirleme_suc" and provision_data.get("special_1052son"):
            penalty_text = self.calculator.format_penalty_display(penalty_result["final_penalty"])
            ratio_text = self.format_ratio_with_kat(provision_data.get("ratio", "1/4"))
            sub_option = str(provision_data.get("sub_option", "TCK 43/1"))
            if sub_option == "TCK 43/2":
                return self.render_form_template(
                    template_id="cinsel_taciz/provision/zincirleme_43_2_105_2_son/v1",
                    variables={
                        "{oran}": ratio_text,
                        "{ceza_metni}": f"<b>{penalty_text} ile cezalandırılmasına,</b>",
                    },
                    fallback=(
                        "Aynı suçun birden fazla kişiye karşı tek bir fiille işlendiği anlaşılmakla, yargı kararları "
                        "kapsamında TCK 105/2-son maddesinin uygulanmasından önceki ceza miktarı üzerinden, TCK'nın "
                        "43/2 delaletiyle TCK'nın 43/1 maddesi uyarınca cezasında takdiren {oran} oranında artırım "
                        "yapılarak, bu miktarın 105/2-son maddesiyle belirlenen cezaya eklenmesi suretiyle {ceza_metni}"
                    ),
                    group="Ortak Hükümler",
                    title="Zincirleme Suç (TCK 43/2) - 105/2-son İstisnası",
                    rules_ref="cinsel_taciz_zincirleme_105_2_son_43_2",
                )
            sentence = self.render_form_template(
                template_id="cinsel_taciz/provision/zincirleme_43_1_105_2_son/v1",
                variables={
                    "{sanığın}": self.get_actor_roles(self.get_form_data())["sanığın"],
                    "{oran}": ratio_text,
                    "{ceza_metni}": f"<b>{penalty_text} ile cezalandırılmasına,</b>",
                },
                fallback=(
                    "Bir suç işleme kararının icrası kapsamında, {sanığın} değişik zamanlarda aynı suçu birden fazla "
                    "işlediği anlaşılmakla, yargı kararları kapsamında TCK 105/2-son maddesinin uygulanmasından "
                    "önceki ceza miktarı üzerinden, cezasında TCK'nın 43/1 maddesi uyarınca takdiren {oran} "
                    "oranında artırım yapılarak, bu miktarın 105/2-son maddesiyle belirlenen cezaya eklenmesi "
                    "suretiyle {ceza_metni}"
                ),
                group="Ortak Hükümler",
                title="Zincirleme Suç (TCK 43/1) - 105/2-son İstisnası",
                rules_ref="cinsel_taciz_zincirleme_105_2_son",
            )
            return self.apply_child_actor_roles(sentence, self.get_form_data())
        return super().generate_provision_sentence(provision_data, penalty_result)

    def generate_sentence_parts(self, form_data, penalty_result):
        if not form_data.get("aggravated_1052son", {}).get("selected"):
            return super().generate_sentence_parts(form_data, penalty_result)

        try:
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
                        "penalty": base_penalty.copy(),
                    })

            for step in calculation_steps[1:]:
                step_penalty = step.get("penalty", {}) or {}
                step_description = str(step.get("description", "") or "")

                if "Olası Kast" in step_description or "Bilinçli Taksir" in step_description:
                    intent_data = {
                        "type": "olasi_kast" if "Olası Kast" in step_description else "bilinçli_taksir",
                        "ratio": step.get("ratio_text") or step.get("ratio", "1/4"),
                    }
                    step_sentence = self.generate_intent_sentence(intent_data, {"final_penalty": step_penalty})
                    if step_sentence:
                        parts.append({
                            "type": "intent",
                            "text": step_sentence,
                            "description": step_description,
                            "penalty": step_penalty.copy(),
                        })
                elif "Nitelikli hal" in step_description:
                    qualified_sentence = self.generate_combined_qualified_sentence(
                        form_data.get("qualified_circumstances", []),
                        {"final_penalty": step_penalty},
                    )
                    if qualified_sentence:
                        parts.append({
                            "type": "qualified",
                            "text": qualified_sentence,
                            "description": step_description,
                            "penalty": step_penalty.copy(),
                        })
                elif step_description == "Ağırlaşmış Nitelikli Hal (TCK 105/2-son)":
                    sentence = self.generate_1052son_sentence(
                        step_penalty,
                        step.get("selected_labels", []),
                    )
                    if sentence:
                        parts.append({
                            "type": "qualified",
                            "text": sentence,
                            "description": step_description,
                            "penalty": step_penalty.copy(),
                        })
                elif "Basit Yargılama Usulü" in step_description:
                    sentence = self.generate_provision_sentence(
                        {"key": "basit_yargilama_usulu", "ratio": step.get("ratio_text", "1/4")},
                        {"final_penalty": step_penalty},
                    )
                    if sentence:
                        parts.append({
                            "type": "provision",
                            "text": sentence,
                            "description": step_description,
                            "penalty": step_penalty.copy(),
                        })
                elif "Üst Sınır Denetimi (TCK 61/7)" in step_description:
                    sentence = self.generate_provision_sentence(
                        {"key": "tck_61_7_ust_sinir", "cap_years": str(step_penalty.get("years", 0))},
                        {"final_penalty": step_penalty},
                    )
                    if sentence:
                        parts.append({
                            "type": "provision",
                            "text": sentence,
                            "description": step_description,
                            "penalty": step_penalty.copy(),
                        })
                elif "Yaş Küçüklüğü Üst Sınır" in step_description:
                    self._append_yas_kucuklugu_cap_part(parts, step_description, step_penalty)
                else:
                    handled = False
                    for prov in form_data.get("common_provisions", []):
                        prov_data = ORTAK_HUKUMLER.get(prov.get("key"), {})
                        if self._is_matching_common_provision_step(prov, prov_data, step_description):
                            if prov.get("key") == "takdiri_indirim":
                                sub_option = str(prov.get("sub_option", ""))
                                if "Uygulanmasın" in sub_option:
                                    sentence = self.generate_takdiri_indirim_red_sentence({"final_penalty": step_penalty})
                                    parts.append({
                                        "type": "takdiri_indirim_red",
                                        "text": sentence,
                                        "description": "Takdiri İndirim Uygulanmaması",
                                        "penalty": step_penalty.copy(),
                                    })
                                else:
                                    sentence = self.generate_takdiri_indirim_sentence({"final_penalty": step_penalty})
                                    parts.append({
                                        "type": "takdiri_indirim",
                                        "text": sentence,
                                        "description": "Takdiri İndirim",
                                        "penalty": step_penalty.copy(),
                                    })
                            else:
                                prov_payload = dict(prov)
                                if step.get("special_1052son_chain"):
                                    prov_payload["special_1052son"] = True
                                    prov_payload["ratio"] = step.get("ratio_text", prov_payload.get("ratio", "1/4"))
                                    prov_payload["sub_option"] = step.get("sub_option", prov_payload.get("sub_option", "TCK 43/1"))
                                sentence = self.generate_provision_sentence(prov_payload, {"final_penalty": step_penalty})
                                if sentence:
                                    parts.append({
                                        "type": "provision",
                                        "text": sentence,
                                        "description": step_description,
                                        "penalty": step_penalty.copy(),
                                    })
                            handled = True
                            break

                    if not handled and step.get("special_1052son_chain"):
                        sentence = self.generate_provision_sentence(
                            {
                                "key": "zincirleme_suc",
                                "special_1052son": True,
                                "ratio": step.get("ratio_text", "1/4"),
                                "sub_option": step.get("sub_option", "TCK 43/1"),
                            },
                            {"final_penalty": step_penalty},
                        )
                        if sentence:
                            parts.append({
                                "type": "provision",
                                "text": sentence,
                                "description": "Zincirleme Suç",
                                "penalty": step_penalty.copy(),
                            })

            has_takdiri_red = any(p.get("type") == "takdiri_indirim_red" for p in parts)
            if not has_takdiri_red:
                for prov in form_data.get("common_provisions", []):
                    if prov.get("key") == "takdiri_indirim" and "Uygulanmasın" in str(prov.get("sub_option", "")):
                        parts.append({
                            "type": "takdiri_indirim_red",
                            "text": self.generate_takdiri_indirim_red_sentence(
                                {"final_penalty": penalty_result.get("final_penalty", {})}
                            ),
                            "description": "Takdiri İndirim Uygulanmaması",
                            "penalty": penalty_result.get("final_penalty", {}).copy(),
                        })
                        break

            self.append_shared_tail_parts(parts, form_data, penalty_result, include_auto_adli=True)
            return parts
        except Exception as e:
            print(f"Hata: {e}")
            return []

    def clear_form(self):
        super().clear_form()
        for cb in self.aggravated_1052son_checks.values():
            cb.setChecked(False)
        self._update_1052son_enabled_state()



