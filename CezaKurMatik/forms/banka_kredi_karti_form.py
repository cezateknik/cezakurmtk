#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from qt_compat import QButtonGroup, QCheckBox, QGroupBox, QHBoxLayout, QLabel, QLineEdit, QRadioButton, QVBoxLayout, QWidget

from data.suc_tanimlari import ORTAK_HUKUMLER
from forms.base_form import BaseCrimeForm


class BankaKrediKartiForm(BaseCrimeForm):
    def __init__(self, crime_data, calculator, parent=None):
        self.bank_effective_remorse_widget = None
        super().__init__(crime_data, calculator, parent)

    def _roles(self):
        is_child = self.is_child_crime()
        return {
            "Sanığın": "Sanığın" if not is_child else "Adli süreçteki çocuğun",
            "sanığın": "sanığın" if not is_child else "adli süreçteki çocuğun",
        }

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

        self.create_effective_remorse(common_layout)

        if self.crime_data.get("takdiri_indirim", False):
            self.create_takdiri_indirim_item(common_layout)
            self.create_basit_yargilama_item(common_layout)

        parent_layout.addWidget(common_group)

    def create_effective_remorse(self, parent_layout):
        profile = self._get_effective_remorse_168_profile()
        if not profile:
            return

        wrapper = QWidget()
        wrapper_layout = QVBoxLayout(wrapper)
        wrapper_layout.setContentsMargins(0, 0, 0, 0)
        wrapper_layout.setSpacing(4)

        cb = QCheckBox("Etkin Pişmanlık (TCK m.245/5)")
        cb.stateChanged.connect(self.on_penalty_adjustment_changed)

        ratio_edit = QLineEdit(self.get_ratio_default("common:etkin_pismanlik_168", "1/2"))
        ratio_edit.setMaximumWidth(60)
        ratio_edit.textChanged.connect(self.on_penalty_adjustment_changed)

        top_row = QHBoxLayout()
        top_row.addWidget(cb)
        top_row.addStretch()
        top_row.addWidget(QLabel("Oran:"))
        top_row.addWidget(ratio_edit)
        top_row.addWidget(QLabel("(İndirim)"))
        wrapper_layout.addLayout(top_row)

        option_widget = QWidget()
        option_layout = QVBoxLayout(option_widget)
        option_layout.setContentsMargins(30, 0, 0, 0)
        option_layout.setSpacing(4)

        stage_group = QButtonGroup(self)
        first_btn = None
        self.effective_remorse_168_map = {}
        for idx, opt in enumerate(profile["options"]):
            btn = QRadioButton(opt["label"])
            btn.toggled.connect(self._emit_form_changed)
            stage_group.addButton(btn)
            option_layout.addWidget(btn)
            self.effective_remorse_168_map[opt["label"]] = {
                "ratio": opt["ratio"],
                "law": opt.get("law", ""),
                "stage": opt.get("stage", ""),
            }
            if idx == 0:
                first_btn = btn

        def _sync_ratio():
            checked = stage_group.checkedButton()
            if not checked:
                return
            meta = self.effective_remorse_168_map.get(checked.text(), {})
            desired = str(meta.get("ratio", "1/2"))
            if ratio_edit.text() != desired:
                ratio_edit.setText(desired)

        for btn in stage_group.buttons():
            btn.toggled.connect(_sync_ratio)

        if first_btn:
            first_btn.setChecked(True)

        cb.toggled.connect(option_widget.setVisible)
        option_widget.setVisible(False)
        wrapper_layout.addWidget(option_widget)
        parent_layout.addWidget(wrapper)

        self.bank_effective_remorse_widget = wrapper
        self.common_checkboxes["etkin_pismanlik_168"] = cb
        self.common_ratios["etkin_pismanlik_168"] = ratio_edit
        self.common_sub_options["etkin_pismanlik_168"] = stage_group
        self._sync_effective_remorse_visibility()

    def _sync_effective_remorse_visibility(self):
        widget = getattr(self, "bank_effective_remorse_widget", None)
        if widget is None:
            return
        visible = self.article_combo.currentData() == "245/1"
        widget.setVisible(visible)
        cb = self.common_checkboxes.get("etkin_pismanlik_168")
        if not visible and cb and cb.isChecked():
            cb.setChecked(False)

    def on_article_changed(self):
        super().on_article_changed()
        self._sync_effective_remorse_visibility()

    def generate_base_sentence(self, form_data, penalty_result):
        article = form_data.get("article", "245/1")
        roles = self._roles()
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        ceza_metni = f"<b>{penalty_text} ile cezalandırılmasına,</b>"
        tesdit = self.get_tesdit_or_takdiren(form_data)

        if article == "245/2":
            return self.render_form_template(
                template_id="banka_kredi_karti/base_crime/245_2/v3",
                variables={
                    "{Sanığın}": roles["Sanığın"],
                    "{sanığın}": roles["sanığın"],
                    "{teşdit_varsa}": tesdit,
                    "{ceza_metni}": ceza_metni,
                },
                fallback=(
                    "{Sanığın} banka veya kredi kartlarının kötüye kullanılması suçunu işlediği sabit olmakla, "
                    "suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, {sanığın} amaç ve saiki göz önüne alınarak "
                    "eylemine uyan TCK'nın 245/2 maddesi uyarınca {teşdit_varsa}{ceza_metni}"
                ),
                group="Temel Suç",
                title="245/2",
                rules_ref="banka_kredi_karti_245_2_base",
            )

        if article == "245/3":
            return self.render_form_template(
                template_id="banka_kredi_karti/base_crime/245_3/v3",
                variables={
                    "{Sanığın}": roles["Sanığın"],
                    "{sanığın}": roles["sanığın"],
                    "{teşdit_varsa}": tesdit,
                    "{ceza_metni}": ceza_metni,
                },
                fallback=(
                    "{Sanığın} banka veya kredi kartlarının kötüye kullanılması suçunu işlediği sabit olmakla, suçun işleniş biçimi, "
                    "suçun işlendiği yer ve zaman, suçun konusu ve önemi, {sanığın} amaç ve saiki göz önüne alınarak eylemine uyan "
                    "TCK'nın 245/3 maddesi uyarınca {teşdit_varsa}{ceza_metni}"
                ),
                group="Temel Suç",
                title="245/3",
                rules_ref="banka_kredi_karti_245_3_base",
            )

        return self.render_form_template(
            template_id="banka_kredi_karti/base_crime/245_1/v3",
            variables={
                "{Sanığın}": roles["Sanığın"],
                "{sanığın}": roles["sanığın"],
                "{teşdit_varsa}": tesdit,
                "{ceza_metni}": ceza_metni,
            },
            fallback=(
                "{Sanığın} banka veya kredi kartlarının kötüye kullanılması suçunu işlediği sabit olmakla, "
                "suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, {sanığın} amaç ve saiki "
                "göz önüne alınarak eylemine uyan TCK'nın 245/1 maddesi uyarınca {teşdit_varsa}{ceza_metni}"
            ),
            group="Temel Suç",
            title="245/1",
            rules_ref="banka_kredi_karti_245_1_base",
        )
