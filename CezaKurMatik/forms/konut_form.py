#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from qt_compat import *
from forms.base_form import BaseCrimeForm, NoWheelComboBox

class KonutForm(BaseCrimeForm):
    def supports_apc_choice(self):
        return bool(self.article_combo.currentData() == "116/2")

    def __init__(self, crime_data, calculator, parent=None):
        self.cebir_cb = None
        self.tehdit_cb = None
        self.gece_cb = None
        self.target_combo = None
        super().__init__(crime_data, calculator, parent)
        self._normalize_1161_1162_templates_persist()
        self._normalize_1164_templates_persist()
        self._normalize_qualified_template_persist()

    def _is_widget_alive(self, widget):
        if widget is None:
            return False
        try:
            widget.objectName()
            return True
        except RuntimeError:
            return False

    def _normalize_1161_1162_template_text(self, template_id, text):
        s = str(text or "")
        if template_id == "konut_dokunulmazliginin_ihlali/base_crime/116_1/v1":
            s = s.replace(
                "konut dokunulmazlığını ihlal suçunu",
                "<b>konut dokunulmazlığını ihlal</b> suçunu",
            )
            s = s.replace("<b><b>konut dokunulmazlığını ihlal</b></b>", "<b>konut dokunulmazlığını ihlal</b>")
        elif template_id == "konut_dokunulmazliginin_ihlali/base_crime/116_2/v1":
            s = s.replace(
                "işyeri dokunulmazlığını ihlal suçunu",
                "<b>işyeri dokunulmazlığını ihlal</b> suçunu",
            )
            s = s.replace("<b><b>işyeri dokunulmazlığını ihlal</b></b>", "<b>işyeri dokunulmazlığını ihlal</b>")
        return s

    def _normalize_1161_1162_templates_persist(self):
        self._persist_template_normalization(
            [
                "konut_dokunulmazliginin_ihlali/base_crime/116_1/v1",
                "konut_dokunulmazliginin_ihlali/base_crime/116_2/v1",
            ],
            self._normalize_1161_1162_template_text,
        )

    def _normalize_qualified_template_text(self, text):
        s = str(text or "")
        s = s.replace(
            "{Sanığın} konut dokunulmazlığını ihlal suçunu {seçilen_nitelikli_haller} işlediği anlaşılmakla;",
            "{Sanığın} suçu {seçilen_nitelikli_haller} işlediği anlaşılmakla;",
        )
        s = s.replace(
            "{Sanığın} <b>konut dokunulmazlığını ihlal</b> suçunu {seçilen_nitelikli_haller} işlediği anlaşılmakla;",
            "{Sanığın} suçu {seçilen_nitelikli_haller} işlediği anlaşılmakla;",
        )
        s = s.replace(
            "{Sanığın} {suc_ifadesi} suçunu {seçilen_nitelikli_haller} işlediği anlaşılmakla;",
            "{Sanığın} suçu {seçilen_nitelikli_haller} işlediği anlaşılmakla;",
        )
        return s

    def _normalize_qualified_template_persist(self):
        self._persist_template_normalization("konut/nitelikli_hal/birlesik/v1", self._normalize_qualified_template_text)

    def _normalize_1164_template_text(self, template_id, text):
        s = str(text or "")
        if template_id == "konut/temel_suc/116_4_konut/v1":
            s = s.replace(
                "{Sanığın}, {secilen_116_4_durumu}mağdurun konutuna {secilen_nitelikli_haller} girmek şeklindeki eylemi nedeniyle konut dokunulmazlığını ihlal suçunu işlediği sabit olmakla;",
                "{Sanığın}, {suc_ifadesi} suçunu işlediği sabit olmakla;",
            )
            s = s.replace(
                "{Sanığın}, {secilen_116_4_durumu}mağdurun konutuna girmek şeklindeki eylemi nedeniyle konut dokunulmazlığını ihlal suçunu işlediği sabit olmakla;",
                "{Sanığın}, {suc_ifadesi} suçunu işlediği sabit olmakla;",
            )
            s = s.replace(
                "{Sanığın}, {secilen_116_4_durumu}<b>konut dokunulmazlığını ihlal</b> suçunu işlediği sabit olmakla;",
                "{Sanığın}, {suc_ifadesi} suçunu işlediği sabit olmakla;",
            )
        elif template_id == "konut/temel_suc/116_4_isyeri/v1":
            s = s.replace(
                "{Sanığın}, {secilen_116_4_durumu}mağdura ait iş yerine {secilen_nitelikli_haller} girmek şeklindeki eylemi nedeniyle konut dokunulmazlığını ihlal suçunu işlediği sabit olmakla;",
                "{Sanığın}, {suc_ifadesi} suçunu işlediği sabit olmakla;",
            )
            s = s.replace(
                "{Sanığın}, {secilen_116_4_durumu}mağdura ait iş yerine girmek şeklindeki eylemi nedeniyle konut dokunulmazlığını ihlal suçunu işlediği sabit olmakla;",
                "{Sanığın}, {suc_ifadesi} suçunu işlediği sabit olmakla;",
            )
            s = s.replace(
                "{Sanığın}, {secilen_116_4_durumu}<b>işyeri dokunulmazlığını ihlal</b> suçunu işlediği sabit olmakla;",
                "{Sanığın}, {suc_ifadesi} suçunu işlediği sabit olmakla;",
            )
        return s

    def _normalize_1164_templates_persist(self):
        self._persist_template_normalization(
            [
                "konut/temel_suc/116_4_konut/v1",
                "konut/temel_suc/116_4_isyeri/v1",
            ],
            self._normalize_1164_template_text,
        )
        
    def update_special_conditions(self):
        """Konut dokunulmazlığı için özel durumlar"""
        self.cebir_cb = None
        self.tehdit_cb = None
        self.gece_cb = None
        self.target_combo = None

        # Önceki widget'ları temizle
        while self.special_conditions_layout.count():
            child = self.special_conditions_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        current_article = self.article_combo.currentData()
        
        if current_article == "116/4":
            # Cebir/tehdit/gece vakti seçenekleri
            conditions_label = QLabel("Nitelikli Durumlar:")
            self.special_conditions_layout.addWidget(conditions_label)
            
            self.cebir_cb = QCheckBox("Cebir suretiyle")
            self.cebir_cb.stateChanged.connect(self._emit_form_changed)
            self.special_conditions_layout.addWidget(self.cebir_cb)
            
            self.tehdit_cb = QCheckBox("Tehdit suretiyle")
            self.tehdit_cb.stateChanged.connect(self._emit_form_changed)
            self.special_conditions_layout.addWidget(self.tehdit_cb)
            
            self.gece_cb = QCheckBox("Gece vakti")
            self.gece_cb.stateChanged.connect(self._emit_form_changed)
            self.special_conditions_layout.addWidget(self.gece_cb)
            
            # Hangi fıkraya uygulanacağı seçimi
            target_label = QLabel("Uygulama Alanı:")
            self.special_conditions_layout.addWidget(target_label)
            
            # DÜZELTME: Mouse wheel devre dışı ComboBox kullan
            self.target_combo = NoWheelComboBox()
            self.target_combo.addItem("Konut (116/1)", "116/1")
            self.target_combo.addItem("İşyeri (116/2)", "116/2")
            self.target_combo.currentTextChanged.connect(self._emit_form_changed)
            self.special_conditions_layout.addWidget(self.target_combo)
            
    def get_form_data(self):
        """Form verilerini al (override)"""
        data = super().get_form_data()
        
        current_article = self.article_combo.currentData()
        
        if current_article == "116/4":
            data["special_conditions"] = []
            if self._is_widget_alive(self.cebir_cb) and self.cebir_cb.isChecked():
                data["special_conditions"].append("cebir")
            if self._is_widget_alive(self.tehdit_cb) and self.tehdit_cb.isChecked():
                data["special_conditions"].append("tehdit")
            if self._is_widget_alive(self.gece_cb) and self.gece_cb.isChecked():
                data["special_conditions"].append("gece")
                
            if self._is_widget_alive(self.target_combo):
                data["target_article"] = self.target_combo.currentData()
        
        return data

    def _format_116_4_condition_text(self, special_conditions):
        """116/4 işleniş biçimlerini ortak ve akıcı bir ifadede birleştir."""
        selected = set(special_conditions or [])
        has_cebir = "cebir" in selected
        has_tehdit = "tehdit" in selected
        has_gece = "gece" in selected

        if has_cebir and has_tehdit:
            manner = "cebir ve tehdit suretiyle"
        elif has_cebir:
            manner = "cebir suretiyle"
        elif has_tehdit:
            manner = "tehdit suretiyle"
        else:
            manner = ""

        if has_gece:
            return f"{manner} gece vakti".strip()
        return manner
        
    def generate_base_sentence(self, form_data, penalty_result):
        """Temel konut dokunulmazlığı cümlesini oluştur"""
        article = form_data["article"]
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        
        # Çocuk suçluluğu kontrolü
        is_child = self.is_child_crime(form_data)
        
        # Değişkenler
        variables = {
            "Sanığın": "Sanığın" if not is_child else "Adli süreçteki çocuğun",
            "sanığın": "sanığın" if not is_child else "adli süreçteki çocuğun",
            "ceza_metni": f"<b>{penalty_text} ile cezalandırılmasına,</b>",
            "teşdit_varsa": self.get_tesdit_or_takdiren(form_data),
            "birden_fazla_nitelikli_hal": self.get_multiple_qualified_text(form_data),
            "secilen_nitelikli_haller": self.get_selected_qualified_text(form_data)
        }
        
        # Şablon seçimi
        if article == "116/1":
            return self.render_form_template(
                template_id="konut_dokunulmazliginin_ihlali/base_crime/116_1/v1",
                variables={
                    "{Sanığın}": variables["Sanığın"],
                    "{sanığın}": variables["sanığın"],
                    "{suc_adi}": "konut dokunulmazlığını ihlal",
                    "{kanun_maddesi}": "116/1.",
                    "{ceza_metni}": variables["ceza_metni"],
                    "{teşdit_varsa}": variables["teşdit_varsa"],
                },
                fallback=(
                    "{Sanığın}, <b>konut dokunulmazlığını ihlal</b> suçunu işlediği sabit olmakla; "
                    "suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, "
                    "{sanığın} amaç ve saiki göz önüne alınarak eylemine uyan "
                    "TCK'nın 116/1. maddesi uyarınca {teşdit_varsa}{ceza_metni}"
                ),
                group="Temel Suç",
                title="116/1",
                rules_ref="konut_base_116_1",
            )
        
        elif article == "116/2":
            return self.render_form_template(
                template_id="konut_dokunulmazliginin_ihlali/base_crime/116_2/v1",
                variables={
                    "{Sanığın}": variables["Sanığın"],
                    "{sanığın}": variables["sanığın"],
                    "{suc_adi}": "işyeri dokunulmazlığını ihlal",
                    "{kanun_maddesi}": "116/2.",
                    "{ceza_metni}": variables["ceza_metni"],
                    "{teşdit_varsa}": variables["teşdit_varsa"],
                },
                fallback=(
                    "{Sanığın}, <b>işyeri dokunulmazlığını ihlal</b> suçunu işlediği sabit olmakla; "
                    "suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, "
                    "{sanığın} amaç ve saiki göz önüne alınarak eylemine uyan "
                    "TCK'nın 116/2. maddesi uyarınca {teşdit_varsa}{ceza_metni}"
                ),
                group="Temel Suç",
                title="116/2",
                rules_ref="konut_base_116_2",
            )
        
        elif article == "116/4":
            # Özel durumları al
            special_conditions = form_data.get("special_conditions", [])
            target_article = form_data.get("target_article", "116/1")
            
            condition_text = self._format_116_4_condition_text(special_conditions)
            
            variables["secilen_116_4_durumu"] = condition_text + " " if condition_text else ""
            
            if target_article == "116/1":
                if condition_text:
                    suc_ifadesi = f"<b>{condition_text} konut dokunulmazlığını ihlal</b>"
                else:
                    suc_ifadesi = "<b>nitelikli konut dokunulmazlığını ihlal</b>"
                return self.render_form_template(
                    template_id="konut/temel_suc/116_4_konut/v1",
                    variables={
                        "{Sanığın}": variables["Sanığın"],
                        "{sanığın}": variables["sanığın"],
                        "{secilen_116_4_durumu}": variables["secilen_116_4_durumu"],
                        "{suc_ifadesi}": suc_ifadesi,
                        "{teşdit_varsa}": variables["teşdit_varsa"],
                        "{ceza_metni}": variables["ceza_metni"],
                    },
                    fallback=(
                        "{Sanığın}, {suc_ifadesi} suçunu işlediği sabit olmakla; "
                        "suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, "
                        "{sanığın} amaç ve saiki göz önüne alınarak eylemine uyan "
                        "TCK'nın 116/4. maddesi uyarınca {teşdit_varsa}{ceza_metni}"
                    ),
                    group="Temel Suç",
                    title="116/4 Konut",
                    rules_ref="konut_base_116_4_konut",
                )
            else:  # 116/2
                if condition_text:
                    suc_ifadesi = f"<b>{condition_text} işyeri dokunulmazlığını ihlal</b>"
                else:
                    suc_ifadesi = "<b>nitelikli işyeri dokunulmazlığını ihlal</b>"
                return self.render_form_template(
                    template_id="konut/temel_suc/116_4_isyeri/v1",
                    variables={
                        "{Sanığın}": variables["Sanığın"],
                        "{sanığın}": variables["sanığın"],
                        "{secilen_116_4_durumu}": variables["secilen_116_4_durumu"],
                        "{suc_ifadesi}": suc_ifadesi,
                        "{teşdit_varsa}": variables["teşdit_varsa"],
                        "{ceza_metni}": variables["ceza_metni"],
                    },
                    fallback=(
                        "{Sanığın}, {suc_ifadesi} suçunu işlediği sabit olmakla; "
                        "suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, "
                        "{sanığın} amaç ve saiki göz önüne alınarak eylemine uyan "
                        "TCK'nın 116/4. maddesi uyarınca {teşdit_varsa}{ceza_metni}"
                    ),
                    group="Temel Suç",
                    title="116/4 İşyeri",
                    rules_ref="konut_base_116_4_isyeri",
                )
        else:
            template = "Geçersiz konut maddesi: {article}"
        
        return self.safe_format(template, variables)
        
    def get_selected_qualified_text(self, form_data):
        """Seçilen nitelikli hallerin metnini al"""
        selected = []
        
        for qual in form_data.get("qualified_circumstances", []):
            # Nitelik verisini bul
            for n in self.crime_data["nitelikli_haller"]:
                if n["kod"] == qual["code"]:
                    selected.append(n["text"])
                    break
        
        if len(selected) > 1:
            return " ve ".join(selected)
        elif len(selected) == 1:
            return selected[0]
        else:
            return ""
            
    def get_multiple_qualified_text(self, form_data):
        """Birden fazla nitelikli hal kontrolü - DÜZELTME: Sadece nitelikli haller"""
        qualified_count = len(form_data.get("qualified_circumstances", []))
        
        # Sadece nitelikli haller 1'den fazla ise metni ekle
        if qualified_count > 1:
            return "kanunda öngörülen nitelikli hallerden birden fazlasının birlikte bulunması, "
        return ""
        
    def clear_form(self):
        """Formu temizle (override)"""
        super().clear_form()
        
        # Özel durumları temizle
        if self._is_widget_alive(self.cebir_cb):
            self.cebir_cb.setChecked(False)
        if self._is_widget_alive(self.tehdit_cb):
            self.tehdit_cb.setChecked(False)
        if self._is_widget_alive(self.gece_cb):
            self.gece_cb.setChecked(False)
        
        if self._is_widget_alive(self.target_combo):
            self.target_combo.setCurrentIndex(0)

    def get_ordered_qualified_adjustments(self, qualified_circumstances):
        """Konut için nitelikli haller tek artırım olarak uygulanır (en yüksek oran)."""
        if not qualified_circumstances:
            return []
        max_ratio = 0
        max_ratio_text = "0"
        for qual in qualified_circumstances:
            ratio_val = self.calculator.parse_ratio(str(qual.get("ratio", "0")))
            if ratio_val > max_ratio:
                max_ratio = ratio_val
                max_ratio_text = str(qual.get("ratio", "0"))
        return [{
            "type": "increase",
            "ratio": max_ratio_text,
            "description": "Nitelikli hal (birleşik)"
        }]

    def generate_combined_qualified_sentence(self, qualified_circumstances, penalty_result, form_data=None):
        """Konut dokunulmazlığında birleşik nitelikli hal cümlesi."""
        try:
            penalty_text = self.calculator.format_penalty_display(penalty_result["final_penalty"])

            max_ratio = 0
            max_ratio_text = "0"
            selected_texts = []
            selected_codes = []

            for qual in qualified_circumstances:
                ratio_val = self.calculator.parse_ratio(str(qual.get("ratio", "0")))
                if ratio_val > max_ratio:
                    max_ratio = ratio_val
                    max_ratio_text = str(qual.get("ratio", "0"))
                selected_codes.append(qual.get("code", ""))

                for nitelik in self.crime_data["nitelikli_haller"]:
                    if nitelik["kod"] == qual["code"]:
                        if qual.get("sub_options"):
                            selected_text = " ve ".join(qual["sub_options"])
                            if nitelik.get("karsi_eklenir", False):
                                selected_text += " karşı"
                        else:
                            selected_text = nitelik["text"]
                            if nitelik.get("karsi_eklenir", False) and not selected_text.endswith(" karşı"):
                                selected_text += " karşı"
                        selected_texts.append(selected_text)
                        break

            if len(selected_texts) >= 3:
                combined_text = ", ".join(selected_texts[:-1]) + " ve " + selected_texts[-1]
            elif len(selected_texts) == 2:
                combined_text = " ve ".join(selected_texts)
            elif len(selected_texts) == 1:
                combined_text = selected_texts[0]
            else:
                combined_text = "nitelikli haller"

            roles = self.get_actor_roles(form_data)
            formatted_ratio = self.format_ratio_with_kat(max_ratio_text)

            suffixes = []
            for code in selected_codes:
                _, _, suffix = code.partition("-")
                if suffix and suffix not in suffixes:
                    suffixes.append(suffix)
            madde_kodu = "119/1"
            if suffixes:
                madde_kodu = f"{madde_kodu}-" + ".".join(suffixes)

            variables = {
                "Sanığın": roles["Sanığın"],
                "seçilen_nitelikli_haller": combined_text,
                "oran": formatted_ratio,
                "madde_kodu": madde_kodu,
                "madde_eki": "" if "cümle" in str(madde_kodu) else " maddesi",
                "ceza_metni": f"<b>{penalty_text} ile cezalandırılmasına,</b>"
            }

            current_article = self.article_combo.currentData()
            target_article = "116/1"
            if current_article == "116/2":
                target_article = "116/2"
            elif current_article == "116/4" and self._is_widget_alive(self.target_combo):
                target_article = self.target_combo.currentData() or "116/1"

            template = self.template_registry.render(
                "konut/nitelikli_hal/birlesik/v1",
                {},
                fallback=(
                    "{Sanığın} suçu {seçilen_nitelikli_haller} işlediği anlaşılmakla; "
                    "cezasında TCK'nın {madde_kodu}{madde_eki} uyarınca {oran} oranında artırım yapılmak suretiyle "
                    "{ceza_metni}"
                ),
            )

            sentence = self.safe_format(template, variables)
            # Koruma: Eski/kayıtlı şablonlarda placeholder dönüşmezse rol dilini zorla düzelt.
            if self.is_child_crime(form_data):
                sentence = sentence.replace("Sanığın suçu", "Adli süreçteki çocuğun suçu")
                sentence = sentence.replace("Sanığın", "Adli süreçteki çocuğun")
                sentence = sentence.replace("sanığın", "adli süreçteki çocuğun")
            return sentence
        except Exception as e:
            print(f"Hata: {e}")
            return "Cümle oluşturulamadı."




