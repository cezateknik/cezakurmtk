#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from forms.base_form import BaseCrimeForm
from qt_compat import QButtonGroup, QGroupBox, QHBoxLayout, QRadioButton


class Kanun6136Form(BaseCrimeForm):
    def supports_apc_choice(self):
        return bool(self.article_combo.currentData() == "15/4")

    OLD_DATE_VALUE = "before_2024_11_30"
    NEW_DATE_VALUE = "after_2024_11_30"

    def __init__(self, crime_data, calculator, parent=None):
        self.date_group = None
        self.date_before_radio = None
        self.date_after_radio = None
        super().__init__(crime_data, calculator, parent)
        self._register_qualified_templates()
        self._normalize_6136_qualified_templates_persist()
        self._normalize_6136_templates_persist()

    def create_pre_penalty_controls(self, parent_layout):
        group = QGroupBox("Suç Tarihi")
        layout = QHBoxLayout(group)
        layout.setContentsMargins(8, 6, 8, 6)
        layout.setSpacing(12)

        self.date_group = QButtonGroup(self)
        self.date_group.setExclusive(True)
        self.date_before_radio = QRadioButton("30.11.2024 öncesi")
        self.date_after_radio = QRadioButton("30.11.2024 ve Sonrası")
        self.date_group.addButton(self.date_before_radio)
        self.date_group.addButton(self.date_after_radio)
        self.date_after_radio.setChecked(True)

        self.date_before_radio.toggled.connect(self._on_date_choice_changed)
        self.date_after_radio.toggled.connect(self._on_date_choice_changed)
        layout.addWidget(self.date_before_radio)
        layout.addWidget(self.date_after_radio)
        layout.addStretch()

        self.date_group_box = group
        parent_layout.addWidget(group)

    def create_qualified_circumstances(self, parent_layout):
        super().create_qualified_circumstances(parent_layout)
        item = parent_layout.itemAt(parent_layout.count() - 1)
        widget = item.widget() if item is not None else None
        self.qualified_group = widget if isinstance(widget, QGroupBox) else None
        self.update_qualified_visibility()

    def update_qualified_visibility(self):
        super().update_qualified_visibility()
        group = getattr(self, "qualified_group", None)
        if group is None:
            return
        any_visible = any(not row_widget.isHidden() for row_widget in self.qualified_row_widgets.values())
        group.setVisible(any_visible)

    def on_article_changed(self):
        super().on_article_changed()
        self._sync_date_controls_visibility()
        self._apply_date_sensitive_defaults()

    def _current_fikra_data(self):
        try:
            article = self.article_combo.currentData()
            return self.crime_data.get("fikralar", {}).get(article, {}) if article else {}
        except Exception:
            return {}

    def _selected_date_value(self):
        if self.date_before_radio is not None and self.date_before_radio.isChecked():
            return self.OLD_DATE_VALUE
        return self.NEW_DATE_VALUE

    def _is_old_law_selected(self):
        return self._selected_date_value() == self.OLD_DATE_VALUE

    def _sync_date_controls_visibility(self):
        fikra = self._current_fikra_data()
        visible = bool(fikra.get("tarih_secimi"))
        if getattr(self, "date_group_box", None) is not None:
            self.date_group_box.setVisible(visible)
        if not visible and self.date_after_radio is not None:
            self.date_after_radio.setChecked(True)

    def _on_date_choice_changed(self, _checked=False):
        self._apply_date_sensitive_defaults()
        self._emit_form_changed()

    def _apply_date_sensitive_defaults(self):
        try:
            fikra = self._current_fikra_data()
            if not fikra:
                return

            suffix = "_eski" if self._is_old_law_selected() and fikra.get("tarih_secimi") else ""
            alt_sinir = fikra.get(f"alt_sinir{suffix}") or fikra.get("alt_sinir", {})
            fine_days = fikra.get(f"alt_sinir_adli_para_gun{suffix}", fikra.get("alt_sinir_adli_para_gun", 0))

            self._set_numeric_input(self.year_spin, alt_sinir.get("yil", 0))
            self._set_numeric_input(self.month_spin, alt_sinir.get("ay", 0))
            self._set_numeric_input(self.day_spin, alt_sinir.get("gun", 0))
            self._set_numeric_input(self.fine_spin, fine_days)
        except Exception:
            pass

    def load_default_values(self):
        super().load_default_values()
        self._apply_date_sensitive_defaults()

    def get_form_data(self):
        data = super().get_form_data()
        data["law_date_choice"] = self._selected_date_value()
        data["law_date_label"] = "30.11.2024 öncesi" if self._is_old_law_selected() else "30.11.2024 ve Sonrası"
        return data

    def _article_to_template_code(self, article):
        return str(article or "").replace("/", "_").replace("-", "_").replace(".", "_")

    def _all_base_template_ids(self):
        return [
            f"6136_sayili_kanuna_muhalefet/base_crime/{self._article_to_template_code(article)}/v1"
            for article in self.crime_data.get("fikralar", {}).keys()
        ]

    def _template_code_to_article(self, template_id):
        prefix = "6136_sayili_kanuna_muhalefet/base_crime/"
        suffix = "/v1"
        tid = str(template_id or "")
        if not tid.startswith(prefix) or not tid.endswith(suffix):
            return ""
        code = tid[len(prefix):-len(suffix)]
        for article in self.crime_data.get("fikralar", {}).keys():
            if self._article_to_template_code(article) == code:
                return article
        return ""

    def _normalize_6136_template_text(self, template_id, text):
        value = str(text or "")
        value = value.replace("eylemine uyan TCK'nın {kanun_maddesi} uyarınca", "eylemine uyan {kanun_maddesi} uyarınca")
        value = value.replace("eylemine uyan TCK'nın [kanun_maddesi] uyarınca", "eylemine uyan [kanun_maddesi] uyarınca")
        article = self._template_code_to_article(template_id)
        if article == "12/2":
            prefixes = [
                "{Sanığın} 6136 sayılı Kanun'un 12/1.fıkrasında yazılı fiili <b>iki veya daha çok kişiyle birlikte</b> gerçekleştirerek <b>6136 sayılı Kanun'a muhalefet</b> suçunu işlediği sabit olmakla; ",
                "{Sanığın} <b>{suc_adi}</b> suçunu işlediği sabit olmakla; ",
                "{Sanığın} <b>[suc_adi]</b> suçunu işlediği sabit olmakla; ",
                "{Sanığın} <b>1.fıkrada yazılı fiilleri iki yada daha çok kişinin toplu olarak işlemesi</b> suçunu işlediği sabit olmakla; ",
                "{Sanığın} <b>1.fıkrada yazılı iki yada daha çok kişinin toplu olarak işlemesi</b> suçunu işlediği sabit olmakla; ",
                "{Sanığın} 1.fıkrada yazılı iki yada daha çok kişinin toplu olarak işlemesi suçunu işlediği sabit olmakla; ",
            ]
            new_prefix = "{Sanığın} <b>6136 sayılı Kanun'a muhalefet</b> suçunu işlediği sabit olmakla; "
            for old_prefix in prefixes:
                value = value.replace(old_prefix, new_prefix)
        if article == "14/2":
            value = value.replace(
                "<b>1.fıkradaki eylemleri teşekkül halinde işleme</b>",
                "<b>6136 sayılı Kanun'a muhalefet</b>",
            )
            value = value.replace(
                "<b>{suc_adi}</b>",
                "<b>6136 sayılı Kanun'a muhalefet</b>",
            )
            value = value.replace(
                "<b>[suc_adi]</b>",
                "<b>6136 sayılı Kanun'a muhalefet</b>",
            )
        suc_adi = self._get_sentence_crime_name(article)
        if suc_adi:
            value = value.replace("<b>{suc_adi}</b>", f"<b>{suc_adi}</b>")
            value = value.replace("<b>[suc_adi]</b>", f"<b>{suc_adi}</b>")
        return value

    def _normalize_6136_templates_persist(self):
        self._persist_template_normalization(self._all_base_template_ids(), self._normalize_6136_template_text)

    def _get_sentence_crime_name(self, article):
        fikra = self.crime_data.get("fikralar", {}).get(article, {}) if article else {}
        return str(fikra.get("suc_adi") or self._default_crime_name_for_sentence(article))

    def _get_law_reference(self, article, form_data):
        fikra = self.crime_data.get("fikralar", {}).get(article, {}) if article else {}
        if fikra.get("tarih_secimi") and form_data.get("law_date_choice") == self.OLD_DATE_VALUE:
            return str(fikra.get("kanun_maddesi_eski") or fikra.get("kanun_maddesi") or article)
        return str(fikra.get("kanun_maddesi") or article)

    def _get_penalty_clause(self, article, penalty_result):
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        return f"<b>{penalty_text} ile cezalandırılmasına,</b>"

    def _get_qualified_meta(self, code):
        for item in self.crime_data.get("nitelikli_haller", []):
            if item.get("kod") == code:
                return item
        return {}

    def _format_qualified_code_for_template(self, code):
        return str(code or "").replace("/", "_").replace("-", "_").replace(".", "_")

    def _qualified_law_reference(self, code):
        code = str(code or "")
        sentence_refs = {
            "12/6-son": "12/6-2.cümlesi",
            "14/1-son": "14/1-2.cümlesi",
        }
        if code in sentence_refs:
            return f"6136 sayılı Kanun'un {sentence_refs[code]}"
        if code == "Ek-5":
            return "6136 sayılı Kanun'un Ek 5. maddesi"
        clean_code = code.replace("-son", "")
        return f"6136 sayılı Kanun'un {clean_code}. maddesi"

    def _qualified_template_id(self, code):
        return f"6136_sayili_kanuna_muhalefet/qualified/{self._format_qualified_code_for_template(code)}/v1"

    def _qualified_template_fallback(self, code=None):
        code = str(code or "")
        if code == "12/3":
            return (
                "Suçun <b>{nitelikli_hal}</b> anlaşıldığından; "
                "{kanun_maddesi} uyarınca cezasında {oran} oranında {islem} yapılarak {ceza_metni}"
            )
        if code == "14/3":
            return (
                "Fiilin <b>{nitelikli_hal}</b> anlaşıldığından; "
                "{kanun_maddesi} uyarınca cezasında {oran} oranında {islem} yapılarak {ceza_metni}"
            )
        if code == "12/5":
            return (
                "{Nitelikli_hal} nedeniyle; "
                "{kanun_maddesi} uyarınca cezasında {oran} oranında {islem} yapılarak {ceza_metni}"
            )
        if code in {"12/4", "12/5", "12/6-son", "14/1-son", "14/4", "15/2", "Ek-5"}:
            return (
                "<b>{Nitelikli_hal}</b> nedeniyle; "
                "{kanun_maddesi} uyarınca cezasında {oran} oranında {islem} yapılarak {ceza_metni}"
            )
        return (
            "<b>{Nitelikli_hal}</b> anlaşıldığından; "
            "{kanun_maddesi} uyarınca cezasında {oran} oranında {islem} yapılarak {ceza_metni}"
        )

    def _all_qualified_template_ids(self):
        return [
            self._qualified_template_id(item.get("kod"))
            for item in self.crime_data.get("nitelikli_haller", [])
            if str(item.get("kod", "")).strip()
        ]

    def _normalize_6136_qualified_template_text(self, template_id, text):
        value = str(text or "")
        if "/12_3/" in str(template_id or ""):
            replacements = {
                "{Sanığın} eyleminde <b>{nitelikli_hal}</b> anlaşıldığından; ": "Suçun <b>{nitelikli_hal}</b> anlaşıldığından; ",
                "{Sanığın} eyleminde {nitelikli_hal} anlaşıldığından; ": "Suçun {nitelikli_hal} anlaşıldığından; ",
                "Sanığın eyleminde <b>{nitelikli_hal}</b> anlaşıldığından; ": "Suçun <b>{nitelikli_hal}</b> anlaşıldığından; ",
                "Sanığın eyleminde {nitelikli_hal} anlaşıldığından; ": "Suçun {nitelikli_hal} anlaşıldığından; ",
            }
        elif "/14_3/" in str(template_id or ""):
            replacements = {
                "{Sanığın} eyleminde <b>{nitelikli_hal}</b> anlaşıldığından; ": "Fiilin <b>{nitelikli_hal}</b> anlaşıldığından; ",
                "{Sanığın} eyleminde {nitelikli_hal} anlaşıldığından; ": "Fiilin {nitelikli_hal} anlaşıldığından; ",
                "Sanığın eyleminde <b>{nitelikli_hal}</b> anlaşıldığından; ": "Fiilin <b>{nitelikli_hal}</b> anlaşıldığından; ",
                "Sanığın eyleminde {nitelikli_hal} anlaşıldığından; ": "Fiilin {nitelikli_hal} anlaşıldığından; ",
                "Suçun <b>{nitelikli_hal}</b> anlaşıldığından; ": "Fiilin <b>{nitelikli_hal}</b> anlaşıldığından; ",
                "Suçun {nitelikli_hal} anlaşıldığından; ": "Fiilin {nitelikli_hal} anlaşıldığından; ",
            }
        elif "/12_5/" in str(template_id or ""):
            replacements = {
                "<b>{Nitelikli_hal}</b> nedeniyle; ": "{Nitelikli_hal} nedeniyle; ",
                "<b>{nitelikli_hal}</b> nedeniyle; ": "{Nitelikli_hal} nedeniyle; ",
                "<b>{Nitelikli_hal}</b> anlaşıldığından; ": "{Nitelikli_hal} nedeniyle; ",
                "<b>{nitelikli_hal}</b> anlaşıldığından; ": "{Nitelikli_hal} nedeniyle; ",
                "{Sanığın} eyleminde <b>{nitelikli_hal}</b> anlaşıldığından; ": "{Nitelikli_hal} nedeniyle; ",
                "Sanığın eyleminde <b>{nitelikli_hal}</b> anlaşıldığından; ": "{Nitelikli_hal} nedeniyle; ",
            }
        else:
            replacements = {
                "{Sanığın} eyleminde <b>{nitelikli_hal}</b> anlaşıldığından; ": "<b>{Nitelikli_hal}</b> nedeniyle; ",
                "{Sanığın} eyleminde {nitelikli_hal} anlaşıldığından; ": "{Nitelikli_hal} nedeniyle; ",
                "Sanığın eyleminde <b>{nitelikli_hal}</b> anlaşıldığından; ": "<b>{Nitelikli_hal}</b> nedeniyle; ",
                "Sanığın eyleminde {nitelikli_hal} anlaşıldığından; ": "{Nitelikli_hal} nedeniyle; ",
                "Suçun <b>{nitelikli_hal}</b> anlaşıldığından; ": "<b>{Nitelikli_hal}</b> nedeniyle; ",
                "Suçun {nitelikli_hal} anlaşıldığından; ": "{Nitelikli_hal} nedeniyle; ",
                "<b>{nitelikli_hal}</b> anlaşıldığından; ": "<b>{Nitelikli_hal}</b> nedeniyle; ",
                "<b>{Nitelikli_hal}</b> anlaşıldığından; ": "<b>{Nitelikli_hal}</b> nedeniyle; ",
            }
        for old, new in replacements.items():
            value = value.replace(old, new)
        return value

    def _normalize_6136_qualified_templates_persist(self):
        self._persist_template_normalization(
            self._all_qualified_template_ids(),
            self._normalize_6136_qualified_template_text,
        )

    def _register_qualified_templates(self):
        for meta in self.crime_data.get("nitelikli_haller", []):
            code = str(meta.get("kod", "")).strip()
            if not code:
                continue
            try:
                self.template_registry.ensure_template(
                    template_id=self._qualified_template_id(code),
                    fallback_text=self._qualified_template_fallback(code),
                    module=str(getattr(self, "crime_name", "") or "6136 sayılı Kanuna Muhalefet"),
                    group="Nitelikli Haller",
                    title=f"Nitelikli Hal - {code}",
                    format_hint="rich",
                    rules_ref="kanun_6136_qualified_sentence",
                )
            except Exception:
                pass

    def generate_qualified_sentence(self, qualified_data, penalty_result):
        code = str((qualified_data or {}).get("code", "")).strip()
        meta = self._get_qualified_meta(code)
        roles = self.get_actor_roles()
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        ratio_text = self.format_ratio_with_kat(str((qualified_data or {}).get("ratio", meta.get("varsayilan_oran", ""))))
        is_indirim = str(meta.get("tip", "artırım")).strip().lower() == "indirim"
        islem = "indirim" if is_indirim else "artırım"
        nitelikli_hal = str(meta.get("text") or meta.get("label") or code).strip()
        kanun_maddesi = self._qualified_law_reference(code)
        template_id = self._qualified_template_id(code)
        title = f"Nitelikli Hal - {code}"
        fallback = self._qualified_template_fallback(code)
        return self.render_form_template(
            template_id,
            {
                "{Sanığın}": roles["Sanığın"],
                "{nitelikli_hal}": nitelikli_hal,
                "{Nitelikli_hal}": self._capitalize_first(nitelikli_hal),
                "{kanun_maddesi}": kanun_maddesi,
                "{oran}": ratio_text,
                "{islem}": islem,
                "{ceza_metni}": f"<b>{penalty_text} ile cezalandırılmasına,</b>",
            },
            fallback,
            group="Nitelikli Haller",
            title=title,
            rules_ref="kanun_6136_qualified_sentence",
        )

    def _capitalize_first(self, text):
        value = str(text or "").strip()
        if not value:
            return value
        return value[:1].upper() + value[1:]

    def generate_combined_qualified_sentence(self, qualified_circumstances, penalty_result, form_data=None):
        scoped = list(qualified_circumstances or [])
        if not scoped:
            return ""
        if len(scoped) == 1:
            return self.generate_qualified_sentence(scoped[0], penalty_result)

        # Normal akışta 6136 halleri ayrı adımlar halinde gelir; yine de çoklu seçim
        # birleşirse en yüksek oranlı hali esas alarak özel kanun kalıbını koru.
        best = max(
            scoped,
            key=lambda q: self.calculator.parse_ratio(str(q.get("ratio", "0"))),
        )
        return self.generate_qualified_sentence(best, penalty_result)

    def generate_base_sentence(self, form_data, penalty_result):
        article = form_data.get("article")
        roles = self.get_actor_roles(form_data)
        suc_adi = self._get_sentence_crime_name(article)
        kanun_maddesi = self._get_law_reference(article, form_data)
        ceza_metni = self._get_penalty_clause(article, penalty_result)
        template_id = f"6136_sayili_kanuna_muhalefet/base_crime/{self._article_to_template_code(article)}/v1"
        title = f"Temel Suç - {article}"
        if str(article) == "12/2":
            fallback = (
                "{Sanığın} <b>6136 sayılı Kanun'a muhalefet</b> suçunu işlediği sabit olmakla; "
                "suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, {sanığın} amaç ve saiki "
                "göz önüne alınarak eylemine uyan {kanun_maddesi} uyarınca {teşdit_varsa}{ceza_metni}"
            )
        elif str(article) == "12/6":
            fallback = (
                "{Sanığın} kurusıkı tabir edilen ses veya gaz fişeği ya da benzerlerini atabilen silahı, "
                "teknik özelliklerinde değişiklik yaparak 6136 sayılı Kanun hükümlerine tabi silah haline "
                "dönüştürerek üzerine atılı <b>6136 sayılı Kanun'a muhalefet</b> suçunu işlediği sabit olmakla; "
                "suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, {sanığın} amaç ve saiki "
                "göz önüne alınarak eylemine uyan {kanun_maddesi} uyarınca {teşdit_varsa}{ceza_metni}"
            )
        else:
            fallback = (
                "{Sanığın} "
                f"<b>{suc_adi}</b>"
                " suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, "
                "suçun konusu ve önemi, {sanığın} amaç ve saiki göz önüne alınarak eylemine uyan {kanun_maddesi} uyarınca "
                "{teşdit_varsa}{ceza_metni}"
            )
        return self.render_form_template(
            template_id,
            {
                "{Sanığın}": roles["Sanığın"],
                "{sanığın}": roles["sanığın"],
                "{kanun_maddesi}": kanun_maddesi,
                "{teşdit_varsa}": self.get_tesdit_or_takdiren(form_data),
                "{ceza_metni}": ceza_metni,
            },
            fallback,
            group="Temel Suç",
            title=title,
            rules_ref="kanun_6136_base_sentence",
        )
