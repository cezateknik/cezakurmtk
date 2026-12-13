#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from forms.base_form import BaseCrimeForm
from qt_compat import QCheckBox, QHBoxLayout, QLabel, QVBoxLayout, QWidget


class CocukCinselIstismarForm(BaseCrimeForm):
    def __init__(self, crime_data, calculator, parent=None):
        self.magdur_12_alti_cb = None
        self.q1034_scope_a_cb = None
        self.q1034_force_cb = None
        self.q1034_threat_cb = None
        self.q1034_scope_b_cb = None
        super().__init__(crime_data, calculator, parent)
        self._normalize_1034_templates_persist()
        # İlk açılışta (103/1-a varsayılanı için) özel koşulların görünmesini sağla.
        self.on_article_changed()

    def _normalize_1034_template_text(self, text):
        import re
        s = str(text or "")
        s = re.sub(
            r"(cebirle/tehditle|cebirle|tehditle|cebir ve tehditle|silah kullanmak suretiyle)(</b>)?\s+gerçekleştirildiği",
            r"\1\2 gerçekleştirdiği",
            s,
            flags=re.IGNORECASE,
        )
        s = s.replace(
            "TCK'nın 103/4 maddesinde belirtilen şekilde gerçekleştirildiği",
            "TCK'nın 103/4 maddesinde belirtilen şekilde gerçekleştirdiği",
        )
        s = s.replace(" gerçekleştirilmesi gerçekleştirildiği", " gerçekleştirdiği")
        return s

    def _normalize_1034_templates_persist(self):
        """103/4 metin düzeltmelerini şablon kayıtlarına kalıcı uygula."""
        canonical_1034 = "cocuklarin_cinsel_istismari/qualified/103_4/v1"
        canonical_1033_4 = "cocuklarin_cinsel_istismari/qualified/103_3_4_birlesik/v1"
        legacy_1034 = "cocuk_cinsel_istismar/qualified/103_4/v1"
        legacy_1033_4 = "cocuk_cinsel_istismar/qualified/103_3_4_birlesik/v1"
        template_ids = [
            canonical_1034,
            canonical_1033_4,
            legacy_1034,
            legacy_1033_4,
        ]
        self._persist_template_normalization(template_ids, self._normalize_1034_template_text)

        # Eski template id'lerinde override varsa, tekil görünüm için kanonik id'ye taşı.
        legacy_to_canonical = {
            legacy_1034: canonical_1034,
            legacy_1033_4: canonical_1033_4,
        }
        changed_overrides = False
        for legacy_id, canonical_id in legacy_to_canonical.items():
            legacy_ov = self.template_registry.overrides.get(legacy_id)
            canonical_ov = self.template_registry.overrides.get(canonical_id)
            if isinstance(legacy_ov, dict) and not isinstance(canonical_ov, dict):
                self.template_registry.overrides[canonical_id] = legacy_ov
                self.template_registry.overrides.pop(legacy_id, None)
                changed_overrides = True

        if changed_overrides:
            self.template_registry._write_json(self.template_registry.overrides_path, self.template_registry.overrides)

    def update_special_conditions(self):
        while self.special_conditions_layout.count():
            child = self.special_conditions_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        article = self.article_combo.currentData()
        if article not in {"103/1-a", "103/1-sarkintilik-a", "103/2"}:
            self.magdur_12_alti_cb = None
            return

        self.magdur_12_alti_cb = QCheckBox("Mağdur 12 yaşını tamamlamamış")
        self.magdur_12_alti_cb.stateChanged.connect(self.on_magdur_12_alti_changed)
        self.magdur_12_alti_cb.stateChanged.connect(self._emit_form_changed)
        self.special_conditions_layout.addWidget(self.magdur_12_alti_cb)

    def on_magdur_12_alti_changed(self, _state):
        self.load_default_values()
        self.form_changed.emit()

    def create_qualified_circumstances(self, parent_layout):
        super().create_qualified_circumstances(parent_layout)

        row_widget = self.qualified_row_widgets.get("103/4")
        main_cb = self.qualified_checkboxes.get("103/4")
        if row_widget is None or main_cb is None:
            return

        scope_a_widget = QWidget()
        scope_a_layout = QVBoxLayout(scope_a_widget)
        scope_a_layout.setContentsMargins(30, 0, 0, 0)
        scope_a_layout.setSpacing(4)
        self.q1034_scope_a_cb = QCheckBox("103/1-a kapsamında Tehdit veya Cebirle")
        self.q1034_force_cb = QCheckBox("Cebir")
        self.q1034_threat_cb = QCheckBox("Tehdit")
        scope_a_layout.addWidget(self.q1034_scope_a_cb)

        scope_a_children_widget = QWidget()
        scope_a_children_layout = QVBoxLayout(scope_a_children_widget)
        scope_a_children_layout.setContentsMargins(24, 0, 0, 0)
        scope_a_children_layout.setSpacing(2)

        force_row = QWidget()
        force_row_layout = QHBoxLayout(force_row)
        force_row_layout.setContentsMargins(0, 0, 0, 0)
        force_row_layout.setSpacing(6)
        force_prefix = QLabel("a)")
        force_prefix.setStyleSheet("color: #475569; font-size: 11px;")
        force_row_layout.addWidget(force_prefix)
        force_row_layout.addWidget(self.q1034_force_cb)
        force_row_layout.addStretch()

        threat_row = QWidget()
        threat_row_layout = QHBoxLayout(threat_row)
        threat_row_layout.setContentsMargins(0, 0, 0, 0)
        threat_row_layout.setSpacing(6)
        threat_prefix = QLabel("b)")
        threat_prefix.setStyleSheet("color: #475569; font-size: 11px;")
        threat_row_layout.addWidget(threat_prefix)
        threat_row_layout.addWidget(self.q1034_threat_cb)
        threat_row_layout.addStretch()

        scope_a_children_layout.addWidget(force_row)
        scope_a_children_layout.addWidget(threat_row)
        scope_a_layout.addWidget(scope_a_children_widget)

        scope_b_widget = QWidget()
        scope_b_layout = QHBoxLayout(scope_b_widget)
        scope_b_layout.setContentsMargins(30, 0, 0, 0)
        scope_b_layout.setSpacing(8)
        self.q1034_scope_b_cb = QCheckBox("103/1-b kapsamında Silahla")
        scope_b_layout.addWidget(self.q1034_scope_b_cb)
        scope_b_layout.addStretch()

        row_widget.layout().addWidget(scope_a_widget)
        row_widget.layout().addWidget(scope_b_widget)

        for cb in (
            self.q1034_scope_a_cb,
            self.q1034_force_cb,
            self.q1034_threat_cb,
            self.q1034_scope_b_cb,
        ):
            cb.stateChanged.connect(self.on_penalty_adjustment_changed)
            cb.stateChanged.connect(self._emit_form_changed)

        def _toggle_scope_a_children():
            checked = bool(self.q1034_scope_a_cb and self.q1034_scope_a_cb.isChecked())
            scope_a_children_widget.setVisible(checked)
            if not checked:
                self.q1034_force_cb.setChecked(False)
                self.q1034_threat_cb.setChecked(False)

        def _toggle_main_children(state):
            visible = state == 2
            scope_a_widget.setVisible(visible)
            scope_b_widget.setVisible(visible)
            if not visible:
                self.q1034_scope_a_cb.setChecked(False)
                self.q1034_scope_b_cb.setChecked(False)
                self.q1034_force_cb.setChecked(False)
                self.q1034_threat_cb.setChecked(False)
            _toggle_scope_a_children()

        self.q1034_scope_a_cb.stateChanged.connect(lambda _state: _toggle_scope_a_children())
        main_cb.stateChanged.connect(_toggle_main_children)
        _toggle_main_children(2 if main_cb.isChecked() else 0)

    def load_default_values(self):
        article = self.article_combo.currentData()
        data = self.crime_data.get("fikralar", {}).get(article, {})
        if not data:
            return super().load_default_values()

        use_12 = bool(self.magdur_12_alti_cb and self.magdur_12_alti_cb.isChecked())
        alt = data.get("alt_sinir_12yas") if use_12 else data.get("alt_sinir")
        alt = alt or data.get("alt_sinir", {"yil": 0, "ay": 0, "gun": 0})

        self.year_spin.setValue(int(alt.get("yil", 0)))
        self.month_spin.setValue(int(alt.get("ay", 0)))
        self.day_spin.setValue(int(alt.get("gun", 0)))
        self.fine_spin.setValue(int(data.get("alt_sinir_adli_para_gun", 0)))
        self.update_article_change_notice()

    def get_form_data(self):
        data = super().get_form_data()
        data["magdur_12_alti"] = bool(self.magdur_12_alti_cb and self.magdur_12_alti_cb.isChecked())
        return data

    def get_qualified_circumstances(self):
        qualified = super().get_qualified_circumstances()
        for qual in qualified:
            if qual.get("code") == "103/4":
                qual["scope_a"] = bool(self.q1034_scope_a_cb and self.q1034_scope_a_cb.isChecked())
                qual["scope_b"] = bool(self.q1034_scope_b_cb and self.q1034_scope_b_cb.isChecked())
                qual["force"] = bool(self.q1034_force_cb and self.q1034_force_cb.isChecked())
                qual["threat"] = bool(self.q1034_threat_cb and self.q1034_threat_cb.isChecked())
        return qualified

    def get_ordered_qualified_adjustments(self, qualified_circumstances):
        """103/3 bentlerini tek, 103/4 fıkrasını ise bağımsız artırım olarak uygula."""
        selected = list(qualified_circumstances or [])
        selected_1033 = [
            qual for qual in selected
            if str(qual.get("code", "")).startswith("103/3-")
        ]
        selected_other = [
            qual for qual in selected
            if not str(qual.get("code", "")).startswith("103/3-")
        ]

        adjustments = []
        if selected_1033:
            ratio_candidates = []
            suffixes = []
            for qual in selected_1033:
                ratio_text = str(qual.get("ratio", "1/2")).strip() or "1/2"
                ratio_candidates.append((self.calculator.parse_ratio(ratio_text), ratio_text))
                suffix = str(qual.get("code", "")).split("103/3-", 1)[-1]
                if suffix and suffix not in suffixes:
                    suffixes.append(suffix)
            ratio_text = max(ratio_candidates, key=lambda item: item[0])[1]
            display_code = "103/3-" + ".".join(suffixes)
            adjustments.append({
                "type": "increase",
                "ratio": ratio_text,
                "description": f"Nitelikli hal ({display_code})",
            })

        for qual in selected_other:
            adjustments.extend(super().get_ordered_qualified_adjustments([qual]))
        return adjustments

    def _roles(self):
        is_child = self.is_child_crime()
        return {
            "Sanığın": "Sanığın" if not is_child else "Adli süreçteki çocuğun",
            "sanığın": "sanığın" if not is_child else "adli süreçteki çocuğun",
        }

    def _default_crime_name_for_sentence(self, article_code=None):
        """103/2'de suç adını 'nitelikli cinsel istismar' olarak üret."""
        code = str(article_code or self.article_combo.currentData() or "")
        if code == "103/2":
            return "çocuğun nitelikli cinsel istismarı"
        if code in {"103/1-sarkintilik-a", "103/1-sarkintilik-b"}:
            return "sarkıntılık düzeyinde çocuğun cinsel istismarı"
        return "çocuğun cinsel istismarı"

    def _render_1034_scope_a_phrase(self, qual):
        force = bool(qual.get("force"))
        threat = bool(qual.get("threat"))
        if force and threat:
            phrase = "cebir ve tehditle"
        elif force:
            phrase = "cebirle"
        elif threat:
            phrase = "tehditle"
        else:
            phrase = "cebirle/tehditle"
        return f"<b>{phrase}</b>"

    def _render_1034_texts(self, qual):
        texts = []
        if qual.get("scope_a"):
            texts.append(
                "TCK'nın 103. maddesinin birinci fıkrasının (a) bendindeki çocuklara karşı "
                f"{self._render_1034_scope_a_phrase(qual)}"
            )
        if qual.get("scope_b"):
            texts.append(
                "TCK'nın 103. maddesinin birinci fıkrasının (b) bendindeki çocuklara karşı "
                "<b>silah kullanmak suretiyle</b>"
            )
        return texts

    def _normalize_1034_verbs(self, sentence):
        """103/4 metinlerinde pasif fiil çekimlerini aktif hale getir."""
        return self._normalize_1034_template_text(sentence)

    def generate_base_sentence(self, form_data, penalty_result):
        roles = self._roles()
        article = form_data.get("article", "103/1-a")
        magdur_12_alti = bool(form_data.get("magdur_12_alti", False))
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        ceza_metni = f"<b>{penalty_text} ile cezalandırılmasına,</b>"
        tesdit = self.get_tesdit_or_takdiren(form_data)

        if article == "103/1-a":
            madde_ref = "TCK'nın 103/1-a maddesi delaleti ile TCK'nın 103/1-1. ve 3. cümlesi" if magdur_12_alti else "TCK'nın 103/1-a maddesi delaleti ile TCK'nın 103/1-1. cümlesi"
            suc_ifadesi = "<b>çocuğun cinsel istismarı</b>"
        elif article == "103/1-b":
            madde_ref = "TCK'nın 103/1-b maddesi delaleti ile TCK'nın 103/1-1. ve 3. cümlesi" if magdur_12_alti else "TCK'nın 103/1-b maddesi delaleti ile TCK'nın 103/1-1. cümlesi"
            suc_ifadesi = "<b>çocuğun cinsel istismarı</b>"
        elif article == "103/1-sarkintilik-a":
            madde_ref = "TCK'nın 103/1-a maddesi delaleti ile TCK'nın 103/1-2. ve 3. cümlesi" if magdur_12_alti else "TCK'nın 103/1-a maddesi delaleti ile TCK'nın 103/1-2. cümlesi"
            suc_ifadesi = "<b>sarkıntılık düzeyinde çocuğun cinsel istismarı</b>"
        elif article == "103/1-sarkintilik-b":
            madde_ref = "TCK'nın 103/1-b maddesi delaleti ile TCK'nın 103/1-2. ve 3. cümlesi" if magdur_12_alti else "TCK'nın 103/1-b maddesi delaleti ile TCK'nın 103/1-2. cümlesi"
            suc_ifadesi = "<b>sarkıntılık düzeyinde çocuğun cinsel istismarı</b>"
        else:  # 103/2
            madde_ref = "TCK'nın 103/2-2. cümlesi" if magdur_12_alti else "TCK'nın 103/2-1. cümlesi"
            suc_ifadesi = "<b>çocuğun nitelikli cinsel istismarı</b>"

        magdur_prefix = "12 yaşından küçük mağdura karşı " if magdur_12_alti else ""
        return self.render_form_template(
            template_id=f"cocuklarin_cinsel_istismari/base_crime/{article.replace('/', '_').replace('-', '_')}/v1",
            variables={
                "{Sanığın}": roles["Sanığın"],
                "{magdur_prefix}": magdur_prefix,
                "{suc_ifadesi}": suc_ifadesi,
                "{sanığın}": roles["sanığın"],
                "{madde_ref}": madde_ref,
                "{teşdit_varsa}": tesdit,
                "{ceza_metni}": ceza_metni,
            },
            fallback=(
                "{Sanığın} {magdur_prefix}{suc_ifadesi} suçunu işlediği sabit olmakla, "
                "suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, "
                "{sanığın} amaç ve saiki dikkate alınarak eylemine uyan {madde_ref} "
                "uyarınca {teşdit_varsa}{ceza_metni}"
            ),
            group="Temel Suç",
            title=article,
            rules_ref="cocuk_cinsel_istismar_base",
        )

    def generate_combined_qualified_sentence(self, qualified_circumstances, penalty_result):
        roles = self._roles()
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        ceza_metni = f"<b>{penalty_text} ile cezalandırılmasına,</b>"

        selected = list(qualified_circumstances or [])
        if not selected:
            return ""

        if len(selected) == 1 and selected[0].get("code") == "103/4":
            qual = selected[0]
            ratio = self.format_ratio_with_kat(qual.get("ratio", "1/2"))
            texts = self._render_1034_texts(qual)
            if len(texts) >= 2:
                nitelikli_metni = " ve ".join(texts)
            elif len(texts) == 1:
                nitelikli_metni = texts[0]
            else:
                nitelikli_metni = "TCK'nın 103/4 maddesinde belirtilen şekilde"

            sentence = self.render_form_template(
                template_id="cocuklarin_cinsel_istismari/qualified/103_4/v1",
                variables={
                    "{Sanığın}": roles["Sanığın"],
                    "{nitelikli_metni}": nitelikli_metni,
                    "{oran}": ratio,
                    "{ceza_metni}": ceza_metni,
                },
                fallback=(
                    "{Sanığın} atılı suçu {nitelikli_metni} gerçekleştirdiği anlaşılmakla; "
                    "cezasında TCK'nın 103/4 maddesi uyarınca {oran} oranında artırım yapılarak {ceza_metni}"
                ),
                group="Nitelikli Haller",
                title="103/4",
                rules_ref="cocuk_cinsel_istismar_103_4",
            )
            return self._normalize_1034_verbs(sentence)

        if any(str(q.get("code", "")) == "103/4" for q in selected):
            ratio = "1/2"
            texts = []
            for qual in selected:
                code = str(qual.get("code", ""))
                if code == "103/4":
                    texts.extend(self._render_1034_texts(qual))
                    ratio = qual.get("ratio", ratio)
                    continue
                meta = self.qualified_meta.get(code, {})
                txt = str(meta.get("text", "")).strip()
                if txt:
                    texts.append(txt)
                ratio = qual.get("ratio", ratio)

            if len(texts) >= 3:
                combined_text = ", ".join(texts[:-1]) + " ve " + texts[-1]
            elif len(texts) == 2:
                combined_text = " ve ".join(texts)
            elif len(texts) == 1:
                combined_text = texts[0]
            else:
                combined_text = "nitelikli hallerin birlikte bulunması"

            sentence = self.render_form_template(
                template_id="cocuklarin_cinsel_istismari/qualified/103_3_4_birlesik/v1",
                variables={
                    "{Sanığın}": roles["Sanığın"],
                    "{combined_text}": combined_text,
                    "{oran}": self.format_ratio_with_kat(ratio),
                    "{ceza_metni}": ceza_metni,
                },
                fallback=(
                    "{Sanığın} atılı suçta <b>{combined_text}</b> nitelikli hallerinin bulunduğu anlaşılmakla; "
                    "cezasında TCK'nın 103/3-4 maddeleri uyarınca {oran} oranında artırım yapılarak {ceza_metni}"
                ),
                group="Nitelikli Haller",
                title="103/3-4 birleşik",
                rules_ref="cocuk_cinsel_istismar_103_3_4_birlesik",
            )
            return self._normalize_1034_verbs(sentence)

        return super().generate_combined_qualified_sentence(qualified_circumstances, penalty_result)



