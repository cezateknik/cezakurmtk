#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from qt_compat import *
from forms.base_form import BaseCrimeForm, NoWheelComboBox

class KastenYaralamaForm(BaseCrimeForm):
    FRACTURE_DEGREE_RULES = {
        1: {"severity": "hafif", "ratio": "1/12"},
        2: {"severity": "orta", "ratio": "2/12"},
        3: {"severity": "orta", "ratio": "3/12"},
        4: {"severity": "ağır", "ratio": "4/12"},
        5: {"severity": "ağır", "ratio": "5/12"},
        6: {"severity": "ağır", "ratio": "6/12"},
    }

    def __init__(self, crime_data, calculator, parent=None):
        self.kadina_karsi_cb = None
        self.crime_date_group = None
        self.crime_date_old_rb = None
        self.crime_date_new_rb = None
        self.aggravated_checkboxes = {}
        self.aggravated_ratios = {}
        self.aggravated_sub_options = {}
        self.aggravated_87_3_degree_buttons = {"kirik": {}, "cikik": {}}
        self.aggravated_87_3_degree_widgets = {}
        self._floating_messages = []
        super().__init__(crime_data, calculator, parent)
        self._ensure_base_sentence_templates()
        self._ensure_oldlaw_reference_templates()
        self._normalize_86_1_template_persist()
        self._normalize_86_2_template_persist()
        self._normalize_87_templates_persist()
        zs_cb = (self.common_checkboxes or {}).get("zincirleme_suc")
        if zs_cb is not None:
            zs_cb.stateChanged.connect(self.on_zincirleme_suc_changed)

    def _normalize_86_1_template_text(self, text):
        s = str(text or "")
        s = s.replace("{SanÄ±ÄŸÄ±n}", "{Sanığın}")
        s = s.replace("{sanÄ±ÄŸÄ±n}", "{sanığın}")
        s = s.replace("{teÅŸdit_varsa}", "{teşdit_varsa}")
        s = s.replace("{suÃ§_adi}", "{suc_adi}")
        s = s.replace("Sanığın ", "{Sanığın} ")
        s = s.replace(" sanığın amaç ve saiki", " {sanığın} amaç ve saiki")
        s = s.replace("{Sanığın} {suc_adi} suçunu", "{Sanığın} {hukuki_alacak_amaci}{suc_adi} suçunu")
        s = s.replace("{Sanığın} <b>{suc_adi}</b> suçunu", "{Sanığın} {hukuki_alacak_amaci}<b>{suc_adi}</b> suçunu")
        return s

    def _normalize_86_1_template_persist(self):
        self._persist_template_normalization("kasten_yaralama/temel_suc/86_1/v1", self._normalize_86_1_template_text)

    def _ensure_base_sentence_templates(self):
        self.template_registry.ensure_template(
            "kasten_yaralama/temel_suc/86_1/v1",
            (
                "{Sanığın} {hukuki_alacak_amaci}{suc_adi} suçunu işlediği sabit olmakla, suçun işleniş biçimi, "
                "suçun işlendiği yer ve zaman, suçun konusu ve önemi, {birden_fazla_nitelikli_hal} "
                "{sanığın} amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın {kanun_maddesi}{madde_eki} "
                "uyarınca {teşdit_varsa}{ceza_metni}"
            ),
            module="Kasten Yaralama",
            group="Temel Suç",
            title="86/1 Temel Suç",
            format_hint="html",
            rules_ref="kasten_yaralama_86_1",
        )
        self.template_registry.ensure_template(
            "kasten_yaralama/temel_suc/86_2/v1",
            (
                "{Sanığın} {hukuki_alacak_amaci}{suc_ifadesi} suçunu işlediği sabit olmakla, suçun işleniş biçimi, "
                "suçun işlendiği yer ve zaman, suçun konusu ve önemi, {birden_fazla_nitelikli_hal} "
                "{sanığın} amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın {kanun_maddesi}{madde_eki} "
                "uyarınca {teşdit_varsa}{ceza_metni}"
            ),
            module="Kasten Yaralama",
            group="Temel Suç",
            title="86/2 Temel Suç",
            format_hint="html",
            rules_ref="kasten_yaralama_86_2",
        )

    def _normalize_86_2_template_text(self, text):
        s = str(text or "")
        s = s.replace("{SanÄ±ÄŸÄ±n}", "{Sanığın}")
        s = s.replace("{sanÄ±ÄŸÄ±n}", "{sanığın}")
        s = s.replace("{teÅŸdit_varsa}", "{teşdit_varsa}")
        s = s.replace("{suÃ§_adi}", "{suc_adi}")
        s = s.replace("Sanığın ", "{Sanığın} ")
        s = s.replace(" sanığın amaç ve saiki", " {sanığın} amaç ve saiki")
        s = s.replace("{kadına_karsi}{suc_adi} suçunu", "{suc_ifadesi} suçunu")
        s = s.replace("{kadına_karsi} {suc_adi} suçunu", "{suc_ifadesi} suçunu")
        s = s.replace("{Sanığın} {suc_ifadesi} suçunu", "{Sanığın} {hukuki_alacak_amaci}{suc_ifadesi} suçunu")
        return s

    def _normalize_86_2_template_persist(self):
        self._persist_template_normalization("kasten_yaralama/temel_suc/86_2/v1", self._normalize_86_2_template_text)

    def _normalize_87_template_text(self, text):
        s = str(text or "")
        s = s.replace("{SanÄ±ÄŸÄ±n}", "{Sanığın}")
        s = s.replace("{sanÄ±ÄŸÄ±n}", "{sanığın}")
        s = s.replace("Sanığın ", "{Sanığın} ")
        s = s.replace(" sanığın ", " {sanığın} ")
        return s

    def _normalize_87_templates_persist(self):
        self._persist_template_normalization(
            [
                "kasten_yaralama/agirlasmis/87_1_bentli/v1",
                "kasten_yaralama/agirlasmis/87_1_genel/v1",
                "kasten_yaralama/agirlasmis/87_2_bentli/v1",
                "kasten_yaralama/agirlasmis/87_2_genel/v1",
            ],
            self._normalize_87_template_text,
        )

    def _ensure_oldlaw_reference_templates(self):
        """86/1 ve 86/2 için eski kanun ibaresi şablonlarını oluştur/normalize et."""
        short_ref = "7550 sayılı Kanun ile değişiklik öncesi lehe olan"
        changed = False
        for article in ("86/1", "86/2"):
            tid = f"kasten_yaralama/temel_suc/{article.replace('/', '_')}_oldlaw_ref/v1"
            expected_title = f"{article} Eski Kanun İbaresi"
            rec = self.template_registry.ensure_template(
                tid,
                short_ref,
                module="Kasten Yaralama",
                group="Temel Suç",
                title=expected_title,
                format_hint="plain",
                rules_ref="oldlaw_prefix_7550",
            )
            if rec.title != expected_title:
                rec.title = expected_title
                changed = True
            # Önceki uzun default metin varsa, özelleştirilmemiş kayıtta kısa ibareye geçir.
            if (
                tid not in self.template_registry.overrides
                and isinstance(rec.template_text, str)
                and "TCK'nın 86/" in rec.template_text
            ):
                rec.template_text = short_ref
                rec.placeholders = self.template_registry._extract_protected_tokens(short_ref)
                rec.protected_tokens = list(rec.placeholders)
                changed = True
        if changed:
            self.template_registry._persist_defaults()

    def create_pre_penalty_controls(self, parent_layout):
        """Ceza miktarı üstü suç tarihi seçimi."""
        group = QGroupBox("Suç Tarihi")
        group.setObjectName("crimeDateGroup")
        layout = QHBoxLayout(group)
        layout.setContentsMargins(8, 6, 8, 6)
        layout.setSpacing(10)

        self.crime_date_group = QButtonGroup(self)
        self.crime_date_old_rb = QRadioButton("04.06.2025 öncesi")
        self.crime_date_new_rb = QRadioButton("04.06.2025 ve sonrası")
        self.crime_date_old_rb.setObjectName("crimeDateOption")
        self.crime_date_new_rb.setObjectName("crimeDateOption")
        self.crime_date_new_rb.setChecked(True)  # varsayılan

        self.crime_date_group.addButton(self.crime_date_old_rb)
        self.crime_date_group.addButton(self.crime_date_new_rb)

        self.crime_date_old_rb.toggled.connect(self.on_crime_date_changed)
        self.crime_date_new_rb.toggled.connect(self.on_crime_date_changed)

        layout.addWidget(self.crime_date_old_rb)
        layout.addWidget(self.crime_date_new_rb)
        layout.addStretch()
        parent_layout.addWidget(group)

    def on_zincirleme_suc_changed(self, state):
        """Kasten yaralamada TCK 43/3 kontrol uyarısı."""
        if state != 2:
            return
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Warning)
        msg.setWindowTitle("Uyarı")
        msg.setText("Uyarı: Suç kasten yaralama. TCK m.43/3 hükmünü kontrol ediniz!")
        msg.setStandardButtons(QMessageBox.Ok)
        msg.setModal(False)
        msg.setAttribute(Qt.WA_DeleteOnClose, True)
        msg.finished.connect(lambda *_args, m=msg: self._floating_messages.remove(m) if m in self._floating_messages else None)
        self._floating_messages.append(msg)
        msg.show()

    def is_new_date_regime(self):
        return bool(self.crime_date_new_rb and self.crime_date_new_rb.isChecked())

    def supports_apc_choice(self):
        return bool(self.article_combo.currentData() == "86/2")

    def supports_legal_claim_purpose(self):
        return True

    def _default_crime_name_for_sentence(self, article_code=None):
        """Kasten yaralamada metinlerde 'basit kasten yaralama' yerine sabit suç adı kullan."""
        return "kasten yaralama"

    def _apply_old_law_reference(self, text, article_code):
        """04.06.2025 öncesi rejimde 86/1-86/2 için kanun atfını özel metne çevir."""
        try:
            import re
            if self.is_new_date_regime():
                return text
            if article_code not in {"86/1", "86/2"}:
                return text
            new_ref = f"7550 sayılı Kanun ile değişiklik öncesi lehe olan TCK'nın {article_code} maddesi uyarınca"
            t = str(text)
            # Farklı şablon yazımlarını yakala:
            # - TCK'nın 86/1 maddesi uyarınca
            # - TCK'nın 86/1 uyarınca
            # - TCK’nin 86/1 maddesi uyarınca (farklı apostrof)
            patterns = [
                # Dar kalıplar
                rf"TCK[’']n[ıi]n\s*{re.escape(article_code)}\s*maddesi\s*uyarınca",
                rf"TCK[’']n[ıi]n\s*{re.escape(article_code)}\s*uyarınca",
                # Geniş kalıplar (arada ekstra sözcükler olsa da yakala)
                rf"TCK[’']n[ıi]n\s*{re.escape(article_code)}[^,;]*?\s*uyarınca",
                rf"TCK\s*[’']?n[ıi]n\s*{re.escape(article_code)}[^,;]*?\s*uyarınca",
            ]
            for p in patterns:
                t = re.sub(p, new_ref, t, flags=re.IGNORECASE)
            return t
        except Exception:
            return text

    def _get_87_ratio(self, code, use_new=None):
        """87/1-87/2 artırım oranını tarih rejimine göre döndür."""
        if use_new is None:
            use_new = self.is_new_date_regime()
        data = self.crime_data.get("agirlasmis_haller", {}).get(code, {})
        if use_new:
            fallback = str(data.get("artirim_orani_yeni", data.get("artirim_orani", "1")))
            return self.get_ratio_default(f"aggravated:{code}:yeni", fallback)
        fallback = str(data.get("artirim_orani_eski", data.get("artirim_orani", "1")))
        return self.get_ratio_default(f"aggravated:{code}:eski", fallback)

    def _sync_87_ratio_inputs(self):
        """87/1 ve 87/2 oran kutularını aktif tarih rejimine göre güncelle."""
        for code in ("87/1", "87/2"):
            ratio_input = self.aggravated_ratios.get(code)
            if ratio_input is None:
                continue
            default_ratio = self._get_87_ratio(code)
            ratio_input.blockSignals(True)
            ratio_input.setText(default_ratio)
            ratio_input.blockSignals(False)

    def on_crime_date_changed(self):
        """Suç tarihi değişince alt sınırları yeni rejime göre güncelle."""
        self.load_default_values()
        self._sync_87_ratio_inputs()
        if self.aggravated_checkboxes.get("87/4") and self.aggravated_checkboxes["87/4"].isChecked():
            self._apply_87_4_default_range()
        if self.kadina_karsi_cb and self.kadina_karsi_cb.isChecked() and self.article_combo.currentData() == "86/2":
            self.on_kadina_karsi_changed(2)
        self.sync_apc_choice_visibility()
        self.form_changed.emit()

    def _get_87_4_range(self):
        data_87_4 = self.crime_data.get("agirlasmis_haller", {}).get("87/4", {})
        current_article = self._get_87_4_base_article()
        if self.is_new_date_regime():
            ranges = data_87_4.get("secmeli_aralik_yeni") or data_87_4.get("secmeli_aralik", {})
        else:
            ranges = data_87_4.get("secmeli_aralik_eski") or data_87_4.get("secmeli_aralik", {})
        return (ranges or {}).get(current_article)

    def _is_87_4_selected(self):
        cb = self.aggravated_checkboxes.get("87/4")
        return bool(cb and cb.isChecked())

    def _has_86_3_qualified(self):
        try:
            return any(cb.isChecked() for cb in self.qualified_checkboxes.values())
        except Exception:
            return False

    def _get_87_4_base_article(self):
        sub_opts = self.aggravated_sub_options.get("87/4", {})
        rb_86_3 = sub_opts.get("86/3") if isinstance(sub_opts, dict) else None
        return "86/3" if rb_86_3 is not None and rb_86_3.isChecked() else "86/1"

    def _get_87_4_range_for_form_data(self, form_data):
        data_87_4 = self.crime_data.get("agirlasmis_haller", {}).get("87/4", {})
        base_article = str(form_data.get("aggravated_87_4_base_article") or "86/1")
        if form_data.get("crime_date_regime") == "new":
            ranges = data_87_4.get("secmeli_aralik_yeni") or data_87_4.get("secmeli_aralik", {})
        else:
            ranges = data_87_4.get("secmeli_aralik_eski") or data_87_4.get("secmeli_aralik", {})
        return (ranges or {}).get(base_article, {})

    def _apply_87_4_default_range(self):
        aralik = self._get_87_4_range()
        if not aralik:
            return
        self.year_spin.setValue(int(aralik.get("min_yil", 0)))
        self.month_spin.setValue(0)
        self.day_spin.setValue(0)

    def _restore_default_penalty_after_87_4(self):
        current_article = self.article_combo.currentData()
        fikra_data = self.crime_data.get("fikralar", {}).get(current_article, {})
        if not fikra_data:
            self.load_default_values()
            return

        use_new = self.is_new_date_regime()
        duration_key = current_article
        default_key = "alt_sinir"
        if use_new and "alt_sinir_yeni" in fikra_data:
            duration_key = f"{current_article}__alt_sinir_yeni"
            default_key = "alt_sinir_yeni"

        if (
            current_article == "86/2"
            and self.kadina_karsi_cb
            and self.kadina_karsi_cb.isChecked()
        ):
            duration_key = "86/2__kadina_karsi_alt_sinir_yeni" if use_new else "86/2__kadina_karsi_alt_sinir"
            default_key = "kadina_karsi_alt_sinir_yeni" if use_new else "kadina_karsi_alt_sinir"

        direct_default = fikra_data.get(default_key, fikra_data.get("alt_sinir", {}))
        custom = self.penalty_duration_registry.get_duration(self.crime_name, duration_key)
        year = int(custom.get("yil", direct_default.get("yil", 0)))
        month = int(custom.get("ay", direct_default.get("ay", 0)))
        day = int(custom.get("gun", direct_default.get("gun", 0)))
        fine_days = int(custom.get("fine_gun", fikra_data.get("alt_sinir_adli_para_gun", 0)))

        if year == 0 and month == 0 and day == 0 and any(direct_default.get(k, 0) for k in ("yil", "ay", "gun")):
            year = int(direct_default.get("yil", 0))
            month = int(direct_default.get("ay", 0))
            day = int(direct_default.get("gun", 0))

        self.year_spin.setValue(year)
        self.month_spin.setValue(month)
        self.day_spin.setValue(day)
        self.fine_spin.setValue(fine_days)
        
    def update_special_conditions(self):
        """Özel durumları güncelle - TCK 86/2 için kadına karşı seçeneği"""
        # Önceki widget'ları temizle
        while self.special_conditions_layout.count():
            child = self.special_conditions_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        current_article = self.article_combo.currentData()
        
        if current_article == "86/2":
            # Kadına karşı checkbox
            self.kadina_karsi_cb = QCheckBox("Kadına Karşı")
            self.kadina_karsi_cb.stateChanged.connect(self.on_kadina_karsi_changed)
            self.kadina_karsi_cb.stateChanged.connect(self._emit_form_changed)
            self.special_conditions_layout.addWidget(self.kadina_karsi_cb)
        else:
            self.kadina_karsi_cb = None
            
    def on_kadina_karsi_changed(self, state):
        """Kadına karşı seçimi değiştiğinde alt sınırı güncelle"""
        if self.kadina_karsi_cb and self.kadina_karsi_cb.isChecked():
            # Kadına karşı alt sınır (suç tarihine göre + override desteği)
            special_key = "86/2__kadina_karsi_alt_sinir_yeni" if self.is_new_date_regime() else "86/2__kadina_karsi_alt_sinir"
            kadina_karsi_sinir = self.penalty_duration_registry.get_duration(self.crime_name, special_key)
            self.year_spin.setValue(kadina_karsi_sinir["yil"])
            self.month_spin.setValue(kadina_karsi_sinir["ay"])
            self.day_spin.setValue(kadina_karsi_sinir["gun"])
        else:
            # Normal alt sınır
            self.load_default_values()
        self.sync_apc_choice_visibility()

    def restore_hapis_after_apc_choice(self):
        if isinstance(getattr(self, "_apc_choice_saved_hapis", None), dict):
            return super().restore_hapis_after_apc_choice()
        self.load_default_values()
        if self.article_combo.currentData() == "86/2" and self.kadina_karsi_cb and self.kadina_karsi_cb.isChecked():
            special_key = "86/2__kadina_karsi_alt_sinir_yeni" if self.is_new_date_regime() else "86/2__kadina_karsi_alt_sinir"
            kadina_karsi_sinir = self.penalty_duration_registry.get_duration(self.crime_name, special_key)
            self.year_spin.setValue(kadina_karsi_sinir["yil"])
            self.month_spin.setValue(kadina_karsi_sinir["ay"])
            self.day_spin.setValue(kadina_karsi_sinir["gun"])
            self.fine_spin.setValue(kadina_karsi_sinir.get("fine_gun", 0))

    def load_default_values(self):
        """Varsayılan ceza değerlerini suç tarihine göre yükle."""
        try:
            current_article = self.article_combo.currentData()
            if not current_article or current_article not in self.crime_data.get("fikralar", {}):
                return super().load_default_values()

            fikra_data = self.crime_data["fikralar"][current_article]
            use_new = self.is_new_date_regime()

            alt_key = "alt_sinir_yeni" if use_new and "alt_sinir_yeni" in fikra_data else "alt_sinir"
            ust_key = "ust_sinir_yeni" if use_new and "ust_sinir_yeni" in fikra_data else "ust_sinir"
            _ = ust_key  # sadece okunabilirlik için; üst sınır şu an UI'da kullanılmıyor.

            alt_sinir = fikra_data.get(alt_key, fikra_data.get("alt_sinir", {}))
            year = alt_sinir.get("yil", 0)
            month = alt_sinir.get("ay", 0)
            day = alt_sinir.get("gun", 0)
            fine_days = fikra_data.get("alt_sinir_adli_para_gun", 0)

            duration_key = current_article
            if use_new and "alt_sinir_yeni" in fikra_data:
                duration_key = f"{current_article}__alt_sinir_yeni"

            custom = self.penalty_duration_registry.get_duration(self.crime_name, duration_key)
            year = custom.get("yil", year)
            month = custom.get("ay", month)
            day = custom.get("gun", day)
            fine_days = custom.get("fine_gun", fine_days)

            self.year_spin.setValue(year)
            self.month_spin.setValue(month)
            self.day_spin.setValue(day)
            self.fine_spin.setValue(fine_days)
            self.update_article_change_notice()
            self._sync_87_ratio_inputs()
            if self.aggravated_checkboxes.get("87/4") and self.aggravated_checkboxes["87/4"].isChecked():
                self._apply_87_4_default_range()
            self.sync_apc_choice_visibility()
        except Exception as e:
            print(f"Hata: {e}")
            super().load_default_values()
            self.sync_apc_choice_visibility()
            
    def create_aggravated_circumstances(self, parent_layout):
        """TCK 87 Ağırlaşmış haller"""
        if "agirlasmis_haller" not in self.crime_data:
            return
        for cb in self.qualified_checkboxes.values():
            cb.stateChanged.connect(self._sync_87_4_range_if_selected)
            
        aggr_group = QGroupBox("Neticesi Sebebiyle Ağırlaşmış Yaralama (TCK 87)")
        aggr_layout = QVBoxLayout(aggr_group)
        aggr_layout.setSpacing(12)
        
        # 87/1
        self.create_87_1_section(aggr_layout)
        
        # 87/2
        self.create_87_2_section(aggr_layout)
        
        # 87/3
        self.create_87_3_section(aggr_layout)
        
        # 87/4
        self.create_87_4_section(aggr_layout)
        
        parent_layout.addWidget(aggr_group)
        
    def create_87_1_section(self, parent_layout):
        """TCK 87/1 bölümü"""
        data_87_1 = self.crime_data["agirlasmis_haller"]["87/1"]

        h_layout = QHBoxLayout()
        cb_87_1 = QCheckBox(data_87_1["label"])
        cb_87_1.stateChanged.connect(self.on_penalty_adjustment_changed)
        ratio_87_1 = QLineEdit(self._get_87_ratio("87/1"))
        ratio_87_1.setMaximumWidth(60)
        ratio_87_1.textChanged.connect(self.on_penalty_adjustment_changed)

        h_layout.addWidget(cb_87_1)
        h_layout.addStretch()
        h_layout.addWidget(QLabel("Oran:"))
        h_layout.addWidget(ratio_87_1)
        h_layout.addWidget(QLabel("(Artırım)"))
        parent_layout.addLayout(h_layout)
        
        # Alt bentler
        bentler_widget = QWidget()
        bentler_layout = QVBoxLayout(bentler_widget)
        bentler_layout.setContentsMargins(20, 0, 0, 0)
        
        bent_checkboxes = {}
        for bent in data_87_1["bentler"]:
            bent_cb = QCheckBox(f"{bent['text']} ({bent['kod']})")
            bent_cb.setProperty("sentence_text", bent["text"])
            bent_cb.stateChanged.connect(self.on_penalty_adjustment_changed)
            bent_cb.stateChanged.connect(self._emit_form_changed)
            bentler_layout.addWidget(bent_cb)
            bent_checkboxes[bent["kod"]] = bent_cb
        
        parent_layout.addWidget(bentler_widget)
        
        # Ana checkbox değiştiğinde bentleri göster/gizle
        cb_87_1.stateChanged.connect(lambda state, w=bentler_widget: w.setVisible(state == 2))
        bentler_widget.setVisible(False)
        
        self.aggravated_checkboxes["87/1"] = cb_87_1
        self.aggravated_ratios["87/1"] = ratio_87_1
        self.aggravated_sub_options["87/1"] = bent_checkboxes
        
    def create_87_2_section(self, parent_layout):
        """TCK 87/2 bölümü"""
        data_87_2 = self.crime_data["agirlasmis_haller"]["87/2"]

        h_layout = QHBoxLayout()
        cb_87_2 = QCheckBox(data_87_2["label"])
        cb_87_2.stateChanged.connect(self.on_penalty_adjustment_changed)
        cb_87_2.stateChanged.connect(self.update_yas_kucuklugu_31_4_visibility)
        ratio_87_2 = QLineEdit(self._get_87_ratio("87/2"))
        ratio_87_2.setMaximumWidth(60)
        ratio_87_2.textChanged.connect(self.on_penalty_adjustment_changed)

        h_layout.addWidget(cb_87_2)
        h_layout.addStretch()
        h_layout.addWidget(QLabel("Oran:"))
        h_layout.addWidget(ratio_87_2)
        h_layout.addWidget(QLabel("(Artırım)"))
        parent_layout.addLayout(h_layout)
        
        # Alt bentler
        bentler_widget = QWidget()
        bentler_layout = QVBoxLayout(bentler_widget)
        bentler_layout.setContentsMargins(20, 0, 0, 0)
        
        bent_checkboxes = {}
        for bent in data_87_2["bentler"]:
            bent_cb = QCheckBox(f"{bent['text']} ({bent['kod']})")
            bent_cb.setProperty("sentence_text", bent["text"])
            bent_cb.stateChanged.connect(self.on_penalty_adjustment_changed)
            bent_cb.stateChanged.connect(self._emit_form_changed)
            bentler_layout.addWidget(bent_cb)
            bent_checkboxes[bent["kod"]] = bent_cb
        
        parent_layout.addWidget(bentler_widget)
        
        # Ana checkbox değiştiğinde bentleri göster/gizle
        cb_87_2.stateChanged.connect(lambda state, w=bentler_widget: w.setVisible(state == 2))
        bentler_widget.setVisible(False)
        
        self.aggravated_checkboxes["87/2"] = cb_87_2
        self.aggravated_ratios["87/2"] = ratio_87_2
        self.aggravated_sub_options["87/2"] = bent_checkboxes
        
    def create_87_3_section(self, parent_layout):
        """TCK 87/3 bölümü (Kemik kırığı)"""
        data_87_3 = self.crime_data["agirlasmis_haller"]["87/3"]
        
        h_layout = QHBoxLayout()
        
        cb_87_3 = QCheckBox(data_87_3["label"])
        cb_87_3.stateChanged.connect(self.on_penalty_adjustment_changed)
        
        ratio_87_3 = QLineEdit(self.get_ratio_default("aggravated:87/3", "1/12"))
        ratio_87_3.setMaximumWidth(60)
        ratio_87_3.textChanged.connect(self.on_penalty_adjustment_changed)
        
        h_layout.addWidget(cb_87_3)
        h_layout.addStretch()
        h_layout.addWidget(QLabel("Oran:"))
        h_layout.addWidget(ratio_87_3)
        h_layout.addWidget(QLabel("(Artırım)"))
        
        parent_layout.addLayout(h_layout)

        # Kırık/Çıkık seçimi
        type_widget = QWidget()
        type_layout = QVBoxLayout(type_widget)
        type_layout.setContentsMargins(24, 0, 0, 0)
        type_layout.setSpacing(4)
        type_layout.addWidget(QLabel("Tür:"))
        kirik_rb = QRadioButton("Kırık")
        cikik_rb = QRadioButton("Çıkık")
        kirik_rb.setChecked(True)  # Varsayılan
        type_group = QButtonGroup(self)
        type_group.addButton(kirik_rb)
        type_group.addButton(cikik_rb)
        kirik_rb.toggled.connect(self._emit_form_changed)
        cikik_rb.toggled.connect(self._emit_form_changed)
        kirik_rb.toggled.connect(lambda checked: self._sync_87_3_degree_visibility())
        cikik_rb.toggled.connect(lambda checked: self._sync_87_3_degree_visibility())
        type_layout.addWidget(kirik_rb)

        kirik_degree_widget, kirik_degree_buttons = self._create_87_3_degree_widget(ratio_87_3)
        type_layout.addWidget(kirik_degree_widget)

        type_layout.addWidget(cikik_rb)
        cikik_degree_widget, cikik_degree_buttons = self._create_87_3_degree_widget(ratio_87_3)
        type_layout.addWidget(cikik_degree_widget)

        parent_layout.addWidget(type_widget)
        cb_87_3.stateChanged.connect(lambda state, w=type_widget: w.setVisible(state == 2))
        cb_87_3.stateChanged.connect(lambda _state: self._sync_87_3_degree_visibility())
        type_widget.setVisible(False)
        
        self.aggravated_checkboxes["87/3"] = cb_87_3
        self.aggravated_ratios["87/3"] = ratio_87_3
        self.aggravated_sub_options["87/3"] = {"kirik": kirik_rb, "cikik": cikik_rb}
        self.aggravated_87_3_degree_buttons = {"kirik": kirik_degree_buttons, "cikik": cikik_degree_buttons}
        self.aggravated_87_3_degree_widgets = {"kirik": kirik_degree_widget, "cikik": cikik_degree_widget}
        self._sync_87_3_degree_visibility()

    def _create_87_3_degree_widget(self, ratio_edit):
        degree_widget = QWidget()
        degree_layout = QHBoxLayout(degree_widget)
        degree_layout.setContentsMargins(24, 2, 0, 6)
        degree_layout.setSpacing(6)
        degree_layout.addWidget(QLabel("Derece:"))
        degree_group = QButtonGroup(self)
        degree_group.setExclusive(True)
        degree_buttons = {}
        for degree in self.FRACTURE_DEGREE_RULES:
            rb = QPushButton(str(degree))
            rb.setCheckable(True)
            rb.setToolTip(f"{degree}. derece")
            rb.setFixedSize(32, 24)
            rb.setStyleSheet(
                "QPushButton { background:#ffffff; border:1px solid #cbd5e1; border-radius:7px; "
                "color:#1f2937; font-weight:700; font-size:12px; padding:0px; }"
                "QPushButton:hover { background:#f0f9ff; border-color:#7dd3fc; }"
                "QPushButton:checked { background:#2E86AB; border-color:#1D5F7F; color:#ffffff; }"
                "QPushButton:pressed { background:#24749C; }"
            )
            if degree == 1:
                rb.setChecked(True)
            rb.toggled.connect(lambda checked, d=degree, r=ratio_edit: self._on_87_3_degree_changed(d, r) if checked else None)
            rb.toggled.connect(lambda _checked: self._emit_form_changed())
            degree_group.addButton(rb, degree)
            degree_layout.addWidget(rb)
            degree_buttons[degree] = rb
        degree_layout.addStretch()
        return degree_widget, degree_buttons

    def _sync_87_3_degree_visibility(self):
        widgets = getattr(self, "aggravated_87_3_degree_widgets", {})
        sub_opts = self.aggravated_sub_options.get("87/3", {})
        show_kirik = bool(sub_opts.get("kirik") and sub_opts["kirik"].isChecked())
        active_key = "kirik" if show_kirik else "cikik"
        for key, widget in widgets.items():
            if widget is not None:
                widget.setVisible(key == active_key)

        ratio_edit = self.aggravated_ratios.get("87/3")
        for degree, rb in self.aggravated_87_3_degree_buttons.get(active_key, {}).items():
            if rb.isChecked():
                self._on_87_3_degree_changed(degree, ratio_edit)
                break

    def _on_87_3_degree_changed(self, degree, ratio_edit):
        rule = self.FRACTURE_DEGREE_RULES.get(int(degree), self.FRACTURE_DEGREE_RULES[1])
        if ratio_edit is not None and ratio_edit.text() != rule["ratio"]:
            ratio_edit.blockSignals(True)
            ratio_edit.setText(rule["ratio"])
            ratio_edit.blockSignals(False)
        self.on_penalty_adjustment_changed()
        
    def create_87_4_section(self, parent_layout):
        """TCK 87/4 bölümü (Ölüm neticesi)"""
        data_87_4 = self.crime_data["agirlasmis_haller"]["87/4"]
        
        cb_87_4 = QCheckBox(data_87_4["label"])
        cb_87_4.stateChanged.connect(self.on_87_4_changed)
        cb_87_4.stateChanged.connect(self.update_yas_kucuklugu_31_4_visibility)
        parent_layout.addWidget(cb_87_4)

        base_widget = QWidget()
        base_layout = QVBoxLayout(base_widget)
        base_layout.setContentsMargins(30, 0, 0, 0)
        base_group = QButtonGroup(self)
        base_86_1 = QRadioButton("86/1'lik yaralama")
        base_86_3 = QRadioButton("86/3'lük yaralama")
        base_86_1.setChecked(True)
        base_group.addButton(base_86_1)
        base_group.addButton(base_86_3)
        base_86_1.toggled.connect(self._sync_87_4_range_if_selected)
        base_86_3.toggled.connect(self._sync_87_4_range_if_selected)
        base_layout.addWidget(base_86_1)
        base_layout.addWidget(base_86_3)
        base_widget.setVisible(False)
        parent_layout.addWidget(base_widget)
        cb_87_4.toggled.connect(base_widget.setVisible)
        
        # Uyarı mesajı - Minimal tasarım
        warning_label = QLabel("⚠️ 87/4 seçildiğinde diğer bentler devre dışı kalır ve seçilen yaralama tabanına göre sabit ceza aralığı uygulanır.")
        warning_label.setStyleSheet("color: #856404; font-weight: normal; font-size: 10px;")
        warning_label.setWordWrap(True)
        parent_layout.addWidget(warning_label)
        
        self.aggravated_checkboxes["87/4"] = cb_87_4
        self.aggravated_sub_options["87/4"] = {
            "base_group": base_group,
            "86/1": base_86_1,
            "86/3": base_86_3,
            "widget": base_widget,
        }

    def _sync_87_4_range_if_selected(self):
        if self._is_87_4_selected():
            self._apply_87_4_default_range()
        self.form_changed.emit()
        
    def on_87_4_changed(self, state):
        """87/4 seçildiğinde diğer bentleri devre dışı bırak"""
        is_87_4_checked = (state == 2)
        
        # Diğer ağırlaşmış halleri devre dışı bırak
        for key, cb in self.aggravated_checkboxes.items():
            if key != "87/4":
                cb.setEnabled(not is_87_4_checked)
                if is_87_4_checked:
                    cb.setChecked(False)
        
        # 87/4 tabanı kendi altında seçilir; yukarıdaki 86/3 nitelikli halleri ayrıca kullanılmaz.
        for cb in self.qualified_checkboxes.values():
            cb.setEnabled(not is_87_4_checked)
            if is_87_4_checked:
                cb.setChecked(False)
        
        if is_87_4_checked:
            # 87/4 için sabit ceza aralığını ayarla
            self._apply_87_4_default_range()
        else:
            self._restore_default_penalty_after_87_4()
        
        self.form_changed.emit()
        
    def get_form_data(self):
        """Form verilerini al (override)"""
        data = super().get_form_data()
        data["crime_date_regime"] = "new" if self.is_new_date_regime() else "old"
        
        # Kadına karşı bilgisi
        if self.kadina_karsi_cb:
            data["kadina_karsi"] = self.kadina_karsi_cb.isChecked()
        
        # Ağırlaşmış haller
        data["aggravated_circumstances"] = self.get_aggravated_circumstances()
        if any(aggr.get("code") == "87/4" for aggr in data.get("aggravated_circumstances", [])):
            data["aggravated_87_4_base_article"] = self._get_87_4_base_article()
            aralik = self._get_87_4_range_for_form_data(data)
            if aralik:
                data["penalty"] = {
                    "years": int(aralik.get("min_yil", 0)),
                    "months": 0,
                    "days": 0,
                    "fine": 0,
                }
        
        return data
        
    def get_aggravated_circumstances(self):
        """Ağırlaşmış halleri al"""
        aggravated = []
        
        for key, cb in self.aggravated_checkboxes.items():
            if cb.isChecked():
                aggr_data = {"code": key}
                
                if key in self.aggravated_ratios:
                    aggr_data["ratio"] = self.aggravated_ratios[key].text()
                
                if key == "87/3":
                    sub_opts = self.aggravated_sub_options.get(key, {})
                    is_cikik = bool(sub_opts.get("cikik") and sub_opts["cikik"].isChecked())
                    type_key = "cikik" if is_cikik else "kirik"
                    type_text = "Çıkık" if is_cikik else "Kırık"
                    degree = 1
                    degree_buttons = self.aggravated_87_3_degree_buttons.get(type_key, {})
                    for d, rb in degree_buttons.items():
                        if rb.isChecked():
                            degree = int(d)
                            break
                    rule = self.FRACTURE_DEGREE_RULES.get(degree, self.FRACTURE_DEGREE_RULES[1])
                    aggr_data["selected_bents"] = [type_key]
                    aggr_data["selected_bent_texts"] = [type_text]
                    aggr_data["degree"] = degree
                    aggr_data["severity"] = rule["severity"]
                    aggr_data["ratio"] = rule["ratio"]
                    aggravated.append(aggr_data)
                    continue

                if key in self.aggravated_sub_options:
                    sub_opts = self.aggravated_sub_options[key]
                    if key == "87/4" and isinstance(sub_opts, dict):
                        aggr_data["base_article"] = self._get_87_4_base_article()
                        aggravated.append(aggr_data)
                        continue
                    selected_bents = []
                    selected_bent_texts = []
                    
                    for bent_key, bent_cb in sub_opts.items():
                        if bent_cb.isChecked():
                            selected_bents.append(bent_key)
                            selected_bent_texts.append(bent_cb.property("sentence_text") or bent_cb.text())
                    
                    aggr_data["selected_bents"] = selected_bents
                    aggr_data["selected_bent_texts"] = selected_bent_texts
                
                aggravated.append(aggr_data)
        
        return aggravated
        
    def generate_base_sentence(self, form_data, penalty_result):
        """Temel kasten yaralama cümlesini oluştur"""
        import re
        article = form_data["article"]
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        is_kadina_karsi = bool(form_data.get("kadina_karsi", False))
        has_87_4 = any(
            aggr.get("code") == "87/4"
            for aggr in form_data.get("aggravated_circumstances", [])
        )
        
        # Çocuk suçluluğu kontrolü
        is_child = self.is_child_crime()

        if has_87_4:
            kanun_maddesi = "87/4-2. cümle" if form_data.get("aggravated_87_4_base_article") == "86/3" else "87/4-1. cümle"
            variables = {
                "sanığın": "sanığın" if not is_child else "adli süreçteki çocuğun",
                "Sanığın": "Sanığın" if not is_child else "Adli süreçteki çocuğun",
                "hukuki_alacak_amaci": self.get_legal_claim_purpose_text(form_data),
                "suc_adi": "<b>kasten yaralama sonucu ölüme neden olma</b>",
                "kanun_maddesi": kanun_maddesi,
                "madde_eki": "" if "cümle" in kanun_maddesi else " maddesi",
                "ceza_metni": f"<b>{penalty_text} ile cezalandırılmasına,</b>",
                "teşdit_varsa": self.get_tesdit_or_takdiren(form_data),
                "birden_fazla_nitelikli_hal": self.get_multiple_qualified_text(form_data),
            }
            template = self.template_registry.get_text(
                "kasten_yaralama/temel_suc/87_4/v1",
                fallback=(
                    "{Sanığın} {hukuki_alacak_amaci}{suc_adi} suçunu işlediği sabit olmakla, suçun işleniş biçimi, "
                    "suçun işlendiği yer ve zaman, suçun konusu ve önemi, {birden_fazla_nitelikli_hal}"
                    "{sanığın} amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın {kanun_maddesi}{madde_eki} "
                    "uyarınca {teşdit_varsa}{ceza_metni}"
                ),
            )
            sentence = self.safe_format(template, variables)
            sentence = self.apply_legal_claim_purpose_to_sentence(sentence, form_data)
            if str(form_data.get("crime_date_regime", "")).lower() == "old":
                oldlaw_prefix = self.template_registry.render(
                    "kasten_yaralama/temel_suc/87_4_oldlaw_ref/v1",
                    {},
                    fallback="7550 sayılı Kanun ile değişiklik öncesi lehe olan",
                )
                sentence = sentence.replace(
                    f"eylemine uyan TCK'nın {kanun_maddesi}{variables['madde_eki']} uyarınca",
                    f"eylemine uyan {oldlaw_prefix} TCK'nın {kanun_maddesi}{variables['madde_eki']} uyarınca",
                )
            return sentence
        
        if article == "86/2":
            kanun_maddesi = "86/2-2. cümle" if is_kadina_karsi else "86/2-1.cümle"
        else:
            kanun_maddesi = f"86/{article.split('/')[1]}"

        # Değişkenler
        variables = {
            "sanığın": "sanığın" if not is_child else "adli süreçteki çocuğun",
            "Sanığın": "Sanığın" if not is_child else "Adli süreçteki çocuğun",
            "sanık": "sanık" if not is_child else "adli süreçteki çocuk",
            "suc_adi": "kasten yaralama",
            "suc_ifadesi": "<b>kadına karşı kasten yaralama</b>" if is_kadina_karsi and article == "86/2" else "<b>kasten yaralama</b>",
            "hukuki_alacak_amaci": self.get_legal_claim_purpose_text(form_data),
            "kanun_maddesi": kanun_maddesi,
            "madde_eki": "" if "cümle" in str(kanun_maddesi) else " maddesi",
            "ceza_metni": f"<b>{penalty_text} ile cezalandırılmasına,</b>",
            "teşdit_varsa": self.get_tesdit_or_takdiren(form_data),
            "tercihen": "tercihen ",
            "kadına_karsi": "kadına karşı " if is_kadina_karsi else "",
            "birden_fazla_nitelikli_hal": self.get_multiple_qualified_text(form_data)
        }
        
        # Şablon seçimi
        if article == "86/1":
            template = self.template_registry.get_text(
                "kasten_yaralama/temel_suc/86_1/v1",
                fallback=(
                    "{Sanığın} {hukuki_alacak_amaci}{suc_adi} suçunu işlediği sabit olmakla, suçun işleniş biçimi, "
                    "suçun işlendiği yer ve zaman, suçun konusu ve önemi, {birden_fazla_nitelikli_hal} "
                    "{sanığın} amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın {kanun_maddesi}{madde_eki} "
                    "uyarınca {teşdit_varsa}{ceza_metni}"
                ),
            )
        elif article == "86/2":
            template = self.template_registry.get_text(
                "kasten_yaralama/temel_suc/86_2/v1",
                fallback=(
                    "{Sanığın} {hukuki_alacak_amaci}{suc_ifadesi} suçunu işlediği sabit olmakla, suçun işleniş biçimi, "
                    "suçun işlendiği yer ve zaman, suçun konusu ve önemi, {birden_fazla_nitelikli_hal} "
                    "{sanığın} amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın {kanun_maddesi}{madde_eki} "
                    "uyarınca {teşdit_varsa}{ceza_metni}"
                ),
            )
        else:
            template = "Geçersiz madde: {kanun_maddesi}"
        sentence = self.safe_format(template, variables)
        sentence = self.apply_legal_claim_purpose_to_sentence(sentence, form_data)
        # Eski şablonlarda geçen "takdiren ve {tercihen}{teşdit_varsa}" kalıbında
        # yeni merkezi ifadeyle çakışan çift yazımları normalize et.
        if form_data.get("threat", False):
            sentence = re.sub(
                r"(?i)(?:<b>)?takdiren(?:</b>)?\s+(?:<b>)?ve(?:</b>)?\s+(?:<b>)?tercihen(?:</b>)?\s*<b>teşdiden</b>\s+(?:<b>)?ve(?:</b>)?\s+(?:<b>)?tercihen(?:</b>)?\s*",
                "teşdiden ve tercihen ",
                sentence,
            )
            sentence = re.sub(
                r"(?i)(<b>teşdiden</b>\s+(?:<b>)?ve(?:</b>)?\s+(?:<b>)?tercihen(?:</b>)?\s*){2,}",
                "teşdiden ve tercihen ",
                sentence,
            )
        else:
            sentence = re.sub(
                r"(?i)(?:<b>)?takdiren(?:</b>)?\s+(?:<b>)?ve(?:</b>)?\s+(?:<b>)?tercihen(?:</b>)?\s*<b>takdiren</b>\s+(?:<b>)?ve(?:</b>)?\s+<b>tercihen</b>\s*",
                "takdiren ve tercihen ",
                sentence,
            )
            sentence = re.sub(
                r"(?i)(?:<b>)?takdiren(?:</b>)\s+<b>takdiren</b>\s+(?:<b>)?ve(?:</b>)?\s+<b>tercihen</b>\s*",
                "takdiren ve tercihen ",
                sentence,
            )
            sentence = re.sub(
                r"(?i)(<b>takdiren</b>\s+(?:<b>)?ve(?:</b>)?\s+<b>tercihen</b>\s*){2,}",
                "takdiren ve tercihen ",
                sentence,
            )

        # 04.06.2025 öncesi için 86/1 ve 86/2 metinlerinde özel ibare
        # Not: Bu ibare template'ten çekilir, böylece "Hüküm Metinlerini Değiştir" ekranında düzenlenebilir.
        is_old = str(form_data.get("crime_date_regime", "")).lower() == "old"
        if article in {"86/1", "86/2"}:
            oldlaw_template_id = f"kasten_yaralama/temel_suc/{article.replace('/', '_')}_oldlaw_ref/v1"
            oldlaw_prefix = self.template_registry.render(
                oldlaw_template_id,
                {},
                fallback="7550 sayılı Kanun ile değişiklik öncesi lehe olan",
            )
            if is_old:
                src = f"eylemine uyan TCK'nın {variables['kanun_maddesi']}{variables['madde_eki']} uyarınca"
                dst = (
                    f"eylemine uyan {oldlaw_prefix} "
                    f"TCK'nın {variables['kanun_maddesi']}{variables['madde_eki']} uyarınca"
                )
                sentence = sentence.replace(src, dst)

        if article == "86/2":
            target_ref = "TCK'nın 86/2-2. cümle" if is_kadina_karsi else "TCK'nın 86/2-1.cümle"
            sentence = re.sub(r"TCK[’']n[ıi]n\s*86/2(?!-)(?:\s*maddesi)?", target_ref, sentence)
            sentence = sentence.replace(f"{target_ref} maddesi", target_ref)

        return sentence
        
    def get_multiple_qualified_text(self, form_data):
        """Birden fazla nitelikli hal kontrolü - Sadece nitelikli haller"""
        qualified_count = len(form_data.get("qualified_circumstances", []))
        
        # Sadece nitelikli haller 1'den fazla ise metni ekle
        if qualified_count > 1:
            return "kanunda öngörülen nitelikli hallerden birden fazlasının birlikte bulunması, "
        return ""
        
    def generate_aggravated_sentence(self, aggr_data, penalty_result):
        """Ağırlaşmış hal cümlesini oluştur - DÜZELTME: Öncelik kuralları ile"""
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        form_data = self.get_form_data()
        roles = self.get_actor_roles(form_data)

        variables = {
            "Sanığın": roles["Sanığın"],
            "sanığın": roles["sanığın"],
            "ceza_metni": f"<b>{penalty_text} ile cezalandırılmasına,</b>"
        }

        def _render_aggr_template(template_id, fallback, title):
            return self.render_form_template(
                template_id,
                variables,
                fallback,
                group="Ağırlaşmış Yaralama",
                title=title,
                rules_ref="kasten_yaralama_aggravated_template",
            )

        def _aggr_display_code(base_code: str, selected_bents) -> str:
            """87/1 ve 87/2 için seçili bentlere göre gösterim kodu üretir."""
            try:
                bents = [str(b).strip() for b in (selected_bents or []) if str(b).strip()]
                if not bents:
                    return base_code
                suffixes = []
                for b in bents:
                    # beklenen: 87/1-a, 87/2-d vb.
                    if "-" in b:
                        suffixes.append(b.split("-")[-1].strip())
                suffixes = [s for s in suffixes if s]
                if not suffixes:
                    return base_code
                seen = []
                for s in suffixes:
                    if s not in seen:
                        seen.append(s)
                if len(seen) == 1:
                    return f"{base_code}-{seen[0]}"
                return f"{base_code}-{'.'.join(seen)}"
            except Exception:
                return base_code
        
        code = aggr_data["code"]
        
        # DÜZELTME: Öncelik kuralları için özel cümle şablonları
        aggravated_circumstances = form_data.get("aggravated_circumstances", [])
        selected_codes = [aggr["code"] for aggr in aggravated_circumstances]
        
        if code == "87/1":
            ratio_87_1 = str(aggr_data.get("ratio", "")).strip() or self._get_87_ratio("87/1")
            formatted_ratio_87_1 = self.format_ratio_with_kat(ratio_87_1)
            display_code_87_1 = _aggr_display_code("87/1", aggr_data.get("selected_bents", []))
            selected_bent_texts = aggr_data.get("selected_bent_texts", [])
            pregnancy_bent = "gebe bir kadına karşı işlenip de çocuğunun vaktinden önce doğmasına"
            def _with_magdurun(text: str) -> str:
                if text == pregnancy_bent:
                    return text
                return text if text.startswith("mağdurun ") else f"mağdurun {text}"
            
            # 87/1 + 87/3 birlikte seçilmiş mi kontrol et
            if "87/3" in selected_codes:
                # 87/1 + 87/3 birlikte seçildiğinde özel cümle
                template = _render_aggr_template(
                    "kasten_yaralama/agirlasmis/87_1_ve_87_3/v1",
                    (
                        "{Sanığın} kasten yaralama eyleminin hem TCK'nın 87/1 maddesinde belirtilen {87_1_bentleri} "
                        "hem de TCK'nın 87/3 maddesinde düzenlenen kemik kırığı neticesine neden olduğu anlaşılmakla; "
                        "yasa gereği daha yüksek ceza öngören TCK'nın 87/1 maddesi uyarınca {artirim_orani} oranında "
                        "artırım yapılmak suretiyle {ceza_metni}"
                    ),
                    "87/1 ve 87/3",
                )
                
                if selected_bent_texts:
                    variables["87_1_bentleri"] = " ve ".join(_with_magdurun(t) for t in selected_bent_texts)
                else:
                    variables["87_1_bentleri"] = "neticelere"
            else:
                # Normal 87/1 cümlesi
                if selected_bent_texts:
                    bent_metni = " ve ".join(_with_magdurun(t) for t in selected_bent_texts)
                    variables["87_1_bentleri"] = bent_metni
                    template = _render_aggr_template(
                        "kasten_yaralama/agirlasmis/87_1_bentli/v1",
                        (
                            "{Sanığın} kasten yaralama eyleminin {87_1_bentleri} neden olduğu anlaşılmakla; "
                            "cezasında TCK'nın 87/1 maddesi uyarınca {artirim_orani} oranında artırım yapılmak suretiyle "
                            "{ceza_metni}"
                        ),
                        "87/1 Bentli",
                    )
                else:
                    template = _render_aggr_template(
                        "kasten_yaralama/agirlasmis/87_1_genel/v1",
                        (
                            "{Sanığın} kasten yaralama eyleminin TCK'nın 87/1 maddesinde belirtilen neticelere "
                            "neden olduğu anlaşılmakla; cezasında TCK'nın 87/1 maddesi uyarınca {artirim_orani} oranında "
                            "artırım yapılmak suretiyle {ceza_metni}"
                        ),
                        "87/1 Genel",
                    )
            variables["artirim_orani"] = formatted_ratio_87_1
            variables["madde_kodu_87_1"] = display_code_87_1
                          
        elif code == "87/2":
            ratio_87_2 = str(aggr_data.get("ratio", "")).strip() or self._get_87_ratio("87/2")
            formatted_ratio_87_2 = self.format_ratio_with_kat(ratio_87_2)
            display_code_87_2 = _aggr_display_code("87/2", aggr_data.get("selected_bents", []))
            selected_bent_texts = aggr_data.get("selected_bent_texts", [])
            
            # 87/1 + 87/2 + 87/3 birlikte seçilmiş mi kontrol et
            if "87/1" in selected_codes and "87/3" in selected_codes:
                template = _render_aggr_template(
                    "kasten_yaralama/agirlasmis/87_1_87_2_87_3/v1",
                    (
                        "{Sanığın} kasten yaralama eyleminin TCK'nın 87/1, 87/2 ve 87/3 maddelerinde belirtilen "
                        "neticelere neden olduğu anlaşılmakla; 87/2 maddesi, yasa gereği daha yüksek ceza öngördüğünden, "
                        "eylemine uyan TCK'nın 87/2 maddesi uyarınca {artirim_orani} oranında artırım yapılmak suretiyle "
                        "{ceza_metni}"
                    ),
                    "87/1, 87/2 ve 87/3",
                )
            # 87/2 + 87/1 birlikte seçilmiş mi kontrol et
            elif "87/1" in selected_codes:
                # 87/2 + 87/1 birlikte seçildiğinde özel cümle
                template = _render_aggr_template(
                    "kasten_yaralama/agirlasmis/87_1_ve_87_2/v1",
                    (
                        "{Sanığın} kasten yaralama eyleminin hem TCK'nın 87/1 hem de 87/2 maddelerinde belirtilen "
                        "neticelere neden olduğu anlaşılmakla; 87/2 maddesi, yasa gereği daha yüksek ceza öngördüğünden, "
                        "eylemine uyan TCK'nın 87/2 maddesi uyarınca {artirim_orani} oranında artırım yapılmak suretiyle "
                        "{ceza_metni}"
                    ),
                    "87/1 ve 87/2",
                )
            # 87/2 + 87/3 birlikte seçilmiş mi kontrol et
            elif "87/3" in selected_codes:
                template = _render_aggr_template(
                    "kasten_yaralama/agirlasmis/87_2_ve_87_3/v1",
                    (
                        "{Sanığın} kasten yaralama eyleminin hem TCK'nın 87/2 maddesinde belirtilen {87_2_bentleri} "
                        "hem de TCK'nın 87/3 maddesinde düzenlenen kemik kırığı neticesine neden olduğu anlaşılmakla; "
                        "yasa gereği daha yüksek ceza öngören TCK'nın 87/2 maddesi uyarınca {artirim_orani} oranında "
                        "artırım yapılmak suretiyle {ceza_metni}"
                    ),
                    "87/2 ve 87/3",
                )
                
                if selected_bent_texts:
                    variables["87_2_bentleri"] = " ve ".join(selected_bent_texts)
                else:
                    variables["87_2_bentleri"] = "neticelere"
            else:
                # Normal 87/2 cümlesi
                if selected_bent_texts:
                    bent_metni = " ve ".join(selected_bent_texts)
                    variables["87_2_bentleri"] = bent_metni
                    template = _render_aggr_template(
                        "kasten_yaralama/agirlasmis/87_2_bentli/v1",
                        (
                            "{Sanığın} kasten yaralama eyleminin {87_2_bentleri} neden olduğu anlaşılmakla; "
                            "cezasında TCK'nın 87/2 maddesi uyarınca {artirim_orani} oranında artırım yapılmak suretiyle "
                            "{ceza_metni}"
                        ),
                        "87/2 Bentli",
                    )
                else:
                    template = _render_aggr_template(
                        "kasten_yaralama/agirlasmis/87_2_genel/v1",
                        (
                            "{Sanığın} kasten yaralama eyleminin TCK'nın 87/2 maddesinde belirtilen neticelere "
                            "neden olduğu anlaşılmakla; cezasında TCK'nın 87/2 maddesi uyarınca {artirim_orani} oranında "
                            "artırım yapılmak suretiyle {ceza_metni}"
                        ),
                        "87/2 Genel",
                    )
            variables["artirim_orani"] = formatted_ratio_87_2
            variables["madde_kodu_87_2"] = display_code_87_2
                          
        elif code == "87/3":
            formatted_ratio = self.format_ratio_with_kat(aggr_data.get("ratio", "1/12"))
            variables["oran"] = formatted_ratio
            selected_bents = aggr_data.get("selected_bents", [])
            is_cikik = "cikik" in selected_bents
            degree = int(aggr_data.get("degree", 1) or 1)
            rule = self.FRACTURE_DEGREE_RULES.get(degree, self.FRACTURE_DEGREE_RULES[1])
            severity = str(aggr_data.get("severity") or rule["severity"])
            degree_text = f"{severity} ({degree})."
            variables["derece_metni"] = degree_text
            variables["ceza_metni"] = f"<b>{penalty_text} ile cezalandırılmasına,</b>"
            if is_cikik:
                template = (
                    "{Sanığın} eylemi sonucunda mağdurun vücudunda kemik çıkığı oluştuğu, "
                    "kemik çıkığının hayat fonksiyonlarını {derece_metni} derecede etkileyecek "
                    "nitelikte olduğu anlaşılmakla; cezasında TCK'nın 87/3 maddesi uyarınca {oran} oranında artırım yapılarak "
                    "{ceza_metni}"
                )
            else:
                template = (
                    "{Sanığın} eylemi sonucunda mağdurun vücudunda kemik kırığı oluştuğu, "
                    "kemik kırığının hayat fonksiyonlarını {derece_metni} derecede etkileyecek "
                    "nitelikte olduğu anlaşılmakla; cezasında TCK'nın 87/3 maddesi uyarınca {oran} oranında artırım yapılarak "
                    "{ceza_metni}"
                )
                      
        elif code == "87/4":
            template = _render_aggr_template(
                "kasten_yaralama/agirlasmis/87_4/v1",
                (
                    "{Sanığın} kasten yaralama eyleminin mağdurun ölümüne neden olduğu anlaşıldığından; "
                    "eylemine uyan TCK'nın 87/4 maddesi uyarınca {ceza_metni}"
                ),
                "87/4",
            )
                      
        else:
            template = f"Bilinmeyen ağırlaşmış hal: {code}"

        # Eski sabit oranlı özelleştirilmiş şablonlarla geriye uyumluluk.
        if "artirim_orani" in variables:
            template = template.replace("1/2 kat", variables["artirim_orani"])
            template = template.replace("1 kat", variables["artirim_orani"])
            template = template.replace("2 kat", variables["artirim_orani"])
        
        sentence = self.safe_format(template, variables)
        sentence = self.apply_child_actor_roles(sentence, form_data)

        # 87/1 ve 87/2'de seçili bent varsa madde atfını bentli göster.
        if code == "87/1":
            disp = variables.get("madde_kodu_87_1", "87/1")
            sentence = sentence.replace("TCK'nın 87/1 maddesi", f"TCK'nın {disp} maddesi")
            sentence = sentence.replace("TCK'nın 87/1 maddesinde", f"TCK'nın {disp} maddesinde")
        elif code == "87/2":
            disp = variables.get("madde_kodu_87_2", "87/2")
            sentence = sentence.replace("TCK'nın 87/2 maddesi", f"TCK'nın {disp} maddesi")
            sentence = sentence.replace("TCK'nın 87/2 maddesinde", f"TCK'nın {disp} maddesinde")

        return sentence
        
    def calculate_penalty(self):
        """Cezayi hesapla - TCK 87 alt sinir kurali ara adimda uygulanir."""
        try:
            form_data = self.get_form_data()
            base_penalty = form_data["penalty"]
            takdiri_selected = any(
                str(prov.get("key")) == "takdiri_indirim"
                for prov in form_data.get("common_provisions", [])
            )

            pre_adjustments = []
            deferred_intent_adjustments = []
            common_adjustments = []

            aggravated_circumstances = form_data.get("aggravated_circumstances", [])
            effective_aggravated = self.apply_priority_rules(aggravated_circumstances) if aggravated_circumstances else []
            has_87_1_or_87_2 = any(aggr.get("code") in ["87/1", "87/2"] for aggr in effective_aggravated)

            # 1) Olasi kast / bilincli taksir
            for intent in form_data["intent_provisions"]:
                intent_adjustment = {
                    "type": "decrease" if intent["adjustment_type"] == "indirim" else "increase",
                    "ratio": intent["ratio"],
                    "description": "Olas\u0131 Kast" if intent["type"] == "olasi_kast" else "Bilin\u00e7li Taksir"
                }
                # Istisna: 87/1 veya 87/2 varsa olasi kast bu asamadan sonra uygulanir.
                if has_87_1_or_87_2 and intent.get("type") == "olasi_kast":
                    deferred_intent_adjustments.append(intent_adjustment)
                else:
                    pre_adjustments.append(intent_adjustment)

            # 2) Nitelikli haller (kanuni sira: once artirma sonra indirme)
            qualified_circumstances = form_data["qualified_circumstances"]
            has_87_4 = any(aggr["code"] == "87/4" for aggr in aggravated_circumstances)
            if not has_87_4 and qualified_circumstances:
                # Birden fazla 86/3 seciminde tek artirim adimi uygula (en yuksek oran)
                max_qual = None
                max_ratio = -1.0
                for qual in qualified_circumstances:
                    ratio_val = self.calculator.parse_ratio(qual.get("ratio", "0"))
                    if ratio_val > max_ratio:
                        max_ratio = ratio_val
                        max_qual = qual

                if max_qual is not None:
                    pre_adjustments.append({
                        "type": "increase",
                        "ratio": max_qual.get("ratio", "0"),
                        "description": "Nitelikli hal"
                    })

            # 3) TCK 87 agirlasmis haller (oncelik kurallari ile)
            for aggr in effective_aggravated:
                if aggr["code"] == "87/4":
                    continue
                elif aggr["code"] == "87/1":
                    ratio_87_1 = str(aggr.get("ratio", "")).strip() or self._get_87_ratio(
                        "87/1", use_new=(form_data.get("crime_date_regime") == "new")
                    )
                    pre_adjustments.append({
                        "type": "increase",
                        "ratio": ratio_87_1,
                        "description": "A\u011f\u0131rla\u015fm\u0131\u015f Yaralama (TCK 87/1)"
                    })
                elif aggr["code"] == "87/2":
                    ratio_87_2 = str(aggr.get("ratio", "")).strip() or self._get_87_ratio(
                        "87/2", use_new=(form_data.get("crime_date_regime") == "new")
                    )
                    pre_adjustments.append({
                        "type": "increase",
                        "ratio": ratio_87_2,
                        "description": "A\u011f\u0131rla\u015fm\u0131\u015f Yaralama (TCK 87/2)"
                    })
                elif aggr["code"] == "87/3":
                    pre_adjustments.append({
                        "type": "increase",
                        "ratio": aggr.get("ratio", "1/12"),
                        "description": "Kemik K\u0131r\u0131\u011f\u0131 (TCK 87/3)"
                    })

            # 4) Ortak hukumler (TCK 87 alt sinir uygulamasindan sonra)
            for prov in self.get_ordered_common_provisions(form_data["common_provisions"]):
                if prov["key"] == "basit_yargilama_usulu":
                    common_adjustments.append({
                        "type": "decrease",
                        "ratio": prov.get("ratio", "1/4"),
                        "description": "Basit Yargılama Usulü (CMK 251/3)"
                    })
                    continue

                from data.suc_tanimlari import ORTAK_HUKUMLER
                prov_data = ORTAK_HUKUMLER.get(prov["key"], {})
                if not prov_data:
                    continue

                if prov["key"] == "takdiri_indirim":
                    sub_option = prov.get("sub_option", "")
                    if "Uygulanmas\u0131n" in sub_option:
                        continue
                    common_adjustments.append({
                        "type": "decrease",
                        "ratio": prov.get("ratio", self.get_ratio_default("common:takdiri_indirim", "1/6")),
                        "description": "Takdiri \u0130ndirim (TCK 62/1)"
                    })
                else:
                    if prov["key"] == "yas_kucuklugu":
                        if str(prov.get("tck_31_4_mode", "")) == "no_31_3":
                            continue
                        common_adjustments.append(self.resolve_common_provision_adjustment(prov, prov_data))
                        cap_adjustment = self._get_yas_kucuklugu_cap_adjustment(prov)
                        if cap_adjustment:
                            common_adjustments.append(cap_adjustment)
                    else:
                        common_adjustments.append(self.resolve_common_provision_adjustment(prov, prov_data))

            # PRE phase
            # 61/7 üst sınır denetimi bu fazda çalışmaz; takdiri indirim aşamasından sonra çalıştırılacak.
            pre_result = self.calculator.calculate_penalty_with_steps(
                base_penalty,
                pre_adjustments,
                include_auto_cap=False
            )
            calculation_steps = pre_result.get("calculation_steps", [])
            current_penalty = pre_result.get("final_penalty", base_penalty)

            # Apply TCK 87 minimum at the moment 87 is applied
            minimum_adjustment = None
            current_article = form_data.get("article")
            # 86/3 nitelikli hallerinden en az biri seçildiyse,
            # TCK 87 alt sınırında "üçüncü fıkra" tabanı uygulanmalı.
            minimum_base_article = current_article
            try:
                if any(str(q.get("code", "")).startswith("86/3") for q in form_data.get("qualified_circumstances", [])):
                    minimum_base_article = "86/3"
            except Exception:
                minimum_base_article = current_article
            regime_key = "asgari_ceza_yeni" if form_data.get("crime_date_regime") == "new" else "asgari_ceza_eski"
            minimums_override = {}
            for aggr_code in ("87/1", "87/2"):
                aggr_def = self.crime_data.get("agirlasmis_haller", {}).get(aggr_code, {})
                if regime_key in aggr_def:
                    minimums_override[aggr_code] = aggr_def.get(regime_key, {})
                elif "asgari_ceza" in aggr_def:
                    minimums_override[aggr_code] = aggr_def.get("asgari_ceza", {})

            for aggr in effective_aggravated:
                if aggr["code"] in ["87/1", "87/2"]:
                    adjusted_penalty, was_adjusted = self.calculator.check_minimum_penalty_87(
                        current_penalty,
                        minimum_base_article,
                        aggr["code"],
                        minimums_override=minimums_override
                    )
                    if was_adjusted:
                        original_penalty = current_penalty.copy()
                        current_penalty = adjusted_penalty
                        calculation_steps.append({
                            "step": "Minimum",
                            "description": f"Alt S\u0131n\u0131r Uygulamas\u0131 ({aggr['code']})",
                            "penalty": current_penalty.copy(),
                            "ratio": None
                        })
                        minimum_adjustment = {
                            "was_adjusted": True,
                            "article": minimum_base_article,
                            "aggravated_code": aggr["code"],
                            "original_penalty": original_penalty,
                            "required_min": (minimums_override.get(aggr["code"], {}) or {}).get(minimum_base_article, {})
                        }
                    break

            # POST phase: (istisna varsa) olasi kast + common provisions
            post_adjustments = deferred_intent_adjustments + common_adjustments
            # 61/7 denetimini sadece bu aşamada (takdiri indirim bloğundan sonra) uygula.
            post_result = self.calculator.calculate_penalty_with_steps(
                current_penalty,
                post_adjustments,
                include_auto_cap=takdiri_selected
            )
            post_steps = post_result.get("calculation_steps", [])
            if len(post_steps) > 1:
                calculation_steps.extend(post_steps[1:])
            current_penalty = post_result.get("final_penalty", current_penalty)

            result = {
                "final_penalty": current_penalty,
                "calculation_steps": calculation_steps
            }
            if minimum_adjustment:
                result["minimum_adjustment"] = minimum_adjustment

            return result
        except Exception as e:
            print(f"Hata: {e}")
            return {
                "final_penalty": {"years": 0, "months": 0, "days": 0, "fine": 0},
                "calculation_steps": []
            }
    def apply_priority_rules(self, aggravated_circumstances):
        """87 fıkraları için öncelik kuralları uygula - SADECE CEZA HESAPLAMASI İÇİN"""
        # Hangi fıkraların seçili olduğunu bul
        selected_codes = [aggr["code"] for aggr in aggravated_circumstances]
        
        # Öncelik kuralları - SADECE CEZA HESAPLAMASI İÇİN
        if "87/4" in selected_codes:
            # 87/4 varsa sadece onu döndür
            return [aggr for aggr in aggravated_circumstances if aggr["code"] == "87/4"]
        elif "87/2" in selected_codes:
            # 87/2 varsa sadece onu döndür (87/1 ve 87/3'ü geçersiz kılar)
            return [aggr for aggr in aggravated_circumstances if aggr["code"] == "87/2"]
        elif "87/1" in selected_codes and "87/3" in selected_codes:
            # 87/1 ve 87/3 beraber varsa sadece 87/1'i döndür
            return [aggr for aggr in aggravated_circumstances if aggr["code"] == "87/1"]
        else:
            # Diğer durumlarda tümünü döndür
            return aggravated_circumstances
        
    def generate_sentence_parts(self, form_data, penalty_result):
        """Hukum parcalarini olustur - Alt sinir kontrolu ile"""
        try:
            parts = []
            minimum_adjustment = penalty_result.get("minimum_adjustment", {})

            # calculation_steps'ten adim adim penalty'leri al
            calculation_steps = penalty_result.get("calculation_steps", [])

            # Temel suc cumlesi - ilk adimin penalty'sini kullan
            if calculation_steps:
                base_penalty = calculation_steps[0]["penalty"]
                base_sentence = self.generate_base_sentence(form_data, {"final_penalty": base_penalty})
                base_sentence = self._apply_joint_perpetration_delalet(base_sentence, form_data)
                if base_sentence:
                    parts.append({
                        "type": "base_crime",
                        "text": base_sentence,
                        "description": "Temel Suç",
                        "penalty": base_penalty.copy()
                    })

            # Her adim icin ayri cumle olustur (temel ceza adimini atla)
            for i, step in enumerate(calculation_steps[1:], 1):
                step_penalty = step["penalty"]
                step_description = step["description"]

                if self._append_yas_kucuklugu_cap_part(parts, step_description, step_penalty):
                    continue

                if "Olas\u0131 Kast" in step_description or "Bilin\u00e7li Taksir" in step_description:
                    intent_data = {
                        "type": "olasi_kast" if "Olas\u0131 Kast" in step_description else "bilin\u00e7li_taksir",
                        "ratio": step.get("ratio", "1/4")
                    }
                    step_sentence = self.generate_intent_sentence(intent_data, {"final_penalty": step_penalty})
                    if step_sentence:
                        parts.append({
                            "type": "intent",
                            "text": step_sentence,
                            "description": step_description,
                            "penalty": step_penalty.copy()
                        })

                elif "Nitelikli hal" in step_description:
                    qualified_circumstances = form_data["qualified_circumstances"]
                    if qualified_circumstances:
                        qualified_sentence = self.generate_combined_qualified_sentence(qualified_circumstances, {"final_penalty": step_penalty})
                        if qualified_sentence:
                            parts.append({
                                "type": "qualified",
                                "text": qualified_sentence,
                                "description": step_description,
                                "penalty": step_penalty.copy()
                            })

                elif ("A\u011f\u0131rla\u015fm\u0131\u015f" in step_description) or ("Kemik K\u0131r\u0131\u011f\u0131" in step_description) or ("\u00d6l\u00fcm Neticesi" in step_description):
                    aggravated_circumstances = self.apply_priority_rules(form_data.get("aggravated_circumstances", []))
                    for aggr in aggravated_circumstances:
                        if aggr["code"] in step_description or step_description in ["\u00d6l\u00fcm Neticesi (TCK 87/4)", "Kemik K\u0131r\u0131\u011f\u0131 (TCK 87/3)"]:
                            aggr_sentence = self.generate_aggravated_sentence(aggr, {"final_penalty": step_penalty})
                            if aggr_sentence:
                                parts.append({
                                    "type": "aggravated",
                                    "text": aggr_sentence,
                                    "description": step_description,
                                    "penalty": step_penalty.copy()
                                })
                            break

                elif "Alt S\u0131n\u0131r Uygulamas\u0131" in step_description:
                    if minimum_adjustment.get("was_adjusted", False):
                        min_sentence = self.generate_minimum_adjustment_sentence(
                            minimum_adjustment,
                            {"final_penalty": step_penalty}
                        )
                        if min_sentence:
                            parts.append({
                                "type": "minimum_adjustment",
                                "text": min_sentence,
                                "description": "Alt S\u0131n\u0131r Gerek\u00e7esi",
                                "penalty": step_penalty.copy()
                            })

                elif "Üst Sınır Denetimi (TCK 61/7)" in step_description:
                    cap_sentence = self.generate_provision_sentence(
                        {"key": "tck_61_7_ust_sinir"},
                        {"final_penalty": step_penalty}
                    )
                    if cap_sentence:
                        parts.append({
                            "type": "provision",
                            "text": cap_sentence,
                            "description": step_description,
                            "penalty": step_penalty.copy()
                        })

                elif "Basit Yargılama Usulü" in step_description:
                    basit_sentence = self.generate_provision_sentence(
                        {"key": "basit_yargilama_usulu", "ratio": step.get("ratio", "1/4")},
                        {"final_penalty": step_penalty}
                    )
                    if basit_sentence:
                        parts.append({
                            "type": "provision",
                            "text": basit_sentence,
                            "description": step_description,
                            "penalty": step_penalty.copy()
                        })

                else:
                    for prov in self.get_ordered_common_provisions(form_data["common_provisions"]):
                        from data.suc_tanimlari import ORTAK_HUKUMLER
                        prov_data = ORTAK_HUKUMLER.get(prov["key"], {})
                        if self._is_matching_common_provision_step(prov, prov_data, step_description):
                            if prov["key"] == "takdiri_indirim":
                                sub_option = prov.get("sub_option", "")
                                if "Uygulanmas\u0131n" in sub_option:
                                    takdiri_red_sentence = self.generate_takdiri_indirim_red_sentence({"final_penalty": step_penalty})
                                    parts.append({
                                        "type": "takdiri_indirim_red",
                                        "text": takdiri_red_sentence,
                                        "description": "Takdiri İndirim Uygulanmaması",
                                        "penalty": step_penalty.copy()
                                    })
                                else:
                                    takdiri_sentence = self.generate_takdiri_indirim_sentence({"final_penalty": step_penalty})
                                    parts.append({
                                        "type": "takdiri_indirim",
                                        "text": takdiri_sentence,
                                        "description": "Takdiri İndirim",
                                        "penalty": step_penalty.copy()
                                    })
                            else:
                                prov_sentence = self.generate_provision_sentence(prov, {"final_penalty": step_penalty})
                                if prov_sentence:
                                    parts.append({
                                        "type": "provision",
                                        "text": prov_sentence,
                                        "description": step_description,
                                        "penalty": step_penalty.copy()
                                    })
                            break

            # "Takdiri İndirim Uygulanmasın" seçeneğinde hesap adımı oluşmadığı için
            # red cümlesini manuel olarak ekle.
            has_takdiri_red = any(p.get("type") == "takdiri_indirim_red" for p in parts)
            if not has_takdiri_red:
                for prov in form_data.get("common_provisions", []):
                    if prov.get("key") == "takdiri_indirim" and "Uygulanmasın" in str(prov.get("sub_option", "")):
                        takdiri_red_sentence = self.generate_takdiri_indirim_red_sentence(
                            {"final_penalty": penalty_result.get("final_penalty", {})}
                        )
                        parts.append({
                            "type": "takdiri_indirim_red",
                            "text": takdiri_red_sentence,
                            "description": "Takdiri İndirim Uygulanmaması",
                            "penalty": penalty_result.get("final_penalty", {}).copy() if isinstance(penalty_result.get("final_penalty", {}), dict) else {}
                        })
                        break

            has_yas_31_4_no = any("Yaş Küçüklüğü Uygulanmaması (TCK 31/4)" in str(p.get("description", "")) for p in parts)
            if not has_yas_31_4_no:
                for prov in form_data.get("common_provisions", []):
                    if prov.get("key") == "yas_kucuklugu" and str(prov.get("tck_31_4_mode", "")) == "no_31_3":
                        sentence = self.generate_provision_sentence(
                            prov,
                            {"final_penalty": penalty_result.get("final_penalty", {})},
                        )
                        if sentence:
                            parts.append({
                                "type": "provision",
                                "text": sentence,
                                "description": "Yaş Küçüklüğü Uygulanmaması (TCK 31/4)",
                                "penalty": penalty_result.get("final_penalty", {}).copy() if isinstance(penalty_result.get("final_penalty", {}), dict) else {},
                            })
                        break

            self.append_shared_tail_parts(parts, form_data, penalty_result, include_auto_adli=True)

            return parts
        except Exception as e:
            print(f"Hata: {e}")
            return []
    def generate_minimum_adjustment_sentence(self, min_adjustment, penalty_result):
        """Alt sınır gerekçe cümlesini oluştur"""
        try:
            penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
            
            # Çocuk suçluluğu kontrolü
            is_child = self.is_child_crime()
            required_min = min_adjustment.get("required_min") or {}
            min_year = int(required_min.get("yil", 0))
            min_month = int(required_min.get("ay", 0))
            min_day = int(required_min.get("gun", 0))

            min_parts = []
            if min_year > 0:
                min_parts.append(f"{min_year} yıl")
            if min_month > 0:
                min_parts.append(f"{min_month} ay")
            if min_day > 0:
                min_parts.append(f"{min_day} gün")
            min_ceza_text = " ".join(min_parts).strip()
             
            variables = {
                "sanığın": "sanığın" if not is_child else "adli süreçteki çocuğun",
                "ceza_metni": f"<b>{penalty_text} ile cezalandırılmasına,</b>",
                "min_ceza": min_ceza_text
            }
            
            article = min_adjustment["article"]
            aggravated_code = min_adjustment["aggravated_code"]
            
            if aggravated_code == "87/1":
                if article == "86/1":
                    template = self.template_registry.render(
                        "kasten_yaralama/minimum/87_1_86_1/v1",
                        {
                            "[sanığın]": variables["sanığın"],
                            "[CEZA_METNI]": variables["ceza_metni"],
                        },
                        fallback=(
                            "Ancak, TCK'nın 87/1-son cümle düzenlemesi uyarınca, birinci fıkraya giren "
                            "hallerde verilecek ceza {min_ceza}dan az olamayacağından, {sanığın} {ceza_metni}"
                        ),
                    )
                elif article == "86/3":
                    template = self.template_registry.render(
                        "kasten_yaralama/minimum/87_1_86_3/v1",
                        {
                            "[sanığın]": variables["sanığın"],
                            "[CEZA_METNI]": variables["ceza_metni"],
                        },
                        fallback=(
                            "Ancak, TCK'nın 87/1-son cümle düzenlemesi uyarınca, üçüncü fıkraya giren "
                            "hallerde verilecek ceza {min_ceza}dan az olamayacağından, {sanığın} {ceza_metni}"
                        ),
                    )
                else:
                    template = "Alt sınır gerekçesi oluşturulamadı."
                    
            elif aggravated_code == "87/2":
                if article == "86/1":
                    template = self.template_registry.render(
                        "kasten_yaralama/minimum/87_2_86_1/v1",
                        {
                            "[sanığın]": variables["sanığın"],
                            "[CEZA_METNI]": variables["ceza_metni"],
                        },
                        fallback=(
                            "Ancak, TCK'nın 87/2-son cümle düzenlemesi uyarınca, birinci fıkraya giren "
                            "hallerde verilecek ceza {min_ceza}dan az olamayacağından, {sanığın} {ceza_metni}"
                        ),
                    )
                elif article == "86/3":
                    template = self.template_registry.render(
                        "kasten_yaralama/minimum/87_2_86_3/v1",
                        {
                            "[sanığın]": variables["sanığın"],
                            "[CEZA_METNI]": variables["ceza_metni"],
                        },
                        fallback=(
                            "Ancak, TCK'nın 87/2-son cümle düzenlemesi uyarınca, üçüncü fıkraya giren "
                            "hallerde verilecek ceza {min_ceza}dan az olamayacağından, {sanığın} {ceza_metni}"
                        ),
                    )
                else:
                    template = "Alt sınır gerekçesi oluşturulamadı."
            else:
                template = "Bilinmeyen ağırlaşmış hal için alt sınır gerekçesi."

            # Şablonda eski sabit alt sınır ifadesi varsa, seçili döneme göre dinamik hale getir.
            min_ceza = variables.get("min_ceza", "").strip()
            if min_ceza:
                import re
                dynamic_min_text = f"hallerde verilecek ceza {min_ceza}dan az olamayacağından,"
                # Eski/sabit tüm alt sınır kalıplarını dinamik min ceza metnine çevir.
                template = re.sub(
                    r"hallerde verilecek cezanın alt sınırı\s+[^,]+?\s+hapis cezası olduğundan,",
                    dynamic_min_text,
                    template,
                    flags=re.IGNORECASE
                )
                template = re.sub(
                    r"hallerde verilecek ceza\s+[^,]+?yıldan az olamayacağından,",
                    dynamic_min_text,
                    template,
                    flags=re.IGNORECASE
                )
                # Kullanıcı düzenlemesi/HTML etiketleri nedeniyle ara metin değişse bile
                # alt sınır cümlesini dinamik min ceza metniyle normalize et.
                template = re.sub(
                    r"hallerde verilecek ceza.*?az olamayacağından,",
                    dynamic_min_text,
                    template,
                    flags=re.IGNORECASE | re.DOTALL
                )
                template = re.sub(
                    r"hallerde verilecek ceza.*?olduğundan,",
                    dynamic_min_text,
                    template,
                    flags=re.IGNORECASE | re.DOTALL
                )
            
            if "{sanığın}" in template or "{ceza_metni}" in template or "{min_ceza}" in template:
                return self.safe_format(template, variables)
            return template
        except Exception as e:
            print(f"Alt sınır gerekçe cümlesi hatası: {e}")
            return "Alt sınır gerekçesi oluşturulamadı."
        
    def generate_qualified_sentence(self, qualified_data, penalty_result):
        """Nitelikli hal cümlesini oluştur"""
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        
        # Nitelik verisini bul
        nitelik = None
        for n in self.crime_data["nitelikli_haller"]:
            if n["kod"] == qualified_data["code"]:
                nitelik = n
                break
        
        if not nitelik:
            return f"Bilinmeyen nitelik: {qualified_data['code']}"
        
        # Alt seçenekler varsa metni oluştur
        if "sub_options" in qualified_data and qualified_data["sub_options"]:
            selected_text = " ve ".join(qualified_data["sub_options"])
            if nitelik.get("karsi_eklenir", False):
                selected_text += " karşı"
        else:
            selected_text = nitelik["text"]
            if nitelik.get("karsi_eklenir", False):
                selected_text += " karşı"
        
        # Oran formatını düzelt (tam sayılar için "kat" ekle)
        formatted_ratio = self.format_ratio_with_kat(qualified_data["ratio"])
        
        variables = {
            "Sanığın": "Sanığın",
            "seçilen_nitelikli_haller": selected_text,
            "karsi_ek": " karşı" if nitelik.get("karsi_eklenir", False) else "",
            "madde_kodu": qualified_data["code"],
            "oran": formatted_ratio,
            "yeni_ceza_metni": f"<b>{penalty_text}</b>"
        }
        
        template = self.template_registry.render(
            "kasten_yaralama/nitelikli_hal/86_3/v1",
            {},
            fallback=(
                "{Sanığın} bu suçu <b>{seçilen_nitelikli_haller}</b> "
                "işlediği anlaşılmakla; cezasında TCK'nın {madde_kodu} uyarınca "
                "{oran} oranında artırım yapılmak suretiyle {yeni_ceza_metni} ile cezalandırılmasına,"
            ),
        )
        
        return self.safe_format(template, variables)
        
    def clear_form(self):
        """Formu temizle (override)"""
        super().clear_form()
        
        # Kadına karşı checkbox
        if self.kadina_karsi_cb:
            self.kadina_karsi_cb.setChecked(False)
        
        # Ağırlaşmış halleri temizle
        for cb in self.aggravated_checkboxes.values():
            cb.setChecked(False)
            cb.setEnabled(True)  # 87/4 devre dışı bırakma durumunu sıfırla
        
        # Nitelikli halleri yeniden etkinleştir
        for cb in self.qualified_checkboxes.values():
            cb.setEnabled(True)
