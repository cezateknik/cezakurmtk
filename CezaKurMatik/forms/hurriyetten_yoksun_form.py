#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from qt_compat import QLabel, QCheckBox, QGroupBox, QVBoxLayout, QHBoxLayout, QLineEdit, QWidget
from data.suc_tanimlari import ORTAK_HUKUMLER
from forms.base_form import BaseCrimeForm


class HurriyettenYoksunForm(BaseCrimeForm):
    def __init__(self, crime_data, calculator, parent=None):
        self.cebir_cb = None
        self.tehdit_cb = None
        self.hile_cb = None
        self.qual_1093_family_checks = {}
        self.qual_1093_victim_checks = {}
        super().__init__(crime_data, calculator, parent)
        self._normalize_1092_template_persist()

    def _normalize_1092_template_text(self, text):
        s = str(text or "")
        s = s.replace(
            "{Sanığın} {islenis} suretiyle mağduru hürriyetinden yoksun bıraktığı anlaşılmakla; bu suretle kişiyi "
            "hürriyetinden yoksun kılma suçunu işlediği sabit olmakla,",
            "{Sanığın}, {suc_ifadesi} suçunu işlediği sabit olmakla,",
        )
        s = s.replace(
            "{Sanığın} {islenis} suretiyle mağduru hürriyetinden yoksun bıraktığı anlaşılmakla; bu suretle kişiyi hürriyetinden yoksun kılma suçunu işlediği sabit olmakla,",
            "{Sanığın}, {suc_ifadesi} suçunu işlediği sabit olmakla,",
        )
        s = s.replace("{islenis} suretiyle kişiyi hürriyetinden yoksun kılma", "{suc_ifadesi}")
        s = s.replace("{islenis} suretiyle", "{suc_ifadesi}")
        s = s.replace("{islenis}", "{suc_ifadesi}")
        return s

    def _normalize_1092_template_persist(self):
        self._persist_template_normalization("hurriyetten_yoksun/base_crime/109_2/v1", self._normalize_1092_template_text)

    def update_special_conditions(self):
        while self.special_conditions_layout.count():
            child = self.special_conditions_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        self.cebir_cb = None
        self.tehdit_cb = None
        self.hile_cb = None

        if self.article_combo.currentData() != "109/2":
            return

        self.special_conditions_layout.addWidget(QLabel("İşleniş Şekli:"))
        self.cebir_cb = QCheckBox("Cebir")
        self.tehdit_cb = QCheckBox("Tehdit")
        self.hile_cb = QCheckBox("Hile")
        self.cebir_cb.stateChanged.connect(self._emit_form_changed)
        self.tehdit_cb.stateChanged.connect(self._emit_form_changed)
        self.hile_cb.stateChanged.connect(self._emit_form_changed)
        self.special_conditions_layout.addWidget(self.cebir_cb)
        self.special_conditions_layout.addWidget(self.tehdit_cb)
        self.special_conditions_layout.addWidget(self.hile_cb)

    def create_common_provisions(self, parent_layout):
        """Ortak hükümler (TCK 61) + forma özel Etkin Pişmanlık (TCK 110)."""
        common_group = QGroupBox("Ortak Hükümler")
        common_layout = QVBoxLayout(common_group)
        common_layout.setSpacing(12)

        if self.crime_data.get("tesebbüs", False):
            self.create_common_provision_item(
                common_layout, "tesebbüs", ORTAK_HUKUMLER["tesebbüs"]
            )

        if self.crime_data.get("zincirleme_suc", False):
            self.create_zincirleme_suc_item(common_layout)

        self.create_haksiz_tahrik_item(common_layout)
        self.create_yas_kucuklugu_item(common_layout)

        # Yaş Küçüklüğü'nden hemen sonra, Takdiri İndirim'den önce
        self.create_common_provision_item(
            common_layout,
            "etkin_pismanlik_110",
            {"label": "Etkin Pişmanlık (TCK m.110)", "varsayilan_oran": "1/2", "tip": "indirim"},
        )

        if self.crime_data.get("takdiri_indirim", False):
            self.create_takdiri_indirim_item(common_layout)
            self.create_basit_yargilama_item(common_layout)

        parent_layout.addWidget(common_group)

    def _get_short_option_label(self, full_text):
        mapping = {
            "birden fazla kişi tarafından birlikte": "birden fazla kişiyle",
            "kamu görevinin sağladığı nüfuz kötüye kullanılmak suretiyle": "nüfuzu kötüye kullanmak suretiyle",
            "çocuğa ya da beden veya ruh bakımından kendini savunamayacak durumda bulunan kişiye karşı": "çocuğa veya kendini savunamayacak kişiye karşı",
        }
        return mapping.get(full_text, full_text)

    def _get_1093_option_label(self, full_text):
        code_map = {
            "silahla": "109/3-a",
            "birden fazla kişi tarafından birlikte": "109/3-b",
            "kişinin yerine getirdiği kamu görevi nedeniyle": "109/3-c",
            "kamu görevinin sağladığı nüfuz kötüye kullanılmak suretiyle": "109/3-d",
            "üstsoy, altsoy, eş veya boşandığı eşe karşı": "109/3-e",
            "üstsoya karşı": "109/3-e",
            "altsoya karşı": "109/3-e",
            "eşe karşı": "109/3-e",
            "boşandığı eşe karşı": "109/3-e",
            "çocuğa ya da beden veya ruh bakımından kendini savunamayacak durumda bulunan kişiye karşı": "109/3-f",
            "çocuğa karşı": "109/3-f",
            "beden veya ruh bakımından kendini savunamayacak durumda bulunan kişiye karşı": "109/3-f",
        }
        label = self._get_short_option_label(full_text)
        code = code_map.get(full_text)
        return f"{label} ({code})" if code else label

    def create_qualified_circumstances(self, parent_layout):
        """109/3 için ana seçenekler + ilgili kalemlerde alt seçenekler."""
        if not self.crime_data.get("nitelikli_haller"):
            return

        self.qual_1093_family_checks = {}
        self.qual_1093_victim_checks = {}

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

            ratio_edit = QLineEdit(nitelik["varsayilan_oran"])
            ratio_edit.setMaximumWidth(60)
            ratio_edit.textChanged.connect(self.on_penalty_adjustment_changed)

            h_layout = QHBoxLayout()
            h_layout.addWidget(cb)
            h_layout.addStretch()
            h_layout.addWidget(QLabel("Oran:"))
            h_layout.addWidget(ratio_edit)
            row_layout.addLayout(h_layout)

            if nitelik.get("kod") == "109/3":
                sub_widget = QWidget()
                sub_layout = QVBoxLayout(sub_widget)
                sub_layout.setContentsMargins(30, 0, 0, 0)
                sub_layout.setSpacing(4)

                sub_checkboxes = {}

                # Ana seçenekler (eski düzen korunur)
                parent_family_text = "üstsoy, altsoy, eş veya boşandığı eşe karşı"
                parent_victim_text = "çocuğa ya da beden veya ruh bakımından kendini savunamayacak durumda bulunan kişiye karşı"
                main_options = [
                    "silahla",
                    "birden fazla kişi tarafından birlikte",
                    "kişinin yerine getirdiği kamu görevi nedeniyle",
                    "kamu görevinin sağladığı nüfuz kötüye kullanılmak suretiyle",
                    parent_family_text,
                    parent_victim_text,
                ]

                for opt_text in main_options:
                    parent_cb = QCheckBox(self._get_1093_option_label(opt_text))
                    parent_cb.stateChanged.connect(self._emit_form_changed)
                    sub_layout.addWidget(parent_cb)
                    sub_checkboxes[opt_text] = parent_cb

                    if opt_text == parent_family_text:
                        # 109/3-e alt seçenekleri, ebeveynin hemen altında
                        family_widget = QWidget()
                        family_layout = QVBoxLayout(family_widget)
                        family_layout.setContentsMargins(20, 0, 0, 0)
                        family_layout.setSpacing(3)
                        family_map = [
                            ("üstsoya karşı", "üstsoya karşı"),
                            ("altsoya karşı", "altsoya karşı"),
                            ("eşe karşı", "eşe karşı"),
                            ("boşandığı eşe karşı", "boşandığı eşe karşı"),
                        ]
                        family_children_checks = []
                        for key_text, label_text in family_map:
                            child_cb = QCheckBox(self._get_1093_option_label(label_text))
                            child_cb.stateChanged.connect(self._emit_form_changed)
                            family_layout.addWidget(child_cb)
                            sub_checkboxes[key_text] = child_cb
                            family_children_checks.append(child_cb)
                            if key_text == "boşandığı eşe karşı":
                                note_text = self._normalize_change_note(
                                    "Değişiklik bendi: 08/07/2021 t. 7331 s. K. m.9"
                                )
                                note_label = QLabel(f"⚠️ {note_text}")
                                note_label.setStyleSheet("color: #856404; font-size: 10px;")
                                note_label.setWordWrap(True)
                                note_label.setVisible(False)
                                family_layout.addWidget(note_label)
                                child_cb.toggled.connect(note_label.setVisible)
                        sub_layout.addWidget(family_widget)
                        parent_cb.stateChanged.connect(lambda state, w=family_widget: w.setVisible(state == 2))
                        parent_cb.stateChanged.connect(
                            lambda state, checks=family_children_checks: [c.setChecked(False) for c in checks] if state != 2 else None
                        )
                        family_widget.setVisible(False)

                    if opt_text == parent_victim_text:
                        # 109/3-f alt seçenekleri, ebeveynin hemen altında
                        victim_widget = QWidget()
                        victim_layout = QVBoxLayout(victim_widget)
                        victim_layout.setContentsMargins(20, 0, 0, 0)
                        victim_layout.setSpacing(3)
                        victim_map = [
                            ("çocuğa karşı", "çocuğa karşı"),
                            ("beden veya ruh bakımından kendini savunamayacak durumda bulunan kişiye karşı", "beden veya ruh bakımından kendini savunamayacak durumda bulunan kişiye karşı"),
                        ]
                        victim_children_checks = []
                        for key_text, label_text in victim_map:
                            child_cb = QCheckBox(self._get_1093_option_label(label_text))
                            child_cb.stateChanged.connect(self._emit_form_changed)
                            victim_layout.addWidget(child_cb)
                            sub_checkboxes[key_text] = child_cb
                            victim_children_checks.append(child_cb)
                        sub_layout.addWidget(victim_widget)
                        parent_cb.stateChanged.connect(lambda state, w=victim_widget: w.setVisible(state == 2))
                        parent_cb.stateChanged.connect(
                            lambda state, checks=victim_children_checks: [c.setChecked(False) for c in checks] if state != 2 else None
                        )
                        victim_widget.setVisible(False)

                row_layout.addWidget(sub_widget)
                self.qualified_sub_options[nitelik["kod"]] = sub_checkboxes

                cb.stateChanged.connect(lambda state, w=sub_widget: w.setVisible(state == 2))
                sub_widget.setVisible(False)

            elif "secenekler" in nitelik:
                sub_widget = QGroupBox("Alt Seçenekler")
                sub_layout = QVBoxLayout(sub_widget)
                sub_layout.setContentsMargins(12, 8, 8, 8)
                sub_layout.setSpacing(4)

                sub_checkboxes = {}
                for full_option in nitelik["secenekler"]:
                    short_label = self._get_short_option_label(full_option)
                    sub_cb = QCheckBox(short_label)
                    sub_cb.stateChanged.connect(self._emit_form_changed)
                    sub_layout.addWidget(sub_cb)
                    # Hükme giden değer olarak uzun (kanundaki) metni koru
                    sub_checkboxes[full_option] = sub_cb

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

    def get_form_data(self):
        data = super().get_form_data()
        if data.get("article") == "109/2":
            selected = []
            if self.cebir_cb and self.cebir_cb.isChecked():
                selected.append("cebir")
            if self.tehdit_cb and self.tehdit_cb.isChecked():
                selected.append("tehdit")
            if self.hile_cb and self.hile_cb.isChecked():
                selected.append("hile")
            data["islenis_sekilleri"] = selected
        return data

    def _find_qualified(self, form_data, code):
        for qual in form_data.get("qualified_circumstances", []):
            if qual.get("code") == code:
                return qual
        return None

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

            qual_1093 = self._find_qualified(form_data, "109/3")
            qual_1095 = self._find_qualified(form_data, "109/5")
            if qual_1093:
                adjustments.append({
                    "type": "increase",
                    "ratio": qual_1093.get("ratio", "1"),
                    "description": "Nitelikli hal (109/3)",
                })
            if qual_1095:
                adjustments.append({
                    "type": "increase",
                    "ratio": qual_1095.get("ratio", "1/2"),
                    "description": "Nitelikli hal (109/5)",
                })

            for prov in self.get_ordered_common_provisions(form_data.get("common_provisions", [])):
                if prov.get("key") == "etkin_pismanlik_110":
                    adjustments.append({
                        "type": "decrease",
                        "ratio": prov.get("ratio", "1/2"),
                        "description": "Etkin Pişmanlık (TCK 110/1)",
                    })
                    continue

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
                    sub_option = str(prov.get("sub_option", ""))
                    if "Uygulanmasın" in sub_option:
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
            return {
                "final_penalty": {"years": 0, "months": 0, "days": 0, "fine": 0},
                "calculation_steps": [],
            }

    def get_ordered_common_provisions(self, common_provisions):
        """Forma özel sıra: Yaş Küçüklüğü -> Etkin Pişmanlık (110) -> Takdiri İndirim."""
        order_map = {
            "tesebbüs": 10,
            "tesebbus": 10,
            "zincirleme_suc": 30,
            "haksiz_tahrik": 40,
            "yas_kucuklugu": 50,
            "etkin_pismanlik_110": 55,
            "takdiri_indirim": 80,
            "basit_yargilama_usulu": 90,
        }
        return sorted(list(common_provisions or []), key=lambda p: order_map.get(p.get("key"), 999))

    def _join_islenis(self, values):
        if len(values) >= 3:
            return ", ".join(values[:-1]) + " ve " + values[-1]
        if len(values) == 2:
            return " ve ".join(values)
        if len(values) == 1:
            return values[0]
        return "cebir, tehdit veya hile"

    def generate_base_sentence(self, form_data, penalty_result):
        article = form_data.get("article")
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        is_child = self.is_child_crime()
        sanigin = "Sanığın" if not is_child else "Adli süreçteki çocuğun"
        sanigin_l = "sanığın" if not is_child else "adli süreçteki çocuğun"
        birden_fazla_nitelikli_hal = ""
        if self._should_include_multi_qualified_clause(form_data):
            birden_fazla_nitelikli_hal = "kanunda öngörülen nitelikli hallerden birden fazlasının birlikte bulunması, "
        tesdit_varsa = self.get_tesdit_or_takdiren(form_data)
        ceza_metni = f"<b>{penalty_text} ile cezalandırılmasına,</b>"

        if article == "109/1":
            sentence = self.render_form_template(
                template_id="hurriyetten_yoksun/base_crime/109_1/v1",
                variables={
                    "{Sanığın}": sanigin,
                    "{sanığın}": sanigin_l,
                    "{birden_fazla_nitelikli_hal}": birden_fazla_nitelikli_hal,
                    "{teşdit_varsa}": tesdit_varsa,
                    "{ceza_metni}": ceza_metni,
                },
                fallback=(
                    "{Sanığın} kişiyi hürriyetinden yoksun kılma suçunu işlediği sabit olmakla, suçun işleniş biçimi, "
                    "suçun işlendiği yer ve zaman, suçun konusu ve önemi, {birden_fazla_nitelikli_hal}{sanığın} amaç ve saiki göz önüne alınarak "
                    "eylemine uyan TCK'nın 109/1 maddesi uyarınca {teşdit_varsa}{ceza_metni}"
                ),
                group="Temel Suç",
                title="109/1",
                rules_ref="hurriyetten_yoksun_109_1_base",
            )
            if birden_fazla_nitelikli_hal and birden_fazla_nitelikli_hal not in sentence:
                sentence = sentence.replace(
                    f"{sanigin_l} amaç ve saiki göz önüne alınarak",
                    f"{birden_fazla_nitelikli_hal}{sanigin_l} amaç ve saiki göz önüne alınarak",
                    1,
                )
            return sentence

        selected_islenis = form_data.get("islenis_sekilleri", []) or []
        if selected_islenis:
            islenis = self._join_islenis(selected_islenis)
            suc_ifadesi = f"<b>{islenis} suretiyle kişiyi hürriyetinden yoksun kılma</b>"
        else:
            suc_ifadesi = "<b>nitelikli kişiyi hürriyetinden yoksun kılma</b>"
        sentence = self.render_form_template(
            template_id="hurriyetten_yoksun/base_crime/109_2/v1",
            variables={
                "{Sanığın}": sanigin,
                "{suc_ifadesi}": suc_ifadesi,
                "{sanığın}": sanigin_l,
                "{birden_fazla_nitelikli_hal}": birden_fazla_nitelikli_hal,
                "{teşdit_varsa}": tesdit_varsa,
                "{ceza_metni}": ceza_metni,
            },
            fallback=(
                "{Sanığın}, {suc_ifadesi} suçunu işlediği sabit olmakla, suçun işleniş biçimi, suçun işlendiği yer ve "
                "zaman, suçun konusu ve önemi, {birden_fazla_nitelikli_hal}{sanığın} amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 109/2 "
                "maddesi uyarınca {teşdit_varsa}{ceza_metni}"
            ),
            group="Temel Suç",
            title="109/2",
            rules_ref="hurriyetten_yoksun_109_2_base",
        )
        if birden_fazla_nitelikli_hal and birden_fazla_nitelikli_hal not in sentence:
            sentence = sentence.replace(
                f"{sanigin_l} amaç ve saiki göz önüne alınarak",
                f"{birden_fazla_nitelikli_hal}{sanigin_l} amaç ve saiki göz önüne alınarak",
                1,
            )
        return sentence

    def _get_1093_text(self, qual_1093):
        if not qual_1093:
            return "109/3 kapsamındaki nitelikli hallerle"
        opts = qual_1093.get("sub_options", []) or []
        if len(opts) >= 3:
            return ", ".join(opts[:-1]) + " ve " + opts[-1]
        if len(opts) == 2:
            return " ve ".join(opts)
        if len(opts) == 1:
            return opts[0]
        return "109/3 kapsamındaki nitelikli hallerle"

    def _get_1093_selection(self, qual_1093):
        """109/3 için seçilen nitelikleri ve bent kodlarını üret."""
        if not qual_1093:
            return "109/3 kapsamındaki nitelikli hallerle", "109/3"

        parent_family_text = "üstsoy, altsoy, eş veya boşandığı eşe karşı"
        parent_victim_text = "çocuğa ya da beden veya ruh bakımından kendini savunamayacak durumda bulunan kişiye karşı"

        opts = list(qual_1093.get("sub_options", []) or [])
        opt_set = set(opts)

        # Alt seçenek seçiliyse üst başlığı metinden çıkar.
        family_children = {"üstsoya karşı", "altsoya karşı", "eşe karşı", "boşandığı eşe karşı"}
        victim_children = {"çocuğa karşı", "beden veya ruh bakımından kendini savunamayacak durumda bulunan kişiye karşı"}
        if family_children.intersection(opt_set) and parent_family_text in opt_set:
            opt_set.remove(parent_family_text)
        if victim_children.intersection(opt_set) and parent_victim_text in opt_set:
            opt_set.remove(parent_victim_text)

        ordered_opts = [o for o in opts if o in opt_set]
        if not ordered_opts:
            return "109/3 kapsamındaki nitelikli hallerle", "109/3"

        code_map = {
            "silahla": "109/3-a",
            "birden fazla kişi tarafından birlikte": "109/3-b",
            "kişinin yerine getirdiği kamu görevi nedeniyle": "109/3-c",
            "kamu görevinin sağladığı nüfuz kötüye kullanılmak suretiyle": "109/3-d",
            "üstsoy, altsoy, eş veya boşandığı eşe karşı": "109/3-e",
            "üstsoya karşı": "109/3-e",
            "altsoya karşı": "109/3-e",
            "eşe karşı": "109/3-e",
            "boşandığı eşe karşı": "109/3-e",
            "çocuğa ya da beden veya ruh bakımından kendini savunamayacak durumda bulunan kişiye karşı": "109/3-f",
            "çocuğa karşı": "109/3-f",
            "beden veya ruh bakımından kendini savunamayacak durumda bulunan kişiye karşı": "109/3-f",
        }
        code_order = ["109/3-a", "109/3-b", "109/3-c", "109/3-d", "109/3-e", "109/3-f"]
        selected_codes = {code_map[o] for o in ordered_opts if o in code_map}
        ordered_codes = [c for c in code_order if c in selected_codes]
        if ordered_codes:
            same_prefix = all(c.startswith("109/3-") for c in ordered_codes)
            if same_prefix:
                suffixes = [c.split("109/3-", 1)[1] for c in ordered_codes]
                code_text = "109/3-" + ".".join(suffixes)
            else:
                code_text = ",".join(ordered_codes)
        else:
            code_text = "109/3"

        if len(ordered_opts) >= 3:
            text = ", ".join(ordered_opts[:-1]) + " ve " + ordered_opts[-1]
        elif len(ordered_opts) == 2:
            text = " ve ".join(ordered_opts)
        else:
            text = ordered_opts[0]
        return text, code_text

    def _should_include_multi_qualified_clause(self, form_data):
        """109/3 alt bentlerinde çoklu seçim varsa temel suçta birleşik hal ibaresini göster."""
        if super()._should_include_multi_qualified_clause(form_data):
            return True
        qual_1093 = self._find_qualified(form_data, "109/3")
        sub_options = list((qual_1093 or {}).get("sub_options", []) or [])
        return len(sub_options) > 1

    def generate_etkin_pismanlik_110_sentence(self, penalty_result):
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        is_child = self.is_child_crime()
        sanigin = "Sanığın" if not is_child else "Adli süreçteki çocuğun"
        return self.render_form_template(
            template_id="hurriyetten_yoksun/provision/etkin_pismanlik_110_1/v1",
            variables={
                "{Sanığın}": sanigin,
                "{ceza_metni}": f"<b>{penalty_text} ile cezalandırılmasına,</b>",
            },
            fallback=(
                "{Sanığın} soruşturmaya başlanmadan önce mağdurun şahsına zararı dokunmaksızın, onu kendiliğinden "
                "güvenli bir yerde serbest bıraktığı anlaşılmakla, cezasında TCK'nın 110/1 maddesi uyarınca 1/2 "
                "oranında indirim yapılarak {ceza_metni}"
            ),
            group="Ortak Hükümler",
            title="Etkin Pişmanlık (110/1)",
            rules_ref="hurriyetten_yoksun_110_1",
        )

    def generate_1093_sentence(self, form_data, penalty_result):
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        is_child = self.is_child_crime()
        qual_1093 = self._find_qualified(form_data, "109/3")
        ratio = self.format_ratio_with_kat((qual_1093 or {}).get("ratio", "1"))
        nitelikler, madde_kodu = self._get_1093_selection(qual_1093)
        sanigin = "Sanığın" if not is_child else "Adli süreçteki çocuğun"
        sentence = self.render_form_template(
            template_id="hurriyetten_yoksun/qualified/109_3/v1",
            variables={
                "{Sanığın}": sanigin,
                "{nitelikler}": nitelikler,
                "{madde_kodu}": madde_kodu,
                "{oran}": ratio,
                "{ceza_metni}": f"<b>{penalty_text} ile cezalandırılmasına,</b>",
            },
            fallback=(
                "{Sanığın} kişiyi hürriyetinden yoksun kılma suçunu {nitelikler} işlediği anlaşılmakla; "
                "cezasında TCK'nın {madde_kodu} maddesi uyarınca {oran} oranında artırım yapılarak {ceza_metni}"
            ),
            group="Nitelikli Haller",
            title="109/3",
            rules_ref="hurriyetten_yoksun_109_3",
        )
        # Eski override şablonlarında sabit "109/3 maddesi" kalmış olabilir.
        if "TCK'nın 109/3 maddesi" in sentence and madde_kodu != "109/3":
            sentence = sentence.replace("TCK'nın 109/3 maddesi", f"TCK'nın {madde_kodu} maddesi")
        return sentence

    def generate_1095_sentence(self, form_data, penalty_result):
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        is_child = self.is_child_crime()
        qual_1095 = self._find_qualified(form_data, "109/5")
        ratio = self.format_ratio_with_kat((qual_1095 or {}).get("ratio", "1/2"))
        sanigin_l = "sanığın" if not is_child else "adli süreçteki çocuğun"
        return self.render_form_template(
            template_id="hurriyetten_yoksun/qualified/109_5/v1",
            variables={
                "{sanığın}": sanigin_l,
                "{oran}": ratio,
                "{ceza_metni}": f"<b>{penalty_text} ile cezalandırılmasına,</b>",
            },
            fallback=(
                "Suçun cinsel amaçla işlendiği anlaşılmakla; {sanığın} cezasında TCK'nın 109/5 maddesi uyarınca "
                "{oran} oranında artırım yapılarak {ceza_metni}"
            ),
            group="Nitelikli Haller",
            title="109/5",
            rules_ref="hurriyetten_yoksun_109_5",
        )

    def generate_sentence_parts(self, form_data, penalty_result):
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
                step_penalty = step["penalty"]
                step_description = step["description"]

                if self._append_yas_kucuklugu_cap_part(parts, step_description, step_penalty):
                    continue

                if "Olası Kast" in step_description or "Bilinçli Taksir" in step_description:
                    intent_data = {
                        "type": "olasi_kast" if "Olası Kast" in step_description else "bilinçli_taksir",
                        "ratio": step.get("ratio", "1/4"),
                    }
                    step_sentence = self.generate_intent_sentence(intent_data, {"final_penalty": step_penalty})
                    if step_sentence:
                        parts.append({
                            "type": "intent",
                            "text": step_sentence,
                            "description": step_description,
                            "penalty": step_penalty.copy(),
                        })
                elif "Nitelikli hal (109/3)" in step_description:
                    parts.append({
                        "type": "qualified",
                        "text": self.generate_1093_sentence(form_data, {"final_penalty": step_penalty}),
                        "description": step_description,
                        "penalty": step_penalty.copy(),
                    })
                elif "Nitelikli hal (109/5)" in step_description:
                    parts.append({
                        "type": "qualified",
                        "text": self.generate_1095_sentence(form_data, {"final_penalty": step_penalty}),
                        "description": step_description,
                        "penalty": step_penalty.copy(),
                    })
                elif "Etkin Pişmanlık (TCK 110/1)" in step_description:
                    parts.append({
                        "type": "provision",
                        "text": self.generate_etkin_pismanlik_110_sentence({"final_penalty": step_penalty}),
                        "description": step_description,
                        "penalty": step_penalty.copy(),
                    })
                elif "Basit Yargılama Usulü" in step_description:
                    step_sentence = self.generate_provision_sentence(
                        {"key": "basit_yargilama_usulu", "ratio": step.get("ratio", "1/4")},
                        {"final_penalty": step_penalty},
                    )
                    if step_sentence:
                        parts.append({
                            "type": "provision",
                            "text": step_sentence,
                            "description": step_description,
                            "penalty": step_penalty.copy(),
                        })
                else:
                    for prov in self.get_ordered_common_provisions(form_data.get("common_provisions", [])):
                        prov_data = ORTAK_HUKUMLER.get(prov.get("key"), {})
                        if self._is_matching_common_provision_step(prov, prov_data, step_description):
                            if prov.get("key") == "takdiri_indirim":
                                sub_option = str(prov.get("sub_option", ""))
                                if "Uygulanmasın" in sub_option:
                                    red = self.generate_takdiri_indirim_red_sentence({"final_penalty": step_penalty})
                                    parts.append({
                                        "type": "takdiri_indirim_red",
                                        "text": red,
                                        "description": "Takdiri İndirim Uygulanmaması",
                                        "penalty": step_penalty.copy(),
                                    })
                                else:
                                    takdiri = self.generate_takdiri_indirim_sentence({"final_penalty": step_penalty})
                                    parts.append({
                                        "type": "takdiri_indirim",
                                        "text": takdiri,
                                        "description": "Takdiri İndirim",
                                        "penalty": step_penalty.copy(),
                                    })
                            else:
                                prov_sentence = self.generate_provision_sentence(prov, {"final_penalty": step_penalty})
                                if prov_sentence:
                                    parts.append({
                                        "type": "provision",
                                        "text": prov_sentence,
                                        "description": step_description,
                                        "penalty": step_penalty.copy(),
                                    })
                            break

            has_takdiri_red = any(p.get("type") == "takdiri_indirim_red" for p in parts)
            if not has_takdiri_red:
                for prov in form_data.get("common_provisions", []):
                    if prov.get("key") == "takdiri_indirim" and "Uygulanmasın" in str(prov.get("sub_option", "")):
                        red = self.generate_takdiri_indirim_red_sentence(
                            {"final_penalty": penalty_result.get("final_penalty", {})}
                        )
                        parts.append({
                            "type": "takdiri_indirim_red",
                            "text": red,
                            "description": "Takdiri İndirim Uygulanmaması",
                            "penalty": penalty_result.get("final_penalty", {}).copy() if isinstance(penalty_result.get("final_penalty", {}), dict) else {},
                        })
                        break

            self.append_shared_tail_parts(parts, form_data, penalty_result, include_auto_adli=True)
            return parts
        except Exception as e:
            print(f"Hata: {e}")
            return []






