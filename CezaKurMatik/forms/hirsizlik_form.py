#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import re
from data.suc_tanimlari import ORTAK_HUKUMLER
from forms.base_form import BaseCrimeForm
from qt_compat import QCheckBox, QGroupBox, QVBoxLayout, QLabel


class HirsizlikForm(BaseCrimeForm):
    def __init__(self, crime_data, calculator, parent=None):
        self._ensure_142_aggregate_article(crime_data)
        self.nitelikli_142_checkboxes = {}
        super().__init__(crime_data, calculator, parent)
        self._register_142_combined_template()
        self._normalize_142_combined_template_persist()
        self._normalize_142_2_b_son_template_persist()
        self._normalize_142_base_templates_persist()

    def _register_142_combined_template(self):
        """Hüküm Metnini Değiştir ekranında şablonun görünmesi için ön-kayıt."""
        try:
            self.template_registry.ensure_template(
                template_id="hirsizlik/base_crime/142_birlesik/v1",
                template_text=(
                    "{Sanığın} {suc_ifadesi} suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, "
                    "suçun konusu ve önemi, {birden_fazla_nitelikli_hal}{sanığın} amaç ve saiki göz önüne alınarak eylemine uyan "
                    "TCK'nın {kanun_maddesi} maddesi uyarınca {teşdit_varsa}{ceza_metni}"
                ),
                module="hirsizlik",
                group="Temel Suç",
                title="142",
                variables=["{Sanığın}", "{suc_ifadesi}", "{birden_fazla_nitelikli_hal}", "{sanığın}", "{kanun_maddesi}", "{teşdit_varsa}", "{ceza_metni}"],
                rules_ref="hirsizlik_142_birlesik_base",
            )
        except Exception:
            pass

    def _ensure_142_aggregate_article(self, crime_data):
        """142 alt bentlerini tek fıkra altında yönetebilmek için toplu 142 kaydı ekle."""
        try:
            fikralar = crime_data.setdefault("fikralar", {})
            if "142" in fikralar:
                return
            fikralar["142"] = {
                "label": "Nitelikli Hırsızlık (142)",
                "ui_label": "Nitelikli Hırsızlık (142)",
                "alt_sinir": {"yil": 3, "ay": 0, "gun": 0},
                "ust_sinir": {"yil": 12, "ay": 0, "gun": 0},
                "degisiklik_notu": "142. maddedeki bentler seçime göre birlikte uygulanabilir.",
            }
        except Exception:
            pass

    def create_article_selection(self, parent_layout):
        """Hırsızlık için fıkra seçimini özelleştir: 142 alt bentleri tek başlık altında."""
        super().create_article_selection(parent_layout)
        try:
            allowed_order = ["141/1", "142", "144/1-a", "144/1-b"]
            custom_labels = {"142": "Nitelikli Hırsızlık (142)"}
            self.article_combo.blockSignals(True)
            self.article_combo.clear()
            for key in allowed_order:
                fikra = self.crime_data.get("fikralar", {}).get(key)
                if not fikra:
                    continue
                label = custom_labels.get(key) or fikra.get("ui_label", fikra.get("label", key))
                self.article_combo.addItem(label, key)
            self.article_combo.blockSignals(False)
            self.article_combo.setCurrentIndex(0 if self.article_combo.count() else -1)
            self.on_article_changed()
        except Exception:
            pass

    def supports_apc_choice(self):
        return bool(self.article_combo.currentData() in {"144/1-a", "144/1-b"})

    def _clear_special_conditions_layout(self):
        try:
            while self.special_conditions_layout.count():
                child = self.special_conditions_layout.takeAt(0)
                widget = child.widget()
                if widget is not None:
                    widget.deleteLater()
        except Exception:
            pass

    def update_special_conditions(self):
        """142 seçildiğinde alt bentleri çoklu seçim olarak göster."""
        self._clear_special_conditions_layout()
        self.nitelikli_142_checkboxes = {}

        current_article = ""
        try:
            current_article = str(self.article_combo.currentData() or "")
        except Exception:
            current_article = ""

        if current_article != "142":
            return

        try:
            group = QGroupBox("Nitelikli Hırsızlık Seçenekleri (TCK 142)")
            group_layout = QVBoxLayout(group)
            group_layout.setContentsMargins(8, 6, 8, 6)
            group_layout.setSpacing(6)

            section_142_1 = [
                ("142/1-a", "Kamu kurumu/ibadethane/kamu hizmetine tahsis eşya (142/1-a)"),
                ("142/1-c", "Ulaşım aracında veya varış-kalkış yerinde eşya (142/1-c)"),
                ("142/1-d", "Afet/felaket zararını önleme eşyası (142/1-d)"),
                ("142/1-e", "Adet/tahsis/kullanımı gereği açıkta bırakılmış eşya (142/1-e)"),
            ]
            section_142_2 = [
                ("142/2-a", "Malı koruyamayacak durumda olmadan/ölümden yararlanma (142/2-a)"),
                ("142/2-b", "Elde/üstte taşınan eşyayı çekip alma veya özel beceri (142/2-b)"),
                ("142/2-c", "Afet veya sosyal olay korku/kargaşasından yararlanma (142/2-c)"),
                ("142/2-d", "Haksız/taklit anahtar veya aletle kilit açma (142/2-d)"),
                ("142/2-e", "Bilişim sistemlerinin kullanılması suretiyle (142/2-e)"),
                ("142/2-f", "Tanınmamak için tedbir veya yetkisiz resmi sıfat (142/2-f)"),
                ("142/2-g", "Büyük/küçükbaş hayvan hakkında (142/2-g)"),
                ("142/2-h", "Kilitli veya bina/eklenti içindeki eşya (142/2-h)"),
            ]
            section_142_3 = [
                ("142/3", "Sıvı/gaz enerji ve tesisleri hakkında (142/3)"),
            ]

            def add_section(title, items):
                header = QLabel(title)
                header.setStyleSheet("font-weight: 700; color: #334155; margin-top: 4px;")
                group_layout.addWidget(header)
                for code, label in items:
                    cb = QCheckBox(label)
                    cb.stateChanged.connect(self._on_142_option_changed)
                    group_layout.addWidget(cb)
                    self.nitelikli_142_checkboxes[code] = cb

            add_section("142/1 Bentleri", section_142_1)
            add_section("142/2 Bentleri", section_142_2)
            add_section("142/3 Fıkrası", section_142_3)

            self.special_conditions_layout.addWidget(group)
            self._sync_142_penalty_defaults()
        except Exception:
            pass

    def _on_142_option_changed(self):
        self._sync_142_penalty_defaults()
        self._emit_form_changed()

    def _get_142_default_bounds(self, selected_codes):
        """Seçili 142 bentlerine göre varsayılan alt/üst sınırı belirle."""
        if not selected_codes:
            return {"yil": 3, "ay": 0, "gun": 0}, {"yil": 7, "ay": 0, "gun": 0}

        fikralar = self.crime_data.get("fikralar", {})
        min_limits = []
        max_limits = []
        for code in selected_codes:
            meta = fikralar.get(code) or {}
            min_limits.append(meta.get("alt_sinir", {"yil": 0, "ay": 0, "gun": 0}))
            max_limits.append(meta.get("ust_sinir", {"yil": 0, "ay": 0, "gun": 0}))

        def to_days(v):
            yil = int((v or {}).get("yil", 0))
            ay = int((v or {}).get("ay", 0))
            gun = int((v or {}).get("gun", 0))
            return yil * 365 + ay * 30 + gun

        selected_min = max(min_limits, key=to_days) if min_limits else {"yil": 3, "ay": 0, "gun": 0}
        selected_max = max(max_limits, key=to_days) if max_limits else {"yil": 7, "ay": 0, "gun": 0}
        return selected_min, selected_max

    def _sync_142_penalty_defaults(self):
        """142 alt bent seçimlerine göre ceza giriş alanına varsayılan değer yükle."""
        try:
            current_article = str(self.article_combo.currentData() or "")
        except Exception:
            current_article = ""
        if current_article != "142":
            return

        selected = self._get_selected_142_options()
        selected_min, _selected_max = self._get_142_default_bounds(selected)
        self._set_numeric_input(self.year_spin, selected_min.get("yil", 0))
        self._set_numeric_input(self.month_spin, selected_min.get("ay", 0))
        self._set_numeric_input(self.day_spin, selected_min.get("gun", 0))

    def load_default_values(self):
        """Hırsızlık için varsayılanları yükle; 142'de alt bent seçimine göre dinamik uygula."""
        super().load_default_values()
        try:
            current_article = str(self.article_combo.currentData() or "")
        except Exception:
            current_article = ""
        if current_article == "142":
            self._sync_142_penalty_defaults()

    def _get_selected_142_options(self):
        out = []
        for code, cb in (self.nitelikli_142_checkboxes or {}).items():
            try:
                if cb.isChecked():
                    out.append(code)
            except Exception:
                continue
        return out

    def _join_human_list(self, items):
        vals = [str(v).strip() for v in (items or []) if str(v).strip()]
        if not vals:
            return ""
        if len(vals) == 1:
            return vals[0]
        if len(vals) == 2:
            return f"{vals[0]} ve {vals[1]}"
        return f"{', '.join(vals[:-1])} ve {vals[-1]}"

    def _format_142_law_ref(self, option_codes):
        """142 alt bentlerini TCK yazımında birleştir (ör. 142/1-a.c,142/2-d.e)."""
        codes = [str(c) for c in (option_codes or []) if str(c).startswith("142/")]
        if not codes:
            return "142"

        grouped = {}
        for code in codes:
            if code == "142/3":
                grouped.setdefault("142/3", [])
                continue
            m = re.match(r"^(142/\d+)-([a-z])$", code)
            if m:
                grouped.setdefault(m.group(1), []).append(m.group(2))
            else:
                grouped.setdefault(code, [])

        parts = []
        for key in sorted(grouped.keys()):
            suffixes = sorted(set(grouped.get(key, [])))
            if suffixes:
                parts.append(f"{key}-{'.'.join(suffixes)}")
            else:
                parts.append(key)
        return ",".join(parts)

    def _roles(self):
        is_child = self.is_child_crime()
        return {
            "Sanığın": "Sanığın" if not is_child else "Adli süreçteki çocuğun",
            "sanığın": "sanığın" if not is_child else "adli süreçteki çocuğun",
            "Sanık": "Sanık" if not is_child else "Adli süreçteki çocuk",
        }

    def _normalize_142_2_b_son_template_text(self, text):
        s = str(text or "")
        s = s.replace("TCK'nın 142/2-b son cümlesi uyarınca", "TCK'nın 142/2-son cümlesi uyarınca")
        return s

    def _normalize_142_2_b_son_template_persist(self):
        self._persist_template_normalization("hirsizlik/qualified/142_2_b_son/v1", self._normalize_142_2_b_son_template_text)

    def _normalize_142_combined_template_text(self, text):
        s = str(text or "")
        # 142 birleşik şablonda suç adı sabit "hırsızlık" kalmış eski kayıtları düzelt.
        s = s.replace("{Sanığın} <b>{fiil} hırsızlık</b> suçunu işlediği", "{Sanığın} {suc_ifadesi} suçunu işlediği")
        s = s.replace("{Sanığın} hırsızlık suçunu işlediği", "{Sanığın} {suc_ifadesi} suçunu işlediği")
        s = s.replace("{Sanığın} <b>hırsızlık</b> suçunu işlediği", "{Sanığın} {suc_ifadesi} suçunu işlediği")
        s = s.replace("{Sanığın} hırsızlık suçunu {fiil} işlediği", "{Sanığın} {suc_ifadesi} suçunu işlediği")
        return s

    def _normalize_142_combined_template_persist(self):
        self._persist_template_normalization(
            "hirsizlik/base_crime/142_birlesik/v1",
            self._normalize_142_combined_template_text,
        )

    def _normalize_142_base_template_text(self, text, template_id=""):
        s = str(text or "")
        tid = str(template_id or "")
        if "142_3" in tid:
            return s
        if "hırsızlık suçunu {fiil} işlediği" in s:
            s = s.replace("hırsızlık suçunu {fiil} işlediği", "<b>{fiil} hırsızlık</b> suçunu işlediği")
        if "<b>{suc_adi}</b> suçunu işlediği" in s and ("142_1_" in tid or "142_2_" in tid):
            s = s.replace("<b>{suc_adi}</b> suçunu işlediği", "<b>{fiil} hırsızlık</b> suçunu işlediği")
            s = s.replace("{kanun_maddesi} uyarınca", "{kanun_maddesi} maddesi uyarınca")
        return s

    def _normalize_142_base_templates_persist(self):
        target_ids = [
            "hirsizlik/base_crime/142_1-a/v1",
            "hirsizlik/base_crime/142_1-c/v1",
            "hirsizlik/base_crime/142_1-d/v1",
            "hirsizlik/base_crime/142_1-e/v1",
            "hirsizlik/base_crime/142_2-a/v1",
            "hirsizlik/base_crime/142_2-b/v1",
            "hirsizlik/base_crime/142_2-c/v1",
            "hirsizlik/base_crime/142_2-d/v1",
            "hirsizlik/base_crime/142_2-e/v1",
            "hirsizlik/base_crime/142_2-f/v1",
            "hirsizlik/base_crime/142_2-g/v1",
            "hirsizlik/base_crime/142_2-h/v1",
            "hirsizlik/base_crime/142_1_a/v1",
            "hirsizlik/base_crime/142_1_c/v1",
            "hirsizlik/base_crime/142_1_d/v1",
            "hirsizlik/base_crime/142_1_e/v1",
            "hirsizlik/base_crime/142_2_a/v1",
            "hirsizlik/base_crime/142_2_b/v1",
            "hirsizlik/base_crime/142_2_c/v1",
            "hirsizlik/base_crime/142_2_d/v1",
            "hirsizlik/base_crime/142_2_e/v1",
            "hirsizlik/base_crime/142_2_f/v1",
            "hirsizlik/base_crime/142_2_g/v1",
            "hirsizlik/base_crime/142_2_h/v1",
        ]
        for tid in target_ids:
            self._persist_template_normalization(
                tid,
                lambda _template_id, text, _tid=tid: self._normalize_142_base_template_text(text, _tid),
            )

    def get_form_data(self):
        data = super().get_form_data()
        article = data.get("article", "")
        data["special_conditions"] = self._get_selected_142_options() if article == "142" else []
        filtered = []
        selected_142 = set(data.get("special_conditions", []))
        for qual in data.get("qualified_circumstances", []):
            code = qual.get("code", "")
            if code == "142/2-b-son" and not ((article == "142/2-b") or ("142/2-b" in selected_142)):
                continue
            if code == "142/3-orgut" and not ((article == "142/3") or ("142/3" in selected_142)):
                continue
            filtered.append(qual)
        data["qualified_circumstances"] = filtered
        return data

    def calculate_penalty(self):
        try:
            form_data = self.get_form_data()
            base_penalty = form_data["penalty"]
            takdiri_selected = any(
                str(prov.get("key")) == "takdiri_indirim"
                for prov in form_data.get("common_provisions", [])
            )
            adjustments = []

            for intent in form_data.get("intent_provisions", []):
                adjustments.append({
                    "type": "decrease" if intent.get("adjustment_type") == "indirim" else "increase",
                    "ratio": intent.get("ratio", "0"),
                    "description": "Olası Kast" if intent.get("type") == "olasi_kast" else "Bilinçli Taksir",
                })

            adjustments.extend(self.get_ordered_qualified_adjustments(form_data.get("qualified_circumstances", [])))

            for prov in self.get_ordered_common_provisions(form_data.get("common_provisions", [])):
                if prov.get("key") == "basit_yargilama_usulu":
                    adjustments.append({
                        "type": "decrease",
                        "ratio": prov.get("ratio", "1/4"),
                        "description": "Basit Yargılama Usulü (CMK 251/3)",
                    })
                    continue

                prov_data = ORTAK_HUKUMLER.get(prov.get("key"), {})
                if not prov_data:
                    continue

                if prov.get("key") == "takdiri_indirim":
                    if "Uygulanmasın" in str(prov.get("sub_option", "")):
                        continue
                    adjustments.append({
                        "type": "decrease",
                        "ratio": prov.get("ratio", self.get_ratio_default("common:takdiri_indirim", "1/6")),
                        "description": "Takdiri İndirim (TCK 62/1)",
                    })
                else:
                    adjustments.append(self.resolve_common_provision_adjustment(prov, prov_data))
                    if prov["key"] == "yas_kucuklugu":
                        cap_adjustment = self._get_yas_kucuklugu_cap_adjustment(prov)
                        if cap_adjustment:
                            adjustments.append(cap_adjustment)

            return self.calculator.calculate_penalty_with_steps(
                base_penalty,
                adjustments,
                include_auto_cap=takdiri_selected
            )
        except Exception as e:
            print(f"Hata: {e}")
            return {"final_penalty": {"years": 0, "months": 0, "days": 0, "fine": 0}, "calculation_steps": []}

    def generate_base_sentence(self, form_data, penalty_result):
        article = form_data.get("article", "141/1")
        roles = self._roles()
        sanigin_u = roles.get("Sanığın") or roles.get("Sanığın") or "Sanığın"
        sanigin_l = roles.get("sanığın") or roles.get("sanığın") or "sanığın"
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        tesdit = self.get_tesdit_or_takdiren(form_data)
        ceza_metni = f"<b>{penalty_text} ile cezalandırılmasına,</b>"

        if article == "141/1":
            return self.render_form_template(
                template_id="hirsizlik/base_crime/141_1/v1",
                variables={
                    "{Sanığın}": sanigin_u,
                    "{sanığın}": sanigin_l,
                    "{teşdit_varsa}": tesdit,
                    "{ceza_metni}": ceza_metni,
                },
                fallback=(
                    "{Sanığın} hırsızlık suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, "
                    "{sanığın} amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 141/1 maddesi uyarınca {teşdit_varsa}{ceza_metni}"
                ),
                group="Temel Suç",
                title="141/1",
                rules_ref="hirsizlik_141_1_base",
            )

        if article == "142":
            selected_142 = form_data.get("special_conditions", []) or []
            fiil_map_142 = {
                "142/1-a": "kime ait olursa olsun kamu kurum ve kuruluşlarında veya ibadete ayrılmış yerlerde bulunan ya da kamu yararına veya hizmetine tahsis edilen eşya hakkında",
                "142/1-c": "halkın yararlanmasına sunulmuş ulaşım aracı içinde veya bunların belli varış veya kalkış yerlerinde bulunan eşya hakkında",
                "142/1-d": "bir afet veya genel bir felaketin meydana getirebileceği zararları önlemek veya hafifletmek maksadıyla hazırlanan eşya hakkında",
                "142/1-e": "adet veya tahsis veya kullanımları gereği açıkta bırakılmış eşya hakkında",
                "142/2-a": "kişinin malını koruyamayacak durumda olmasından veya ölmesinden yararlanarak",
                "142/2-b": "elde veya üstte taşınan eşyayı çekip almak suretiyle ya da özel beceriyle",
                "142/2-c": "doğal bir afetin veya sosyal olayların meydana getirdiği korku veya kargaşadan yararlanarak",
                "142/2-d": "haksız yere elde bulundurulan veya taklit anahtarla ya da diğer bir aletle kilit açmak veya kilitlenmesini engellemek suretiyle",
                "142/2-e": "bilişim sistemlerinin kullanılması suretiyle",
                "142/2-f": "tanınmamak için tedbir alarak veya yetkisi olmadığı halde resmi sıfat takınarak",
                "142/2-g": "büyük veya küçük baş hayvan hakkında",
                "142/2-h": "herkesin girebileceği bir yerde bırakılmakla birlikte kilitlenmek suretiyle ya da bina veya eklentileri içinde muhafaza altına alınmış olan eşya hakkında",
                "142/3": "sıvı veya gaz halindeki enerji hakkında ve bunların nakline, işlenmesine veya depolanmasına ait tesislerde",
            }
            selected_fiiller = [fiil_map_142.get(k) for k in selected_142 if fiil_map_142.get(k)]
            has_specific_142 = bool(selected_fiiller)
            fiil_text = self._join_human_list(selected_fiiller)
            madde_ref = self._format_142_law_ref(selected_142)
            multi_qual = "kanunda öngörülen nitelikli hallerden birden fazlasının birlikte bulunması, " if len(selected_142) > 1 else ""
            crime_phrase = "<b>{fiil} hırsızlık</b>" if has_specific_142 else "<b>nitelikli hırsızlık</b>"
            return self.render_form_template(
                template_id="hirsizlik/base_crime/142_birlesik/v1",
                variables={
                    "{Sanığın}": sanigin_u,
                    "{sanığın}": sanigin_l,
                    "{suc_ifadesi}": crime_phrase,
                    "{fiil}": fiil_text,
                    "{kanun_maddesi}": madde_ref,
                    "{birden_fazla_nitelikli_hal}": multi_qual,
                    "{teşdit_varsa}": tesdit,
                    "{ceza_metni}": ceza_metni,
                },
                fallback=(
                    "{Sanığın} {suc_ifadesi} suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, "
                    "suçun konusu ve önemi, {birden_fazla_nitelikli_hal}{sanığın} amaç ve saiki göz önüne alınarak eylemine uyan "
                    "TCK'nın {kanun_maddesi} maddesi uyarınca {teşdit_varsa}{ceza_metni}"
                ),
                group="Temel Suç",
                title="142",
                rules_ref="hirsizlik_142_birlesik_base",
            )

        fiil_map = {
            "142/1-a": "kime ait olursa olsun kamu kurum ve kuruluşlarında veya ibadete ayrılmış yerlerde bulunan ya da kamu yararına veya hizmetine tahsis edilen eşya hakkında",
            "142/1-c": "halkın yararlanmasına sunulmuş ulaşım aracı içinde veya bunların belli varış veya kalkış yerlerinde bulunan eşya hakkında",
            "142/1-d": "bir afet veya genel bir felaketin meydana getirebileceği zararları önlemek veya hafifletmek maksadıyla hazırlanan eşya hakkında",
            "142/1-e": "adet veya tahsis veya kullanımları gereği açıkta bırakılmış eşya hakkında",
            "142/2-a": "kişinin malını koruyamayacak durumda olmasından veya ölmesinden yararlanarak",
            "142/2-b": "elde veya üstte taşınan eşyayı çekip almak suretiyle ya da özel beceriyle",
            "142/2-c": "doğal bir afetin veya sosyal olayların meydana getirdiği korku veya kargaşadan yararlanarak",
            "142/2-d": "haksız yere elde bulundurulan veya taklit anahtarla ya da diğer bir aletle kilit açmak veya kilitlenmesini engellemek suretiyle",
            "142/2-e": "bilişim sistemlerinin kullanılması suretiyle",
            "142/2-f": "tanınmamak için tedbir alarak veya yetkisi olmadığı halde resmi sıfat takınarak",
            "142/2-g": "büyük veya küçük baş hayvan hakkında",
            "142/2-h": "herkesin girebileceği bir yerde bırakılmakla birlikte kilitlenmek suretiyle ya da bina veya eklentileri içinde muhafaza altına alınmış olan eşya hakkında",
            "142/3": "sıvı veya gaz halindeki enerji hakkında ve bunların nakline, işlenmesine veya depolanmasına ait tesislerde",
            "144/1-a": "paydaş veya elbirliği ile malik olunan mal üzerinde",
            "144/1-b": "bir hukuki ilişkiye dayanan alacağı tahsil amacıyla",
        }
        fiil = fiil_map.get(article, "")
        if fiil:
            fallback_text = (
                "{Sanığın} <b>{fiil} hırsızlık</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, "
                "{sanığın} amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın {kanun_maddesi} maddesi uyarınca {teşdit_varsa}{ceza_metni}"
            )
            if article == "142/3":
                fallback_text = (
                    "{Sanığın} hırsızlık suçunu {fiil} işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, "
                    "{sanığın} amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın {kanun_maddesi} maddesi uyarınca {teşdit_varsa}{ceza_metni}"
                )
            return self.render_form_template(
                template_id=f"hirsizlik/base_crime/{article.replace('/', '_')}/v1",
                variables={
                    "{Sanığın}": sanigin_u,
                    "{fiil}": fiil,
                    "{sanığın}": sanigin_l,
                    "{kanun_maddesi}": article,
                    "{teşdit_varsa}": tesdit,
                    "{ceza_metni}": ceza_metni,
                },
                fallback=fallback_text,
                group="Temel Suç",
                title=article,
                rules_ref="hirsizlik_fikra_base",
            )

        return self.render_form_template(
            template_id="hirsizlik/base_crime/fallback/v1",
            variables={
                "{Sanığın}": sanigin_u,
                "{sanığın}": sanigin_l,
                "{kanun_maddesi}": article,
                "{teşdit_varsa}": tesdit,
                "{ceza_metni}": ceza_metni,
            },
            fallback=(
                "{Sanığın} hırsızlık suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, "
                "{sanığın} amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın {kanun_maddesi} maddesi uyarınca {teşdit_varsa}{ceza_metni}"
            ),
            group="Temel Suç",
            title="Fallback",
            rules_ref="hirsizlik_base_fallback",
        )

    def generate_qualified_sentence(self, qualified_data, penalty_result):
        code = qualified_data.get("code", "")
        ratio = self.format_ratio_with_kat(qualified_data.get("ratio", "1/2"))
        roles = self._roles()
        sanigin_u = roles.get("Sanığın") or roles.get("Sanığın") or "Sanığın"
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        ceza_metni = f"<b>{penalty_text} ile cezalandırılmasına,</b>"

        if code == "143":
            return self.render_form_template(
                template_id="hirsizlik/qualified/143/v1",
                variables={"{oran}": ratio, "{ceza_metni}": ceza_metni},
                fallback="Suçun gece vakti işlendiği anlaşılmakla; cezasında TCK'nın 143. maddesi uyarınca {oran} oranında artırım yapılarak {ceza_metni}",
                group="Nitelikli Haller",
                title="143",
                rules_ref="hirsizlik_143",
            )
        if code == "145":
            return self.render_form_template(
                template_id="hirsizlik/qualified/145/v1",
                variables={"{oran}": ratio, "{ceza_metni}": ceza_metni},
                fallback="Hırsızlık suçuna konu malın değerinin az olduğu gözetilerek; cezasında TCK'nın 145. maddesi uyarınca {oran} oranında indirim yapılarak {ceza_metni}",
                group="Nitelikli Haller",
                title="145",
                rules_ref="hirsizlik_145",
            )
        if code == "146/1":
            return self.render_form_template(
                template_id="hirsizlik/qualified/146_1/v1",
                variables={"{oran}": ratio, "{ceza_metni}": ceza_metni},
                fallback="Hırsızlık suçunun, malın geçici bir süre kullanılıp zilyedine iade edilmek üzere işlendiği anlaşılmakla; cezasında TCK'nın 146/1 maddesi uyarınca {oran} oranında indirim yapılarak {ceza_metni}",
                group="Nitelikli Haller",
                title="146/1",
                rules_ref="hirsizlik_146_1",
            )
        if code == "142/2-b-son":
            return self.render_form_template(
                template_id="hirsizlik/qualified/142_2_b_son/v1",
                variables={"{oran}": ratio, "{ceza_metni}": ceza_metni},
                fallback="Suçun 142/2-b bendinde belirtilen surette, beden veya ruh bakımından kendisini savunamayacak durumda olan kimseye karşı işlendiği anlaşılmakla; cezasında TCK'nın 142/2-son cümlesi uyarınca {oran} oranında artırım yapılarak {ceza_metni}",
                group="Nitelikli Haller",
                title="142/2-b Son Cümle",
                rules_ref="hirsizlik_142_2_b_son",
            )
        if code == "142/3-orgut":
            return self.render_form_template(
                template_id="hirsizlik/qualified/142_3_orgut/v1",
                variables={"{oran}": ratio, "{ceza_metni}": ceza_metni},
                fallback="Fiilin bir örgütün faaliyeti çerçevesinde işlendiği anlaşılmakla; cezasında TCK'nın 142/3 son cümlesi uyarınca {oran} oranında artırım yapılarak {ceza_metni}",
                group="Nitelikli Haller",
                title="142/3 Örgüt",
                rules_ref="hirsizlik_142_3_orgut",
            )
        if code == "142/5":
            return self.render_form_template(
                template_id="hirsizlik/qualified/142_5/v1",
                variables={"{oran}": ratio, "{ceza_metni}": ceza_metni},
                fallback="Hırsızlık suçunun işlenmesi sonucunda haberleşme, enerji ya da demiryolu veya havayolu ulaşımı alanında kamu hizmetinin geçici de olsa aksadığı anlaşılmakla; cezasında TCK'nın 142/5 maddesi uyarınca {oran} oranında artırım yapılarak {ceza_metni}",
                group="Nitelikli Haller",
                title="142/5",
                rules_ref="hirsizlik_142_5",
            )
        return self.render_form_template(
            template_id="hirsizlik/qualified/fallback/v1",
            variables={"{Sanığın}": sanigin_u, "{kod}": code, "{ceza_metni}": ceza_metni},
            fallback="{Sanığın} hakkında nitelikli hal ({kod}) uygulanarak {ceza_metni}",
            group="Nitelikli Haller",
            title="Fallback",
            rules_ref="hirsizlik_qualified_fallback",
        )
    def _find_qualified(self, form_data, code):
        for qual in form_data.get("qualified_circumstances", []):
            if qual.get("code") == code:
                return qual
        return None

    def generate_sentence_parts(self, form_data, penalty_result):
        try:
            parts = []
            steps = penalty_result.get("calculation_steps", [])

            if steps:
                base_penalty = steps[0]["penalty"]
                base_sentence = self.generate_base_sentence(form_data, {"final_penalty": base_penalty})
                base_sentence = self._apply_joint_perpetration_delalet(base_sentence, form_data)
                if base_sentence:
                    parts.append({
                        "type": "base_crime",
                        "text": base_sentence,
                        "description": "Temel Suç",
                        "penalty": base_penalty.copy(),
                    })

            for step in steps[1:]:
                step_penalty = step["penalty"]
                desc = step.get("description", "")

                if self._append_yas_kucuklugu_cap_part(parts, desc, step_penalty):
                    continue

                if "Olası Kast" in desc or "Bilinçli Taksir" in desc:
                    intent_data = {
                        "type": "olasi_kast" if "Olası Kast" in desc else "bilinçli_taksir",
                        "ratio": step.get("ratio", "1/4"),
                    }
                    text = self.generate_intent_sentence(intent_data, {"final_penalty": step_penalty})
                    if text:
                        parts.append({"type": "intent", "text": text, "description": desc, "penalty": step_penalty.copy()})
                    continue

                m = re.search(r"Nitelikli hal \(([^)]+)\)", desc)
                if m:
                    code = m.group(1)
                    qual = self._find_qualified(form_data, code)
                    if qual:
                        text = self.generate_qualified_sentence(qual, {"final_penalty": step_penalty})
                        parts.append({"type": "qualified", "text": text, "description": desc, "penalty": step_penalty.copy()})
                    continue

                if "Basit Yargılama Usulü" in desc:
                    text = self.generate_provision_sentence(
                        {"key": "basit_yargilama_usulu", "ratio": step.get("ratio", "1/4")},
                        {"final_penalty": step_penalty},
                    )
                    if text:
                        parts.append({"type": "provision", "text": text, "description": desc, "penalty": step_penalty.copy()})
                    continue

                for prov in self.get_ordered_common_provisions(form_data.get("common_provisions", [])):
                    prov_data = ORTAK_HUKUMLER.get(prov.get("key"), {})
                    if not self._is_matching_common_provision_step(prov, prov_data, desc):
                        continue
                    if prov.get("key") == "takdiri_indirim":
                        if "Uygulanmasın" in str(prov.get("sub_option", "")):
                            text = self.generate_takdiri_indirim_red_sentence({"final_penalty": step_penalty})
                            parts.append({
                                "type": "takdiri_indirim_red",
                                "text": text,
                                "description": "Takdiri İndirim Uygulanmaması",
                                "penalty": step_penalty.copy(),
                            })
                        else:
                            text = self.generate_takdiri_indirim_sentence({"final_penalty": step_penalty})
                            parts.append({
                                "type": "takdiri_indirim",
                                "text": text,
                                "description": "Takdiri İndirim",
                                "penalty": step_penalty.copy(),
                            })
                    else:
                        text = self.generate_provision_sentence(prov, {"final_penalty": step_penalty})
                        if text:
                            parts.append({"type": "provision", "text": text, "description": desc, "penalty": step_penalty.copy()})
                    break

            has_takdiri_red = any(p.get("type") == "takdiri_indirim_red" for p in parts)
            if not has_takdiri_red:
                for prov in form_data.get("common_provisions", []):
                    if prov.get("key") == "takdiri_indirim" and "Uygulanmasın" in str(prov.get("sub_option", "")):
                        text = self.generate_takdiri_indirim_red_sentence({"final_penalty": penalty_result.get("final_penalty", {})})
                        parts.append({
                            "type": "takdiri_indirim_red",
                            "text": text,
                            "description": "Takdiri İndirim Uygulanmaması",
                            "penalty": penalty_result.get("final_penalty", {}).copy() if isinstance(penalty_result.get("final_penalty", {}), dict) else {},
                        })
                        break

            self.append_shared_tail_parts(parts, form_data, penalty_result, include_auto_adli=True)
            return parts
        except Exception as e:
            print(f"Hata: {e}")
            return []








