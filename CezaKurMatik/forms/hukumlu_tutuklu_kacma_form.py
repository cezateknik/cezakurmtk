from qt_compat import QCheckBox, QGroupBox, QHBoxLayout, QLabel, QLineEdit, QVBoxLayout

from data.suc_tanimlari import ORTAK_HUKUMLER
from forms.base_form import BaseCrimeForm


class HukumluTutukluKacmaForm(BaseCrimeForm):
    """TCK 292 için TCK 293 özel etkin pişmanlık destekli form."""

    ETKIN_PISMANLIK_293_TEMPLATE_ID = "hukumlu_tutuklu_kacma/provision/etkin_pismanlik_293_1/v1"

    def __init__(self, crime_data, calculator, parent=None):
        self.cebir_cb = None
        self.tehdit_cb = None
        super().__init__(crime_data, calculator, parent)
        self._normalize_292_2_template_persist()

    def _normalize_292_2_template_text(self, text):
        s = str(text or "")
        s = s.replace("{islenis} kullanarak hükümlü veya tutuklunun kaçması", "{islenis} hükümlü veya tutuklunun kaçması")
        return s

    def _normalize_292_2_template_persist(self):
        self._persist_template_normalization(
            "hukumlu_tutuklu_kacma/base_crime/292_2/v1",
            self._normalize_292_2_template_text,
        )

    def create_special_conditions(self, parent_layout):
        self.update_special_conditions()

    def update_special_conditions(self):
        while self.special_conditions_layout.count():
            child = self.special_conditions_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        self.cebir_cb = None
        self.tehdit_cb = None

        visible = self.article_combo.currentData() == "292/2"
        self.special_conditions_widget.setVisible(visible)
        if not visible:
            return

        self.special_conditions_layout.addWidget(QLabel("İşleniş Şekli:"))
        self.cebir_cb = QCheckBox("Cebir")
        self.tehdit_cb = QCheckBox("Tehdit")
        self.cebir_cb.stateChanged.connect(self._emit_form_changed)
        self.tehdit_cb.stateChanged.connect(self._emit_form_changed)
        self.special_conditions_layout.addWidget(self.cebir_cb)
        self.special_conditions_layout.addWidget(self.tehdit_cb)

    def get_form_data(self):
        data = super().get_form_data()
        if data.get("article") == "292/2":
            selected = []
            if self.cebir_cb and self.cebir_cb.isChecked():
                selected.append("cebir")
            if self.tehdit_cb and self.tehdit_cb.isChecked():
                selected.append("tehdit")
            data["islenis_sekilleri"] = selected
        return data

    def create_common_provisions(self, parent_layout):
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
        self.create_effective_remorse_293(common_layout)

        if self.crime_data.get("takdiri_indirim", False):
            self.create_takdiri_indirim_item(common_layout)
            self.create_basit_yargilama_item(common_layout)

        parent_layout.addWidget(common_group)

    def create_effective_remorse_293(self, parent_layout):
        cb = QCheckBox("Etkin Pişmanlık (TCK 293/1)")
        cb.stateChanged.connect(self.on_penalty_adjustment_changed)

        ratio_edit = QLineEdit(self.get_ratio_default("common:etkin_pismanlik_293", "3/6"))
        ratio_edit.setMaximumWidth(60)
        ratio_edit.textChanged.connect(self.on_penalty_adjustment_changed)

        section_layout = QVBoxLayout()
        section_layout.setContentsMargins(0, 0, 0, 0)
        section_layout.setSpacing(3)

        top_row = QHBoxLayout()
        top_row.setContentsMargins(0, 0, 0, 0)
        top_row.setSpacing(12)
        top_row.addWidget(cb)
        top_row.addStretch()
        top_row.addWidget(QLabel("Oran:"))
        top_row.addWidget(ratio_edit)
        top_row.addWidget(QLabel("(İndirim)"))
        section_layout.addLayout(top_row)

        ratio_explanation = QLabel("İndirim aralığı: 1/6 - 5/6")
        ratio_explanation.setWordWrap(True)
        ratio_explanation.setStyleSheet("color: #475569; font-size: 10px; padding-left: 28px;")
        ratio_explanation.setVisible(False)
        cb.toggled.connect(ratio_explanation.setVisible)
        section_layout.addWidget(ratio_explanation)
        self.etkin_pismanlik_293_ratio_explanation = ratio_explanation

        warning = QLabel("Kaçma süresinin altı ayı geçmesi halinde cezada indirim yapılmaz.")
        warning.setWordWrap(True)
        warning.setStyleSheet("color: #b45309; font-size: 11px; padding-left: 28px;")
        warning.setVisible(False)
        cb.toggled.connect(warning.setVisible)
        section_layout.addWidget(warning)
        self.etkin_pismanlik_293_warning = warning

        parent_layout.addLayout(section_layout)

        self.common_checkboxes["etkin_pismanlik_293"] = cb
        self.common_ratios["etkin_pismanlik_293"] = ratio_edit

    def get_ordered_common_provisions(self, common_provisions):
        order_map = {
            "tesebbüs": 10,
            "tesebbus": 10,
            "istirak": 20,
            "iştirak": 20,
            "zincirleme_suc": 30,
            "haksiz_tahrik": 40,
            "yas_kucuklugu": 50,
            "akil_hastaligi": 60,
            "sahsi_sebepler": 70,
            "etkin_pismanlik_168": 75,
            "etkin_pismanlik_293": 75,
            "takdiri_indirim": 80,
            "basit_yargilama_usulu": 90,
        }
        return sorted(list(common_provisions or []), key=lambda p: order_map.get(p.get("key"), 999))

    def resolve_common_provision_adjustment(self, prov, prov_data):
        if prov.get("key") == "etkin_pismanlik_293":
            ratio = prov.get("ratio", "") or prov_data.get("varsayilan_oran", "3/6")
            return {
                "type": "decrease",
                "ratio": ratio,
                "description": "Etkin Pişmanlık (TCK 293/1)",
            }
        return super().resolve_common_provision_adjustment(prov, prov_data)

    def _join_islenis(self, values):
        selected = set(values or [])
        if {"cebir", "tehdit"}.issubset(selected):
            return "cebir ve tehdit suretiyle"
        if "tehdit" in selected:
            return "tehdit suretiyle"
        if "cebir" in selected:
            return "cebir kullanarak"
        return "cebir veya tehdit suretiyle"

    def generate_base_sentence(self, form_data, penalty_result):
        if form_data.get("article") != "292/2":
            return super().generate_base_sentence(form_data, penalty_result)

        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        roles = self.get_actor_roles(form_data)
        birden_fazla_nitelikli_hal = ""
        if self._should_include_multi_qualified_clause(form_data):
            birden_fazla_nitelikli_hal = "kanunda öngörülen nitelikli hallerden birden fazlasının birlikte bulunması, "
        selected_islenis = form_data.get("islenis_sekilleri", []) or []
        islenis = self._join_islenis(selected_islenis)
        ceza_metni = f"<b>{penalty_text} ile cezalandırılmasına,</b>"

        return self.render_form_template(
            template_id="hukumlu_tutuklu_kacma/base_crime/292_2/v1",
            variables={
                "{Sanığın}": roles["Sanığın"],
                "{sanığın}": roles["sanığın"],
                "{islenis}": islenis,
                "{birden_fazla_nitelikli_hal}": birden_fazla_nitelikli_hal,
                "{teşdit_varsa}": self.get_tesdit_or_takdiren(form_data),
                "{ceza_metni}": ceza_metni,
            },
            fallback=(
                "{Sanığın} <b>{islenis} hükümlü veya tutuklunun kaçması</b> suçunu işlediği sabit olmakla; "
                "suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, "
                "{birden_fazla_nitelikli_hal}{sanığın} amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 292/2 "
                "maddesi uyarınca {teşdit_varsa}{ceza_metni}"
            ),
            group="Temel Suç",
            title="292/2",
            rules_ref="hukumlu_tutuklu_kacma_292_2_base",
        )

    def get_ordered_qualified_adjustments(self, qualified_circumstances):
        selected = list(qualified_circumstances or [])
        code_set = {str(q.get("code", "")) for q in selected}
        if not {"292/3-1", "292/3-2"}.issubset(code_set):
            return super().get_ordered_qualified_adjustments(qualified_circumstances)

        ratio_candidates = []
        for qual in selected:
            if str(qual.get("code", "")) in {"292/3-1", "292/3-2"}:
                ratio_text = str(qual.get("ratio", "1")).strip() or "1"
                ratio_candidates.append((self.calculator.parse_ratio(ratio_text), ratio_text))
        merged_ratio = max(ratio_candidates, key=lambda item: item[0])[1] if ratio_candidates else "1"

        other_qualified = [
            qual for qual in selected
            if str(qual.get("code", "")) not in {"292/3-1", "292/3-2"}
        ]
        return [{
            "type": "increase",
            "ratio": merged_ratio,
            "description": "Nitelikli hal (292/3)",
        }] + super().get_ordered_qualified_adjustments(other_qualified)

    def generate_combined_qualified_sentence(self, qualified_circumstances, penalty_result, form_data=None):
        selected = list(qualified_circumstances or [])
        code_set = {str(q.get("code", "")) for q in selected}
        if {"292/3-1", "292/3-2"}.issubset(code_set):
            ratio_candidates = []
            for qual in selected:
                if str(qual.get("code", "")) in {"292/3-1", "292/3-2"}:
                    ratio_text = str(qual.get("ratio", "1")).strip() or "1"
                    ratio_candidates.append((self.calculator.parse_ratio(ratio_text), ratio_text))
            merged_ratio = max(ratio_candidates, key=lambda item: item[0])[1] if ratio_candidates else "1"
            return self.generate_292_3_sentence({"code": "292/3", "ratio": merged_ratio}, penalty_result)

        if len(qualified_circumstances or []) == 1:
            code = str((qualified_circumstances or [{}])[0].get("code", ""))
            if code in {"292/3-1", "292/3-2"}:
                return self.generate_292_3_sentence((qualified_circumstances or [{}])[0], penalty_result)
        return super().generate_combined_qualified_sentence(qualified_circumstances, penalty_result, form_data=form_data)

    def generate_292_3_sentence(self, qualified_data, penalty_result):
        code = str(qualified_data.get("code", ""))
        if code not in {"292/3", "292/3-1", "292/3-2"}:
            return ""

        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        roles = self.get_actor_roles()
        ratio = self.format_ratio_with_kat(qualified_data.get("ratio", "1"))
        if code == "292/3":
            nitelik = "silahlı olarak ve birden çok tutuklu veya hükümlü tarafından birlikte işlendiği"
            title = "292/3"
        elif code == "292/3-1":
            nitelik = "silahlı olarak işlendiği"
            title = "292/3 - Silahlı"
        else:
            nitelik = "birden çok tutuklu veya hükümlü tarafından birlikte işlendiği"
            title = "292/3 - Birlikte"

        return self.render_form_template(
            template_id=f"hukumlu_tutuklu_kacma/qualified/{code.replace('/', '_')}/v1",
            variables={
                "{Sanığın}": roles["Sanığın"],
                "{nitelik}": nitelik,
                "{oran}": ratio,
                "{ceza_metni}": f"<b>{penalty_text} ile cezalandırılmasına,</b>",
            },
            fallback=(
                "Suçun {nitelik} anlaşılmakla; TCK'nın 292/3 maddesi uyarınca cezasında {oran} oranında "
                "artırım yapılarak {ceza_metni}"
            ),
            group="Nitelikli Haller",
            title=title,
            rules_ref="hukumlu_tutuklu_kacma_292_3",
        )

    def generate_provision_sentence(self, provision_data, penalty_result):
        if provision_data.get("key") != "etkin_pismanlik_293":
            return super().generate_provision_sentence(provision_data, penalty_result)

        penalty_text = self.calculator.format_penalty_display(penalty_result["final_penalty"])
        roles = self.get_actor_roles()
        formatted_ratio = self.format_ratio_with_kat(provision_data.get("ratio", ""))
        ceza_metni = f"<b>{penalty_text} ile cezalandırılmasına,</b>"

        return self.render_form_template(
            template_id=self.ETKIN_PISMANLIK_293_TEMPLATE_ID,
            variables={
                "{Sanığın}": roles["Sanığın"],
                "{sanığın}": roles["sanığın"],
                "{oran}": formatted_ratio,
                "{ceza_metni}": ceza_metni,
            },
            fallback=(
                "{Sanığın} kaçtıktan sonra etkin pişmanlık göstererek kendiliğinden teslim olduğu anlaşılmakla; "
                "kaçtığı günden itibaren teslimin gerçekleştiği güne kadar geçen süre dikkate alınarak cezasında "
                "TCK'nın 293/1 maddesi uyarınca {oran} oranında indirim yapılarak {ceza_metni}"
            ),
            group="Ortak Hükümler",
            title="Etkin Pişmanlık (TCK 293/1)",
            rules_ref="provision_etkin_pismanlik_293_1",
        )
