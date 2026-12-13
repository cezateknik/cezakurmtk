#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import re
from qt_compat import QButtonGroup, QGroupBox, QHBoxLayout, QRadioButton
from forms.base_form import BaseCrimeForm


class TaksirleYaralamaForm(BaseCrimeForm):
    def __init__(self, crime_data, calculator, parent=None):
        self.crime_date_group = None
        self.crime_date_old_rb = None
        self.crime_date_new_rb = None
        super().__init__(crime_data, calculator, parent)
        self._normalize_89_templates_persist()

    def _normalize_89_template_text(self, template_id, text):
        tid = str(template_id or "")
        if tid.endswith("taksirle_yaralama/qualified/89_genel/v1"):
            return (
                "[Sanığın] taksirle yaralama eylemi [NETICE_IFADESI] anlaşılmakla; "
                "cezasında TCK'nın [MADDE_KODU][MADDE_EKI] uyarınca [ORAN] oranında [TIP] yapılarak [CEZA_METNI]"
            )
        if tid.endswith("taksirle_yaralama/qualified/89_2_89_3_birlesik/v1"):
            return (
                "[Sanığın] taksirle yaralama eylemi [NETICE_IFADESI] anlaşılmakla; 89/3 fıkrası yasa gereği daha ağır cezayı "
                "gerektirdiğinden, cezasında TCK'nın [MADDE_KODU] maddesi uyarınca [ORAN] oranında [TIP] yapılarak [CEZA_METNI]"
            )
        return text

    def _normalize_89_templates_persist(self):
        self._persist_template_normalization(
            [
                "taksirle_yaralama/qualified/89_genel/v1",
                "taksirle_yaralama/qualified/89_2_89_3_birlesik/v1",
            ],
            self._normalize_89_template_text,
        )

    def create_pre_penalty_controls(self, parent_layout):
        group = QGroupBox("Suç Tarihi")
        group.setObjectName("crimeDateGroup")
        layout = QHBoxLayout(group)
        layout.setContentsMargins(8, 6, 8, 6)
        layout.setSpacing(10)

        self.crime_date_group = QButtonGroup(self)
        self.crime_date_old_rb = QRadioButton("25.12.2025 öncesi")
        self.crime_date_new_rb = QRadioButton("25.12.2025 ve sonrası")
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

    def _default_crime_name_for_sentence(self, article_code=None):
        """89/4 için temel suç adını istenen kalıpta üret."""
        if str(article_code or "") == "89/4":
            return "birden fazla kişinin yaralanmasına neden olacak şekilde taksirli yaralama"
        return super()._default_crime_name_for_sentence(article_code)

    def supports_apc_choice(self):
        return bool(self.article_combo.currentData() == "89/1")

    def on_crime_date_changed(self):
        self.load_default_values()
        self.sync_apc_choice_visibility()
        self.form_changed.emit()

    def get_form_data(self):
        data = super().get_form_data()
        data["crime_date_regime"] = "new" if self.is_new_date_regime() else "old"
        return data

    def load_default_values(self):
        try:
            current_article = self.article_combo.currentData()
            if not current_article or current_article not in self.crime_data.get("fikralar", {}):
                return super().load_default_values()

            fikra_data = self.crime_data["fikralar"][current_article]
            use_new = self.is_new_date_regime()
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

    def generate_base_sentence(self, form_data, penalty_result):
        text = super().generate_base_sentence(form_data, penalty_result)
        article = str(form_data.get("article", ""))
        if form_data.get("crime_date_regime") != "old":
            return text
        if article not in {"89/1", "89/4"}:
            return text

        new_ref = f"7571 sayılı Kanun ile değişiklik öncesi lehe olan TCK'nın {article} maddesi uyarınca"
        patterns = [
            rf"TCK[’']n[ıi]n\s*{re.escape(article)}\s*maddesi\s*uyarınca",
            rf"TCK[’']n[ıi]n\s*{re.escape(article)}\s*uyarınca",
            rf"TCK\s*[’']?n[ıi]n\s*{re.escape(article)}[^,;]*?\s*uyarınca",
        ]
        duplicate_ref = (
            f"7571 sayılı Kanun ile değişiklik öncesi lehe olan "
            f"7571 sayılı Kanun ile değişiklik öncesi lehe olan TCK'nın {article} maddesi uyarınca"
        )
        text = text.replace(duplicate_ref, new_ref)
        text = re.sub(
            r"(7571 sayılı Kanun ile değişiklik öncesi lehe olan\s+){2,}(TCK[’']n[ıi]n\s*"
            + re.escape(article)
            + r"\s*maddesi\s*uyarınca)",
            r"7571 sayılı Kanun ile değişiklik öncesi lehe olan \2",
            text,
            flags=re.IGNORECASE,
        )
        if new_ref in text:
            return text
        for p in patterns:
            updated = re.sub(p, new_ref, text, count=1, flags=re.IGNORECASE)
            if updated != text:
                text = updated
                break
        text = re.sub(
            r"(7571 sayılı Kanun ile değişiklik öncesi lehe olan\s+){2,}(TCK[’']n[ıi]n\s*"
            + re.escape(article)
            + r"\s*maddesi\s*uyarınca)",
            r"7571 sayılı Kanun ile değişiklik öncesi lehe olan \2",
            text,
            flags=re.IGNORECASE,
        )
        return text

    def _should_include_multi_qualified_clause(self, form_data):
        if self.crime_name == "Taksirle Yaralama" or str(self.crime_data.get("madde", "")).strip() == "TCK 89":
            qualifieds = list((form_data or {}).get("qualified_circumstances", []) or [])
            taksir_89 = [q for q in qualifieds if str(q.get("code", "")).strip() in {"89/2", "89/3"}]
            if len(taksir_89) > 1:
                return True
            if any(len([o for o in (q.get("sub_options") or []) if o]) > 1 for q in taksir_89):
                return True
        return super()._should_include_multi_qualified_clause(form_data)

    def _qualified_display_code(self, code, selected_options):
        code = str(code or "").strip()
        nitelik = next(
            (
                n for n in self.crime_data.get("nitelikli_haller", [])
                if isinstance(n, dict) and str(n.get("kod", "")).strip() == code
            ),
            {},
        )
        all_options = [str(opt).strip() for opt in nitelik.get("secenekler", [])]
        selected = [str(opt).strip() for opt in (selected_options or []) if str(opt).strip()]
        letters = []
        for opt in selected:
            try:
                idx = all_options.index(opt)
            except ValueError:
                continue
            letters.append(chr(ord("a") + idx))
        if not letters:
            return code
        seen = []
        for letter in letters:
            if letter not in seen:
                seen.append(letter)
        return f"{code}-{'.'.join(seen)}"

    def generate_combined_qualified_sentence(self, qualified_circumstances, penalty_result, form_data=None):
        """89/2-89/3 için daha doğal cümle üretimi."""
        try:
            codes = [str(q.get("code", "")) for q in (qualified_circumstances or [])]
            if not codes or not all(c.startswith("89/") for c in codes):
                return super().generate_combined_qualified_sentence(qualified_circumstances, penalty_result)

            fail_ifadesi = self.get_actor_roles(form_data or {})["Sanığın"]
            penalty_text = self.calculator.format_penalty_display(penalty_result["final_penalty"])
            nitelik_by_code = {
                n.get("kod"): n for n in self.crime_data.get("nitelikli_haller", [])
                if isinstance(n, dict)
            }

            max_ratio = -1.0
            max_ratio_text = "0"
            max_code = ""
            max_tip = "artırım"
            selected_text_by_code = {}
            selected_options_by_code = {}
            selected_codes = []

            def join_tr(items):
                clean = [str(item).strip(" ,;") for item in (items or []) if str(item).strip(" ,;")]
                if len(clean) >= 3:
                    return ", ".join(clean[:-1]) + " ve " + clean[-1]
                if len(clean) == 2:
                    return " ve ".join(clean)
                return clean[0] if clean else ""

            def normalize_result_text(text):
                s = str(text or "").strip(" ,;")
                s = re.sub(r"^\s*mağdur(?:da|un)\s+", "", s, flags=re.IGNORECASE)
                s = re.sub(
                    r"\s*(meydana\s+gelmesi(?:\s+nedeniyle)?|meydana\s+geldiği)\s*$",
                    "",
                    s,
                    flags=re.IGNORECASE,
                )
                return s.strip(" ,;")

            def subject_result_phrase(text):
                s = str(text or "").strip(" ,;")
                pregnancy_results = (
                    "gebe bir kadının çocuğunun vaktinden önce doğmasına",
                    "gebe bir kadının çocuğunun düşmesine",
                )
                if any(s.lower() == result for result in pregnancy_results):
                    return f"<b>{s}</b> neden olduğu"
                return f"mağdurun <b>{s}</b> neden olduğu"

            for qual in qualified_circumstances:
                ratio_text = str(qual.get("ratio", "0"))
                ratio_val = self.calculator.parse_ratio(ratio_text)
                code = str(qual.get("code", ""))
                if code:
                    selected_codes.append(code)
                if ratio_val > max_ratio:
                    max_ratio = ratio_val
                    max_ratio_text = ratio_text
                    max_code = code
                    max_tip = str(nitelik_by_code.get(code, {}).get("tip", "artırım")).strip().lower()

                opts = [o for o in (qual.get("sub_options") or []) if o]
                txt = join_tr(opts) if opts else str(nitelik_by_code.get(code, {}).get("text", "")).strip()
                txt = normalize_result_text(txt)
                if txt:
                    if code and code not in selected_text_by_code:
                        selected_text_by_code[code] = txt
                    if code and code not in selected_options_by_code:
                        selected_options_by_code[code] = opts

            formatted_ratio = self.format_ratio_with_kat(max_ratio_text)
            selected_code_set = set(selected_codes)
            has_89_2 = "89/2" in selected_code_set
            has_89_3 = "89/3" in selected_code_set

            # 89/2 ve 89/3 birlikte seçilmişse tek artırım uygulanır;
            # yasa gereği daha ağır olan 89/3 esas alınır.
            if has_89_2 and has_89_3:
                text_89_2 = selected_text_by_code.get("89/2", "89/2 kapsamındaki sonuçlar")
                text_89_3 = selected_text_by_code.get("89/3", "89/3 kapsamındaki sonuçlar")
                generic_89_2 = "kapsam" in text_89_2
                generic_89_3 = "kapsam" in text_89_3
                if generic_89_2 and generic_89_3:
                    netice_ifadesi = (
                        "mağdurda hem TCK'nın 89/2 kapsamında sayılan sonuçları hem de "
                        "TCK'nın 89/3 kapsamında sayılan sonuçları meydana getirdiği"
                    )
                elif generic_89_2:
                    netice_ifadesi = (
                        "mağdurda TCK'nın 89/2 kapsamında sayılan sonuçları meydana getirdiği "
                        f"ve {subject_result_phrase(text_89_3)}"
                    )
                elif generic_89_3:
                    netice_ifadesi = (
                        f"{subject_result_phrase(text_89_2)} ve mağdurda "
                        "TCK'nın 89/3 kapsamında sayılan sonuçları meydana getirdiği"
                    )
                else:
                    netice_ifadesi = (
                        f"hem {subject_result_phrase(text_89_2)} hem de {subject_result_phrase(text_89_3)}"
                    )
                return self.render_form_template(
                    "taksirle_yaralama/qualified/89_2_89_3_birlesik/v1",
                    {
                        "[Sanığın]": fail_ifadesi,
                        "[NETICE_IFADESI]": netice_ifadesi,
                        "[MADDE_KODU]": self._qualified_display_code("89/3", selected_options_by_code.get("89/3", [])),
                        "[ORAN]": formatted_ratio,
                        "[TIP]": "indirim" if max_tip == "indirim" else "artırım",
                        "[CEZA_METNI]": f"<b>{penalty_text} ile cezalandırılmasına,</b>",
                    },
                    (
                        "[Sanığın] taksirle yaralama eylemi [NETICE_IFADESI] anlaşılmakla; 89/3 fıkrası yasa gereği daha ağır cezayı gerektirdiğinden, "
                        "cezasında TCK'nın [MADDE_KODU] maddesi uyarınca [ORAN] oranında [TIP] yapılarak [CEZA_METNI]"
                    ),
                    group="Nitelikli Haller",
                    title="Nitelikli Hal - 89/2+89/3 Birleşik",
                    rules_ref="taksirle_yaralama_qualified_89_2_89_3_combined",
                )
            madde_kodu = self._qualified_display_code(max_code, selected_options_by_code.get(max_code, []))
            madde_eki = "" if "cümle" in madde_kodu else " maddesi"

            combined_text = selected_text_by_code.get(max_code, f"{max_code} kapsamındaki sonuçlar")
            if "kapsam" in combined_text:
                netice_ifadesi = f"mağdurda TCK'nın {max_code} kapsamında sayılan sonuçları meydana getirdiği"
            else:
                netice_ifadesi = subject_result_phrase(combined_text)
            return self.render_form_template(
                "taksirle_yaralama/qualified/89_genel/v1",
                {
                    "[Sanığın]": fail_ifadesi,
                    "[NETICE_IFADESI]": netice_ifadesi,
                    "[MADDE_KODU]": madde_kodu,
                    "[MADDE_EKI]": madde_eki,
                    "[ORAN]": formatted_ratio,
                    "[TIP]": "indirim" if max_tip == "indirim" else "artırım",
                    "[CEZA_METNI]": f"<b>{penalty_text} ile cezalandırılmasına,</b>",
                },
                (
                    "[Sanığın] taksirle yaralama eylemi [NETICE_IFADESI] anlaşılmakla; "
                    "cezasında TCK'nın [MADDE_KODU][MADDE_EKI] uyarınca [ORAN] oranında [TIP] yapılarak [CEZA_METNI]"
                ),
                group="Nitelikli Haller",
                title="Nitelikli Hal - 89 Genel",
                rules_ref="taksirle_yaralama_qualified_general",
            )
        except Exception:
            return super().generate_combined_qualified_sentence(qualified_circumstances, penalty_result)


