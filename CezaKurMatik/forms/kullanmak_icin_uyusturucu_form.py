#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from qt_compat import QCheckBox, QGroupBox, QHBoxLayout, QLabel, QLineEdit, QVBoxLayout, QWidget
from data.suc_tanimlari import ORTAK_HUKUMLER
from forms.base_form import BaseCrimeForm


class KullanmakIcinUyusturucuForm(BaseCrimeForm):
    def __init__(self, crime_data, calculator, parent=None):
        self.ep_main_cb = None
        self.ep_192_3_ratio = None
        self.ep_192_3_option_checks = {}
        super().__init__(crime_data, calculator, parent)
        self._persist_191_10_template()

    def _roles(self):
        is_child = self.is_child_crime()
        return {
            "Sanigin": "Sanığın" if not is_child else "Adli süreçteki çocuğun",
            "sanigin": "sanığın" if not is_child else "adli süreçteki çocuğun",
            "Sanik": "Sanık" if not is_child else "Adli süreçteki çocuk",
        }

    def _normalize_191_10_template_text(self, template_id, text):
        return text.replace(
            "Fiilin okul, yurt, hastane, kışla veya ibadethane gibi toplu bulunulan bina ve tesisler ile bunların sınırlarına "
            "iki yüz metreden yakın mesafe içindeki umumi veya umuma açık yerlerde işlendiği anlaşıldığından; cezasında "
            "TCK'nın 191/10 maddesi uyarınca [ORAN] oranında artırım yapılarak [CEZA_METNI]",
            "Suçun TCK'nın 191/10 maddesinde belirtilen yerlere iki yüz metreden yakın mesafedeki umuma açık yerde işlendiği "
            "anlaşıldığından; cezasında TCK'nın 191/10 maddesi uyarınca [ORAN] oranında artırım yapılarak [CEZA_METNI]",
        ).replace(
            "{Sanığın} <b>{suc_adi}</b> suçunu {nitelikli_hal} işlediği anlaşıldığından; cezasında TCK'nın {kod} "
            "uyarınca {oran} oranında indirim yapılarak {ceza_metni}",
            "Suçun TCK'nın 191/10 maddesinde belirtilen yerlere iki yüz metreden yakın mesafedeki umuma açık yerde işlendiği "
            "anlaşıldığından; cezasında TCK'nın 191/10 maddesi uyarınca {oran} oranında artırım yapılarak {ceza_metni}",
        )

    def _persist_191_10_template(self):
        self._persist_template_normalization(
            [
                "kullanmak_icin_uyusturucu/qualified/191_10/v1",
                "kullanmak_icin_uyusturucu_madde/qualified/191_10/v1",
            ],
            self._normalize_191_10_template_text,
        )

    def create_common_provisions(self, parent_layout):
        common_group = QGroupBox("Ortak Hükümler")
        common_layout = QVBoxLayout(common_group)
        common_layout.setSpacing(12)

        if self.crime_data.get("tesebbüs", False):
            self.create_common_provision_item(common_layout, "tesebbüs", ORTAK_HUKUMLER["tesebbüs"])
        if self.crime_data.get("zincirleme_suc", False):
            self.create_zincirleme_suc_item(common_layout)

        self.create_haksiz_tahrik_item(common_layout)
        self.create_yas_kucuklugu_item(common_layout)

        # 188 formuyla aynı etkin pişmanlık modeli: sadece 192/3
        self.ep_main_cb = QCheckBox("Etkin Pişmanlık (TCK m.192/3)")
        self.ep_main_cb.stateChanged.connect(self.on_penalty_adjustment_changed)
        ep_row = QHBoxLayout()
        ep_row.addWidget(self.ep_main_cb)
        ep_row.addStretch()
        ep_row.addWidget(QLabel("Oran:"))
        self.ep_192_3_ratio = QLineEdit(self.get_ratio_default("special:etkin_pismanlik_192_3", "1/2"))
        self.ep_192_3_ratio.setMaximumWidth(60)
        self.ep_192_3_ratio.textChanged.connect(self.on_penalty_adjustment_changed)
        ep_row.addWidget(self.ep_192_3_ratio)
        ep_row.addWidget(QLabel("(İndirim)"))
        common_layout.addLayout(ep_row)

        ep_opts_widget = QWidget()
        ep_opts_layout = QVBoxLayout(ep_opts_widget)
        ep_opts_layout.setContentsMargins(30, 0, 0, 0)
        ep_opts_layout.setSpacing(4)

        opt_suc = QCheckBox("Suçun meydana çıkması")
        opt_fail = QCheckBox("Failin yakalanmasına yardım")
        opt_ortak = QCheckBox("Diğer suç ortaklarının yakalanmasına yardım")
        for cb in (opt_suc, opt_fail, opt_ortak):
            cb.setChecked(False)
            cb.stateChanged.connect(self.on_penalty_adjustment_changed)
            ep_opts_layout.addWidget(cb)

        self.ep_192_3_option_checks = {
            "suc": opt_suc,
            "fail": opt_fail,
            "ortak": opt_ortak,
        }

        self.ep_main_cb.toggled.connect(ep_opts_widget.setVisible)
        ep_opts_widget.setVisible(False)
        common_layout.addWidget(ep_opts_widget)

        if self.crime_data.get("takdiri_indirim", False):
            self.create_takdiri_indirim_item(common_layout)
            self.create_basit_yargilama_item(common_layout)

        parent_layout.addWidget(common_group)

    def get_common_provisions(self):
        provisions = super().get_common_provisions()
        if not (self.ep_main_cb and self.ep_main_cb.isChecked()):
            return provisions

        selected = []
        for key, cb in self.ep_192_3_option_checks.items():
            if cb.isChecked():
                selected.append(key)

        provisions.append(
            {
                "key": "etkin_pismanlik_192_3",
                "ratio": self.ep_192_3_ratio.text(),
                "sub_option": {"selected": selected},
            }
        )
        return provisions

    def get_ordered_common_provisions(self, common_provisions):
        order_map = {
            "tesebbüs": 10,
            "tesebbus": 10,
            "zincirleme_suc": 30,
            "haksiz_tahrik": 40,
            "yas_kucuklugu": 50,
            "etkin_pismanlik_192_3": 55,
            "takdiri_indirim": 80,
            "basit_yargilama_usulu": 90,
        }
        return sorted(list(common_provisions or []), key=lambda p: order_map.get(p.get("key"), 999))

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
                adjustments.append(
                    {
                        "type": "decrease" if intent.get("adjustment_type") == "indirim" else "increase",
                        "ratio": intent.get("ratio", "0"),
                        "description": "Olası Kast" if intent.get("type") == "olasi_kast" else "Bilinçli Taksir",
                    }
                )

            adjustments.extend(self.get_ordered_qualified_adjustments(form_data.get("qualified_circumstances", [])))

            for prov in self.get_ordered_common_provisions(form_data.get("common_provisions", [])):
                key = prov.get("key")
                if key == "etkin_pismanlik_192_3":
                    adjustments.append(
                        {
                            "type": "decrease",
                            "ratio": prov.get("ratio", "1/2"),
                            "description": "Etkin Pişmanlık (TCK 192/3)",
                        }
                    )
                    continue
                if key == "basit_yargilama_usulu":
                    adjustments.append(
                        {
                            "type": "decrease",
                            "ratio": prov.get("ratio", "1/4"),
                            "description": "Basit Yargılama Usulü (CMK 251/3)",
                        }
                    )
                    continue

                prov_data = ORTAK_HUKUMLER.get(key, {})
                if not prov_data:
                    continue
                if key == "takdiri_indirim":
                    if "Uygulanmasın" in str(prov.get("sub_option", "")):
                        continue
                    adjustments.append(
                        {
                            "type": "decrease",
                            "ratio": prov.get("ratio", self.get_ratio_default("common:takdiri_indirim", "1/6")),
                            "description": "Takdiri İndirim (TCK 62/1)",
                        }
                    )
                else:
                    adjustments.append(self.resolve_common_provision_adjustment(prov, prov_data))
                    if prov["key"] == "yas_kucuklugu":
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

    def generate_base_sentence(self, form_data, penalty_result):
        roles = self._roles()
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        tesdit = self.get_tesdit_or_takdiren(form_data)
        ceza_metni = f"<b>{penalty_text} ile cezalandırılmasına,</b>"
        return self.render_form_template(
            "kullanmak_icin_uyusturucu/base_crime/191_1/v1",
            {
                "[Sanığın]": roles["Sanigin"],
                "[sanığın]": roles["sanigin"],
                "[TEŞDİT]": tesdit,
                "[CEZA_METNI]": ceza_metni,
            },
            (
                "[Sanığın] <b>kullanmak için uyuşturucu veya uyarıcı madde satın almak, kabul etmek veya bulundurmak ya da "
                "uyuşturucu veya uyarıcı madde kullanmak</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, "
                "suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 191/1 maddesi uyarınca [TEŞDİT][CEZA_METNI]"
            ),
            group="Temel Suç",
            title="Temel Suç - 191/1",
            rules_ref="kullanmak_icin_uyusturucu_base_sentence",
        )

    def generate_qualified_sentence(self, qualified_data, penalty_result):
        ratio = self.format_ratio_with_kat(qualified_data.get("ratio", "1/2"))
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        ceza_metni = f"<b>{penalty_text} ile cezalandırılmasına,</b>"
        return self.render_form_template(
            "kullanmak_icin_uyusturucu/qualified/191_10/v1",
            {
                "[ORAN]": ratio,
                "[CEZA_METNI]": ceza_metni,
                "{oran}": ratio,
                "{ceza_metni}": ceza_metni,
            },
            (
                "Suçun TCK'nın 191/10 maddesinde belirtilen yerlere iki yüz metreden yakın mesafedeki umuma açık yerde işlendiği anlaşıldığından; cezasında "
                "TCK'nın 191/10 maddesi uyarınca [ORAN] oranında artırım yapılarak [CEZA_METNI]"
            ),
            group="Nitelikli Haller",
            title="Nitelikli Hal - 191/10",
            rules_ref="kullanmak_icin_uyusturucu_qualified_191_10",
        )

    def _format_192_3_scope(self, selected):
        sel = set(selected or [])
        if not sel:
            sel = {"suc", "fail", "ortak"}
        has_suc = "suc" in sel
        has_fail = "fail" in sel
        has_ortak = "ortak" in sel

        if has_suc and has_fail and has_ortak:
            return "suçun meydana çıkmasına ve fail veya diğer suç ortaklarının yakalanmasına"
        if has_suc and has_fail and not has_ortak:
            return "suçun meydana çıkmasına ve failin yakalanmasına"
        if has_suc and has_ortak and not has_fail:
            return "suçun meydana çıkmasına ve diğer suç ortaklarının yakalanmasına"
        if not has_suc and has_fail and has_ortak:
            return "failin veya diğer suç ortaklarının yakalanmasına"
        if has_suc:
            return "suçun meydana çıkmasına"
        if has_fail:
            return "failin yakalanmasına"
        if has_ortak:
            return "diğer suç ortaklarının yakalanmasına"
        return "suçun meydana çıkmasına ve fail veya diğer suç ortaklarının yakalanmasına"

    def generate_etkin_192_3_sentence(self, penalty_result, ratio, selected=None):
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        scope_text = self._format_192_3_scope(selected)
        roles = self._roles()
        return self.render_form_template(
            "kullanmak_icin_uyusturucu/provision/etkin_pismanlik_192_3/v1",
            {
                "[Sanığın]": roles["Sanigin"],
                "[KAPSAM]": scope_text,
                "[ORAN]": self.format_ratio_with_kat(ratio),
                "[CEZA_METNI]": f"<b>{penalty_text} ile cezalandırılmasına,</b>",
            },
            (
                "[Sanığın] suç haber alındıktan sonra gönüllü olarak [KAPSAM] hizmet ve yardım ederek etkin pişmanlık gösterdiği anlaşılmakla; "
                "yardımın niteliği de dikkate alınarak TCK'nın 192/3 maddesi uyarınca takdiren [ORAN] oranında indirim yapılarak [CEZA_METNI]"
            ),
            group="Ortak Hükümler",
            title="Etkin Pişmanlık (TCK 192/3)",
            rules_ref="kullanmak_icin_uyusturucu_etkin_192_3",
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
                    intent_data = {"type": "olasi_kast" if "Olası Kast" in desc else "bilinçli_taksir", "ratio": step.get("ratio", "1/3")}
                    txt = self.generate_intent_sentence(intent_data, {"final_penalty": step_penalty})
                    if txt:
                        parts.append({"type": "intent", "text": txt, "description": desc, "penalty": step_penalty.copy()})
                    continue

                if "Nitelikli hal" in desc:
                    qual = self._find_qualified(form_data, "191/10")
                    if qual:
                        txt = self.generate_qualified_sentence(qual, {"final_penalty": step_penalty})
                        parts.append({"type": "qualified", "text": txt, "description": desc, "penalty": step_penalty.copy()})
                    continue

                if "Etkin Pişmanlık (TCK 192/3)" in desc:
                    ep_selected = []
                    for prov in form_data.get("common_provisions", []):
                        if prov.get("key") == "etkin_pismanlik_192_3":
                            sub_opt = prov.get("sub_option", {})
                            if isinstance(sub_opt, dict):
                                ep_selected = list(sub_opt.get("selected", []) or [])
                            break
                    txt = self.generate_etkin_192_3_sentence(
                        {"final_penalty": step_penalty},
                        step.get("ratio", "1/2"),
                        ep_selected,
                    )
                    parts.append({"type": "provision", "text": txt, "description": desc, "penalty": step_penalty.copy()})
                    continue

                if "Basit Yargılama Usulü" in desc:
                    txt = self.generate_provision_sentence({"key": "basit_yargilama_usulu", "ratio": step.get("ratio", "1/4")}, {"final_penalty": step_penalty})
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
                        final_penalty = penalty_result.get("final_penalty", {}) or {}
                        txt = self.generate_takdiri_indirim_red_sentence({"final_penalty": final_penalty})
                        if txt:
                            parts.append({
                                "type": "takdiri_indirim_red",
                                "text": txt,
                                "description": "Takdiri İndirim Uygulanmaması",
                                "penalty": final_penalty.copy() if isinstance(final_penalty, dict) else {},
                            })
                        break

            self.append_shared_tail_parts(parts, form_data, penalty_result, include_auto_adli=True)
            return parts
        except Exception as e:
            print(f"Hata: {e}")
            return []





