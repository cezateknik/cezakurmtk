#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from qt_compat import QCheckBox, QGroupBox, QHBoxLayout, QLabel, QLineEdit, QVBoxLayout, QWidget, QGridLayout
from data.suc_tanimlari import ORTAK_HUKUMLER
from forms.base_form import BaseCrimeForm


class UyusturucuTicaretiForm(BaseCrimeForm):
    def __init__(self, crime_data, calculator, parent=None):
        self.child_sale_cb = None
        self.ep_main_cb = None
        self.ep_192_3_ratio = None
        self.ep_192_3_option_checks = {}
        super().__init__(crime_data, calculator, parent)
        self._persist_188_1_template()

    def _roles(self):
        is_child = self.is_child_crime()
        return {
            "Sanigin": "Sanığın" if not is_child else "Adli süreçteki çocuğun",
            "sanigin": "sanığın" if not is_child else "adli süreçteki çocuğun",
            "Sanik": "Sanık" if not is_child else "Adli süreçteki çocuk",
        }

    def _normalize_188_1_template_text(self, template_id, text):
        text = text.replace(
            "{Sanigin} uyuşturucu veya uyarıcı maddeleri ruhsatsız veya ruhsata aykırı olarak imal, ithal veya ihraç etmek suretiyle "
            "{crime_name_bold} suçunu işlediği sabit olmakla;",
            "{Sanigin} <b>uyuşturucu veya uyarıcı madde imal ve ticareti</b> "
            "suçunu işlediği sabit olmakla;",
        )
        text = text.replace(
            "{Sanığın} <b>{suc_adi}</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, "
            "suçun konusu ve önemi, {sanığın} amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın {kanun_maddesi} uyarınca {ceza_metni}",
            "{Sanigin} <b>uyuşturucu veya uyarıcı madde imal ve ticareti</b> "
            "suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, "
            "{sanigin} amaç ve saiki, uyuşturucu maddenin miktarı göz önüne alınarak eylemine uyan TCK'nın 188/1 maddesi "
            "uyarınca {teşdit_varsa}{ceza_metni}",
        )
        return text

    def _persist_188_1_template(self):
        self._persist_template_normalization(
            [
                "uyusturucu_ticareti/base_crime/188_1/v1",
                "uyusturucu_veya_uyarici_madde_ticareti_yapma/base_crime/188_1/v1",
            ],
            self._normalize_188_1_template_text,
        )

    def update_special_conditions(self):
        while self.special_conditions_layout.count():
            child = self.special_conditions_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        self.child_sale_cb = None

        if self.article_combo.currentData() != "188/3":
            return

        box = QGroupBox("188/3 Özel Durum")
        lay = QVBoxLayout(box)
        self.child_sale_cb = QCheckBox("Satılan/verilen kişinin çocuk olması (hapis alt sınırı 15 yıl)")
        self.child_sale_cb.stateChanged.connect(self.on_child_sale_changed)
        self.child_sale_cb.stateChanged.connect(self._emit_form_changed)
        lay.addWidget(self.child_sale_cb)
        self.special_conditions_layout.addWidget(box)

    def on_child_sale_changed(self, state):
        """188/3 çocuk özel durumunda ceza miktarını eşzamanlı güncelle."""
        try:
            if not self.child_sale_cb:
                return
            if self.child_sale_cb.isChecked():
                child_min = self.penalty_duration_registry.get_duration(
                    self.crime_name, "188/3__cocuga_alt_sinir"
                )
                self._set_numeric_input(self.year_spin, child_min.get("yil", 15))
                self._set_numeric_input(self.month_spin, child_min.get("ay", 0))
                self._set_numeric_input(self.day_spin, child_min.get("gun", 0))
            else:
                self.load_default_values()
        except Exception as e:
            print(f"Hata: {e}")

    def get_form_data(self):
        data = super().get_form_data()
        data["child_sale_for_188_3"] = bool(self.child_sale_cb and self.child_sale_cb.isChecked())
        return data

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

    def create_qualified_circumstances(self, parent_layout):
        """188/4-a alt seçeneklerini taşma yapmadan alt alta göster."""
        if not self.crime_data.get("nitelikli_haller"):
            return

        madde_ref = self.crime_data.get("nitelikli_haller_madde", f"{self.crime_data['madde']}/3")
        qualified_group = QGroupBox(f"Nitelikli Haller ({madde_ref})")
        qualified_layout = QVBoxLayout(qualified_group)
        qualified_layout.setSpacing(8)

        for nitelik in self.crime_data["nitelikli_haller"]:
            row_widget = QWidget()
            row_layout = QVBoxLayout(row_widget)
            row_layout.setContentsMargins(0, 0, 0, 0)
            row_layout.setSpacing(4)

            cb = QCheckBox(nitelik["label"])
            cb.stateChanged.connect(self.on_penalty_adjustment_changed)

            ratio_edit = QLineEdit(self.get_ratio_default(f"qualified:{nitelik['kod']}", nitelik["varsayilan_oran"]))
            ratio_edit.setMaximumWidth(60)
            ratio_edit.textChanged.connect(self.on_penalty_adjustment_changed)

            h_layout = QHBoxLayout()
            h_layout.addWidget(cb)
            h_layout.addStretch()
            h_layout.addWidget(QLabel("Oran:"))
            h_layout.addWidget(ratio_edit)
            tip_raw = str(nitelik.get("tip", "")).strip().lower()
            if tip_raw:
                tip_text = "Artırım" if tip_raw == "artırım" else "İndirim" if tip_raw == "indirim" else tip_raw.title()
                h_layout.addWidget(QLabel(f"({tip_text})"))
            row_layout.addLayout(h_layout)

            note_text = self._normalize_change_note(str(nitelik.get("degisiklik_notu", "") or nitelik.get("uyari_notu", "")).strip())
            if note_text:
                note_label = QLabel(f"⚠️ {note_text}")
                note_label.setStyleSheet("color: #856404; font-size: 10px;")
                note_label.setWordWrap(True)
                note_label.setVisible(False)
                row_layout.addWidget(note_label)
                cb.toggled.connect(note_label.setVisible)
                self.qualified_notice_labels[nitelik["kod"]] = note_label

            if "secenekler" in nitelik:
                sub_widget = QWidget()
                sub_layout = QGridLayout(sub_widget)
                sub_layout.setContentsMargins(30, 0, 0, 0)
                sub_layout.setHorizontalSpacing(12)
                sub_layout.setVerticalSpacing(4)
                sub_checkboxes = {}
                for idx, secenek in enumerate(nitelik["secenekler"]):
                    sub_cb = QCheckBox(secenek)
                    sub_cb.stateChanged.connect(self._emit_form_changed)
                    row = idx // 2
                    col = idx % 2
                    sub_layout.addWidget(sub_cb, row, col)
                    sub_checkboxes[secenek] = sub_cb
                row_layout.addWidget(sub_widget)
                self.qualified_sub_options[nitelik["kod"]] = sub_checkboxes
                cb.stateChanged.connect(lambda state, w=sub_widget: w.setVisible(state == 2))
                sub_widget.setVisible(False)

            self.qualified_checkboxes[nitelik["kod"]] = cb
            self.qualified_ratios[nitelik["kod"]] = ratio_edit
            self.qualified_meta[nitelik["kod"]] = nitelik
            self.qualified_row_widgets[nitelik["kod"]] = row_widget
            qualified_layout.addWidget(row_widget)

        parent_layout.addWidget(qualified_group)
        self.update_qualified_visibility()

    def get_common_provisions(self):
        provisions = super().get_common_provisions()
        if not (self.ep_main_cb and self.ep_main_cb.isChecked()):
            return provisions
        selected = []
        for key, cb in self.ep_192_3_option_checks.items():
            if cb.isChecked():
                selected.append(key)
        provisions.append({
            "key": "etkin_pismanlik_192_3",
            "ratio": self.ep_192_3_ratio.text(),
            "sub_option": {"selected": selected},
        })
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

    def _has_combined_188_4(self, form_data):
        quals = list(form_data.get("qualified_circumstances", []))
        has_4a = any(q.get("code") == "188/4-a" for q in quals)
        has_4b = any(q.get("code") == "188/4-b" for q in quals)
        return has_4a and has_4b

    def calculate_penalty(self):
        try:
            form_data = self.get_form_data()
            base_penalty = form_data["penalty"].copy()
            takdiri_selected = any(
                str(prov.get("key")) == "takdiri_indirim"
                for prov in form_data.get("common_provisions", [])
            )

            if form_data.get("article") == "188/3" and form_data.get("child_sale_for_188_3"):
                total_days = base_penalty.get("years", 0) * 360 + base_penalty.get("months", 0) * 30 + base_penalty.get("days", 0)
                child_min = self.penalty_duration_registry.get_duration(
                    self.crime_name, "188/3__cocuga_alt_sinir"
                )
                min_days = (
                    child_min.get("yil", 15) * 360
                    + child_min.get("ay", 0) * 30
                    + child_min.get("gun", 0)
                )
                if total_days < min_days:
                    base_penalty["years"] = child_min.get("yil", 15)
                    base_penalty["months"] = child_min.get("ay", 0)
                    base_penalty["days"] = child_min.get("gun", 0)

            adjustments = []

            for intent in form_data.get("intent_provisions", []):
                adjustments.append({
                    "type": "decrease" if intent.get("adjustment_type") == "indirim" else "increase",
                    "ratio": intent.get("ratio", "0"),
                    "description": "Olası Kast" if intent.get("type") == "olasi_kast" else "Bilinçli Taksir",
                })

            quals = list(form_data.get("qualified_circumstances", []))
            has_4a = any(q.get("code") == "188/4-a" for q in quals)
            has_4b = any(q.get("code") == "188/4-b" for q in quals)
            if has_4a and has_4b:
                ratio_4a = next((q.get("ratio", "1/2") for q in quals if q.get("code") == "188/4-a"), "1/2")
                adjustments.append({
                    "type": "increase",
                    "ratio": ratio_4a,
                    "description": "Nitelikli hal (188/4-a+b)",
                })
                quals = [q for q in quals if q.get("code") not in ("188/4-a", "188/4-b")]
            adjustments.extend(self.get_ordered_qualified_adjustments(quals))

            for prov in self.get_ordered_common_provisions(form_data.get("common_provisions", [])):
                key = prov.get("key")
                if key == "etkin_pismanlik_192_3":
                    adjustments.append({
                        "type": "decrease",
                        "ratio": prov.get("ratio", "1/2"),
                        "description": "Etkin Pişmanlık (TCK 192/3)",
                    })
                    continue
                if key == "basit_yargilama_usulu":
                    adjustments.append({
                        "type": "decrease",
                        "ratio": prov.get("ratio", "1/4"),
                        "description": "Basit Yargılama Usulü (CMK 251/3)",
                    })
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

    def _humanize_desc(self, desc):
        text = str(desc or "")
        text = text.replace("(188/5-birlikte)", "(188/5)")
        text = text.replace("(188/5-orgut)", "(188/5)")
        text = text.replace("(188/4-a+b)", "(188/4-a.b)")
        return text

    def generate_base_sentence(self, form_data, penalty_result):
        article = form_data.get("article", "188/1")
        roles = self._roles()
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        tesdit = self.get_tesdit_or_takdiren(form_data)
        ceza_metni = f"<b>{penalty_text} ile cezalandırılmasına,</b>"
        has_188_6 = any(q.get("code") == "188/6" for q in form_data.get("qualified_circumstances", []))
        crime_name_bold = (
            "<b>uyuşturucu etki doğuran madde ticareti yapma</b>"
            if has_188_6 else
            "<b>uyuşturucu veya uyarıcı madde ticareti yapma</b>"
        )
        combined_188_4_note = (
            " eylemde TCK'nın 188/4-a ve 188/4-b bentlerindeki nitelikli hallerin birlikte bulunduğu da gözetilerek"
            if self._has_combined_188_4(form_data) else ""
        )

        if article == "188/3":
            if form_data.get("child_sale_for_188_3"):
                return self.render_form_template(
                    template_id="uyusturucu_ticareti/base_crime/188_3_cocuk/v1",
                    variables={
                        "{Sanigin}": roles["Sanigin"],
                        "{crime_name_bold}": crime_name_bold,
                        "{sanigin}": roles["sanigin"],
                        "{combined_188_4_note}": combined_188_4_note,
                        "{teşdit_varsa}": tesdit,
                        "{ceza_metni}": ceza_metni,
                    },
                    fallback=(
                        "{Sanigin} <b>çocuğa</b> yönelik {crime_name_bold} suçunu işlediği sabit olmakla; "
                        "suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, {sanigin} amaç ve saiki, uyuşturucu maddenin miktarı göz önüne alınarak"
                        "{combined_188_4_note} eylemine uyan TCK'nın 188/3-2.cümle uyarınca {teşdit_varsa}{ceza_metni}"
                    ),
                    group="Temel Suç",
                    title="188/3 - Çocuk",
                    rules_ref="uyusturucu_188_3_cocuk_base",
                )
            return self.render_form_template(
                template_id="uyusturucu_ticareti/base_crime/188_3/v1",
                variables={
                    "{Sanigin}": roles["Sanigin"],
                    "{crime_name_bold}": crime_name_bold,
                    "{sanigin}": roles["sanigin"],
                    "{combined_188_4_note}": combined_188_4_note,
                    "{teşdit_varsa}": tesdit,
                    "{ceza_metni}": ceza_metni,
                },
                fallback=(
                    "{Sanigin} {crime_name_bold} suçunu işlediği sabit olmakla; "
                    "suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, {sanigin} amaç ve saiki, uyuşturucu maddenin miktarı göz önüne alınarak"
                    "{combined_188_4_note} eylemine uyan TCK'nın 188/3 maddesi uyarınca {teşdit_varsa}{ceza_metni}"
                ),
                group="Temel Suç",
                title="188/3",
                rules_ref="uyusturucu_188_3_base",
            )
        if article == "188/7":
            return self.render_form_template(
                template_id="uyusturucu_ticareti/base_crime/188_7/v1",
                variables={
                    "{Sanigin}": roles["Sanigin"],
                    "{crime_name_bold}": crime_name_bold,
                    "{sanigin}": roles["sanigin"],
                    "{combined_188_4_note}": combined_188_4_note,
                    "{teşdit_varsa}": tesdit,
                    "{ceza_metni}": ceza_metni,
                },
                fallback=(
                    "{Sanigin} uyuşturucu veya uyarıcı madde üretiminde kullanılan ve ithal veya imali resmi makamların iznine bağlı olan maddeyi ülkeye ithal etmek, imal etmek, "
                    "satmak, satın almak, sevk etmek, nakletmek, depolamak veya ihraç etmek suretiyle {crime_name_bold} suçunu işlediği sabit olmakla; "
                    "suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, {sanigin} amaç ve saiki, uyuşturucu maddenin miktarı göz önüne alınarak"
                    "{combined_188_4_note} eylemine uyan TCK'nın 188/7 maddesi uyarınca {teşdit_varsa}{ceza_metni}"
                ),
                group="Temel Suç",
                title="188/7",
                rules_ref="uyusturucu_188_7_base",
            )
        return self.render_form_template(
            template_id="uyusturucu_ticareti/base_crime/188_1/v1",
            variables={
                "{Sanigin}": roles["Sanigin"],
                "{sanigin}": roles["sanigin"],
                "{combined_188_4_note}": combined_188_4_note,
                "{teşdit_varsa}": tesdit,
                "{ceza_metni}": ceza_metni,
            },
            fallback=(
                "{Sanigin} <b>uyuşturucu veya uyarıcı madde imal ve ticareti</b> "
                "suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, "
                "suçun konusu ve önemi, {sanigin} amaç ve saiki, uyuşturucu maddenin miktarı göz önüne alınarak{combined_188_4_note} eylemine uyan "
                "TCK'nın 188/1 maddesi uyarınca {teşdit_varsa}{ceza_metni}"
            ),
            group="Temel Suç",
            title="188/1",
            rules_ref="uyusturucu_188_1_base",
        )

    def generate_qualified_sentence(self, qualified_data, penalty_result):
        code = qualified_data.get("code", "")
        ratio = self.format_ratio_with_kat(qualified_data.get("ratio", "1/2"))
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        ceza_metni = f"<b>{penalty_text} ile cezalandırılmasına,</b>"
        display_code = "188/5" if code in ("188/5-birlikte", "188/5-orgut") else ("188/4-a.b" if code == "188/4-a+b" else code)
        selected_types = list(qualified_data.get("sub_options", []) or [])

        def _join_types(values):
            if len(values) >= 3:
                return ", ".join(values[:-1]) + " ve " + values[-1]
            if len(values) == 2:
                return " ve ".join(values)
            if len(values) == 1:
                return values[0]
            return ""

        drug_types_text = _join_types(selected_types)
        has_selected_types = bool(drug_types_text)
        drug_types_bold = f"<b>{drug_types_text}</b>" if has_selected_types else ""

        mapping = {
            "188/4-a+b": (
                f"Uyuşturucu maddenin {drug_types_bold} olması ve fiilin 188/4-b kapsamında belirtilen yerlerde işlendiği anlaşıldığından"
                if has_selected_types else
                "Uyuşturucu maddenin 188/4-a kapsamında olup, fiilin 188/4-b kapsamında belirtilen yerlerde işlendiği anlaşıldığından"
            ),
            "188/4-a": (
                f"Uyuşturucu maddenin {drug_types_bold} olması nedeniyle"
                if has_selected_types else
                "Uyuşturucu maddenin 188/4-a kapsamında sayılan maddelerden olduğu anlaşıldığından"
            ),
            "188/4-b": "Suçun TCK'nın 188/4-b maddesinde belirtilen yerlere iki yüz metreden yakın mesafedeki umuma açık yerde işlendiği anlaşıldığından",
            "188/5-birlikte": "Suçun üç veya daha fazla kişi tarafından birlikte işlendiği anlaşıldığından",
            "188/5-orgut": "Suçun örgüt faaliyeti çerçevesinde işlendiği anlaşıldığından",
            "188/6": "Suça konu maddenin üretimi resmi makamların iznine veya satışı yetkili tabip tarafından düzenlenen reçeteye bağlı olan ve uyuşturucu veya uyarıcı madde etkisi doğuran maddelere ilişkin olduğu anlaşıldığından",
            "188/8": "Suçun 188/8 kapsamında sayılan kişi tarafından işlendiği anlaşıldığından",
            "297/1-2.cümle_44": "İnfaz kurumuna veya tutukevine yasak eşya sokmak ayrı bir suç oluşturduğundan",
        }
        base_clause = mapping.get(code, "Nitelikli halin varlığı anlaşıldığından")
        if code == "297/1-2.cümle_44":
            return self.render_form_template(
                template_id="uyusturucu_ticareti/qualified/297_1_2_cumle_44/v1",
                variables={
                    "{oran}": ratio,
                    "{ceza_metni}": ceza_metni,
                },
                fallback=(
                    "İnfaz kurumuna veya tutukevine yasak eşya sokmak ayrı bir suç oluşturduğundan "
                    "TCK 297/1-2. cümlesi ve TCK 44 maddesi uyarınca fikri içtima hükümlerine göre belirlenen "
                    "yukarıdaki cezanın {oran} oranında artırılarak {ceza_metni}"
                ),
                group="Nitelikli Haller",
                title="297/1-2.cümle, 44",
                rules_ref="uyusturucu_qualified_297_1_2_44",
            )
        if code == "188/6":
            return self.render_form_template(
                template_id=f"uyusturucu_ticareti/qualified/{code.replace('/', '_').replace('-', '_')}/v1",
                variables={
                    "{base_clause}": base_clause,
                    "{display_code}": display_code,
                    "{oran}": ratio,
                    "{ceza_metni}": ceza_metni,
                },
                fallback="{base_clause}; cezasında TCK'nın {display_code} maddesi uyarınca {oran} oranında indirim yapılarak {ceza_metni}",
                group="Nitelikli Haller",
                title=code,
                rules_ref="uyusturucu_qualified_sentence",
            )
        return self.render_form_template(
            template_id=f"uyusturucu_ticareti/qualified/{code.replace('/', '_').replace('-', '_')}/v1",
            variables={
                "{base_clause}": base_clause,
                "{display_code}": display_code,
                "{oran}": ratio,
                "{ceza_metni}": ceza_metni,
            },
            fallback="{base_clause}; cezasında TCK'nın {display_code} maddesi uyarınca {oran} oranında artırım yapılarak {ceza_metni}",
            group="Nitelikli Haller",
            title=code,
            rules_ref="uyusturucu_qualified_sentence",
        )

    def generate_etkin_192_1_sentence(self):
        roles = self._roles()
        return self.render_form_template(
            template_id="uyusturucu_ticareti/provision/192_1/v1",
            variables={
                "{Sanigin}": roles["Sanigin"],
            },
            fallback=(
                "{Sanigin} resmi makamlar tarafından haber alınmadan önce suç ortaklarını ve uyuşturucu veya uyarıcı maddelerin saklandığı veya imal edildiği yerleri merciine "
                "haber verip, verilen bilginin suç ortaklarının yakalanmasını veya uyuşturucu/uyarıcı maddenin ele geçirilmesini sağladığı anlaşılmakla; "
                "TCK'nın 192/1 maddesi uyarınca <b>CEZAYA HÜKMOLUNMAMASINA,</b>"
            ),
            group="Ortak Hükümler",
            title="Etkin Pişmanlık (192/1)",
            rules_ref="uyusturucu_192_1_etkin",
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
            template_id="uyusturucu_ticareti/provision/192_3/v1",
            variables={
                "{Sanigin}": roles["Sanigin"],
                "{scope_text}": scope_text,
                "{oran}": self.format_ratio_with_kat(ratio),
                "{ceza_metni}": f"<b>{penalty_text} ile cezalandırılmasına,</b>",
            },
            fallback=(
                "{Sanigin} suç haber alındıktan sonra gönüllü olarak {scope_text} hizmet ve yardım ederek etkin pişmanlık gösterdiği anlaşılmakla; "
                "yardımın niteliği de dikkate alınarak TCK'nın 192/3 maddesi uyarınca takdiren {oran} oranında indirim yapılarak {ceza_metni}"
            ),
            group="Ortak Hükümler",
            title="Etkin Pişmanlık (192/3)",
            rules_ref="uyusturucu_192_3_etkin",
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
                human_desc = self._humanize_desc(desc)

                if self._append_yas_kucuklugu_cap_part(parts, desc, step_penalty):
                    continue

                if "Olası Kast" in desc or "Bilinçli Taksir" in desc:
                    intent_data = {"type": "olasi_kast" if "Olası Kast" in desc else "bilinçli_taksir", "ratio": step.get("ratio", "1/3")}
                    txt = self.generate_intent_sentence(intent_data, {"final_penalty": step_penalty})
                    if txt:
                        parts.append({"type": "intent", "text": txt, "description": human_desc, "penalty": step_penalty.copy()})
                    continue

                if "Nitelikli hal" in desc:
                    code = desc.split("(")[-1].rstrip(")")
                    qual = self._find_qualified(form_data, code)
                    if code == "188/4-a+b" and not qual:
                        source_4a = self._find_qualified(form_data, "188/4-a") or {}
                        qual = {
                            "code": "188/4-a+b",
                            "ratio": step.get("ratio", "1/2"),
                            "sub_options": source_4a.get("sub_options", []),
                        }
                    if qual:
                        txt = self.generate_qualified_sentence(qual, {"final_penalty": step_penalty})
                        parts.append({"type": "qualified", "text": txt, "description": human_desc, "penalty": step_penalty.copy()})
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
                    parts.append({"type": "provision", "text": txt, "description": human_desc, "penalty": step_penalty.copy()})
                    continue

                if "Basit Yargılama Usulü" in desc:
                    txt = self.generate_provision_sentence({"key": "basit_yargilama_usulu", "ratio": step.get("ratio", "1/4")}, {"final_penalty": step_penalty})
                    if txt:
                        parts.append({"type": "provision", "text": txt, "description": human_desc, "penalty": step_penalty.copy()})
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
                            parts.append({"type": "provision", "text": txt, "description": human_desc, "penalty": step_penalty.copy()})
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









