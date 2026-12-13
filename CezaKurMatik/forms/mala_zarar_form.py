#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import re
from qt_compat import QCheckBox, QGroupBox, QLabel, QVBoxLayout
from data.suc_tanimlari import ORTAK_HUKUMLER
from forms.base_form import BaseCrimeForm


class MalaZararForm(BaseCrimeForm):
    def __init__(self, crime_data, calculator, parent=None):
        self.bent_152_1 = {}
        super().__init__(crime_data, calculator, parent)
        self._normalize_152_2_bentli_template_persist()
        self._normalize_152_3_template_persist()

    def _roles(self):
        is_child = self.is_child_crime()
        return {
            "Sanığın": "Sanığın" if not is_child else "Adli süreçteki çocuğun",
            "sanığın": "sanığın" if not is_child else "adli süreçteki çocuğun",
        }

    def _join_with_and(self, values):
        items = [x for x in values if x]
        if len(items) >= 3:
            return ", ".join(items[:-1]) + " ve " + items[-1]
        if len(items) == 2:
            return " ve ".join(items)
        if len(items) == 1:
            return items[0]
        return ""

    def supports_apc_choice(self):
        return bool(self.article_combo.currentData() == "151/1")

    def _get_152_2_code_text(self, opts):
        option_code_map = {
            "yakarak, yakıcı veya patlayıcı madde kullanarak": "152/2-a",
            "toprak kaymasına, çığ düşmesine, sel veya taşkına neden olmak suretiyle": "152/2-b",
            "radyasyona maruz bırakarak, nükleer, biyolojik veya kimyasal silah kullanarak": "152/2-c",
        }
        codes = [option_code_map[o] for o in (opts or []) if o in option_code_map]
        if not codes:
            return "152/2"
        if len(codes) == 1:
            return codes[0]
        suffixes = [c.split("-", 1)[1] for c in codes]
        return "152/2-" + ".".join(suffixes)

    def _normalize_152_2_bentli_template_text(self, text):
        s = str(text or "")
        s = s.replace("TCK'nın 152/2 maddesi uyarınca", "TCK'nın {kod} maddesi uyarınca")
        return s

    def _normalize_152_2_bentli_template_persist(self):
        self._persist_template_normalization("mala_zarar/qualified/152_2_bentli/v1", self._normalize_152_2_bentli_template_text)

    def _normalize_152_3_template_text(self, text):
        s = str(text or "")
        s = s.replace(
            "haberleşme, enerji veya demiryolu/havayolu ulaşımı alanında kamu hizmetinin geçici de olsa aksadığı anlaşılmakla;",
            "haberleşme, enerji ya da demiryolu veya havayolu ulaşımı alanında kamu hizmetinin geçici de olsa aksadığı anlaşılmakla;",
        )
        return s

    def _normalize_152_3_template_persist(self):
        self._persist_template_normalization("mala_zarar/qualified/152_3/v1", self._normalize_152_3_template_text)

    def update_special_conditions(self):
        while self.special_conditions_layout.count():
            child = self.special_conditions_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        self.bent_152_1 = {}
        if self.article_combo.currentData() != "152/1":
            return

        grp = QGroupBox("152/1 Bentleri")
        lay = QVBoxLayout(grp)
        mapping = [
            ("a", "kamu kurum/kuruluşuna ait veya kamu hizmetine tahsis eşya"),
            ("b", "yangın, sel, taşkın, kaza ve felakete karşı koruma eşyası/tesisi"),
            ("c", "dikili ağaç, fidan veya bağ çubuğu"),
            ("d", "sulama, içme suyu veya afetlerden korumaya yarayan tesisler"),
            ("e", "grev/lokavt halinde tarafların bina, tesis veya eşyası"),
            ("f", "siyasi parti/meslek kuruluşu bina, tesis veya eşyası"),
            ("g", "kamu görevlisine görevinden ötürü öç alma amacıyla"),
        ]
        for key, text in mapping:
            cb = QCheckBox(f"{text} (152/1-{key})")
            cb.stateChanged.connect(self._emit_form_changed)
            lay.addWidget(cb)
            self.bent_152_1[key] = cb

        note = QLabel("⚠️ Değişiklik Fıkrası: 18/6/2014-6545 s. Kanun 65 md.")
        note.setStyleSheet("color: #856404; font-size: 10px;")
        note.setWordWrap(True)
        lay.addWidget(note)

        self.special_conditions_layout.addWidget(grp)

    def get_form_data(self):
        data = super().get_form_data()
        data["bent_152_1"] = [k for k, cb in self.bent_152_1.items() if cb.isChecked()]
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
        article = form_data.get("article", "151/1")
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        ceza_metni = f"<b>{penalty_text} ile cezalandırılmasına,</b>"
        tesdit = self.get_tesdit_or_takdiren(form_data)

        if article == "152/1":
            mapping = {
                "a": "kamu kurum ve kuruluşlarına ait, kamu hizmetine tahsis edilmiş veya kamunun yararlanmasına ayrılmış yer, bina, tesis veya diğer eşya hakkında",
                "b": "yangına, sel ve taşkına, kazaya ve diğer felaketlere karşı korunmaya tahsis edilmiş her türlü eşya veya tesis hakkında",
                "c": "devlet ormanı statüsündeki yerler hariç, nerede olursa olsun, her türlü dikili ağaç, fidan veya bağ çubuğu hakkında",
                "d": "sulamaya, içme sularının sağlanmasına veya afetlerden korumaya yarayan tesisler hakkında",
                "e": "grev veya lokavt hallerinde işverenlerin veya işçilerin veya işveren veya işçi sendika veya konfederasyonlarının maliki olduğu veya kullanımında olan bina, tesis veya eşya hakkında",
                "f": "siyasi partilerin, kamu kurumu niteliğindeki meslek kuruluşlarının ve üst kuruluşlarının maliki olduğu veya kullanımında olan bina, tesis veya eşya hakkında",
                "g": "sona ermiş olsa bile, görevinden ötürü öç almak amacıyla bir kamu görevlisinin zararına olarak",
            }
            selected_bentler = [k for k in form_data.get("bent_152_1", []) if k in mapping]
            picks = [mapping[k] for k in selected_bentler]
            bent_text = self._join_with_and(picks)
            kod_text = "152/1-" + ".".join(selected_bentler) if selected_bentler else "152/1"
            birden_fazla_nitelikli = "kanunda öngörülen nitelikli hallerden birden fazlasının birlikte bulunması, " if len(selected_bentler) > 1 else ""
            giris = f"{roles['Sanığın']} <b>nitelikli mala zarar verme</b> suçunu işlediği sabit olmakla; "
            return self.render_form_template(
                template_id="mala_zarar/base_crime/152_1/v1",
                variables={
                    "{giris}": giris,
                    "{birden_fazla_nitelikli_hal}": birden_fazla_nitelikli,
                    "{sanığın}": roles["sanığın"],
                    "{kod_text}": kod_text,
                    "{teşdit_varsa}": tesdit,
                    "{ceza_metni}": ceza_metni,
                },
                fallback=(
                    "{giris}suçun işleniş biçimi, suçun işlendiği yer ve zaman, "
                    "suçun konusu ve önemi, {birden_fazla_nitelikli_hal}{sanığın} amaç ve saiki göz önüne alınarak "
                    "eylemine uyan TCK'nın {kod_text} maddesi uyarınca {teşdit_varsa}{ceza_metni}"
                ),
                group="Temel Suç",
                title="152/1",
                rules_ref="mala_zarar_152_1_base",
            )

        return self.render_form_template(
            template_id="mala_zarar/base_crime/151_1/v1",
            variables={
                "{Sanığın}": roles["Sanığın"],
                "{sanığın}": roles["sanığın"],
                "{teşdit_varsa}": tesdit,
                "{ceza_metni}": ceza_metni,
            },
            fallback=(
                "{Sanığın} mala zarar verme suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, "
                "{sanığın} amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 151/1 maddesi uyarınca {teşdit_varsa}{ceza_metni}"
            ),
            group="Temel Suç",
            title="151/1",
            rules_ref="mala_zarar_151_1_base",
        )

    def generate_qualified_sentence(self, qualified_data, penalty_result):
        code = qualified_data.get("code", "")
        ratio = self.format_ratio_with_kat(qualified_data.get("ratio", "1"))
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        ceza_metni = f"<b>{penalty_text} ile cezalandırılmasına,</b>"

        if code == "152/2":
            opts = qualified_data.get("sub_options", []) or []
            if opts:
                method_text = self._join_with_and(opts)
                code_text = self._get_152_2_code_text(opts)
                return self.render_form_template(
                    template_id="mala_zarar/qualified/152_2_bentli/v1",
                    variables={
                        "{yontem}": method_text,
                        "{kod}": code_text,
                        "{oran}": ratio,
                        "{ceza_metni}": ceza_metni,
                    },
                    fallback="Mala zarar verme suçunun {yontem} işlendiği anlaşılmakla; cezasında TCK'nın {kod} maddesi uyarınca {oran} oranında artırım yapılarak {ceza_metni}",
                    group="Nitelikli Haller",
                    title="152/2 (Bentli)",
                    rules_ref="mala_zarar_152_2_bentli",
                )
            return self.render_form_template(
                template_id="mala_zarar/qualified/152_2/v1",
                variables={
                    "{oran}": ratio,
                    "{ceza_metni}": ceza_metni,
                },
                fallback="Mala zarar verme suçunun TCK'nın 152/2 maddesinde sayılan yöntemlerle işlendiği anlaşılmakla; cezasında TCK'nın 152/2 maddesi uyarınca {oran} oranında artırım yapılarak {ceza_metni}",
                group="Nitelikli Haller",
                title="152/2",
                rules_ref="mala_zarar_152_2",
            )
        if code == "152/3":
            return self.render_form_template(
                template_id="mala_zarar/qualified/152_3/v1",
                variables={
                    "{oran}": ratio,
                    "{ceza_metni}": ceza_metni,
                },
                fallback=(
                    "Mala zarar verme suçunun işlenmesi sonucunda haberleşme, enerji ya da demiryolu veya havayolu ulaşımı alanında kamu hizmetinin geçici de olsa "
                    "aksadığı anlaşılmakla; cezasında TCK'nın 152/3 maddesi uyarınca {oran} oranında artırım yapılarak {ceza_metni}"
                ),
                group="Nitelikli Haller",
                title="152/3",
                rules_ref="mala_zarar_152_3",
            )
        return self.render_form_template(
            template_id="mala_zarar/qualified/fallback/v1",
            variables={
                "{kod}": code,
                "{ceza_metni}": ceza_metni,
            },
            fallback="Nitelikli hal ({kod}) uygulanarak {ceza_metni}",
            group="Nitelikli Haller",
            title="Fallback",
            rules_ref="mala_zarar_qualified_fallback",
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






