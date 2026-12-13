#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from qt_compat import QCheckBox, QGroupBox, QVBoxLayout
from forms.base_form import BaseCrimeForm


class GenelGuvenlikForm(BaseCrimeForm):
    def __init__(self, crime_data, calculator, parent=None):
        self.bent_170_1 = {}
        self.qualified_170_2_group = None
        super().__init__(crime_data, calculator, parent)
        self._persist_170_1_sade_template()
        self._persist_170_1_bentli_template()
        self._persist_170_3_template()
        self._persist_170_2_template()
        # Form ilk açıldığında da 170/1 bentleri görünsün
        self.update_special_conditions()
        try:
            self.special_conditions_widget.setVisible(self.special_conditions_layout.count() > 0)
        except Exception:
            pass

    def create_qualified_circumstances(self, parent_layout):
        super().create_qualified_circumstances(parent_layout)
        row = self.qualified_row_widgets.get("170/2")
        self.qualified_170_2_group = row.parentWidget() if row is not None else None
        self.update_qualified_visibility()

    def update_qualified_visibility(self):
        super().update_qualified_visibility()
        row = self.qualified_row_widgets.get("170/2")
        if self.qualified_170_2_group is not None:
            self.qualified_170_2_group.setVisible(bool(row and not row.isHidden()))

    def _roles(self):
        is_child = self.is_child_crime()
        return {
            "Sanığın": "Sanığın" if not is_child else "Adli süreçteki çocuğun",
            "sanığın": "sanığın" if not is_child else "adli süreçteki çocuğun",
        }

    def _join_with_and(self, values):
        items = [x for x in values if x]
        if len(items) >= 3:
            return ", ".join(items[:-1]) + " ve " + items[-1]
        if len(items) == 2:
            return " ve ".join(items)
        if len(items) == 1:
            return items[0]
        return ""

    def _get_170_1_code_text(self, selected):
        bentler = [b for b in selected if b in {"a", "b", "c"}]
        if not bentler:
            return "170/1"
        if len(bentler) == 1:
            return f"170/1-{bentler[0]}"
        return "170/1-" + ".".join(bentler)

    def _normalize_170_1_bentli_template_text(self, template_id, text):
        return text.replace("TCK'nın 170/1 maddesi uyarınca", "TCK'nın [KOD] maddesi uyarınca")

    def _persist_170_1_bentli_template(self):
        self._persist_template_normalization(
            ["genel_guvenlik/base_crime/170_1_bentli/v1"],
            self._normalize_170_1_bentli_template_text,
        )

    def _normalize_170_1_sade_template_text(self, template_id, text):
        return text.replace(
            "{Sanığın} <b>{suc_adi}</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer "
            "ve zaman, suçun konusu ve önemi, {sanığın} amaç ve saiki göz önüne alınarak eylemine uyan "
            "TCK'nın {kanun_maddesi} uyarınca {ceza_metni}",
            "[Sanığın] <b>genel güvenliğin kasten tehlikeye sokulması</b> suçunu işlediği sabit olmakla; suçun "
            "işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, [sanığın] amaç ve saiki göz "
            "önüne alınarak eylemine uyan TCK'nın 170/1 maddesi uyarınca [TEŞDİT][CEZA_METNI]",
        )

    def _persist_170_1_sade_template(self):
        self._persist_template_normalization(
            [
                "genel_guvenlik/base_crime/170_1_sade/v1",
                "genel_guvenligin_kasten_tehlikeye_sokulmasi/base_crime/170_1/v1",
            ],
            self._normalize_170_1_sade_template_text,
        )

    def _normalize_170_3_template_text(self, template_id, text):
        return text.replace(
            "{Sanığın} <b>{suc_adi}</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer "
            "ve zaman, suçun konusu ve önemi, {sanığın} amaç ve saiki göz önüne alınarak eylemine uyan "
            "TCK'nın {kanun_maddesi} uyarınca {ceza_metni}",
            "[Sanığın] <b>yangın, bina çökmesi, toprak kayması, çığ düşmesi, sel veya taşkın tehlikesine neden "
            "olmak suretiyle genel güvenliğin kasten tehlikeye sokulması</b> suçunu işlediği sabit olmakla; "
            "suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, [sanığın] amaç ve "
            "saiki göz önüne alınarak eylemine uyan TCK'nın 170/3 maddesi uyarınca [TEŞDİT][CEZA_METNI]",
        )

    def _persist_170_3_template(self):
        self._persist_template_normalization(
            [
                "genel_guvenlik/base_crime/170_3/v1",
                "genel_guvenligin_kasten_tehlikeye_sokulmasi/base_crime/170_3/v1",
            ],
            self._normalize_170_3_template_text,
        )

    def _normalize_170_2_template_text(self, template_id, text):
        new = (
            "Suçun kişilerin toplu olarak bulundukları yerlerde işlendiği anlaşılmakla; "
            "cezasında TCK'nın 170/2 maddesi uyarınca [ORAN] oranında artırım yapılarak [CEZA_METNI]"
        )
        text = text.replace(
            "[Sanığın] <b>genel güvenliğin kasten tehlikeye sokulması</b> suçunu kişilerin toplu olarak "
            "bulundukları yerlerde işlediği anlaşılmakla; cezasında TCK'nın 170/2 maddesi uyarınca "
            "[ORAN] oranında artırım yapılarak [CEZA_METNI]",
            new,
        )
        text = text.replace(
            "{Sanığın} <b>{suc_adi}</b> suçunu {nitelikli_hal} işlediği anlaşıldığından; cezasında TCK'nın {kod} "
            "uyarınca {oran} oranında indirim yapılarak {ceza_metni}",
            "Suçun kişilerin toplu olarak bulundukları yerlerde işlendiği anlaşılmakla; cezasında TCK'nın 170/2 "
            "maddesi uyarınca {oran} oranında artırım yapılarak {ceza_metni}",
        )
        return text

    def _persist_170_2_template(self):
        self._persist_template_normalization(
            [
                "genel_guvenlik/qualified/170_2/v1",
                "genel_guvenligin_kasten_tehlikeye_sokulmasi/qualified/170_2/v1",
            ],
            self._normalize_170_2_template_text,
        )

    def supports_apc_choice(self):
        return bool(self.article_combo.currentData() == "170/3")

    def update_special_conditions(self):
        while self.special_conditions_layout.count():
            child = self.special_conditions_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        self.bent_170_1 = {}
        article = self.article_combo.currentData()
        if article not in {"170/1", "170/1-2.cümle"}:
            return

        grp = QGroupBox("170/1 Bentleri")
        lay = QVBoxLayout(grp)
        mapping = [
            ("a", "yangın çıkaran"),
            ("b", "bina çökmesine/toprak kaymasına/çığ/sel/taşkına neden olan"),
            ("c", "silahla ateş eden veya patlayıcı madde kullanan"),
        ]
        for key, text in mapping:
            cb = QCheckBox(text)
            cb.stateChanged.connect(self._emit_form_changed)
            lay.addWidget(cb)
            self.bent_170_1[key] = cb

        self.special_conditions_layout.addWidget(grp)

    def get_form_data(self):
        data = super().get_form_data()
        data["bent_170_1"] = [k for k, cb in self.bent_170_1.items() if cb.isChecked()]
        return data

    def generate_base_sentence(self, form_data, penalty_result):
        article = form_data.get("article", "170/1")
        roles = self._roles()
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        tesdit = self.get_tesdit_or_takdiren(form_data)
        ceza_metni = f"<b>{penalty_text} ile cezalandırılmasına,</b>"

        if article == "170/3":
            return self.render_form_template(
                "genel_guvenlik/base_crime/170_3/v1",
                {
                    "[Sanığın]": roles["Sanığın"],
                    "[sanığın]": roles["sanığın"],
                    "[TEŞDİT]": tesdit,
                    "[CEZA_METNI]": ceza_metni,
                },
                (
                    "[Sanığın] <b>yangın, bina çökmesi, toprak kayması, çığ düşmesi, sel veya taşkın tehlikesine neden olmak suretiyle "
                    "genel güvenliğin kasten tehlikeye sokulması</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, "
                    "suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 170/3 maddesi uyarınca [TEŞDİT][CEZA_METNI]"
                ),
                group="Temel Suç",
                title="Temel Suç - 170/3",
                rules_ref="genel_guvenlik_base_170_3",
            )

        if article == "170/1-2.cümle":
            return self.render_form_template(
                "genel_guvenlik/base_crime/170_1_2_cumle/v1",
                {
                    "[Sanığın]": roles["Sanığın"],
                    "[sanığın]": roles["sanığın"],
                    "[TEŞDİT]": tesdit,
                    "[CEZA_METNI]": ceza_metni,
                },
                (
                    "[Sanığın] <b>ses ve gaz fişeği atabilen silahla ateş etmek suretiyle genel güvenliğin kasten tehlikeye sokulması</b> suçunu "
                    "işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, [sanığın] amaç ve saiki "
                    "göz önüne alınarak eylemine uyan TCK'nın 170/1-2.cümle uyarınca [TEŞDİT][CEZA_METNI]"
                ),
                group="Temel Suç",
                title="Temel Suç - 170/1-2.cümle",
                rules_ref="genel_guvenlik_base_170_1_2_cumle",
            )

        bent_map = {
            "a": "yangın çıkarmak suretiyle",
            "b": "bina çökmesine, toprak kaymasına, çığ düşmesine, sel veya taşkına neden olmak suretiyle",
            "c": "silahla ateş etmek veya patlayıcı madde kullanmak suretiyle",
        }
        selected = [k for k in form_data.get("bent_170_1", []) if k in bent_map]

        # Kullanıcı talebi: bent seçilmemişse sade metin
        if not selected:
            return self.render_form_template(
                "genel_guvenlik/base_crime/170_1_sade/v1",
                {
                    "[Sanığın]": roles["Sanığın"],
                    "[sanığın]": roles["sanığın"],
                    "[TEŞDİT]": tesdit,
                    "[CEZA_METNI]": ceza_metni,
                },
                (
                    "[Sanığın] <b>genel güvenliğin kasten tehlikeye sokulması</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, "
                    "suçun işlendiği yer ve zaman, suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak eylemine uyan "
                    "TCK'nın 170/1 maddesi uyarınca [TEŞDİT][CEZA_METNI]"
                ),
                group="Temel Suç",
                title="Temel Suç - 170/1 (Sade)",
                rules_ref="genel_guvenlik_base_170_1_plain",
            )

        bent_text = self._join_with_and([bent_map[k] for k in selected])
        kod_text = self._get_170_1_code_text(selected)
        return self.render_form_template(
            "genel_guvenlik/base_crime/170_1_bentli/v1",
            {
                "[Sanığın]": roles["Sanığın"],
                "[BENT_METNI]": bent_text,
                "[KOD]": kod_text,
                "[sanığın]": roles["sanığın"],
                "[TEŞDİT]": tesdit,
                "[CEZA_METNI]": ceza_metni,
            },
            (
                "[Sanığın] <b>[BENT_METNI] genel güvenliğin kasten tehlikeye sokulması</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, "
                "suçun işlendiği yer ve zaman, suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak eylemine uyan "
                "TCK'nın [KOD] maddesi uyarınca [TEŞDİT][CEZA_METNI]"
            ),
            group="Temel Suç",
            title="Temel Suç - 170/1 (Bentli)",
            rules_ref="genel_guvenlik_base_170_1_bentli",
        )

    def generate_qualified_sentence(self, qualified_data, penalty_result):
        code = qualified_data.get("code", "") or qualified_data.get("kod", "")
        ratio = self.format_ratio_with_kat(qualified_data.get("ratio", "1/2"))
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        ceza_metni = f"<b>{penalty_text} ile cezalandırılmasına,</b>"

        if code == "170/2":
            return self.render_form_template(
                "genel_guvenligin_kasten_tehlikeye_sokulmasi/qualified/170_2/v1",
                {
                    "[ORAN]": ratio,
                    "[CEZA_METNI]": ceza_metni,
                    "{oran}": ratio,
                    "{ceza_metni}": ceza_metni,
                },
                (
                    "Suçun kişilerin toplu olarak bulundukları yerlerde işlendiği anlaşılmakla; "
                    "cezasında TCK'nın 170/2 maddesi uyarınca [ORAN] oranında artırım yapılarak [CEZA_METNI]"
                ),
                group="Nitelikli Haller",
                title="Nitelikli Hal - 170/2",
                rules_ref="genel_guvenlik_qualified_170_2",
            )

        return super().generate_qualified_sentence(qualified_data, penalty_result)

    def generate_sentence_parts(self, form_data, penalty_result):
        """Ek güvenlik: 170/2 metninde yanlış suç adı kalırsa otomatik düzelt."""
        parts = super().generate_sentence_parts(form_data, penalty_result)
        for part in parts:
            text = str(part.get("text", ""))
            desc = str(part.get("description", ""))
            if "170/2" in text or "170/2" in desc:
                text = text.replace("kasten yaralama", "genel güvenliğin kasten tehlikeye sokulması")
                if (
                    "kişilerin toplu olarak bulundukları yerlerde" in text
                    and "Suçun kişilerin toplu olarak bulundukları yerlerde işlendiği anlaşılmakla;" not in text
                ):
                    part["text"] = (
                        f"Suçun kişilerin toplu olarak bulundukları yerlerde işlendiği anlaşılmakla; "
                        f"cezasında TCK'nın 170/2 maddesi uyarınca "
                        f"{self.format_ratio_with_kat('1/2')} oranında artırım yapılarak "
                        f"<b>{self.calculator.format_penalty_text(penalty_result['final_penalty'])} ile cezalandırılmasına,</b>"
                    )
                else:
                    part["text"] = text
        return parts



