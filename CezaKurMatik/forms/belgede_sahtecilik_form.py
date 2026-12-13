#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from qt_compat import QCheckBox

from forms.base_form import BaseCrimeForm


class BelgedeSahtecilikForm(BaseCrimeForm):
    def supports_apc_choice(self):
        return bool(self.article_combo.currentData() == "206/1")

    def __init__(self, crime_data, calculator, parent=None):
        self.resmi_belge_hukmunde_cb = None
        super().__init__(crime_data, calculator, parent)
        self._persist_template_normalization(
            [
                "resmi_belgede_sahtecilik/qualified/211/v1",
                "ozel_belgede_sahtecilik/qualified/211/v1",
            ],
            self._normalize_211_template_text,
        )

    def _normalize_211_template_text(self, text):
        return str(text or "").replace("TCK'nın 211 maddesi", "TCK'nın 211. maddesi")

    def create_special_conditions(self, parent_layout):
        self.update_special_conditions()

    def update_special_conditions(self):
        while self.special_conditions_layout.count():
            child = self.special_conditions_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        self.resmi_belge_hukmunde_cb = None
        visible = (
            self.crime_name == "Resmi Belgede Sahtecilik"
            and self.article_combo.currentData() in {"204/1", "204/2"}
        )
        self.special_conditions_widget.setVisible(visible)
        if not visible:
            return

        self.resmi_belge_hukmunde_cb = QCheckBox("Resmi belge hükmünde belge (210/1)")
        self.resmi_belge_hukmunde_cb.stateChanged.connect(self._emit_form_changed)
        self.special_conditions_layout.addWidget(self.resmi_belge_hukmunde_cb)

    def get_form_data(self):
        data = super().get_form_data()
        data["resmi_belge_hukmunde_210_1"] = bool(
            self.resmi_belge_hukmunde_cb
            and self.resmi_belge_hukmunde_cb.isChecked()
            and data.get("article") in {"204/1", "204/2"}
        )
        return data

    BASE_CONFIG = {
        "Resmi Belgede Sahtecilik": {
            "204/1": {
                "template_id": "resmi_belgede_sahtecilik/base_crime/204_1/v1",
                "title": "Temel Suç - 204/1",
                "rules_ref": "resmi_belgede_sahtecilik_base_204_1",
                "fallback": (
                    "[Sanığın] <b>resmi belgede sahtecilik</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, "
                    "suçun işlendiği yer ve zaman, suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak eylemine uyan "
                    "TCK'nın 204/1 maddesi uyarınca [TEŞDİT][CEZA_METNI]"
                ),
            },
            "204/2": {
                "template_id": "resmi_belgede_sahtecilik/base_crime/204_2/v1",
                "title": "Temel Suç - 204/2",
                "rules_ref": "resmi_belgede_sahtecilik_base_204_2",
                "fallback": (
                    "[Sanığın] <b>kamu görevlisinin resmi belgede sahteciliği</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, "
                    "suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 204/2 maddesi uyarınca "
                    "[TEŞDİT][CEZA_METNI]"
                ),
            },
        },
        "Resmi Belgeyi Bozmak, Yok Etmek veya Gizlemek": {
            "205/1": {
                "template_id": "resmi_belgeyi_bozmak_yok_etmek_veya_gizlemek/base_crime/205_1/v1",
                "title": "Temel Suç - 205/1",
                "rules_ref": "resmi_belgeyi_bozmak_base_205_1",
                "fallback": (
                    "[Sanığın] <b>resmi belgeyi bozmak, yok etmek veya gizlemek</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun "
                    "işlendiği yer ve zaman, suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 205/1 maddesi "
                    "uyarınca [TEŞDİT][CEZA_METNI]"
                ),
            },
        },
        "Resmi Belgenin Düzenlenmesinde Yalan Beyan": {
            "206/1": {
                "template_id": "resmi_belgenin_duzenlenmesinde_yalan_beyan/base_crime/206_1/v1",
                "title": "Temel Suç - 206/1",
                "rules_ref": "resmi_belgenin_duzenlenmesinde_yalan_beyan_base_206_1",
                "fallback": (
                    "[Sanığın] <b>resmi belgenin düzenlenmesinde yalan beyan</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun "
                    "işlendiği yer ve zaman, suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 206/1 maddesi "
                    "uyarınca [TEŞDİT][CEZA_METNI]"
                ),
            },
        },
        "Özel Belgede Sahtecilik": {
            "207/1": {
                "template_id": "ozel_belgede_sahtecilik/base_crime/207_1/v1",
                "title": "Temel Suç - 207/1",
                "rules_ref": "ozel_belgede_sahtecilik_base_207_1",
                "fallback": (
                    "[Sanığın] <b>özel belgede sahtecilik</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, "
                    "suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 207/1 maddesi uyarınca "
                    "[TEŞDİT][CEZA_METNI]"
                ),
            },
            "207/2": {
                "template_id": "ozel_belgede_sahtecilik/base_crime/207_2/v1",
                "title": "Temel Suç - 207/2",
                "rules_ref": "ozel_belgede_sahtecilik_base_207_2",
                "fallback": (
                    "[Sanığın] <b>özel belgede sahtecilik</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, "
                    "suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 207/2 maddesi delaletiyle TCK'nın 207/1 maddesi uyarınca "
                    "[TEŞDİT][CEZA_METNI]"
                ),
            },
        },
        "Özel Belgeyi Bozmak, Yok Etmek veya Gizlemek": {
            "208/1": {
                "template_id": "ozel_belgeyi_bozmak_yok_etmek_veya_gizlemek/base_crime/208_1/v1",
                "title": "Temel Suç - 208/1",
                "rules_ref": "ozel_belgeyi_bozmak_base_208_1",
                "fallback": (
                    "[Sanığın] <b>özel belgeyi bozmak, yok etmek veya gizlemek</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun "
                    "işlendiği yer ve zaman, suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 208/1 maddesi "
                    "uyarınca [TEŞDİT][CEZA_METNI]"
                ),
            },
        },
        "Açığa İmzanın Kötüye Kullanılması": {
            "209/1": {
                "template_id": "aciga_imzanin_kotuye_kullanilmasi/base_crime/209_1/v1",
                "title": "Temel Suç - 209/1",
                "rules_ref": "aciga_imzanin_kotuye_kullanilmasi_base_209_1",
                "fallback": (
                    "[Sanığın] <b>açığa imzanın kötüye kullanılması</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, "
                    "suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 209/1 maddesi uyarınca "
                    "[TEŞDİT][CEZA_METNI]"
                ),
            },
            "209/2": {
                "template_id": "aciga_imzanin_kotuye_kullanilmasi/base_crime/209_2/v1",
                "title": "Temel Suç - 209/2",
                "rules_ref": "aciga_imzanin_kotuye_kullanilmasi_base_209_2",
                "fallback": (
                    "[Sanığın] <b>açığa imzanın kötüye kullanılması</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, "
                    "suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 209/2 maddesi delaletiyle "
                    "TCK'nın 207/1 maddesi uyarınca [TEŞDİT][CEZA_METNI]"
                ),
            },
        },
    }

    QUALIFIED_CONFIG = {
        "204/3": {
            "template_suffix": "qualified/204_3/v1",
            "title": "Nitelikli Hal - 204/3",
            "rules_ref": "belgede_sahtecilik_qualified_204_3",
            "fallback": (
                "Resmi belgenin, kanun hükmü gereği sahteliği sabit oluncaya kadar geçerli olan belge niteliğinde olduğu anlaşılmakla; "
                "cezasında TCK'nın 204/3 maddesi uyarınca [ORAN] oranında artırım yapılarak [CEZA_METNI]"
            ),
        },
        "205/1-2.cümle": {
            "template_suffix": "qualified/205_1_2_cumle/v1",
            "title": "Nitelikli Hal - 205/1-2.cümle",
            "rules_ref": "belgede_sahtecilik_qualified_205_1_2_cumle",
            "fallback": (
                "Suçun kamu görevlisi tarafından işlendiği anlaşılmakla; cezasında TCK'nın 205/1-2.cümle uyarınca [ORAN] oranında artırım yapılarak "
                "[CEZA_METNI]"
            ),
        },
        "211": {
            "template_suffix": "qualified/211/v1",
            "title": "Daha Az Cezayı Gerektiren Hal - 211",
            "rules_ref": "belgede_sahtecilik_qualified_211",
            "fallback": (
                "Suçun bir hukuki ilişkiye dayanan alacağın ispatı veya gerçek bir durumun belgelenmesi amacıyla işlendiği anlaşılmakla; "
                "cezasında TCK'nın 211 maddesi uyarınca [ORAN] oranında indirim yapılarak [CEZA_METNI]"
            ),
        },
    }

    PREFIX_MAP = {
        "Resmi Belgede Sahtecilik": "resmi_belgede_sahtecilik",
        "Resmi Belgeyi Bozmak, Yok Etmek veya Gizlemek": "resmi_belgeyi_bozmak_yok_etmek_veya_gizlemek",
        "Resmi Belgenin Düzenlenmesinde Yalan Beyan": "resmi_belgenin_duzenlenmesinde_yalan_beyan",
        "Özel Belgede Sahtecilik": "ozel_belgede_sahtecilik",
        "Özel Belgeyi Bozmak, Yok Etmek veya Gizlemek": "ozel_belgeyi_bozmak_yok_etmek_veya_gizlemek",
        "Açığa İmzanın Kötüye Kullanılması": "aciga_imzanin_kotuye_kullanilmasi",
    }

    def _get_base_config(self, article):
        return self.BASE_CONFIG.get(self.crime_name, {}).get(str(article or ""))

    def _get_211_amac_text(self, qual):
        selected = list((qual or {}).get("sub_options", []) or [])
        first = "bir hukuki ilişkiye dayanan alacağın ispatı"
        second = "gerçek bir durumun belgelenmesi"
        ordered = [item for item in (first, second) if item in selected]
        if not ordered:
            ordered = [first, second]
        return " veya ".join(ordered) + " amacıyla"

    def generate_base_sentence(self, form_data, penalty_result):
        config = self._get_base_config(form_data.get("article"))
        if not config:
            return super().generate_base_sentence(form_data, penalty_result)

        roles = self.get_actor_roles(form_data)
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        ceza_metni = f"<b>{penalty_text} ile cezalandırılmasına,</b>"
        tesdit = self.get_tesdit_or_takdiren(form_data)

        sentence = self.render_form_template(
            config["template_id"],
            {
                "[Sanığın]": roles["Sanığın"],
                "[sanığın]": roles["sanığın"],
                "[TEŞDİT]": tesdit,
                "[CEZA_METNI]": ceza_metni,
            },
            config["fallback"],
            group="Temel Suç",
            title=config["title"],
            rules_ref=config["rules_ref"],
        )
        article = str(form_data.get("article", ""))
        if form_data.get("resmi_belge_hukmunde_210_1") and article in {"204/1", "204/2"}:
            standard_ref = f"TCK'nın {article} maddesi uyarınca"
            delalet_ref = f"TCK'nın 210/1. maddesi delaletiyle TCK'nın {article} maddesi uyarınca"
            if delalet_ref not in sentence:
                sentence = sentence.replace(standard_ref, delalet_ref, 1)
        return sentence

    def generate_combined_qualified_sentence(self, qualified_circumstances, penalty_result):
        try:
            if not qualified_circumstances:
                return super().generate_combined_qualified_sentence(qualified_circumstances, penalty_result)

            qual = qualified_circumstances[0]
            code = str(qual.get("code", "")).strip()
            config = self.QUALIFIED_CONFIG.get(code)
            if not config:
                return super().generate_combined_qualified_sentence(qualified_circumstances, penalty_result)

            prefix = self.PREFIX_MAP.get(self.crime_name, "")
            if not prefix:
                return super().generate_combined_qualified_sentence(qualified_circumstances, penalty_result)

            ratio = self.format_ratio_with_kat(qual.get("ratio", "1/2"))
            penalty_text = self.calculator.format_penalty_display(penalty_result["final_penalty"])
            ceza_metni = f"<b>{penalty_text} ile cezalandırılmasına,</b>"
            full_211_amac = "bir hukuki ilişkiye dayanan alacağın ispatı veya gerçek bir durumun belgelenmesi amacıyla"
            amac_211 = self._get_211_amac_text(qual) if code == "211" else ""
            fallback = config["fallback"]
            if code == "211":
                fallback = fallback.replace(full_211_amac, "[AMAC]")

            sentence = self.render_form_template(
                f"{prefix}/{config['template_suffix']}",
                {
                    "[ORAN]": ratio,
                    "[CEZA_METNI]": ceza_metni,
                    "[AMAC]": amac_211,
                },
                fallback,
                group="Nitelikli Haller",
                title=config["title"],
                rules_ref=config["rules_ref"],
            )
            if code == "211":
                sentence = sentence.replace(full_211_amac, amac_211)
                sentence = self._normalize_211_template_text(sentence)
            return sentence
        except Exception:
            return super().generate_combined_qualified_sentence(qualified_circumstances, penalty_result)
