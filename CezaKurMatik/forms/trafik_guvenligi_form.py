#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import re
from qt_compat import QButtonGroup, QCheckBox, QGroupBox, QHBoxLayout, QRadioButton, QVBoxLayout
from forms.base_form import BaseCrimeForm


class TrafikGuvenligiForm(BaseCrimeForm):
    def __init__(self, crime_data, calculator, parent=None):
        self.suruculuk_durumu = {}
        self.crime_date_group = None
        self.crime_date_old_rb = None
        self.crime_date_new_rb = None
        super().__init__(crime_data, calculator, parent)
        self.update_special_conditions()
        try:
            self.special_conditions_widget.setVisible(self.special_conditions_layout.count() > 0)
        except Exception:
            pass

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
        self.crime_date_new_rb.setChecked(True)

        self.crime_date_group.addButton(self.crime_date_old_rb)
        self.crime_date_group.addButton(self.crime_date_new_rb)

        self.crime_date_old_rb.toggled.connect(self.on_crime_date_changed)
        self.crime_date_new_rb.toggled.connect(self.on_crime_date_changed)

        layout.addWidget(self.crime_date_old_rb)
        layout.addWidget(self.crime_date_new_rb)
        layout.addStretch()
        parent_layout.addWidget(group)

    def is_new_date_regime(self):
        return bool(self.crime_date_new_rb and self.crime_date_new_rb.isChecked())

    def on_crime_date_changed(self):
        self.load_default_values()
        self.form_changed.emit()

    def _roles(self):
        is_child = self.is_child_crime()
        return {
            "Sanığın": "Sanığın" if not is_child else "Adli süreçteki çocuğun",
            "sanığın": "sanığın" if not is_child else "adli süreçteki çocuğun",
        }

    def _old_law_prefix(self):
        return self.render_form_template(
            "trafik_guvenligi/oldlaw/7550_ref/v1",
            {},
            "7550 sayılı Kanun ile değişiklik öncesi lehe olan",
            group="Temel Suç",
            title="Eski Kanun İbaresi",
            rules_ref="oldlaw_prefix_7550",
        )

    def update_special_conditions(self):
        while self.special_conditions_layout.count():
            child = self.special_conditions_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        self.suruculuk_durumu = {}
        if self.article_combo.currentData() != "179/3":
            return

        grp = QGroupBox("179/3 Seçenekleri")
        lay = QVBoxLayout(grp)
        options = [
            ("alkol", "Alkol etkisinde"),
            ("uyusturucu", "Uyuşturucu madde etkisinde"),
        ]
        for key, text in options:
            cb = QCheckBox(text)
            cb.stateChanged.connect(self._emit_form_changed)
            cb.stateChanged.connect(lambda state, k=key: self._on_179_3_option_changed(k, state))
            lay.addWidget(cb)
            self.suruculuk_durumu[key] = cb

        self.special_conditions_layout.addWidget(grp)

    def _on_179_3_option_changed(self, changed_key, state):
        # Tek seçim mantığı: birisi seçilince diğeri kapanır.
        if state != 2:
            return
        for key, cb in self.suruculuk_durumu.items():
            if key != changed_key and cb.isChecked():
                cb.blockSignals(True)
                cb.setChecked(False)
                cb.blockSignals(False)
        self.form_changed.emit()

    def get_form_data(self):
        data = super().get_form_data()
        data["crime_date_regime"] = "new" if self.is_new_date_regime() else "old"
        selected = [k for k, cb in self.suruculuk_durumu.items() if cb.isChecked()]
        data["trafik_179_3_neden"] = selected[0] if selected else ""
        return data

    def load_default_values(self):
        """Varsayılan ceza değerlerini suç tarihine göre yükle."""
        try:
            current_article = self.article_combo.currentData()
            if not current_article or current_article not in self.crime_data.get("fikralar", {}):
                return super().load_default_values()

            fikra_data = self.crime_data["fikralar"][current_article]
            use_new = self.is_new_date_regime()

            # 04.06.2025 öncesi:
            # 179/2 -> "üç aydan iki yıla kadar"
            # 179/3 -> "yukarıdaki fıkra hükmüne göre" (179/2 ile aynı)
            old_alt_sinir_map = {
                "179/2": {"yil": 0, "ay": 3, "gun": 0},
                "179/3": {"yil": 0, "ay": 3, "gun": 0},
            }

            if (not use_new) and current_article in old_alt_sinir_map:
                alt_sinir = old_alt_sinir_map[current_article]
            else:
                alt_key = "alt_sinir_yeni" if use_new and "alt_sinir_yeni" in fikra_data else "alt_sinir"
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
        except Exception as e:
            print(f"Hata: {e}")
            super().load_default_values()

    def _apply_old_law_reference(self, text, article_code):
        """04.06.2025 öncesi rejimde 179/2 ve 179/3 için eski kanun atfını uygula."""
        try:
            if self.is_new_date_regime():
                return text
            t = str(text or "")
            oldlaw_prefix = self._old_law_prefix()
            oldlaw_prefix_norm = str(oldlaw_prefix or "").strip()

            if article_code == "179/2":
                new_ref = f"{oldlaw_prefix} TCK'nın 179/2 maddesi uyarınca"
            elif article_code == "179/3":
                new_ref = (
                    "TCK'nın 179/3 maddesi delaleti ile "
                    f"{oldlaw_prefix} TCK'nın 179/2 maddesi uyarınca"
                )
            else:
                return t

            patterns = [
                rf"TCK[’']n[ıi]n\s*{re.escape(article_code)}\s*maddesi\s*uyarınca",
                rf"TCK[’']n[ıi]n\s*{re.escape(article_code)}\s*uyarınca",
                rf"TCK\s*[’']?n[ıi]n\s*{re.escape(article_code)}[^,;]*?\s*uyarınca",
            ]
            for p in patterns:
                t = re.sub(p, new_ref, t, flags=re.IGNORECASE)

            # Şablonda eski kanun ibaresi zaten varsa tekrar eklenmesini engelle.
            # Örn: "7550 ... 7550 ... TCK'nın 179/2 ..."
            if oldlaw_prefix_norm:
                t = re.sub(
                    rf"(?:{re.escape(oldlaw_prefix_norm)}\s+){{2,}}",
                    f"{oldlaw_prefix_norm} ",
                    t,
                    flags=re.IGNORECASE,
                )
            return t
        except Exception:
            return text

    def generate_base_sentence(self, form_data, penalty_result):
        article = form_data.get("article", "179/1")
        roles = self._roles()

        final_penalty = penalty_result.get("final_penalty", {}) if isinstance(penalty_result, dict) else {}
        penalty_text = self.calculator.format_penalty_text(final_penalty)
        if str(penalty_text).strip().lower() == "ceza":
            # Bazı rejimlerde alt sınır 0 olduğundan metin "ceza"ya düşebiliyor;
            # en azından ekrandaki mevcut ceza girdisini kullan.
            fallback_penalty = {
                "years": self._get_numeric_input(self.year_spin),
                "months": self._get_numeric_input(self.month_spin),
                "days": self._get_numeric_input(self.day_spin),
                "fine": self._get_numeric_input(self.fine_spin),
            }
            penalty_text = self.calculator.format_penalty_text(fallback_penalty)
        if str(penalty_text).strip().lower() == "ceza":
            penalty_text = "1 ay hapis cezası"

        tesdit = self.get_tesdit_or_takdiren(form_data)
        ceza_metni = f"<b>{penalty_text} ile cezalandırılmasına,</b>"

        if article == "179/2":
            sentence = self.render_form_template(
                "trafik_guvenligi/base_crime/179_2/v1",
                {
                    "[Sanığın]": roles["Sanığın"],
                    "[sanığın]": roles["sanığın"],
                    "[TEŞDİT]": tesdit,
                    "[CEZA_METNI]": ceza_metni,
                },
                (
                    "[Sanığın] kara, deniz, hava veya demiryolu ulaşım araçlarını kişilerin hayatı, sağlığı veya malvarlığı açısından "
                    "tehlikeli olabilecek şekilde sevk ve idare ederek trafik güvenliğini tehlikeye sokma suçunu işlediği sabit olmakla; "
                    "suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak "
                    "eylemine uyan TCK'nın 179/2 maddesi uyarınca [TEŞDİT][CEZA_METNI]"
                ),
                group="Temel Suç",
                title="Temel Suç - 179/2",
                rules_ref="trafik_guvenligi_base_179_2",
            )
            return self._apply_old_law_reference(sentence, "179/2")

        if article == "179/3":
            neden = form_data.get("trafik_179_3_neden", "")
            if neden == "alkol":
                neden_text = "alkol etkisiyle"
            elif neden == "uyusturucu":
                neden_text = "uyuşturucu madde etkisiyle"
            else:
                neden_text = "alkol veya uyuşturucu madde etkisiyle ya da başka bir nedenle"
            sentence = self.render_form_template(
                "trafik_guvenligi/base_crime/179_3/v1",
                {
                    "[Sanığın]": roles["Sanığın"],
                    "[NEDEN]": neden_text,
                    "[sanığın]": roles["sanığın"],
                    "[TEŞDİT]": tesdit,
                    "[CEZA_METNI]": ceza_metni,
                },
                (
                    "[Sanığın] [NEDEN] emniyetli şekilde araç sevk ve idare edemeyecek halde olmasına rağmen araç kullanarak trafik güvenliğini "
                    "tehlikeye sokma suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, "
                    "[sanığın] amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 179/3 maddesi uyarınca [TEŞDİT][CEZA_METNI]"
                ),
                group="Temel Suç",
                title="Temel Suç - 179/3",
                rules_ref="trafik_guvenligi_base_179_3",
            )
            return self._apply_old_law_reference(sentence, "179/3")

        return self.render_form_template(
            "trafik_guvenligi/base_crime/179_1/v1",
            {
                "[Sanığın]": roles["Sanığın"],
                "[sanığın]": roles["sanığın"],
                "[TEŞDİT]": tesdit,
                "[CEZA_METNI]": ceza_metni,
            },
            (
                "[Sanığın] kara, deniz, hava veya demiryolu ulaşımının güven içinde akışını sağlamak için konulmuş işaretleri değiştirerek, "
                "kullanılamaz hale getirerek, kaldırarak, yanlış işaretler vererek, geçiş, varış, kalkış veya iniş yolları üzerine bir şey koyarak veya teknik "
                "işletim sistemine müdahale ederek başkalarının hayatı, sağlığı veya malvarlığı bakımından tehlikeye neden olmak suretiyle trafik güvenliğini "
                "tehlikeye sokma suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, "
                "[sanığın] amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 179/1 maddesi uyarınca [TEŞDİT][CEZA_METNI]"
            ),
            group="Temel Suç",
            title="Temel Suç - 179/1",
            rules_ref="trafik_guvenligi_base_179_1",
        )


