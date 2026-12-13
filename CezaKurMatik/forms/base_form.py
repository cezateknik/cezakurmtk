#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import re
from qt_compat import *
from data.suc_tanimlari import ORTAK_HUKUMLER
from template_registry import get_registry
from penalty_duration_registry import get_penalty_duration_registry
from ratio_registry import get_penalty_ratio_registry


class NoWheelComboBox(QComboBox):
    """Mouse wheel'i devre dışı bırakan ComboBox"""
    def __init__(self, parent=None):
        super().__init__(parent)
        # Native oku gizle; özel ok paintEvent ile çizilecek.
        self.setStyleSheet(
            "QComboBox::down-arrow { image: none; width: 0px; height: 0px; }"
            "QComboBox::drop-down { width: 18px; border: none; background: transparent; }"
        )
        
    def wheelEvent(self, event):
        # Mouse wheel olayını yok say
        event.ignore()

    def showPopup(self):
        """Açılır listeyi içerik metinleri tam görünecek genişlikte aç."""
        view = self.view()
        if view is not None:
            fm = view.fontMetrics()
            max_text_width = 0
            for i in range(self.count()):
                max_text_width = max(max_text_width, fm.horizontalAdvance(self.itemText(i)))
            frame = view.frameWidth() * 2 if hasattr(view, "frameWidth") else 4
            scrollbar_pad = 24
            popup_width = max(self.width(), max_text_width + frame + scrollbar_pad + 24)
            view.setMinimumWidth(popup_width)
        super().showPopup()

    def paintEvent(self, event):
        """Standart çizim + sağda daha belirgin özel ok."""
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)

        color = QColor("#475569") if self.isEnabled() else QColor("#94a3b8")
        painter.setPen(Qt.NoPen)
        painter.setBrush(color)

        arrow_w = 8.0
        arrow_h = 5.0
        right_pad = 14.0
        cx = float(self.width()) - right_pad
        cy = float(self.height()) / 2.0 + 1.0

        points = QPolygonF([
            QPointF(cx - arrow_w / 2.0, cy - arrow_h / 2.0),
            QPointF(cx + arrow_w / 2.0, cy - arrow_h / 2.0),
            QPointF(cx, cy + arrow_h / 2.0),
        ])
        painter.drawPolygon(points)



class NumericLineEdit(QLineEdit):
    """QLineEdit tabanli, sayisal giris icin yardimci alan."""
    valueChanged = Signal(int)

    def __init__(self, min_value=0, max_value=9999, parent=None):
        super().__init__(parent)
        self._min_value = 0
        self._max_value = 9999
        self.setAlignment(Qt.AlignCenter)
        self.setRange(min_value, max_value)
        self.textChanged.connect(self._emit_numeric_value)
        self.setValue(min_value)

    def setRange(self, min_value, max_value):
        self._min_value = int(min_value)
        self._max_value = int(max_value)
        max_digits = max(1, len(str(abs(self._max_value))))
        regex = QRegularExpression(rf"\d{{0,{max_digits}}}")
        self.setValidator(QRegularExpressionValidator(regex, self))

    def _coerce(self, value):
        try:
            number = int(str(value).strip()) if str(value).strip() else self._min_value
        except (TypeError, ValueError):
            number = self._min_value
        return max(self._min_value, min(self._max_value, number))

    def setValue(self, value):
        coerced = self._coerce(value)
        text = str(coerced)
        if self.text() != text:
            self.setText(text)
        else:
            self.valueChanged.emit(coerced)

    def value(self):
        return self._coerce(self.text())

    def focusOutEvent(self, event):
        self.setValue(self.text())
        super().focusOutEvent(event)

    def _emit_numeric_value(self, _):
        self.valueChanged.emit(self.value())


class BaseCrimeForm(QWidget):
    form_changed = Signal()
    _normalized_template_runs = set()
    
    def __init__(self, crime_data, calculator, parent=None):
        super().__init__(parent)
        self.crime_data = crime_data
        self.crime_name = str(self.crime_data.get("_crime_name", ""))
        self.calculator = calculator
        self.template_registry = get_registry()
        self.penalty_duration_registry = get_penalty_duration_registry()
        self.ratio_registry = get_penalty_ratio_registry()
        self.penalty_adjustments = []  # Sıralı ceza ayarlamaları
        
        # Tüm formlarda bu attribute'ları başlat
        self.qualified_checkboxes = {}
        self.qualified_ratios = {}
        self.qualified_sub_options = {}
        self.qualified_notice_labels = {}
        self.qualified_meta = {}
        self.qualified_row_widgets = {}
        self.common_checkboxes = {}
        self.common_ratios = {}
        self.common_sub_options = {}
        self.other_checkboxes = {}
        self.other_sub_options = {}
        self.protective_checkboxes = {}
        self.protective_sub_options = {}
        self.litigation_checkboxes = {}
        self.litigation_sub_options = {}
        self.kanun_yollari_controls = {}
        self.effective_remorse_168_map = {}
        self._apc_choice_syncing = False
        self._apc_choice_saved_hapis = None
        
        self.init_ui()
        self.load_default_values()
        self.sync_apc_choice_visibility()

    def _emit_form_changed(self, *_args):
        self.form_changed.emit()
        
    def init_ui(self):
        """Temel form arayüzünü oluştur"""
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(16)
        
        # Uyarı mesajı (varsa)
        if "uyari_metni" in self.crime_data and self.crime_data["uyari_metni"]:
            self.create_warning_message(main_layout)

        # Ceza miktarı üstünde gösterilecek özel kontroller (suça özel)
        self.create_pre_penalty_controls(main_layout)
        
        # Ceza miktarları
        self.create_penalty_inputs(main_layout)
        
        # Fıkra seçimi
        self.create_article_selection(main_layout)
        
        # Özel durumlar (sadece bazı suçlarda)
        if "ozel_durumlar" in self.crime_data:
            self.create_special_conditions(main_layout)
        
        # Olası kast / Bilinçli taksir
        self.create_intent_section(main_layout)
        
        # Nitelikli haller
        if self.crime_data.get("nitelikli_haller"):
            self.create_qualified_circumstances(main_layout)
        
        # Ağırlaşmış haller (sadece kasten yaralama)
        if "agirlasmis_haller" in self.crime_data:
            self.create_aggravated_circumstances(main_layout)
        
        # Ortak hükümler (TCK 61)
        self.create_common_provisions(main_layout)
        self.create_other_provisions(main_layout)
        self.create_protective_measures_section(main_layout)
        self.create_litigation_costs_section(main_layout)
        self.create_kanun_yollari_section(main_layout)

        main_layout.addStretch()

    def create_pre_penalty_controls(self, parent_layout):
        """Ceza miktarı üstü suça özel kontrol alanı (opsiyonel)."""
        return

    def _is_taksirli_suc(self):
        """Seçili suç taksirli rejimde mi?"""
        return bool(self.crime_data.get("bilinclitaksir", False))

    def _show_taksirli_suc_warning(self):
        """Taksirli suçlar için standart uyarı."""
        QMessageBox.warning(self, "Uyarı", "Uyarı: Seçtiğiniz suç taksirli suçtur!")

    def _is_only_adli_para_cezasi(self):
        """Yalnız adli para cezası girilmişse True döndür."""
        years = self._get_numeric_input(self.year_spin) if hasattr(self, "year_spin") else 0
        months = self._get_numeric_input(self.month_spin) if hasattr(self, "month_spin") else 0
        days = self._get_numeric_input(self.day_spin) if hasattr(self, "day_spin") else 0
        fine = self._get_numeric_input(self.fine_spin) if hasattr(self, "fine_spin") else 0
        has_hapis = (years > 0) or (months > 0) or (days > 0)
        return (not has_hapis) and (fine > 0)

    def _is_secenek_yaptirim_selected(self):
        """Seçenek yaptırım seçimi aktif mi?"""
        secenek_cb = self.other_checkboxes.get("secenek_yaptirim") if isinstance(self.other_checkboxes, dict) else None
        return bool(secenek_cb and secenek_cb.isChecked())

    def _is_erteleme_yap_selected(self):
        """Erteleme ana seçimi ve 'Hapsi Ertele' alt seçimi aktif mi?"""
        erteleme_cb = self.other_checkboxes.get("erteleme") if isinstance(self.other_checkboxes, dict) else None
        if not (erteleme_cb and erteleme_cb.isChecked()):
            return False
        sub = self.other_sub_options.get("erteleme", {}) if isinstance(self.other_sub_options, dict) else {}
        choices = sub.get("choices", {}) if isinstance(sub, dict) else {}
        ertele_yap = choices.get("yap") if isinstance(choices, dict) else None
        return bool(ertele_yap is None or ertele_yap.isChecked())

    def _is_current_result_short_term_hapis(self):
        """Sonuç hapis cezası TCK 49/2 anlamında kısa süreli mi?"""
        try:
            result = self.calculate_penalty()
            final_penalty = (result or {}).get("final_penalty", {})
            years = int(final_penalty.get("years", 0) or 0)
            months = int(final_penalty.get("months", 0) or 0)
            days = int(final_penalty.get("days", 0) or 0)
            total_days = (
                years * int(getattr(self.calculator, "DAYS_PER_YEAR", 365))
                + months * int(getattr(self.calculator, "DAYS_PER_MONTH", 30))
                + days
            )
            return 0 < total_days <= int(getattr(self.calculator, "DAYS_PER_YEAR", 365))
        except Exception:
            return False

    def _warn_short_term_erteleme_hak_yoksunlugu_if_needed(self):
        """Kısa süreli hapis ertelenmişse 53/1 uyarısını seçim sırasından bağımsız göster."""
        hak_cb = self.other_checkboxes.get("hak_yoksunlugu") if isinstance(self.other_checkboxes, dict) else None
        if not (hak_cb and hak_cb.isChecked()):
            return
        if not self._is_erteleme_yap_selected():
            return
        if not self._is_current_result_short_term_hapis():
            return
        QMessageBox.warning(
            self,
            "Uyarı",
            "Uyarı: Kısa süreli hapis cezası ertelenmişse TCK 53/1 uygulanmaz. (TCK m.53/4)",
        )

    def _is_yas_kucuklugu_selected(self):
        """Yaş küçüklüğü hükmü seçili mi?"""
        cb = self.common_checkboxes.get("yas_kucuklugu") if isinstance(self.common_checkboxes, dict) else None
        return bool(cb and cb.isChecked())

    def _on_hak_yoksunlugu_main_changed(self, state, main_checkbox, sub_widget, hak_531, hak_536):
        """Hak yoksunluğu ana seçimi: görünürlük + varsayılan seçenek."""
        if state == 2:
            if self._is_yas_kucuklugu_selected():
                QMessageBox.warning(
                    self,
                    "Uyarı",
                    "Uyarı: fail fiili işlediği sırada onsekiz yaşını doldurmamış. (bkz. TCK m.53/4)",
                )
            elif self._is_only_adli_para_cezasi():
                QMessageBox.warning(self, "Uyarı", "Uyarı: Ceza yalnız adli para cezasıdır!")
            if self._is_secenek_yaptirim_selected():
                QMessageBox.warning(
                    self,
                    "Uyarı",
                    "Dikkat! Sonuç ceza adli para cezasıdır. TCK m.53/1 hükmünü kontrol ediniz!",
                )
            self._warn_short_term_erteleme_hak_yoksunlugu_if_needed()

        sub_widget.setVisible(state == 2)
        if state != 2:
            return
        if self._is_taksirli_suc():
            hak_536.setChecked(True)
        else:
            hak_531.setChecked(True)
            if self.crime_name == "Görevi Kötüye Kullanma":
                hak_535 = self.other_sub_options.get("hak_yoksunlugu", {}).get("options", {}).get("53_5")
                if hak_535 is not None:
                    hak_535.setChecked(True)

    def _on_hak_531_changed(self, state):
        """Taksirli suçta 53/1 seçilirse uyarı ver."""
        if state == 2 and self._is_taksirli_suc():
            self._show_taksirli_suc_warning()

    def _on_erteleme_main_changed(self, state, sub_widget, ertele_yap):
        """Erteleme görünürlüğünü ve kısa süreli hapis cezası uyarısını yönet."""
        sub_widget.setVisible(state == 2)
        if state != 2:
            return

        ertele_yap.setChecked(True)
        self._warn_short_term_erteleme_hak_yoksunlugu_if_needed()

    def _on_ihbar_bildirimi_changed(self, state, sub_widget):
        """İhbar bildirimi seçimi: görünürlük + taksirli suç uyarısı."""
        sub_widget.setVisible(state == 2)
        if state == 2 and self._is_taksirli_suc():
            self._show_taksirli_suc_warning()

    def _on_ihbar_option_changed(self, state, add_button, remove_button, counts, option_key):
        """İhbar alt seçeneğinin çoğaltma düğmesini ve sayacını yönet."""
        checked = state == 2
        add_button.setVisible(checked)
        if not checked:
            counts[option_key] = 1
        remove_button.setVisible(checked and int(counts.get(option_key, 1)) > 1)
        self._emit_form_changed()

    def _increment_ihbar_option(self, counts, option_key, remove_button):
        """Seçili ihbar metninden bir tane daha oluştur."""
        counts[option_key] = max(1, int(counts.get(option_key, 1))) + 1
        remove_button.setVisible(True)
        self._emit_form_changed()

    def _decrement_ihbar_option(self, counts, option_key, remove_button):
        """Çoğaltılmış ihbar metinlerinden sonuncusunu kaldır."""
        counts[option_key] = max(1, int(counts.get(option_key, 1)) - 1)
        remove_button.setVisible(counts[option_key] > 1)
        self._emit_form_changed()

    def _on_tekerrur_changed(self, state, sub_widget):
        """Tekerrür seçimi: görünürlük + yaş küçüklüğü uyarısı."""
        sub_widget.setVisible(state == 2)
        if state == 2 and self._is_yas_kucuklugu_selected():
            QMessageBox.warning(self, "Uyarı", "Uyarı: Yaş küçüklüğü uygulandı! (TCK m.58/5)")

    def _on_basit_yargilama_changed(self, state):
        """Basit yargılama usulü seçimi: yaş küçüklüğü uyarısı."""
        if state == 2 and self._is_yas_kucuklugu_selected():
            QMessageBox.warning(self, "Uyarı", "Uyarı: Yaş küçüklüğü uygulandı! (CMK m.251/7)")

    def _expand_variable_aliases(self, variables):
        """Placeholder adlarinda olasi UTF-8/CP1254 bozulmalarina karsi ikiz anahtarlar uret."""
        expanded = dict(variables or {})
        for key, value in list(expanded.items()):
            if not isinstance(key, str):
                continue
            try:
                mojibake = key.encode("utf-8").decode("cp1254")
                expanded.setdefault(mojibake, value)
            except Exception:
                pass
            try:
                fixed = key.encode("cp1254").decode("utf-8")
                expanded.setdefault(fixed, value)
            except Exception:
                pass
        return expanded

    def safe_format(self, template, variables):
        """Eksik/bozuk placeholder nedeniyle metin uretimini dusurmeden formatla."""
        class _SafeDict(dict):
            def __missing__(self, key):
                return "{" + str(key) + "}"

        text = str(template or "")
        expanded = self._expand_variable_aliases(variables)
        try:
            return self._normalize_muebbet_penalty_wording(
                self._normalize_discretionary_phrase_bold(
                    self._normalize_kat_artirim_phrase(text.format_map(_SafeDict(expanded)))
                )
            )
        except Exception:
            return self._normalize_muebbet_penalty_wording(
                self._normalize_discretionary_phrase_bold(self._normalize_kat_artirim_phrase(text))
            )

    def _normalize_muebbet_penalty_wording(self, text):
        """Eski şablonlardaki müebbet ceza adını 'hapis cezası' olarak tamamla."""
        value = str(text or "")

        def replace(match):
            wording = match.group(0)
            return re.sub(r"cezası$", "hapis cezası", wording, flags=re.IGNORECASE)

        return re.sub(
            r"\b(?:ağırlaştırılmış\s+)?müebbet\s+cezası\b",
            replace,
            value,
            flags=re.IGNORECASE,
        )

    def _normalize_discretionary_phrase_bold(self, text):
        """'takdiren ve tercihen' kalıbındaki gereksiz bold etiketlerini kaldır."""
        value = str(text or "")
        value = re.sub(r"(?i)<b>\s*(takdiren|teşdiden)\s*</b>", r"\1", value)
        value = re.sub(r"(?i)<b>\s*(tercihen)\s*</b>", r"\1", value)
        value = re.sub(
            r"(?i)\b(takdiren|teşdiden)\s+<b>\s*ve\s*</b>\s+tercihen",
            r"\1 ve tercihen",
            value,
        )
        return value

    def _normalize_kat_artirim_phrase(self, text):
        """Tam sayı kat artırımlarda 'kat oranında' yerine 'kat' yazımını kullan."""
        value = str(text or "")
        value = re.sub(
            r"(?<![/\d])(\b\d+\s*kat)\s+oranında\s+(artırım\s+yapılarak|artırım\s+yapılmak\s+suretiyle|artırılarak)",
            r"\1 \2",
            value,
            flags=re.IGNORECASE,
        )
        return value

    def _enforce_hagb_yer_olmadigina_bold(self, text):
        """HAGB yapmama cümlelerinde ilgili kısmı komple bold standartına çevir."""
        value = str(text or "")
        target = "<b>hükmün açıklanmasının geri bırakılmasına yer olmadığına,</b>"
        if target in value:
            return value
        value = re.sub(
            r"hükmün açıklanmasının geri bırakılmasına\s*<b>\s*yer olmadığına,\s*</b>",
            target,
            value,
            flags=re.IGNORECASE,
        )
        value = re.sub(
            r"hükmün açıklanmasının geri bırakılmasına\s*yer olmadığına,",
            target,
            value,
            flags=re.IGNORECASE,
        )
        return value

    def _enforce_erteleme_yer_olmadigina_bold(self, text):
        """Erteleme yapmama cümlelerinde ilgili kısmı komple bold standartına çevir."""
        value = str(text or "")
        target = "<b>ertelenmesine yer olmadığına,</b>"
        if target in value:
            return value
        value = re.sub(
            r"ertelenmesine\s*<b>\s*yer olmadığına,\s*</b>",
            target,
            value,
            flags=re.IGNORECASE,
        )
        value = re.sub(
            r"ertelenmesine\s*yer olmadığına,",
            target,
            value,
            flags=re.IGNORECASE,
        )
        return value

    def _normalize_erteleme_ihbar_text(self, text):
        """Erteleme bildirimi metninde 'aynen infazı' ifadesini standartlaştır."""
        value = str(text or "")
        return value.replace("erteleme kararın aynen infazı", "erteleme kararın infazı")

    def _normalize_erteleme_pismanlik_red_text(self, text):
        """Erteleme yapmama pişmanlık gerekçesindeki anlatımı standartlaştır."""
        value = str(text or "")
        value = value.replace(
            "Suçu işledikten sonra yargılama sürecinde gösterdiği pişmanlık dolayısıyla tekrar suç işlemeyeceği konusunda kanaat oluşmadığından",
            "Suçu işledikten sonra yargılama sürecindeki davranışları dolayısıyla tekrar suç işlemeyeceği konusunda kanaat oluşmadığından",
        )
        return value.replace("5237 sayılı TCK.nın", "5237 sayılı TCK'nın")

    def _normalize_template_variables(self, variables):
        """Template değişkenleri için hem ham token hem yalın anahtar aliasları üret."""
        expanded = self._expand_variable_aliases(variables or {})
        normalized = dict(expanded)
        for key, value in list(expanded.items()):
            if not isinstance(key, str):
                continue
            if key.startswith("{") and key.endswith("}") and len(key) > 2:
                normalized.setdefault(key[1:-1], value)
            if key.startswith("[") and key.endswith("]") and len(key) > 2:
                normalized.setdefault(key[1:-1], value)
        return normalized

    def _count_unresolved_brace_vars(self, text):
        return len(re.findall(r"\{[^\W][\w]*\}", str(text or ""), flags=re.UNICODE))

    def _count_unresolved_square_vars(self, text):
        return len(re.findall(r"\[[A-Za-zÇĞİÖŞÜçğıöşü_][^\]]*\]", str(text or ""), flags=re.UNICODE))

    def render_form_template(
        self,
        template_id: str,
        variables: dict,
        fallback: str,
        *,
        group: str = "Temel Suç",
        title: str = "",
        rules_ref: str = "form_custom_template",
    ) -> str:
        """Form içi özel metinleri TemplateRegistry'ye bağlayarak üret."""
        try:
            self.template_registry.ensure_template(
                template_id=template_id,
                fallback_text=fallback or "",
                module=str(getattr(self, "crime_name", "") or "Genel"),
                group=group or "Temel Suç",
                title=title or "",
                format_hint=("rich" if "<" in str(fallback or "") and ">" in str(fallback or "") else "plain"),
                rules_ref=rules_ref,
            )
            # Geçmişten gelen auto_seed jenerik metinleri form fallback'i ile gerçek şablona yükselt.
            self.template_registry.promote_auto_seed_template(
                template_id=template_id,
                fallback_text=fallback or "",
                module=str(getattr(self, "crime_name", "") or "Genel"),
                group=group or "Temel Suç",
                title=title or "",
                format_hint=("rich" if "<" in str(fallback or "") and ">" in str(fallback or "") else "plain"),
                rules_ref=rules_ref,
            )
        except Exception:
            pass
        vars_norm = self._normalize_template_variables(variables or {})
        rendered = self.template_registry.render(template_id, vars_norm, fallback=fallback or "")
        rendered = self.safe_format(rendered, vars_norm)

        # Otomatik üretilmiş jenerik şablonlar nedeniyle çözülmemiş {token} kalırsa
        # formun verdiği fallback metne güvenli şekilde düş.
        unresolved_rendered = (
            self._count_unresolved_brace_vars(rendered) + self._count_unresolved_square_vars(rendered)
        )
        if unresolved_rendered > 0 and fallback:
            fallback_rendered = self.safe_format(fallback or "", vars_norm)
            unresolved_fallback = (
                self._count_unresolved_brace_vars(fallback_rendered) + self._count_unresolved_square_vars(fallback_rendered)
            )
            if unresolved_fallback <= unresolved_rendered:
                return self.apply_child_actor_roles(fallback_rendered)
        return self.apply_child_actor_roles(rendered)

    def _normalize_template_text_with(self, normalize_fn, template_id, text):
        try:
            return normalize_fn(template_id, text)
        except TypeError:
            return normalize_fn(text)

    def _persist_template_normalization(self, template_ids, normalize_fn):
        ids = [template_ids] if isinstance(template_ids, str) else list(template_ids or [])
        cache_key = (
            self.__class__.__name__,
            tuple(sorted(str(tid) for tid in ids)),
            getattr(normalize_fn, "__name__", str(normalize_fn)),
        )
        if cache_key in BaseCrimeForm._normalized_template_runs:
            return
        changed_defaults = False
        changed_overrides = False

        for template_id in ids:
            rec = self.template_registry.get_record(template_id)
            if rec and isinstance(rec.template_text, str):
                normalized = self._normalize_template_text_with(normalize_fn, template_id, rec.template_text)
                if normalized != rec.template_text:
                    rec.template_text = normalized
                    rec.placeholders = self.template_registry._extract_protected_tokens(normalized)
                    rec.protected_tokens = list(rec.placeholders)
                    changed_defaults = True

            ov = self.template_registry.overrides.get(template_id)
            if isinstance(ov, dict) and isinstance(ov.get("template_text"), str):
                normalized_ov = self._normalize_template_text_with(normalize_fn, template_id, ov.get("template_text"))
                if normalized_ov != ov.get("template_text"):
                    ov["template_text"] = normalized_ov
                    self.template_registry.overrides[template_id] = ov
                    changed_overrides = True

        if changed_defaults:
            self.template_registry._persist_defaults()
        if changed_overrides:
            self.template_registry._write_json(self.template_registry.overrides_path, self.template_registry.overrides)
        BaseCrimeForm._normalized_template_runs.add(cache_key)
        
    def create_warning_message(self, parent_layout):
        """Uyarı mesajı oluştur - tüm suçlarda minimal satır stili."""
        note_text = self._normalize_change_note(self.crime_data["uyari_metni"])
        warning_label = QLabel(f"⚠️ {note_text}")
        warning_label.setStyleSheet("color: #856404; font-weight: normal; font-size: 10px;")
        warning_label.setWordWrap(True)
        parent_layout.addWidget(warning_label)

    def create_penalty_inputs(self, parent_layout):
        """Ceza girdi alanları"""
        penalty_group = QGroupBox("Ceza Miktarı")
        penalty_layout = QGridLayout(penalty_group)
        penalty_layout.setHorizontalSpacing(8)
        penalty_layout.setVerticalSpacing(6)
        penalty_layout.setContentsMargins(8, 8, 8, 8)

        # Ceza girdileri (kompakt yerleşim)
        penalty_layout.addWidget(QLabel("<b>YIL:</b>"), 0, 0)
        self.year_spin = NumericLineEdit(0, 9999)
        self.year_spin.setMaximumWidth(64)
        self.year_spin.textChanged.connect(self._emit_form_changed)
        penalty_layout.addWidget(self.year_spin, 0, 1)

        penalty_layout.addWidget(QLabel("<b>AY:</b>"), 0, 2)
        self.month_spin = NumericLineEdit(0, 9999)
        self.month_spin.setMaximumWidth(64)
        self.month_spin.textChanged.connect(self._emit_form_changed)
        penalty_layout.addWidget(self.month_spin, 0, 3)

        penalty_layout.addWidget(QLabel("<b>GÜN:</b>"), 0, 4)
        self.day_spin = NumericLineEdit(0, 9999)
        self.day_spin.setMaximumWidth(64)
        self.day_spin.textChanged.connect(self._emit_form_changed)
        penalty_layout.addWidget(self.day_spin, 0, 5)

        penalty_layout.addWidget(QLabel("<b>Adli Para Cezası:</b>"), 0, 6)
        self.fine_spin = NumericLineEdit(0, 2_000_000_000)
        self.fine_spin.setMaximumWidth(84)
        self.fine_spin.textChanged.connect(self._emit_form_changed)
        penalty_layout.addWidget(self.fine_spin, 0, 7)

        # Adli para cezası girildiğinde aktif olacak günlük tutar seçimi
        self.fine_daily_widget = QWidget()
        fine_daily_layout = QHBoxLayout(self.fine_daily_widget)
        fine_daily_layout.setContentsMargins(0, 0, 0, 0)
        fine_daily_layout.setSpacing(8)
        self.fine_daily_group = QButtonGroup(self)
        self.fine_daily_20 = QRadioButton("20 TL")
        self.fine_daily_100 = QRadioButton("100 TL")
        self.fine_daily_group.addButton(self.fine_daily_20)
        self.fine_daily_group.addButton(self.fine_daily_100)
        self.fine_daily_100.setChecked(True)  # varsayılan
        self._last_fine_daily_radio = self.fine_daily_100
        self.fine_daily_20.toggled.connect(self._emit_form_changed)
        self.fine_daily_100.toggled.connect(self._emit_form_changed)
        self.fine_daily_20.toggled.connect(lambda checked, btn=self.fine_daily_20: self._remember_fine_daily_radio(btn, checked))
        self.fine_daily_100.toggled.connect(lambda checked, btn=self.fine_daily_100: self._remember_fine_daily_radio(btn, checked))
        self.fine_daily_20.clicked.connect(lambda _checked=False, btn=self.fine_daily_20: self._select_fine_daily_radio(btn))
        self.fine_daily_100.clicked.connect(lambda _checked=False, btn=self.fine_daily_100: self._select_fine_daily_radio(btn))
        self.fine_daily_custom = NumericLineEdit(0, 2_000_000_000)
        self.fine_daily_custom.setMaximumWidth(72)
        self.fine_daily_custom.setMinimumHeight(26)
        self.fine_daily_custom.setStyleSheet("font-size: 10px; padding-left: 2px; padding-right: 2px; padding-top: 0px; padding-bottom: 0px;")
        self.fine_daily_custom.setPlaceholderText("Tutar")
        self.fine_daily_custom.textChanged.connect(self._emit_form_changed)
        self.fine_daily_custom.textChanged.connect(self._on_fine_daily_custom_changed)
        compact_radio_style = "margin: 0px; padding: 0px; spacing: 2px; font-size: 11px;"
        self.fine_daily_20.setStyleSheet(compact_radio_style)
        self.fine_daily_100.setStyleSheet(compact_radio_style)
        fine_daily_layout.addWidget(self.fine_daily_20)
        fine_daily_layout.addWidget(self.fine_daily_100)
        fine_daily_or_label = QLabel("veya")
        fine_daily_or_label.setStyleSheet("font-size: 11px; margin: 0px; padding: 0px;")
        fine_daily_layout.addWidget(fine_daily_or_label)
        fine_daily_layout.addWidget(self.fine_daily_custom)
        fine_daily_custom_tl_label = QLabel("TL")
        fine_daily_custom_tl_label.setStyleSheet("font-size: 11px; margin: 0px; padding: 0px;")
        fine_daily_layout.addWidget(fine_daily_custom_tl_label)
        fine_daily_layout.addStretch()
        self.fine_daily_widget.setMaximumHeight(32)
        self.fine_daily_widget.setMinimumHeight(26)
        self.fine_daily_widget.setContentsMargins(0, 0, 0, 0)
        penalty_layout.addWidget(self.fine_daily_widget, 0, 8, 1, 3, Qt.AlignVCenter)
        self.fine_daily_widget.setVisible(False)
        self.fine_spin.textChanged.connect(self._on_fine_days_changed)

        self.apc_choice_cb = QPushButton("APC seç")
        self.apc_choice_cb.setCheckable(True)
        self.apc_choice_cb.setToolTip("Kanunda hapis veya adli para cezası seçimlikse adli para cezasını uygula")
        self.apc_choice_cb.setFixedHeight(26)
        self.apc_choice_cb.setFixedWidth(84)
        self.apc_choice_cb.setStyleSheet(
            "QPushButton { background:#eef6fb; border:1px solid #9cc7dd; border-radius:6px; "
            "color:#1f5f7a; font-weight:700; font-size:11px; padding:2px 10px; }"
            "QPushButton:hover { background:#e0f2fe; border-color:#64b5d4; }"
            "QPushButton:pressed { background:#cfeaf7; padding-top:3px; }"
            "QPushButton:checked { background:#2E86AB; border-color:#2E86AB; color:#ffffff; }"
            "QPushButton:checked:hover { background:#24749C; border-color:#24749C; }"
        )
        self.apc_choice_cb.toggled.connect(self._on_apc_choice_toggled)
        penalty_layout.addWidget(self.apc_choice_cb, 2, 7, 1, 1, Qt.AlignHCenter)
        self.apc_choice_cb.setVisible(False)

        # Teşdit + müşterek faillik (yan yana, kompakt aralık)
        self.threat_checkbox = QCheckBox("Teşdit Var")
        self.threat_checkbox.stateChanged.connect(self._emit_form_changed)
        self.joint_perp_checkbox = QCheckBox("37/1")
        self.joint_perp_checkbox.stateChanged.connect(self._emit_form_changed)
        self.legal_claim_checkbox = QCheckBox("150/1")
        self.legal_claim_checkbox.setToolTip("Hukuki alacağın tahsili amacıyla")
        self.legal_claim_checkbox.stateChanged.connect(self._emit_form_changed)

        penalty_flags_widget = QWidget()
        penalty_flags_layout = QHBoxLayout(penalty_flags_widget)
        penalty_flags_layout.setContentsMargins(0, 0, 0, 0)
        penalty_flags_layout.setSpacing(10)
        penalty_flags_layout.addWidget(self.threat_checkbox)
        penalty_flags_layout.addWidget(self.joint_perp_checkbox)
        penalty_flags_layout.addWidget(self.legal_claim_checkbox)
        penalty_flags_layout.addStretch()
        penalty_layout.addWidget(penalty_flags_widget, 2, 0, 1, 6)
        self.sync_legal_claim_visibility()

        penalty_layout.setColumnStretch(11, 1)
        parent_layout.addWidget(penalty_group)

    def _on_fine_days_changed(self):
        """Adli para gün alanına göre günlük tutar seçimlerini göster/gizle."""
        fine_days = self._get_numeric_input(self.fine_spin)
        visible = fine_days > 0
        if hasattr(self, "fine_daily_widget"):
            self.fine_daily_widget.setVisible(visible)
        if visible and hasattr(self, "fine_daily_100") and not self.fine_daily_group.checkedButton():
            self.fine_daily_100.setChecked(True)

    def supports_apc_choice(self):
        """Bu form/fıkra seçimlik adli para cezası kutusunu destekliyor mu?"""
        try:
            return bool(self.article_combo.currentData() in {"133/2"})
        except Exception:
            return False

    def supports_legal_claim_purpose(self):
        """150/1 hukuki alacak amacı seçeneği bu formda kullanılabilir mi?"""
        return False

    def sync_legal_claim_visibility(self):
        cb = getattr(self, "legal_claim_checkbox", None)
        if cb is None:
            return
        visible = bool(self.supports_legal_claim_purpose())
        cb.setVisible(visible)
        if not visible and cb.isChecked():
            cb.setChecked(False)

    def _current_hapis_days(self):
        return (
            self._get_numeric_input(self.year_spin) * 365
            + self._get_numeric_input(self.month_spin) * 30
            + self._get_numeric_input(self.day_spin)
        )

    def sync_apc_choice_visibility(self):
        """APC seç kutusunun görünürlüğünü ve uygulanmasını güncelle."""
        cb = getattr(self, "apc_choice_cb", None)
        if cb is None:
            return
        visible = bool(self.supports_apc_choice())
        cb.setVisible(visible)
        if not visible and cb.isChecked():
            self._apc_choice_syncing = True
            cb.setChecked(False)
            cb.setText("APC seç")
            self._apc_choice_syncing = False
        if visible and cb.isChecked() and not self._apc_choice_syncing:
            self.apply_apc_choice_from_current_hapis()

    def apply_apc_choice_from_current_hapis(self):
        """Mevcut hapis değerini gün adli para cezasına çevir."""
        fine_days = self._current_hapis_days()
        if fine_days <= 0:
            self._on_fine_days_changed()
            return
        self._apc_choice_saved_hapis = {
            "years": self._get_numeric_input(self.year_spin),
            "months": self._get_numeric_input(self.month_spin),
            "days": self._get_numeric_input(self.day_spin),
            "fine": self._get_numeric_input(self.fine_spin),
        }
        self._set_numeric_input(self.year_spin, 0)
        self._set_numeric_input(self.month_spin, 0)
        self._set_numeric_input(self.day_spin, 0)
        self._set_numeric_input(self.fine_spin, fine_days)
        self._on_fine_days_changed()

    def restore_hapis_after_apc_choice(self):
        """APC seçiminden hapis seçimine dönüldüğünde varsayılan hapis değerini yükle."""
        saved = self._apc_choice_saved_hapis if isinstance(self._apc_choice_saved_hapis, dict) else None
        if saved is not None:
            self._set_numeric_input(self.year_spin, saved.get("years", 0))
            self._set_numeric_input(self.month_spin, saved.get("months", 0))
            self._set_numeric_input(self.day_spin, saved.get("days", 0))
            self._set_numeric_input(self.fine_spin, saved.get("fine", 0))
            self._on_fine_days_changed()
            self._apc_choice_saved_hapis = None
            return
        self.load_default_values()

    def _on_apc_choice_toggled(self, checked):
        if self._apc_choice_syncing:
            return
        if checked:
            self.apply_apc_choice_from_current_hapis()
            self.apc_choice_cb.setText("Hapis seç")
        else:
            self._apc_choice_syncing = True
            try:
                self.restore_hapis_after_apc_choice()
            finally:
                self._apc_choice_syncing = False
            self.apc_choice_cb.setText("APC seç")
        self._emit_form_changed()

    def _remember_fine_daily_radio(self, button, checked):
        """Serbest tutar boşalınca dönülecek son hazır günlük tutarı sakla."""
        if checked:
            self._last_fine_daily_radio = button

    def _select_fine_daily_radio(self, button):
        """Hazır günlük tutar seçilirse serbest tutarı devreden çıkar."""
        if button is None:
            return
        if hasattr(self, "fine_daily_custom") and self._get_numeric_input(self.fine_daily_custom) > 0:
            self._set_numeric_input(self.fine_daily_custom, 0)
        if not button.isChecked():
            button.setChecked(True)
        self._last_fine_daily_radio = button
        self._emit_form_changed()

    def _on_fine_daily_custom_changed(self):
        """Serbest günlük tutar girilirse hazır tutar radio seçimini görsel olarak kaldır."""
        if not hasattr(self, "fine_daily_group"):
            return
        custom_rate = self._get_numeric_input(self.fine_daily_custom) if hasattr(self, "fine_daily_custom") else 0
        if custom_rate > 0:
            checked = self.fine_daily_group.checkedButton()
            if checked is not None:
                self.fine_daily_group.setExclusive(False)
                checked.setChecked(False)
                self.fine_daily_group.setExclusive(True)
            return
        if self.fine_daily_group.checkedButton() is None:
            fallback = getattr(self, "_last_fine_daily_radio", None) or getattr(self, "fine_daily_100", None)
            if fallback is not None:
                fallback.setChecked(True)

    def _remember_option_daily_radio(self, button, checked):
        """Seçenek yaptırımında serbest tutar silinince dönülecek hazır tutarı sakla."""
        if checked:
            self._last_option_daily_radio = button

    def _select_option_daily_radio(self, button, custom_input):
        """Seçenek yaptırımında hazır tutar seçilince serbest tutarı devreden çıkar."""
        if button is None:
            return
        if custom_input is not None and self._get_numeric_input(custom_input) > 0:
            self._set_numeric_input(custom_input, 0)
        if not button.isChecked():
            button.setChecked(True)
        self._last_option_daily_radio = button
        self._emit_form_changed()

    def _on_option_daily_custom_changed(self, custom_input, button_group, fallback_button):
        """Seçenek yaptırımında serbest tutar ile hazır tutarları karşılıklı senkronize et."""
        custom_rate = self._get_numeric_input(custom_input) if custom_input is not None else 0
        if custom_rate > 0:
            checked = button_group.checkedButton() if isinstance(button_group, QButtonGroup) else None
            if checked is not None:
                button_group.setExclusive(False)
                checked.setChecked(False)
                button_group.setExclusive(True)
            return
        if isinstance(button_group, QButtonGroup) and button_group.checkedButton() is None:
            fallback = getattr(self, "_last_option_daily_radio", None) or fallback_button
            if fallback is not None:
                fallback.setChecked(True)


    def create_article_selection(self, parent_layout):
        """Fıkra seçimi"""
        article_group = QGroupBox("Suç Fıkrası")
        article_group.setProperty("emphasizedSection", True)
        article_layout = QVBoxLayout(article_group)
        
        # DÜZELTME: Mouse wheel devre dışı ComboBox kullan
        self.article_combo = NoWheelComboBox()
        self.article_combo.setObjectName("articleCombo")
        article_font = QFont("Segoe UI", 10)
        article_font.setWeight(QFont.Weight.DemiBold if hasattr(QFont, "Weight") else QFont.DemiBold)
        self.article_combo.setFont(article_font)
        for key, fikra in self.crime_data["fikralar"].items():
            self.article_combo.addItem(fikra.get("ui_label", fikra["label"]), key)
        
        self.article_combo.currentTextChanged.connect(self.on_article_changed)
        self.article_combo.currentTextChanged.connect(self._emit_form_changed)
        
        article_layout.addWidget(self.article_combo)
        
        # Özel durumlar container
        self.special_conditions_widget = QWidget()
        self.special_conditions_layout = QVBoxLayout(self.special_conditions_widget)
        self.special_conditions_layout.setContentsMargins(0, 0, 0, 0)
        self.special_conditions_layout.setSpacing(4)
        self.special_conditions_widget.setVisible(False)
        article_layout.addWidget(self.special_conditions_widget)

        # Fıkra bazlı değişiklik/ek notu (minimal gösterim)
        self.article_notice_label = QLabel("")
        self.article_notice_label.setStyleSheet("color: #856404; font-size: 10px;")
        self.article_notice_label.setWordWrap(True)
        self.article_notice_label.setVisible(False)
        article_layout.addWidget(self.article_notice_label)
        
        parent_layout.addWidget(article_group)
        
    def create_special_conditions(self, parent_layout):
        """Özel durumlar (alt seçenekler)"""
        # Bu method alt sınıflarda override edilecek
        pass
        
    def create_intent_section(self, parent_layout):
        """Olası kast / Bilinçli taksir bölümü"""
        show_possible_intent = self.crime_data.get("olasi_kast", True)
        show_conscious_negligence = self.crime_data.get("bilinclitaksir", False)
        if not show_possible_intent and not show_conscious_negligence:
            return

        intent_group = QGroupBox("Kast ve Taksir")
        intent_layout = QGridLayout(intent_group)
        intent_layout.setHorizontalSpacing(6)
        intent_layout.setVerticalSpacing(8)
        intent_layout.setColumnStretch(0, 1)

        row = 0
        if show_possible_intent:
            self.possible_intent_cb = QCheckBox("Olası Kast")
            self.possible_intent_ratio = QLineEdit(self.get_ratio_default("intent:olasi_kast", "1/3"))
            self.possible_intent_ratio.setMaximumWidth(60)
            self.possible_intent_cb.stateChanged.connect(self.on_penalty_adjustment_changed)
            self.possible_intent_ratio.textChanged.connect(self.on_penalty_adjustment_changed)

            intent_layout.addWidget(self.possible_intent_cb, row, 0)
            intent_layout.addWidget(QLabel("Oran:"), row, 1)
            intent_layout.addWidget(self.possible_intent_ratio, row, 2)
            intent_layout.addWidget(QLabel("(İndirim)"), row, 3)
            row += 1
        else:
            self.possible_intent_cb = None
            self.possible_intent_ratio = None

        if show_conscious_negligence:
            self.conscious_negligence_cb = QCheckBox("Bilinçli Taksir")
            self.conscious_negligence_ratio = QLineEdit(self.get_ratio_default("intent:bilincli_taksir", "1/3"))
            self.conscious_negligence_ratio.setMaximumWidth(60)
            self.conscious_negligence_cb.stateChanged.connect(self.on_penalty_adjustment_changed)
            self.conscious_negligence_ratio.textChanged.connect(self.on_penalty_adjustment_changed)

            intent_layout.addWidget(self.conscious_negligence_cb, row, 0)
            intent_layout.addWidget(QLabel("Oran:"), row, 1)
            intent_layout.addWidget(self.conscious_negligence_ratio, row, 2)
            intent_layout.addWidget(QLabel("(Artırım)"), row, 3)
        else:
            self.conscious_negligence_cb = None
            self.conscious_negligence_ratio = None

        parent_layout.addWidget(intent_group)
        
    def create_qualified_circumstances(self, parent_layout):
        """Nitelikli haller"""
        madde_ref = self.crime_data.get("nitelikli_haller_madde", f"{self.crime_data['madde']}/3")
        group_title = f"Nitelikli Haller ({madde_ref})"
        qualified_group = QGroupBox(group_title)
        qualified_layout = QVBoxLayout(qualified_group)
        qualified_layout.setSpacing(8)
        
        for nitelik in self.crime_data["nitelikli_haller"]:
            row_widget = QWidget()
            row_layout = QVBoxLayout(row_widget)
            row_layout.setContentsMargins(0, 0, 0, 0)
            row_layout.setSpacing(2 if nitelik.get("kompakt_not_araligi", False) else 4)

            # Ana checkbox
            cb = QCheckBox(nitelik["label"])
            cb.stateChanged.connect(self.on_penalty_adjustment_changed)
            
            # Oran girişi
            ratio_edit = QLineEdit(self.get_ratio_default(f"qualified:{nitelik['kod']}", nitelik["varsayilan_oran"]))
            ratio_edit.setMaximumWidth(60)
            ratio_edit.textChanged.connect(self.on_penalty_adjustment_changed)
            
            # Layout
            h_layout = QHBoxLayout()
            h_layout.addWidget(cb)
            h_layout.addStretch()
            h_layout.addWidget(QLabel("Oran:"))
            h_layout.addWidget(ratio_edit)
            tip_raw = str(nitelik.get("tip", "")).strip().lower()
            if tip_raw:
                tip_text = "Artırım" if tip_raw == "artırım" else "İndirim" if tip_raw == "indirim" else tip_raw.title()
                h_layout.addWidget(QLabel(f"({tip_text})"))
            
            row_layout.addLayout(h_layout)

            ratio_explanation = str(nitelik.get("oran_aciklamasi", "")).strip()
            if ratio_explanation:
                explanation_label = QLabel(ratio_explanation)
                explanation_label.setStyleSheet("color: #475569; font-size: 10px;")
                explanation_label.setWordWrap(True)
                explanation_label.setVisible(False)
                row_layout.addWidget(explanation_label)
                cb.toggled.connect(explanation_label.setVisible)

            note_text = self._normalize_change_note(str(nitelik.get("degisiklik_notu", "") or nitelik.get("uyari_notu", "")).strip())
            if note_text:
                note_label = QLabel(f"⚠️ {note_text}")
                note_label.setStyleSheet("color: #856404; font-size: 10px;")
                note_label.setWordWrap(True)
                note_label.setVisible(False)
                row_layout.addWidget(note_label)
                cb.toggled.connect(note_label.setVisible)
                self.qualified_notice_labels[nitelik["kod"]] = note_label
            
            # Alt seçenekler (varsa)
            if "secenekler" in nitelik:
                sub_widget = QWidget()
                layout_mode = str(nitelik.get("secenek_dizilim", "yatay")).strip().lower()
                sub_layout = QVBoxLayout(sub_widget) if layout_mode == "dikey" else QHBoxLayout(sub_widget)
                sub_layout.setContentsMargins(30, 0, 0, 0)
                
                sub_checkboxes = {}
                sub_button_group = None
                option_type = str(nitelik.get("secenek_tipi", "checkbox")).strip().lower()
                if option_type == "radio":
                    sub_button_group = QButtonGroup(self)
                    sub_button_group.setExclusive(True)
                option_codes = list(nitelik.get("secenek_kodlari", []) or [])
                for idx, secenek in enumerate(nitelik["secenekler"]):
                    display_text = secenek
                    if idx < len(option_codes) and str(option_codes[idx]).strip():
                        display_text = f"{secenek} ({str(option_codes[idx]).strip()})"
                    sub_cb = QRadioButton(display_text) if option_type == "radio" else QCheckBox(display_text)
                    if sub_button_group is not None:
                        sub_button_group.addButton(sub_cb)
                        if idx == int(nitelik.get("varsayilan_secenek_index", 0) or 0):
                            sub_cb.setChecked(True)
                    if option_type == "radio":
                        sub_cb.toggled.connect(self._emit_form_changed)
                        sub_cb.toggled.connect(self.on_penalty_adjustment_changed)
                    else:
                        sub_cb.stateChanged.connect(self._emit_form_changed)
                        sub_cb.stateChanged.connect(self.on_penalty_adjustment_changed)
                    sub_layout.addWidget(sub_cb)
                    sub_checkboxes[secenek] = sub_cb
                
                row_layout.addWidget(sub_widget)
                self.qualified_sub_options[nitelik["kod"]] = sub_checkboxes
                
                # Ana checkbox değiştiğinde alt seçenekleri göster/gizle
                cb.stateChanged.connect(lambda state, w=sub_widget: w.setVisible(state == 2))
                if sub_button_group is not None and sub_button_group.checkedButton() is None:
                    buttons = sub_button_group.buttons()
                    if buttons:
                        buttons[0].setChecked(True)
                sub_widget.setVisible(False)
            
            self.qualified_checkboxes[nitelik["kod"]] = cb
            self.qualified_ratios[nitelik["kod"]] = ratio_edit
            self.qualified_meta[nitelik["kod"]] = nitelik
            self.qualified_row_widgets[nitelik["kod"]] = row_widget
            qualified_layout.addWidget(row_widget)
        
        parent_layout.addWidget(qualified_group)
        self.update_qualified_visibility()
        
    def create_aggravated_circumstances(self, parent_layout):
        """Ağırlaşmış haller (sadece kasten yaralama için)"""
        # Bu method KastenYaralamaForm'da override edilecek
        pass
        
    def create_common_provisions(self, parent_layout):
        """Ortak hükümler (TCK 61)"""
        common_group = QGroupBox("Ortak Hükümler")
        common_layout = QVBoxLayout(common_group)
        common_layout.setSpacing(12)
        
        # Teşebbüs
        if self.crime_data.get("tesebbüs", False):
            self.create_common_provision_item(
                common_layout, "tesebbüs", ORTAK_HUKUMLER["tesebbüs"]
            )
        
        # Zincirleme suç
        if self.crime_data.get("zincirleme_suc", False):
            self.create_zincirleme_suc_item(common_layout)
        
        # Haksız tahrik
        self.create_haksiz_tahrik_item(common_layout)
        
        # Yaş küçüklüğü
        self.create_yas_kucuklugu_item(common_layout)

        # Etkin pişmanlık (suça göre, yaş küçüklüğü ile takdiri indirim arasına)
        if self.crime_data.get("etkin_pismanlik"):
            self.create_effective_remorse(common_layout)
        
        # Takdiri indirim - YENİ MANTIK
        if self.crime_data.get("takdiri_indirim", False):
            self.create_takdiri_indirim_item(common_layout)
            self.create_basit_yargilama_item(common_layout)
        
        parent_layout.addWidget(common_group)

    def create_other_provisions(self, parent_layout):
        """Diğer Hükümler bölümü."""
        group = QGroupBox("Diğer Hükümler")
        layout = QVBoxLayout(group)
        layout.setSpacing(10)

        kazanilmis_cb = QCheckBox("Kazanılmış hak")
        kazanilmis_cb.stateChanged.connect(self._emit_form_changed)
        layout.addWidget(kazanilmis_cb)
        kazanilmis_sub = QWidget()
        kazanilmis_sub_l = QHBoxLayout(kazanilmis_sub)
        kazanilmis_sub_l.setContentsMargins(30, 0, 0, 0)
        kazanilmis_sub_l.addWidget(QLabel("Yol:"))
        kazanilmis_group = QButtonGroup(self)
        kazanilmis_istinaf = QRadioButton("İstinaf")
        kazanilmis_temyiz = QRadioButton("Temyiz")
        kazanilmis_group.addButton(kazanilmis_istinaf)
        kazanilmis_group.addButton(kazanilmis_temyiz)
        kazanilmis_istinaf.toggled.connect(self._emit_form_changed)
        kazanilmis_temyiz.toggled.connect(self._emit_form_changed)
        kazanilmis_istinaf.setChecked(True)
        kazanilmis_sub_l.addWidget(kazanilmis_istinaf)
        kazanilmis_sub_l.addWidget(kazanilmis_temyiz)
        kazanilmis_sub_l.addStretch()
        layout.addWidget(kazanilmis_sub)
        kazanilmis_cb.stateChanged.connect(lambda state, w=kazanilmis_sub: w.setVisible(state == 2))
        kazanilmis_sub.setVisible(False)
        self.other_checkboxes["kazanilmis_hak"] = kazanilmis_cb
        self.other_sub_options["kazanilmis_hak"] = kazanilmis_group

        sec_cb = QCheckBox("Seçenek Yaptırımlar (Hapis → Adli Para Cezası)")
        sec_cb.stateChanged.connect(self._emit_form_changed)
        layout.addWidget(sec_cb)
        sec_sub = QWidget()
        sec_sub_l = QVBoxLayout(sec_sub)
        sec_sub_l.setContentsMargins(30, 0, 0, 0)
        sec_rate_row = QWidget()
        sec_rate_row_l = QHBoxLayout(sec_rate_row)
        sec_rate_row_l.setContentsMargins(0, 0, 0, 0)
        sec_rate_row_l.setSpacing(3)
        sec_rate_row_l.addWidget(QLabel("Günlük tutar:"))
        sec_group = QButtonGroup(self)
        sec_20 = QRadioButton("20 TL")
        sec_100 = QRadioButton("100 TL")
        sec_500 = QRadioButton("500 TL")
        sec_group.addButton(sec_20)
        sec_group.addButton(sec_100)
        sec_group.addButton(sec_500)
        sec_20.toggled.connect(self._emit_form_changed)
        sec_100.toggled.connect(self._emit_form_changed)
        sec_500.toggled.connect(self._emit_form_changed)
        sec_20.toggled.connect(lambda checked, btn=sec_20: self._remember_option_daily_radio(btn, checked))
        sec_100.toggled.connect(lambda checked, btn=sec_100: self._remember_option_daily_radio(btn, checked))
        sec_500.toggled.connect(lambda checked, btn=sec_500: self._remember_option_daily_radio(btn, checked))
        sec_100.setChecked(True)
        self._last_option_daily_radio = sec_100
        sec_rate_row_l.addWidget(sec_20)
        sec_rate_row_l.addWidget(sec_100)
        sec_rate_row_l.addWidget(sec_500)
        sec_or_label = QLabel("veya")
        sec_or_label.setStyleSheet("font-size: 11px; margin: 0px; padding: 0px;")
        sec_rate_row_l.addWidget(sec_or_label)
        sec_custom = NumericLineEdit(0, 2_000_000_000)
        sec_custom.setMaximumWidth(72)
        sec_custom.setMinimumHeight(26)
        sec_custom.setStyleSheet(
            "font-size: 10px; padding-left: 2px; padding-right: 2px; "
            "padding-top: 0px; padding-bottom: 0px;"
        )
        sec_custom.setPlaceholderText("Tutar")
        sec_custom.textChanged.connect(self._emit_form_changed)
        sec_custom.textChanged.connect(
            lambda _text, custom=sec_custom, group=sec_group, fallback=sec_100:
            self._on_option_daily_custom_changed(custom, group, fallback)
        )
        sec_20.clicked.connect(
            lambda _checked=False, btn=sec_20, custom=sec_custom:
            self._select_option_daily_radio(btn, custom)
        )
        sec_100.clicked.connect(
            lambda _checked=False, btn=sec_100, custom=sec_custom:
            self._select_option_daily_radio(btn, custom)
        )
        sec_500.clicked.connect(
            lambda _checked=False, btn=sec_500, custom=sec_custom:
            self._select_option_daily_radio(btn, custom)
        )
        sec_rate_row_l.addWidget(sec_custom)
        sec_custom_tl_label = QLabel("TL")
        sec_custom_tl_label.setStyleSheet("font-size: 11px; margin: 0px; padding: 0px;")
        sec_rate_row_l.addWidget(sec_custom_tl_label)
        sec_rate_row_l.addStretch()
        sec_sub_l.addWidget(sec_rate_row)

        sec_apply_toggle = QCheckBox("Uygulama")
        sec_apply_toggle.stateChanged.connect(self._emit_form_changed)
        sec_sub_l.addWidget(sec_apply_toggle)

        sec_apply_widget = QWidget()
        sec_apply_l = QVBoxLayout(sec_apply_widget)
        sec_apply_l.setContentsMargins(18, 0, 0, 0)
        sec_apply_group = QButtonGroup(self)
        sec_apply_group.setExclusive(True)
        sec_apply_ceza = QRadioButton("Ceza Miktarı")
        sec_apply_kisilik = QRadioButton("Suçlunun Kişiliği")
        sec_apply_hapis = QRadioButton("Hapis Tercih Edilmesi")
        sec_apply_group.addButton(sec_apply_ceza)
        sec_apply_group.addButton(sec_apply_kisilik)
        sec_apply_group.addButton(sec_apply_hapis)
        sec_apply_ceza.toggled.connect(self._emit_form_changed)
        sec_apply_kisilik.toggled.connect(self._emit_form_changed)
        sec_apply_hapis.toggled.connect(self._emit_form_changed)
        sec_apply_l.addWidget(sec_apply_ceza)
        sec_apply_l.addWidget(sec_apply_kisilik)
        sec_apply_l.addWidget(sec_apply_hapis)
        sec_apply_widget.setVisible(False)
        sec_apply_toggle.stateChanged.connect(lambda state, w=sec_apply_widget: w.setVisible(state == 2))
        sec_sub_l.addWidget(sec_apply_widget)

        sec_sub_l.addStretch()
        layout.addWidget(sec_sub)
        sec_cb.stateChanged.connect(lambda state, w=sec_sub: w.setVisible(state == 2))
        sec_sub.setVisible(False)
        self.other_checkboxes["secenek_yaptirim"] = sec_cb
        self.other_sub_options["secenek_yaptirim"] = {
            "daily_group": sec_group,
            "daily_custom": sec_custom,
            "apply_toggle": sec_apply_toggle,
            "apply_group": sec_apply_group,
            "apply_options": {
                "ceza_miktari": sec_apply_ceza,
                "suclunun_kisiligi": sec_apply_kisilik,
                "hapis_tercih": sec_apply_hapis,
            },
        }

        ertele_cb = QCheckBox("Erteleme (TCK m.51)")
        ertele_cb.stateChanged.connect(self._emit_form_changed)
        layout.addWidget(ertele_cb)

        ertele_sub = QWidget()
        ertele_sub_l = QVBoxLayout(ertele_sub)
        ertele_sub_l.setContentsMargins(30, 0, 0, 0)

        ertele_choice_group = QButtonGroup(self)
        ertele_choice_group.setExclusive(True)
        ertele_yap = QRadioButton("Hapsi Ertele")
        ertele_yapma = QRadioButton("Erteleme Yapma")
        ertele_choice_group.addButton(ertele_yap)
        ertele_choice_group.addButton(ertele_yapma)
        ertele_yap.toggled.connect(self._emit_form_changed)
        ertele_yapma.toggled.connect(self._emit_form_changed)
        ertele_sub_l.addWidget(ertele_yap)
        ertele_sub_l.addWidget(ertele_yapma)

        ertele_reason_widget = QWidget()
        ertele_reason_l = QVBoxLayout(ertele_reason_widget)
        ertele_reason_l.setContentsMargins(24, 0, 0, 0)
        ertele_r1 = QCheckBox("Ceza miktarı")
        ertele_r2 = QCheckBox("3 aydan fazla hapis")
        ertele_r3 = QCheckBox("Pişmanlık/Tekrar suç işleyeceği")
        for cb in [ertele_r1, ertele_r2, ertele_r3]:
            cb.stateChanged.connect(self._emit_form_changed)
            ertele_reason_l.addWidget(cb)
        ertele_reason_widget.setVisible(False)
        ertele_sub_l.addWidget(ertele_reason_widget)
        ertele_yapma.toggled.connect(lambda checked, w=ertele_reason_widget: w.setVisible(checked))

        layout.addWidget(ertele_sub)
        ertele_cb.stateChanged.connect(
            lambda state, w=ertele_sub, rb=ertele_yap: self._on_erteleme_main_changed(state, w, rb)
        )
        ertele_sub.setVisible(False)
        self.other_checkboxes["erteleme"] = ertele_cb
        self.other_sub_options["erteleme"] = {
            "choice_group": ertele_choice_group,
            "choices": {"yap": ertele_yap, "yapma": ertele_yapma},
            "reasons": {
                "ceza_miktari": ertele_r1,
                "uc_aydan_fazla": ertele_r2,
                "pismanlik": ertele_r3,
            },
        }

        hak_cb = QCheckBox("Hak Yoksunluğu (TCK m.53)")
        hak_cb.stateChanged.connect(self._emit_form_changed)
        layout.addWidget(hak_cb)
        hak_sub = QWidget()
        hak_sub_l = QVBoxLayout(hak_sub)
        hak_sub_l.setContentsMargins(24, 0, 0, 0)
        hak_531 = QCheckBox("TCK 53/1")
        hak_535 = QCheckBox("TCK 53/5")
        hak_536 = QCheckBox("TCK 53/6")
        for cb in [hak_531, hak_535]:
            cb.stateChanged.connect(self._emit_form_changed)
            hak_sub_l.addWidget(cb)
        hak_535_sub = QWidget()
        hak_535_sub_l = QHBoxLayout(hak_535_sub)
        hak_535_sub_l.setContentsMargins(28, 0, 0, 0)
        hak_535_group = QButtonGroup(self)
        hak_535_e = QRadioButton("TCK 53/1-e")
        hak_535_a = QRadioButton("TCK 53/1-a")
        hak_535_e.setChecked(True)
        hak_535_group.addButton(hak_535_e)
        hak_535_group.addButton(hak_535_a)
        hak_535_e.toggled.connect(self._emit_form_changed)
        hak_535_a.toggled.connect(self._emit_form_changed)
        hak_535_sub_l.addWidget(hak_535_e)
        hak_535_sub_l.addWidget(hak_535_a)
        hak_535_sub_l.addStretch()
        hak_535_sub.setVisible(False)
        hak_535.toggled.connect(hak_535_sub.setVisible)
        hak_sub_l.addWidget(hak_535_sub)
        hak_536.stateChanged.connect(self._emit_form_changed)
        hak_sub_l.addWidget(hak_536)
        hak_531.stateChanged.connect(self._on_hak_531_changed)
        hak_sub.setVisible(False)
        layout.addWidget(hak_sub)
        hak_cb.stateChanged.connect(
            lambda state, cb=hak_cb, w=hak_sub, dflt_531=hak_531, dflt_536=hak_536: self._on_hak_yoksunlugu_main_changed(
                state, cb, w, dflt_531, dflt_536
            )
        )
        self.other_checkboxes["hak_yoksunlugu"] = hak_cb
        self.other_sub_options["hak_yoksunlugu"] = {
            "options": {
                "53_1": hak_531,
                "53_5": hak_535,
                "53_6": hak_536,
            },
            "53_5_group": hak_535_group,
        }

        musadere_cb = QCheckBox("Eşya Müsaderesi (TCK m.54)")
        musadere_cb.stateChanged.connect(self._emit_form_changed)
        layout.addWidget(musadere_cb)
        musadere_sub = QWidget()
        musadere_sub_l = QVBoxLayout(musadere_sub)
        musadere_sub_l.setContentsMargins(30, 0, 0, 0)
        mus_541 = QCheckBox("54/1")
        mus_544 = QCheckBox("54/4")
        mus_iade = QCheckBox("Sahibine iade")
        mus_imha = QCheckBox("İmha")
        mus_delil = QCheckBox("Delil olarak sakla")
        mus_idare = QCheckBox("İdareye Teslim")
        musadere_options = {
            "54_1": mus_541,
            "54_4": mus_544,
            "sahibine_iade": mus_iade,
            "imha": mus_imha,
            "delil": mus_delil,
            "idare": mus_idare,
        }
        musadere_counts = {key: 1 for key in musadere_options}
        musadere_add_buttons = {}
        musadere_remove_buttons = {}
        for option_key, cb in musadere_options.items():
            row = QWidget()
            row_l = QHBoxLayout(row)
            row_l.setContentsMargins(0, 0, 0, 0)
            row_l.setSpacing(6)
            row_l.addWidget(cb)

            add_btn = QPushButton("+1")
            add_btn.setToolTip("Aynı işlemden bir tane daha ekle")
            add_btn.setFixedSize(32, 24)
            add_btn.setStyleSheet(
                "QPushButton { background:#ffffff; border:1px solid #cbd5e1; border-radius:7px; "
                "color:#1f2937; font-weight:700; font-size:11px; padding:0px; }"
                "QPushButton:hover { background:#f0f9ff; border-color:#7dd3fc; }"
                "QPushButton:pressed { background:#dbeafe; }"
            )
            add_btn.setVisible(False)

            remove_btn = QPushButton("-1")
            remove_btn.setToolTip("Eklenen son işlemi kaldır")
            remove_btn.setFixedSize(32, 24)
            remove_btn.setStyleSheet(
                "QPushButton { background:#ffffff; border:1px solid #cbd5e1; border-radius:7px; "
                "color:#1f2937; font-weight:700; font-size:11px; padding:0px; }"
                "QPushButton:hover { background:#fff1f2; border-color:#fda4af; }"
                "QPushButton:pressed { background:#ffe4e6; }"
            )
            remove_btn.setVisible(False)

            add_btn.clicked.connect(
                lambda _checked=False, counts=musadere_counts, key=option_key, button=remove_btn: self._increment_ihbar_option(
                    counts, key, button
                )
            )
            remove_btn.clicked.connect(
                lambda _checked=False, counts=musadere_counts, key=option_key, button=remove_btn: self._decrement_ihbar_option(
                    counts, key, button
                )
            )
            cb.stateChanged.connect(
                lambda state, add=add_btn, remove=remove_btn, counts=musadere_counts, key=option_key: self._on_ihbar_option_changed(
                    state, add, remove, counts, key
                )
            )
            row_l.addWidget(add_btn)
            row_l.addWidget(remove_btn)
            row_l.addStretch()
            musadere_sub_l.addWidget(row)
            musadere_add_buttons[option_key] = add_btn
            musadere_remove_buttons[option_key] = remove_btn
        musadere_sub.setVisible(False)
        layout.addWidget(musadere_sub)
        musadere_cb.stateChanged.connect(lambda state, w=musadere_sub: w.setVisible(state == 2))
        self.other_checkboxes["esya_musaderesi"] = musadere_cb
        self.other_sub_options["esya_musaderesi"] = {
            "options": musadere_options,
            "counts": musadere_counts,
            "add_buttons": musadere_add_buttons,
            "remove_buttons": musadere_remove_buttons,
        }

        mahsup_cb = QCheckBox("Cezada Mahsup")
        mahsup_cb.stateChanged.connect(self._emit_form_changed)
        layout.addWidget(mahsup_cb)
        self.other_checkboxes["cezada_mahsup"] = mahsup_cb

        tek_cb = QCheckBox("Tekerrür (TCK m.58)")
        tek_cb.stateChanged.connect(self._emit_form_changed)
        layout.addWidget(tek_cb)
        tek_sub = QWidget()
        tek_sub_l = QHBoxLayout(tek_sub)
        tek_sub_l.setContentsMargins(30, 0, 0, 0)
        tek_group = QButtonGroup(self)
        tek_1 = QRadioButton("1. kez")
        tek_2 = QRadioButton("2. kez")
        tek_1.setChecked(True)
        tek_group.addButton(tek_1)
        tek_group.addButton(tek_2)
        tek_1.toggled.connect(self._emit_form_changed)
        tek_2.toggled.connect(self._emit_form_changed)
        tek_sub_l.addWidget(tek_1)
        tek_sub_l.addWidget(tek_2)
        tek_sub_l.addStretch()
        layout.addWidget(tek_sub)
        tek_cb.stateChanged.connect(lambda state, w=tek_sub: self._on_tekerrur_changed(state, w))
        tek_sub.setVisible(False)
        self.other_checkboxes["tekerrur"] = tek_cb
        self.other_sub_options["tekerrur"] = tek_group

        hagb_cb = QCheckBox("HAGB (CMK m.231)")
        hagb_cb.stateChanged.connect(self._emit_form_changed)
        layout.addWidget(hagb_cb)
        hagb_sub = QWidget()
        hagb_sub_l = QVBoxLayout(hagb_sub)
        hagb_sub_l.setContentsMargins(30, 0, 0, 0)
        hagb_mode_group = QButtonGroup(self)
        hagb_yap = QRadioButton("HAGB Yap")
        hagb_yapma = QRadioButton("HAGB Yapma")
        hagb_yap.setChecked(True)
        hagb_mode_group.addButton(hagb_yap)
        hagb_mode_group.addButton(hagb_yapma)
        hagb_yap.toggled.connect(self._emit_form_changed)
        hagb_yapma.toggled.connect(self._emit_form_changed)
        hagb_sub_l.addWidget(hagb_yap)
        hagb_direction_widget = QGroupBox("Yönlendirme Tedbirleri (R.G 18.08.2026)")
        hagb_direction_widget.setStyleSheet(
            "QGroupBox { border:1px solid #d8e0ea; border-radius:7px; margin-top:8px; padding:8px 8px 6px 8px; background:#f8fafc; }"
            "QGroupBox::title { subcontrol-origin: margin; left:10px; padding:0 4px; color:#475569; font-weight:600; font-size:11px; }"
        )
        hagb_direction_l = QVBoxLayout(hagb_direction_widget)
        hagb_direction_l.setContentsMargins(8, 8, 8, 4)
        hagb_direction_l.setSpacing(4)
        hagb_direction_group = QButtonGroup(self)
        hagb_direction_none = QRadioButton("Tedbir seçilmedi (18.08.2026 öncesi için)")
        hagb_direction_none.setChecked(True)
        hagb_direction_options = {
            "sosyal_toplumsal": QRadioButton("Sosyal ve toplumsal hizmetler tedbiri"),
            "dijital_risk": QRadioButton("Dijital risklerden korunma tedbiri"),
            "kitap_kutuphane": QRadioButton("Kitap ve kütüphane tedbiri"),
            "cevre": QRadioButton("Çevreye saygı ve çevre temizliği tedbiri"),
            "bagimlilik": QRadioButton("Tütün, nikotin, alkol, kumar, uyuşturucu ve uyarıcı madde ile davranışsal bağımlılık tedbiri"),
        }
        hagb_direction_group.addButton(hagb_direction_none)
        hagb_direction_l.addWidget(hagb_direction_none)
        hagb_direction_none.toggled.connect(self._emit_form_changed)
        for rb in hagb_direction_options.values():
            hagb_direction_group.addButton(rb)
            rb.toggled.connect(self._emit_form_changed)
            hagb_direction_l.addWidget(rb)
        hagb_direction_widget.setVisible(False)
        hagb_sub_l.addWidget(hagb_direction_widget)
        hagb_sub_l.addWidget(hagb_yapma)
        hagb_reason_widget = QWidget()
        hagb_reason_l = QVBoxLayout(hagb_reason_widget)
        hagb_reason_l.setContentsMargins(24, 0, 0, 0)
        hagb_r0 = QCheckBox("Ceza miktarı")
        hagb_r1 = QCheckBox("Denetim süresi içinde")
        hagb_r2 = QCheckBox("Daha önce kasıtlı suç")
        hagb_r3 = QCheckBox("Sanığın Kişiliği")
        hagb_r4 = QCheckBox("Zararın Giderilmemesi")
        for cb in [hagb_r0, hagb_r1, hagb_r2, hagb_r3, hagb_r4]:
            cb.stateChanged.connect(self._emit_form_changed)
            hagb_reason_l.addWidget(cb)
        hagb_reason_widget.setVisible(False)
        hagb_sub_l.addWidget(hagb_reason_widget)
        hagb_yapma.toggled.connect(lambda checked, w=hagb_reason_widget: w.setVisible(checked))
        def _update_hagb_direction_visibility():
            yas_cb = self.common_checkboxes.get("yas_kucuklugu") if isinstance(self.common_checkboxes, dict) else None
            hagb_direction_widget.setVisible(bool(hagb_cb.isChecked() and hagb_yap.isChecked() and yas_cb is not None and yas_cb.isChecked()))
        hagb_yap.toggled.connect(lambda _checked: _update_hagb_direction_visibility())
        hagb_yapma.toggled.connect(lambda _checked: _update_hagb_direction_visibility())
        hagb_cb.stateChanged.connect(lambda _state: _update_hagb_direction_visibility())
        yas_cb_for_direction = self.common_checkboxes.get("yas_kucuklugu") if isinstance(self.common_checkboxes, dict) else None
        if yas_cb_for_direction is not None:
            yas_cb_for_direction.stateChanged.connect(lambda _state: _update_hagb_direction_visibility())
        layout.addWidget(hagb_sub)
        hagb_cb.stateChanged.connect(lambda state, w=hagb_sub: w.setVisible(state == 2))
        hagb_sub.setVisible(False)
        self.other_checkboxes["hagb"] = hagb_cb
        self.other_sub_options["hagb"] = {
            "mode_group": hagb_mode_group,
            "direction_group": hagb_direction_group,
            "direction_none": hagb_direction_none,
            "direction_options": hagb_direction_options,
            "reasons": {
                "ceza_miktari": hagb_r0,
                "denetim_suresi_icinde": hagb_r1,
                "daha_once_kasitli_suc": hagb_r2,
                "sanigin_kisiligi": hagb_r3,
                "zararin_giderilmemesi": hagb_r4,
            },
        }

        ihbar_cb = QCheckBox("İhbar Bildirimi")
        ihbar_cb.stateChanged.connect(self._emit_form_changed)
        layout.addWidget(ihbar_cb)

        ihbar_sub = QWidget()
        ihbar_sub_l = QVBoxLayout(ihbar_sub)
        ihbar_sub_l.setContentsMargins(24, 0, 0, 0)
        ihbar_hagb = QCheckBox("HAGB Bildirimi")
        ihbar_sartli = QCheckBox("Şartlı Tahliye Bildirimi")
        ihbar_erteleme = QCheckBox("Erteleme Bildirimi")
        ihbar_options = {
            "hagb": ihbar_hagb,
            "sartli": ihbar_sartli,
            "erteleme": ihbar_erteleme,
        }
        ihbar_counts = {key: 1 for key in ihbar_options}
        ihbar_add_buttons = {}
        ihbar_remove_buttons = {}
        for option_key, cb in ihbar_options.items():
            row = QWidget()
            row_l = QHBoxLayout(row)
            row_l.setContentsMargins(0, 0, 0, 0)
            row_l.setSpacing(6)
            row_l.addWidget(cb)

            add_btn = QPushButton("+1")
            add_btn.setToolTip("Aynı bildirimden bir tane daha ekle")
            add_btn.setFixedSize(32, 24)
            add_btn.setStyleSheet(
                "QPushButton { background:#ffffff; border:1px solid #cbd5e1; border-radius:7px; "
                "color:#1f2937; font-weight:700; font-size:11px; padding:0px; }"
                "QPushButton:hover { background:#f0f9ff; border-color:#7dd3fc; }"
                "QPushButton:pressed { background:#dbeafe; }"
            )
            add_btn.setVisible(False)

            remove_btn = QPushButton("-1")
            remove_btn.setToolTip("Eklenen son bildirimi kaldır")
            remove_btn.setFixedSize(32, 24)
            remove_btn.setStyleSheet(
                "QPushButton { background:#ffffff; border:1px solid #cbd5e1; border-radius:7px; "
                "color:#1f2937; font-weight:700; font-size:11px; padding:0px; }"
                "QPushButton:hover { background:#fff1f2; border-color:#fda4af; }"
                "QPushButton:pressed { background:#ffe4e6; }"
            )
            remove_btn.setVisible(False)

            add_btn.clicked.connect(
                lambda _checked=False, counts=ihbar_counts, key=option_key, button=remove_btn: self._increment_ihbar_option(
                    counts, key, button
                )
            )
            remove_btn.clicked.connect(
                lambda _checked=False, counts=ihbar_counts, key=option_key, button=remove_btn: self._decrement_ihbar_option(
                    counts, key, button
                )
            )
            cb.stateChanged.connect(
                lambda state, add=add_btn, remove=remove_btn, counts=ihbar_counts, key=option_key: self._on_ihbar_option_changed(
                    state, add, remove, counts, key
                )
            )
            row_l.addWidget(add_btn)
            row_l.addWidget(remove_btn)
            row_l.addStretch()
            ihbar_sub_l.addWidget(row)
            ihbar_add_buttons[option_key] = add_btn
            ihbar_remove_buttons[option_key] = remove_btn
        ihbar_sub.setVisible(False)
        layout.addWidget(ihbar_sub)
        ihbar_cb.stateChanged.connect(lambda state, w=ihbar_sub: self._on_ihbar_bildirimi_changed(state, w))

        self.other_checkboxes["ihbar_bildirimi"] = ihbar_cb
        self.other_sub_options["ihbar_bildirimi"] = {
            "options": ihbar_options,
            "counts": ihbar_counts,
            "add_buttons": ihbar_add_buttons,
            "remove_buttons": ihbar_remove_buttons,
        }

        para_iadesi_cb = QCheckBox("Para İadesi")
        para_iadesi_cb.stateChanged.connect(self._emit_form_changed)
        para_iadesi_cb.setVisible(False)
        layout.addWidget(para_iadesi_cb)
        self.other_checkboxes["para_iadesi"] = para_iadesi_cb

        kolluk_cb = QCheckBox("Kolluğa Bildirim")
        kolluk_cb.stateChanged.connect(self._emit_form_changed)
        layout.addWidget(kolluk_cb)
        self.other_checkboxes["kolluga_bildirim"] = kolluk_cb

        # UI sırası: Kazanılmış hak, Seçenek Yaptırımlar, Hak Yoksunluğu, HAGB, Erteleme, Tekerrür
        try:
            ordered_widgets = [
                kazanilmis_cb, kazanilmis_sub,
                sec_cb, sec_sub,
                hak_cb, hak_sub,
                hagb_cb, hagb_sub,
                ertele_cb, ertele_sub,
                tek_cb, tek_sub,
            ]
            for w in ordered_widgets:
                layout.removeWidget(w)
            insert_idx = 0
            for w in ordered_widgets:
                layout.insertWidget(insert_idx, w)
                insert_idx += 1
        except Exception:
            pass

        self._setup_para_iadesi_visibility()
        parent_layout.addWidget(group)

    def _setup_para_iadesi_visibility(self):
        """Para iadesini yalnız Dolandırıcılıkta etkin pişmanlık seçilince göster."""
        para_cb = self.other_checkboxes.get("para_iadesi")
        etkin_cb = self.common_checkboxes.get("etkin_pismanlik_168") if isinstance(self.common_checkboxes, dict) else None
        if para_cb is None:
            return

        def _sync():
            visible = (
                str(getattr(self, "crime_name", "") or "") == "Dolandırıcılık"
                and etkin_cb is not None
                and etkin_cb.isChecked()
            )
            para_cb.setVisible(visible)
            if not visible and para_cb.isChecked():
                para_cb.setChecked(False)

        if etkin_cb is not None:
            etkin_cb.stateChanged.connect(lambda _state: _sync())
        _sync()

    def create_litigation_costs_section(self, parent_layout):
        """Yargılama Giderleri bölümü (Diğer Hükümlerden bağımsız)."""
        group = QGroupBox("Yargılama Giderleri")
        layout = QVBoxLayout(group)
        layout.setSpacing(10)

        vekalet_cb = QCheckBox("Vekalet Ücreti")
        vekalet_cb.stateChanged.connect(self._emit_form_changed)
        layout.addWidget(vekalet_cb)
        vekalet_sub = QWidget()
        vekalet_sub_l = QHBoxLayout(vekalet_sub)
        vekalet_sub_l.setContentsMargins(24, 0, 0, 0)
        vekalet_group = QButtonGroup(self)
        vekalet_tek = QRadioButton("Tek Sanıklı")
        vekalet_cok = QRadioButton("Çok Sanıklı")
        vekalet_tek.setChecked(True)
        vekalet_group.addButton(vekalet_tek)
        vekalet_group.addButton(vekalet_cok)
        vekalet_tek.toggled.connect(self._emit_form_changed)
        vekalet_cok.toggled.connect(self._emit_form_changed)
        vekalet_sub_l.addWidget(vekalet_tek)
        vekalet_sub_l.addWidget(vekalet_cok)
        vekalet_sub_l.addStretch()
        layout.addWidget(vekalet_sub)
        vekalet_cb.stateChanged.connect(lambda state, w=vekalet_sub: w.setVisible(state == 2))
        vekalet_sub.setVisible(False)
        self.litigation_checkboxes["vekalet_ucreti"] = vekalet_cb
        self.litigation_sub_options["vekalet_ucreti"] = vekalet_group

        yargi_cb = QCheckBox("Yargılama Gideri")
        yargi_cb.stateChanged.connect(self._emit_form_changed)
        layout.addWidget(yargi_cb)
        yargi_sub = QWidget()
        yargi_sub_l = QHBoxLayout(yargi_sub)
        yargi_sub_l.setContentsMargins(24, 0, 0, 0)
        yargi_group = QButtonGroup(self)
        yargi_tek = QRadioButton("Tek Sanık")
        yargi_cok = QRadioButton("Çok Sanıklı")
        yargi_lehe_bozma = QRadioButton("Lehe Bozma Sonrası")
        yargi_tek.setChecked(True)
        yargi_group.addButton(yargi_tek)
        yargi_group.addButton(yargi_cok)
        yargi_group.addButton(yargi_lehe_bozma)
        yargi_tek.toggled.connect(self._emit_form_changed)
        yargi_cok.toggled.connect(self._emit_form_changed)
        yargi_lehe_bozma.toggled.connect(self._emit_form_changed)
        yargi_sub_l.addWidget(yargi_tek)
        yargi_sub_l.addWidget(yargi_cok)
        yargi_sub_l.addWidget(yargi_lehe_bozma)
        yargi_sub_l.addStretch()
        layout.addWidget(yargi_sub)
        yargi_cb.stateChanged.connect(lambda state, w=yargi_sub: w.setVisible(state == 2))
        yargi_sub.setVisible(False)
        self.litigation_checkboxes["yargilama_gideri"] = yargi_cb
        self.litigation_sub_options["yargilama_gideri"] = yargi_group

        parent_layout.addWidget(group)

    def create_protective_measures_section(self, parent_layout):
        """Koruma Tedbirleri bölümü."""
        group = QGroupBox("Koruma Tedbirleri")
        layout = QVBoxLayout(group)
        layout.setSpacing(10)

        tutukluluk_cb = QCheckBox("Tutukluluk")
        tutukluluk_cb.stateChanged.connect(self._emit_form_changed)
        layout.addWidget(tutukluluk_cb)

        tutukluluk_sub = QWidget()
        tutukluluk_sub_l = QVBoxLayout(tutukluluk_sub)
        tutukluluk_sub_l.setContentsMargins(24, 0, 0, 0)
        tutukluluk_sub_l.setSpacing(6)
        tutukluluk_group = QButtonGroup(self)
        for idx, label in enumerate([
            "Tutukluluk Devam Kararı",
            "Hükmen Tutukluluk Kararı",
            "Tahliye",
            "Tahliye ve Yurtdışı Adli Kontrol",
        ]):
            rb = QRadioButton(label)
            if idx == 0:
                rb.setChecked(True)
            rb.toggled.connect(self._emit_form_changed)
            tutukluluk_group.addButton(rb)
            tutukluluk_sub_l.addWidget(rb)
        layout.addWidget(tutukluluk_sub)
        tutukluluk_cb.stateChanged.connect(lambda state, w=tutukluluk_sub: w.setVisible(state == 2))
        tutukluluk_sub.setVisible(False)
        self.protective_checkboxes["tutukluluk"] = tutukluluk_cb
        self.protective_sub_options["tutukluluk"] = tutukluluk_group

        adli_kontrol_cb = QCheckBox("Adli Kontrol")
        adli_kontrol_cb.stateChanged.connect(self._emit_form_changed)
        layout.addWidget(adli_kontrol_cb)

        adli_kontrol_sub = QWidget()
        adli_kontrol_sub_l = QVBoxLayout(adli_kontrol_sub)
        adli_kontrol_sub_l.setContentsMargins(24, 0, 0, 0)
        adli_kontrol_sub_l.setSpacing(6)

        adli_mode_row = QWidget()
        adli_mode_layout = QHBoxLayout(adli_mode_row)
        adli_mode_layout.setContentsMargins(0, 0, 0, 0)
        adli_mode_layout.setSpacing(24)
        adli_mode_group = QButtonGroup(self)
        adli_devam_rb = QRadioButton("Adli Tedbir Devamına")
        adli_konulma_rb = QRadioButton("Adli Tedbir Konulmasına")
        adli_devam_rb.toggled.connect(self._emit_form_changed)
        adli_konulma_rb.toggled.connect(self._emit_form_changed)
        adli_mode_group.addButton(adli_devam_rb)
        adli_mode_group.addButton(adli_konulma_rb)
        adli_mode_layout.addWidget(adli_devam_rb)
        adli_mode_layout.addWidget(adli_konulma_rb)
        adli_mode_layout.addStretch()
        adli_kontrol_sub_l.addWidget(adli_mode_row)

        adli_options_container = QWidget()
        adli_options_layout = QVBoxLayout(adli_options_container)
        adli_options_layout.setContentsMargins(0, 0, 0, 0)
        adli_options_layout.setSpacing(8)

        adli_kontrol_options = {}
        adli_kontrol_labels = [
            ("yurt_disina_cikamamak", "Yurt dışına çıkamamak"),
            ("belirli_yerlere_basvurmak", "Belirli yerlere başvurmak"),
            ("cagrilara_ve_kontrol_tedbirlerine_uymak", "Çağrılara ve kontrol tedbirlerine uymak"),
            ("tasit_kullanamamak", "Taşıt kullanamamak / sürücü belgesini teslim etmek"),
            ("tedavi_veya_muayene", "Tedavi veya muayene tedbiri"),
            ("guvence_miktari_yatirmak", "Güvence miktarı yatırmak"),
            ("silah_bulunduramamak", "Silah bulunduramamak / taşıyamamak"),
            ("magdur_haklari_icin_guvence", "Mağdur hakları için güvence"),
            ("aile_yukumlulukleri_nafaka_guvencesi", "Aile yükümlülükleri / nafaka güvencesi"),
            ("konutunu_terk_etmemek", "Konutunu terk etmemek"),
            ("yerlesim_bolgesini_terk_etmemek", "Belirli yerleşim bölgesini terk etmemek"),
            ("belirlenen_yerlere_gitmemek", "Belirlenen yer veya bölgelere gitmemek"),
        ]
        for key, label in adli_kontrol_labels:
            cb = QCheckBox(label)
            cb.stateChanged.connect(self._emit_form_changed)
            adli_options_layout.addWidget(cb)
            adli_kontrol_options[key] = cb
        adli_kontrol_sub_l.addWidget(adli_options_container)

        def _update_adli_kontrol_visibility():
            checked_btn = adli_mode_group.checkedButton()
            has_selection = checked_btn is not None
            adli_options_container.setVisible(has_selection)
            if not has_selection:
                adli_options_layout.setContentsMargins(0, 0, 0, 0)
                return
            # Alt seçenekleri seçili radio'nun hizasından başlat.
            left_indent = max(0, checked_btn.geometry().x())
            adli_options_layout.setContentsMargins(left_indent, 0, 0, 0)

        adli_devam_rb.toggled.connect(lambda _checked: _update_adli_kontrol_visibility())
        adli_konulma_rb.toggled.connect(lambda _checked: _update_adli_kontrol_visibility())
        adli_mode_group.setExclusive(False)
        adli_devam_rb.setChecked(False)
        adli_konulma_rb.setChecked(False)
        adli_mode_group.setExclusive(True)
        _update_adli_kontrol_visibility()
        layout.addWidget(adli_kontrol_sub)
        adli_kontrol_cb.stateChanged.connect(lambda state, w=adli_kontrol_sub: w.setVisible(state == 2))
        adli_kontrol_sub.setVisible(False)
        self.protective_checkboxes["adli_kontrol"] = adli_kontrol_cb
        self.protective_sub_options["adli_kontrol"] = {
            "mode_group": adli_mode_group,
            "options": adli_kontrol_options,
            "options_container": adli_options_container,
        }

        parent_layout.addWidget(group)

    def create_kanun_yollari_section(self, parent_layout):
        """Kanun Yolları bölümü."""
        group = QGroupBox("Kanun Yolları")
        layout = QVBoxLayout(group)
        layout.setSpacing(10)

        kanun_cb = QCheckBox("Kanun Yolları")
        kanun_cb.stateChanged.connect(self._emit_form_changed)
        layout.addWidget(kanun_cb)

        content = QWidget()
        content_l = QVBoxLayout(content)
        content_l.setContentsMargins(24, 0, 0, 0)
        content_l.setAlignment(Qt.AlignLeft)

        court_group = QButtonGroup(self)
        court_grid = QGridLayout()
        court_grid.setContentsMargins(0, 0, 0, 0)
        court_grid.setHorizontalSpacing(8)
        court_grid.setVerticalSpacing(4)
        asliye_rb = QRadioButton("Asliye Ceza Mahkemesi")
        agir_rb = QRadioButton("Ağır Ceza Mahkemesi")
        asliye_rb.setChecked(True)
        court_group.addButton(asliye_rb)
        court_group.addButton(agir_rb)
        asliye_rb.toggled.connect(self._emit_form_changed)
        agir_rb.toggled.connect(self._emit_form_changed)
        court_grid.addWidget(asliye_rb, 0, 0, 1, 1, Qt.AlignLeft)
        court_grid.addWidget(agir_rb, 0, 1, 1, 1, Qt.AlignLeft)

        asliye_widget = QWidget()
        asliye_layout = QVBoxLayout(asliye_widget)
        asliye_layout.setContentsMargins(12, 0, 0, 0)
        asliye_group = QButtonGroup(self)
        asliye_opts = ["İstinaf", "Temyiz", "İtiraz", "İtiraz ve İstinaf", "BYU", "Kesin", "Kesin ve İstinaf", "Kesin ve İtiraz"]
        for idx, name in enumerate(asliye_opts):
            rb = QRadioButton(name)
            if idx == 0:
                rb.setChecked(True)
            rb.toggled.connect(self._emit_form_changed)
            asliye_group.addButton(rb)
            asliye_layout.addWidget(rb)

        agir_widget = QWidget()
        agir_layout = QVBoxLayout(agir_widget)
        agir_layout.setContentsMargins(12, 0, 0, 0)
        agir_group = QButtonGroup(self)
        agir_opts = ["İstinaf", "Temyiz", "Re'sen", "Re'sen ve İstinaf", "Kesin", "Kesin ve İstinaf"]
        for idx, name in enumerate(agir_opts):
            rb = QRadioButton(name)
            if idx == 0:
                rb.setChecked(True)
            rb.toggled.connect(self._emit_form_changed)
            agir_group.addButton(rb)
            agir_layout.addWidget(rb)
        agir_widget.setVisible(False)

        court_grid.addWidget(asliye_widget, 1, 0, 1, 1, Qt.AlignTop)
        court_grid.addWidget(agir_widget, 1, 1, 1, 1, Qt.AlignTop)
        court_grid.setColumnStretch(0, 0)
        court_grid.setColumnStretch(1, 0)
        content_l.addLayout(court_grid)

        asliye_rb.toggled.connect(lambda checked, w=asliye_widget: w.setVisible(checked))
        agir_rb.toggled.connect(lambda checked, w=agir_widget: w.setVisible(checked))

        layout.addWidget(content)
        kanun_cb.stateChanged.connect(lambda state, w=content: w.setVisible(state == 2))
        content.setVisible(False)

        self.kanun_yollari_controls = {
            "checkbox": kanun_cb,
            "court_group": court_group,
            "asliye_group": asliye_group,
            "agir_group": agir_group,
        }
        parent_layout.addWidget(group)
        
    def create_common_provision_item(self, parent_layout, key, provision_data):
        """Ortak hüküm öğesi oluştur"""
        cb = QCheckBox(provision_data["label"])
        cb.stateChanged.connect(self.on_penalty_adjustment_changed)
        
        ratio_edit = QLineEdit(self.get_ratio_default(f"common:{key}", provision_data["varsayilan_oran"]))
        ratio_edit.setMaximumWidth(60)
        ratio_edit.textChanged.connect(self.on_penalty_adjustment_changed)
        
        h_layout = QHBoxLayout()
        h_layout.addWidget(cb)
        h_layout.addStretch()
        h_layout.addWidget(QLabel("Oran:"))
        h_layout.addWidget(ratio_edit)
        h_layout.addWidget(QLabel(f"({provision_data['tip'].title()})"))
        
        parent_layout.addLayout(h_layout)
        
        self.common_checkboxes[key] = cb
        self.common_ratios[key] = ratio_edit
        
    def create_zincirleme_suc_item(self, parent_layout):
        """Zincirleme suç öğesi"""
        zs_data = ORTAK_HUKUMLER["zincirleme_suc"]
        
        cb = QCheckBox(zs_data["label"])
        cb.stateChanged.connect(self.on_penalty_adjustment_changed)
        
        ratio_edit = QLineEdit(self.get_ratio_default("common:zincirleme_suc", zs_data["varsayilan_oran"]))
        ratio_edit.setMaximumWidth(60)
        ratio_edit.textChanged.connect(self.on_penalty_adjustment_changed)
        
        h_layout = QHBoxLayout()
        h_layout.addWidget(cb)
        h_layout.addStretch()
        h_layout.addWidget(QLabel("Oran:"))
        h_layout.addWidget(ratio_edit)
        h_layout.addWidget(QLabel("(Artırım)"))
        
        parent_layout.addLayout(h_layout)
        
        # Alt seçenekler
        sub_widget = QWidget()
        sub_layout = QHBoxLayout(sub_widget)
        sub_layout.setContentsMargins(30, 0, 0, 0)
        
        # DÜZELTME: Mouse wheel devre dışı ComboBox kullan
        zs_combo = NoWheelComboBox()
        zs_combo.addItems(zs_data["alt_secenekler"])
        zs_combo.currentTextChanged.connect(self._emit_form_changed)
        sub_layout.addWidget(QLabel("Madde:"))
        sub_layout.addWidget(zs_combo)
        sub_layout.addStretch()
        
        parent_layout.addWidget(sub_widget)
        
        # Checkbox değiştiğinde alt seçenekleri göster/gizle
        cb.stateChanged.connect(lambda state, w=sub_widget: w.setVisible(state == 2))
        sub_widget.setVisible(False)
        
        self.common_checkboxes["zincirleme_suc"] = cb
        self.common_ratios["zincirleme_suc"] = ratio_edit
        self.common_sub_options["zincirleme_suc"] = zs_combo
        
    def create_haksiz_tahrik_item(self, parent_layout):
        """Haksız tahrik öğesi"""
        ht_data = ORTAK_HUKUMLER["haksiz_tahrik"]
        
        cb = QCheckBox(ht_data["label"])
        cb.stateChanged.connect(self.on_penalty_adjustment_changed)
        
        ratio_edit = QLineEdit(self.get_ratio_default("common:haksiz_tahrik", ht_data["varsayilan_oran"]))
        ratio_edit.setMaximumWidth(60)
        ratio_edit.textChanged.connect(self.on_penalty_adjustment_changed)
        
        h_layout = QHBoxLayout()
        h_layout.addWidget(cb)
        h_layout.addStretch()
        h_layout.addWidget(QLabel("Oran:"))
        h_layout.addWidget(ratio_edit)
        h_layout.addWidget(QLabel("(İndirim)"))
        
        parent_layout.addLayout(h_layout)
        
        # Alt seçenek
        sub_widget = QWidget()
        sub_layout = QHBoxLayout(sub_widget)
        sub_layout.setContentsMargins(30, 0, 0, 0)
        
        ht_cb = QCheckBox(ht_data["alt_secenek"])
        ht_cb.stateChanged.connect(self._emit_form_changed)
        sub_layout.addWidget(ht_cb)
        sub_layout.addStretch()
        
        parent_layout.addWidget(sub_widget)
        
        # Ana checkbox değiştiğinde alt seçeneği göster/gizle
        cb.stateChanged.connect(lambda state, w=sub_widget: w.setVisible(state == 2))
        sub_widget.setVisible(False)
        
        self.common_checkboxes["haksiz_tahrik"] = cb
        self.common_ratios["haksiz_tahrik"] = ratio_edit
        self.common_sub_options["haksiz_tahrik"] = ht_cb
        
    def create_yas_kucuklugu_item(self, parent_layout):
        """Yaş küçüklüğü öğesi"""
        yk_data = ORTAK_HUKUMLER["yas_kucuklugu"]
        self.yas_kucuklugu_date_group = None
        self.yas_kucuklugu_old_rb = None
        self.yas_kucuklugu_new_rb = None
        
        cb = QCheckBox(yk_data["label"])
        cb.stateChanged.connect(self.on_penalty_adjustment_changed)
        cb.stateChanged.connect(self.on_yas_kucuklugu_changed)  # DÜZELTME: Yeni handler
        
        h_layout = QHBoxLayout()
        h_layout.addWidget(cb)
        h_layout.addStretch()
        ratio_edit = QLineEdit(self.get_ratio_default("common:yas_kucuklugu:31/3", "1/3"))
        ratio_edit.setMaximumWidth(60)
        ratio_edit.textChanged.connect(self.on_penalty_adjustment_changed)
        h_layout.addWidget(QLabel("Oran:"))
        h_layout.addWidget(ratio_edit)
        h_layout.addWidget(QLabel("(İndirim)"))
        
        parent_layout.addLayout(h_layout)
        
        # Alt seçenekler
        sub_widget = QWidget()
        sub_layout = QVBoxLayout(sub_widget)
        sub_layout.setContentsMargins(30, 0, 0, 0)
        
        yk_radio_group = QButtonGroup(self)
        for i, alt_secenek in enumerate(yk_data["alt_secenekler"]):
            yk_ratio = self.get_ratio_default(f"common:yas_kucuklugu:{alt_secenek['kod']}", alt_secenek["oran"])
            radio = QRadioButton(f"{alt_secenek['yas']} yaş ({alt_secenek['kod']})")
            radio.toggled.connect(self.on_penalty_adjustment_changed)
            radio.toggled.connect(lambda checked, r=ratio_edit, o=yk_ratio: r.setText(o) if checked else None)
            radio.toggled.connect(self.update_yas_kucuklugu_31_4_visibility)
            yk_radio_group.addButton(radio)
            sub_layout.addWidget(radio)
            
            # DÜZELTME: 15-18 yaş seçeneğini varsayılan olarak seç
            if alt_secenek['yas'] == "15-18":
                radio.setChecked(True)

        self.yas_kucuklugu_31_4_widget = QWidget()
        yk_31_4_layout = QVBoxLayout(self.yas_kucuklugu_31_4_widget)
        yk_31_4_layout.setContentsMargins(18, 0, 0, 0)
        self.yas_kucuklugu_31_4_apply_313_cb = QCheckBox("TCK 31/4 uyarınca 31/2 yerine 31/3 hükümleri uygulansın")
        self.yas_kucuklugu_31_4_no_313_cb = QCheckBox("TCK 31/4 uyarınca 31/3 hükümleri uygulanmasın")
        self.yas_kucuklugu_31_4_apply_313_cb.toggled.connect(self.on_penalty_adjustment_changed)
        self.yas_kucuklugu_31_4_no_313_cb.toggled.connect(self.on_penalty_adjustment_changed)
        self.yas_kucuklugu_31_4_apply_313_cb.toggled.connect(self.update_yas_kucuklugu_31_4_visibility)
        self.yas_kucuklugu_31_4_no_313_cb.toggled.connect(self.update_yas_kucuklugu_31_4_visibility)
        self.yas_kucuklugu_31_4_notice = QLabel("7593 s. Kanun - <b>RG. 18.08.2026</b>")
        self.yas_kucuklugu_31_4_notice.setTextFormat(Qt.RichText)
        self.yas_kucuklugu_31_4_notice.setStyleSheet("color: #92400e; font-size: 11px;")
        self.yas_kucuklugu_31_4_notice.setVisible(False)
        yk_31_4_layout.addWidget(self.yas_kucuklugu_31_4_apply_313_cb)
        yk_31_4_layout.addWidget(self.yas_kucuklugu_31_4_no_313_cb)
        yk_31_4_layout.addWidget(self.yas_kucuklugu_31_4_notice)
        self.yas_kucuklugu_31_4_widget.setVisible(False)
        sub_layout.addWidget(self.yas_kucuklugu_31_4_widget)
        
        parent_layout.addWidget(sub_widget)
        
        # Ana checkbox değiştiğinde alt seçenekleri göster/gizle
        cb.stateChanged.connect(lambda state, w=sub_widget: w.setVisible(state == 2))
        cb.stateChanged.connect(self.update_yas_kucuklugu_31_4_visibility)
        sub_widget.setVisible(False)
        
        self.common_checkboxes["yas_kucuklugu"] = cb
        self.common_sub_options["yas_kucuklugu"] = yk_radio_group
        self.common_ratios["yas_kucuklugu"] = ratio_edit
        self.update_yas_kucuklugu_31_4_visibility()

    def is_yas_kucuklugu_new_regime(self):
        rb = getattr(self, "yas_kucuklugu_new_rb", None)
        return bool(rb is None or rb.isChecked())

    def _is_yas_kucuklugu_31_4_applicable(self):
        if not self.is_yas_kucuklugu_new_regime():
            return False
        try:
            aggr = self.get_aggravated_circumstances()
            return any(str(item.get("code", "")) in {"87/2", "87/4"} for item in aggr)
        except Exception:
            return False

    def update_yas_kucuklugu_31_4_visibility(self, *_args):
        widget = getattr(self, "yas_kucuklugu_31_4_widget", None)
        if widget is None:
            return
        cb = self.common_checkboxes.get("yas_kucuklugu") if isinstance(self.common_checkboxes, dict) else None
        visible = bool(cb and cb.isChecked() and self._is_yas_kucuklugu_31_4_applicable())
        widget.setVisible(visible)
        apply_cb = getattr(self, "yas_kucuklugu_31_4_apply_313_cb", None)
        no_cb = getattr(self, "yas_kucuklugu_31_4_no_313_cb", None)
        yk_group = self.common_sub_options.get("yas_kucuklugu") if isinstance(self.common_sub_options, dict) else None
        checked_text = yk_group.checkedButton().text() if isinstance(yk_group, QButtonGroup) and yk_group.checkedButton() else ""
        apply_visible = visible and "12-15" in checked_text
        no_visible = visible and "15-18" in checked_text
        if apply_cb is not None:
            apply_cb.setVisible(apply_visible)
            if not apply_visible and apply_cb.isChecked():
                apply_cb.setChecked(False)
        if no_cb is not None:
            no_cb.setVisible(no_visible)
            if not no_visible and no_cb.isChecked():
                no_cb.setChecked(False)
        notice = getattr(self, "yas_kucuklugu_31_4_notice", None)
        if notice is not None:
            notice.setVisible(bool(visible and (
                (apply_cb is not None and apply_cb.isChecked() and not apply_cb.isHidden())
                or (no_cb is not None and no_cb.isChecked() and not no_cb.isHidden())
            )))
        
    def on_yas_kucuklugu_changed(self, state):
        """Yaş küçüklüğü seçildiğinde 15-18 yaş seçeneğini otomatik seç"""
        if state == 2:  # Checked
            # 15-18 yaş radio button'ını bul ve seç
            if "yas_kucuklugu" in self.common_sub_options:
                radio_group = self.common_sub_options["yas_kucuklugu"]
                for button in radio_group.buttons():
                    if "15-18" in button.text():
                        button.setChecked(True)
                        break
        
    def create_takdiri_indirim_item(self, parent_layout):
        """Takdiri indirim öğesi - YENİ MANTIK"""
        # DÜZELTME: Ana checkbox varsayılan olarak seçili olmasın
        main_cb = QCheckBox("Takdiri İndirim")
        main_cb.setChecked(False)  # Varsayılan olarak seçili değil
        main_cb.stateChanged.connect(self.on_penalty_adjustment_changed)
        main_cb.stateChanged.connect(self.on_takdiri_indirim_changed)  # DÜZELTME: Yeni handler
        
        main_layout = QHBoxLayout()
        main_layout.addWidget(main_cb)
        main_layout.addStretch()
        ratio_edit = QLineEdit(self.get_ratio_default("common:takdiri_indirim", "1/6"))
        ratio_edit.setMaximumWidth(60)
        ratio_edit.textChanged.connect(self.on_penalty_adjustment_changed)
        main_layout.addWidget(QLabel("Oran:"))
        main_layout.addWidget(ratio_edit)
        main_layout.addWidget(QLabel("(İndirim)"))
        
        parent_layout.addLayout(main_layout)
        
        # Alt seçenekler
        sub_widget = QWidget()
        sub_layout = QVBoxLayout(sub_widget)
        sub_layout.setContentsMargins(30, 0, 0, 0)
        
        # Radio button group
        self.takdiri_radio_group = QButtonGroup(self)
        
        # Takdiri İndirim Uygula (varsayılan seçili)
        self.takdiri_uygula_radio = QRadioButton("Takdiri İndirim Uygula")
        self.takdiri_uygula_radio.setChecked(True)  # DÜZELTME: Ana checkbox seçildiğinde bu seçili olsun
        self.takdiri_uygula_radio.toggled.connect(self.on_penalty_adjustment_changed)
        self.takdiri_radio_group.addButton(self.takdiri_uygula_radio)
        sub_layout.addWidget(self.takdiri_uygula_radio)
        
        # Takdiri İndirim Uygulanmasın
        self.takdiri_uygulanmasin_radio = QRadioButton("Takdiri İndirim Uygulanmasın")
        self.takdiri_uygulanmasin_radio.toggled.connect(self.on_penalty_adjustment_changed)
        self.takdiri_radio_group.addButton(self.takdiri_uygulanmasin_radio)
        sub_layout.addWidget(self.takdiri_uygulanmasin_radio)

        parent_layout.addWidget(sub_widget)
        
        # Ana checkbox değiştiğinde alt seçenekleri göster/gizle
        main_cb.stateChanged.connect(lambda state, w=sub_widget: w.setVisible(state == 2))
        sub_widget.setVisible(False)  # Varsayılan olarak gizli
        
        self.common_checkboxes["takdiri_indirim"] = main_cb
        self.common_sub_options["takdiri_indirim"] = self.takdiri_radio_group
        self.common_ratios["takdiri_indirim"] = ratio_edit

    def create_basit_yargilama_item(self, parent_layout):
        """Basit yargılama usulü (CMK 251/3) - Takdiri indirimden bağımsız."""
        cb = QCheckBox("Basit Yargılama Usulü (CMK 251/3)")
        cb.stateChanged.connect(self.on_penalty_adjustment_changed)
        cb.stateChanged.connect(self._on_basit_yargilama_changed)

        ratio_edit = QLineEdit(self.get_ratio_default("common:basit_yargilama_usulu", "1/4"))
        ratio_edit.setMaximumWidth(60)
        ratio_edit.textChanged.connect(self.on_penalty_adjustment_changed)

        h_layout = QHBoxLayout()
        h_layout.addWidget(cb)
        h_layout.addStretch()
        h_layout.addWidget(QLabel("Oran:"))
        h_layout.addWidget(ratio_edit)
        h_layout.addWidget(QLabel("(İndirim)"))

        parent_layout.addLayout(h_layout)
        self.common_checkboxes["basit_yargilama_usulu"] = cb
        self.common_ratios["basit_yargilama_usulu"] = ratio_edit
        
    def on_takdiri_indirim_changed(self, state):
        """Takdiri indirim seçildiğinde 'Uygula' seçeneğini otomatik seç"""
        if state == 2:  # Checked
            # "Takdiri İndirim Uygula" radio button'ını seç
            if hasattr(self, 'takdiri_uygula_radio'):
                self.takdiri_uygula_radio.setChecked(True)
            
            # Diger hukumleri temizle
            for cb in self.other_checkboxes.values():
                cb.setChecked(False)
            for key, sub in self.other_sub_options.items():
                if isinstance(sub, QButtonGroup):
                    for btn in sub.buttons():
                        btn.setAutoExclusive(False)
                        btn.setChecked(False)
                        btn.setAutoExclusive(True)
                    if key == "tekerrur":
                        for btn in sub.buttons():
                            if "1. kez" in btn.text():
                                btn.setChecked(True)
                                break
                elif isinstance(sub, dict):
                    mode_group = sub.get("mode_group")
                    if isinstance(mode_group, QButtonGroup):
                        for btn in mode_group.buttons():
                            if "HAGB Yap" in btn.text():
                                btn.setChecked(True)
                                break
                    for rcb in sub.get("reasons", {}).values():
                        rcb.setChecked(False)
        else:
            pass
        
    def create_effective_remorse(self, parent_layout):
        """Etkin pişmanlık"""
        profile = self._get_effective_remorse_168_profile()
        if not profile:
            return

        label = str(profile.get("label", "Etkin Pişmanlık (TCK m.168)"))
        cb = QCheckBox(label)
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
        parent_layout.addLayout(top_row)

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
        parent_layout.addWidget(option_widget)

        self.common_checkboxes["etkin_pismanlik_168"] = cb
        self.common_ratios["etkin_pismanlik_168"] = ratio_edit
        self.common_sub_options["etkin_pismanlik_168"] = stage_group

    def _get_effective_remorse_168_profile(self):
        crime = str(getattr(self, "crime_name", "") or "")
        if crime == "Yağma":
            return {
                "law": "168/3",
                "options": [
                    {"label": "Soruşturma", "ratio": "1/2", "law": "168/3", "stage": "sorusturma"},
                    {"label": "Kovuşturma", "ratio": "1/3", "law": "168/3", "stage": "kovusturma"},
                ],
            }
        if crime == "Karşılıksız Yararlanma":
            ratio = self.get_ratio_default("special:etkin_pismanlik_168_5", "2/3")
            return {
                "law": "168/5",
                "options": [
                    {"label": "Hüküm verilinceye kadar (ceza üçte birine kadar)", "ratio": ratio, "law": "168/5", "stage": "kovusturma"},
                ],
            }
        if crime in {
            "Hırsızlık",
            "Mala Zarar Verme",
            "Güveni Kötüye Kullanma",
            "Dolandırıcılık",
            "Banka veya Kredi Kartlarının Kötüye Kullanılması",
        }:
            profile = {
                "law": "168/1-2",
                "options": [
                    {"label": "Soruşturma", "ratio": "2/3", "law": "168/1", "stage": "sorusturma"},
                    {"label": "Kovuşturma", "ratio": "1/2", "law": "168/2", "stage": "kovusturma"},
                ],
            }
            if crime == "Banka veya Kredi Kartlarının Kötüye Kullanılması":
                profile["label"] = "Etkin Pişmanlık (TCK m.245/5)"
            return profile
        return None
        
    def on_article_changed(self):
        """Fıkra değiştiğinde çağrılır"""
        self.load_default_values()
        self.update_special_conditions()
        self.update_qualified_visibility()
        self.sync_apc_choice_visibility()
        self.sync_legal_claim_visibility()
        try:
            has_special = self.special_conditions_layout.count() > 0
            self.special_conditions_widget.setVisible(has_special)
        except Exception:
            self.special_conditions_widget.setVisible(False)
        self.update_article_change_notice()

    def _is_qualified_applicable(self, nitelik, current_article):
        """Nitelikli halin mevcut fıkrada gösterilip gösterilmeyeceğini belirle."""
        if not isinstance(nitelik, dict):
            return True
        # Geriye dönük uyumluluk:
        # Bazı tanımlarda "articles", bazılarında "target_articles" kullanılıyor.
        target_articles = nitelik.get("articles") or nitelik.get("target_articles")
        if not target_articles:
            return True  # Ortak nitelikli hal: tüm fıkralarda görünür
        return str(current_article) in [str(a) for a in target_articles]

    def update_qualified_visibility(self):
        """Fıkra değişiminde nitelikli halleri suça/fıkraya göre görünür kıl."""
        current_article = self.article_combo.currentData() if hasattr(self, "article_combo") else None
        for code, row_widget in self.qualified_row_widgets.items():
            nitelik = self.qualified_meta.get(code, {})
            visible = self._is_qualified_applicable(nitelik, current_article)
            row_widget.setVisible(visible)
            if not visible:
                cb = self.qualified_checkboxes.get(code)
                if cb and cb.isChecked():
                    cb.setChecked(False)
                sub_opts = self.qualified_sub_options.get(code)
                if isinstance(sub_opts, dict):
                    for sub_cb in sub_opts.values():
                        if sub_cb.isChecked():
                            sub_cb.setChecked(False)
        
    def update_special_conditions(self):
        """Özel durumları güncelle"""
        # Alt sınıflarda implement edilecek
        pass

    def _normalize_change_note(self, text):
        """Değişik/Ek fıkra-bent notlarını standart formata çevir.
        Örnek:
        Değişik fıkra: 02/07/2012 t. 6352 s. K. m.82
        ->
        Değişiklik Fıkrası: 02/07/2012-6352 s. Kanun 82 md.
        """
        raw = str(text or "").strip()
        if not raw:
            return raw

        # Eski kalıp: dd/mm/yyyy t. 1234 s. K. m.62
        pattern = re.compile(
            r"(\d{1,2}/\d{1,2}/\d{4})\s*t\.\s*(\d+)\s*s\.\s*K\.\s*m\.?\s*(\d+)",
            flags=re.IGNORECASE,
        )
        normalized = pattern.sub(r"\1-\2 s. Kanun \3 md.", raw)

        # Terminoloji standardı
        normalized = re.sub(r"\bEk\s+fıkra\b", "Eklenen fıkra", normalized, flags=re.IGNORECASE)
        normalized = re.sub(r"\bDeğişiklik\s+madde\b", "Değişiklik maddesi", normalized, flags=re.IGNORECASE)
        normalized = re.sub(r"\bDeğişik\s+fıkra\b", "Değişiklik Fıkrası", normalized, flags=re.IGNORECASE)
        normalized = re.sub(r"\bDeğişik\b", "Değişiklik", normalized, flags=re.IGNORECASE)
        return normalized

    def update_article_change_notice(self):
        """Seçili fıkraya ait değişiklik/ek notunu göster."""
        if not hasattr(self, "article_notice_label"):
            return
        try:
            current_article = self.article_combo.currentData()
            fikra = self.crime_data.get("fikralar", {}).get(current_article, {}) if current_article else {}
            note_text = self._normalize_change_note(str(fikra.get("degisiklik_notu", "") or fikra.get("uyari_notu", "")).strip())
            if note_text:
                self.article_notice_label.setText(f"⚠️ {note_text}")
                self.article_notice_label.setVisible(True)
            else:
                self.article_notice_label.setVisible(False)
                self.article_notice_label.setText("")
        except Exception:
            self.article_notice_label.setVisible(False)
            self.article_notice_label.setText("")
        
    def on_penalty_adjustment_changed(self):
        """Ceza ayarlama değiştiğinde çağrılır"""
        self.form_changed.emit()
        
    def _set_numeric_input(self, widget, value):
        """Sayisal QLineEdit alanina guvenli deger yazar."""
        if hasattr(widget, "setValue"):
            widget.setValue(value)
        else:
            widget.setText(str(value))

    def _get_numeric_input(self, widget):
        """Sayisal QLineEdit alanindan guvenli int deger okur."""
        if hasattr(widget, "value"):
            return widget.value()
        try:
            return int((widget.text() or "0").strip())
        except (TypeError, ValueError):
            return 0

    def get_ratio_default(self, ratio_code: str, default_ratio: str = "") -> str:
        """Suça özel oran override'ını döndür."""
        try:
            return self.ratio_registry.get_ratio(self.crime_name, ratio_code, default_ratio)
        except Exception:
            return str(default_ratio or "")

    def load_default_values(self):
        """Varsayılan değerleri yükle"""
        try:
            current_article = self.article_combo.currentData()
            if current_article and current_article in self.crime_data["fikralar"]:
                fikra_data = self.crime_data["fikralar"][current_article]
                alt_sinir = fikra_data["alt_sinir"]

                year = alt_sinir.get("yil", 0)
                month = alt_sinir.get("ay", 0)
                day = alt_sinir.get("gun", 0)
                fine_days = fikra_data.get("alt_sinir_adli_para_gun", 0)

                if self.crime_name:
                    custom = self.penalty_duration_registry.get_duration(self.crime_name, current_article)
                    year = custom.get("yil", year)
                    month = custom.get("ay", month)
                    day = custom.get("gun", day)
                    fine_days = custom.get("fine_gun", fine_days)

                self._set_numeric_input(self.year_spin, year)
                self._set_numeric_input(self.month_spin, month)
                self._set_numeric_input(self.day_spin, day)
                self._set_numeric_input(self.fine_spin, fine_days)
            self.update_article_change_notice()
        except Exception as e:
            print(f"Hata: {e}")
            
    def get_form_data(self):
        """Form verilerini al"""
        try:
            data = {
                "article": self.article_combo.currentData(),
                "penalty": {
                    "years": self._get_numeric_input(self.year_spin),
                    "months": self._get_numeric_input(self.month_spin),
                    "days": self._get_numeric_input(self.day_spin),
                    "fine": self._get_numeric_input(self.fine_spin),
                    "fine_daily_rate": self._get_selected_fine_daily_rate(),
                },
                "threat": self.threat_checkbox.isChecked(),
                "joint_perpetration": self.joint_perp_checkbox.isChecked() if hasattr(self, "joint_perp_checkbox") else False,
                "legal_claim_purpose": self.legal_claim_checkbox.isChecked() if hasattr(self, "legal_claim_checkbox") else False,
                "qualified_circumstances": self.get_qualified_circumstances(),
                "common_provisions": self.get_common_provisions(),
                "intent_provisions": self.get_intent_provisions(),
                "other_provisions": self.get_other_provisions(),
                "protective_measures": self.get_protective_measures(),
                "litigation_costs": self.get_litigation_costs(),
                "kanun_yollari": self.get_kanun_yollari()
            }
            
            return data
        except Exception as e:
            print(f"Hata: {e}")
            return {
                "article": None,
                "penalty": {"years": 0, "months": 0, "days": 0, "fine": 0, "fine_daily_rate": 100},
                "threat": False,
                "joint_perpetration": False,
                "legal_claim_purpose": False,
                "qualified_circumstances": [],
                "common_provisions": [],
                "intent_provisions": [],
                "other_provisions": [],
                "protective_measures": [],
                "litigation_costs": [],
                "kanun_yollari": {}
            }
        
    def get_intent_provisions(self):
        """Olası kast/bilinçli taksir bilgilerini al"""
        try:
            intent_provisions = []
            
            # Olası kast
            if getattr(self, 'possible_intent_cb', None) is not None and self.possible_intent_cb.isChecked():
                intent_provisions.append({
                    "type": "olasi_kast",
                    "ratio": self.possible_intent_ratio.text(),
                    "adjustment_type": "indirim"
                })
            
            # Bilinçli taksir
            if getattr(self, 'conscious_negligence_cb', None) is not None and self.conscious_negligence_cb.isChecked():
                intent_provisions.append({
                    "type": "bilinçli_taksir", 
                    "ratio": self.conscious_negligence_ratio.text(),
                    "adjustment_type": "artırım"
                })
                
            return intent_provisions
        except Exception as e:
            print(f"Hata: {e}")
            return []

    def _get_selected_fine_daily_rate(self):
        """Ceza Miktarı bölümündeki günlük tutar seçimini döndür."""
        if hasattr(self, "fine_daily_custom"):
            custom_rate = self._get_numeric_input(self.fine_daily_custom)
            if custom_rate > 0:
                return int(custom_rate)
        if not hasattr(self, "fine_daily_group"):
            return 100
        checked = self.fine_daily_group.checkedButton()
        if not checked:
            return 100
        try:
            return int(str(checked.text()).split()[0])
        except Exception:
            return 100

    def get_tesdit_or_takdiren(self, form_data):
        """Teşdit seçimine göre 'teşdiden' veya 'takdiren' ifadesini döndür."""
        try:
            threat = bool((form_data or {}).get("threat", False))
        except Exception:
            threat = False
        article_code = ""
        try:
            article_code = str((form_data or {}).get("article") or "")
        except Exception:
            article_code = ""
        if not article_code:
            try:
                if hasattr(self, "article_combo") and self.article_combo is not None:
                    article_code = str(self.article_combo.currentData() or "")
            except Exception:
                article_code = ""

        if self._is_hapis_veya_adli_para_article(article_code, form_data=form_data):
            return "teşdiden ve tercihen " if threat else "takdiren ve tercihen "
        return "teşdiden " if threat else "takdiren "

    def _is_hapis_veya_adli_para_article(self, article_code, form_data=None):
        """Seçili fıkrada yaptırım türü 'hapis veya adli para cezası' mı?"""
        code = str(article_code or "").strip()
        if not code:
            return False

        # Bu fıkralarda temel yaptırım alternatiftir: hapis veya adli para cezası.
        optional_articles = {
            "86/2",
            "89/1",
            "105/1",
            "116/2",
            "125/1",
            "125/2",
            "125/3",
            "130/1",
            "133/2",
            "144/1-a",
            "144/1-b",
            "151/1",
            "159/1",
            "163/1",
            "163/2",
            "170/3",
            "206/1",
            "15/4",
        }
        if code in optional_articles:
            return True

        # 106/1 altında alt türlere göre farklı yaptırım: sadece 3. cümle (malvarlığı/sair kötülük)
        # "hapis veya adli para cezası" kapsamındadır.
        if code == "106/1":
            ttype = str((form_data or {}).get("threat_type", "")).strip().lower()
            if ttype in {"property_threat", "malvarligi_tehdidi", "106/1-3.cümle", "106/1-3.cumle"}:
                return True

        return False
        
    def get_qualified_circumstances(self):
        """Nitelikli halleri al"""
        try:
            qualified = []
            for kod, checkbox in self.qualified_checkboxes.items():
                if checkbox.isChecked():
                    ratio = self.qualified_ratios[kod].text()
                    qualified.append({
                        "code": kod,
                        "ratio": ratio,
                        "sub_options": self.get_sub_options(kod)
                    })
            return qualified
        except Exception as e:
            print(f"Hata: {e}")
            return []
        
    def get_sub_options(self, code):
        """Alt seçenekleri al"""
        try:
            if code in self.qualified_sub_options:
                sub_opts = self.qualified_sub_options[code]
                if isinstance(sub_opts, dict):  # Checkbox dict
                    return [key for key, cb in sub_opts.items() if cb.isChecked()]
                elif hasattr(sub_opts, 'currentText'):  # ComboBox
                    return sub_opts.currentText()
            return []
        except Exception as e:
            print(f"Hata: {e}")
            return []
        
    def get_common_provisions(self):
        """Ortak hükümleri al"""
        try:
            provisions = []
            for key, checkbox in self.common_checkboxes.items():
                if checkbox.isChecked():
                    provision_data = {"key": key}
                    
                    if key in self.common_ratios:
                        provision_data["ratio"] = self.common_ratios[key].text()
                    
                    if key in self.common_sub_options:
                        sub_opt = self.common_sub_options[key]
                        if isinstance(sub_opt, QCheckBox):
                            if key == "haksiz_tahrik" and sub_opt.isChecked():
                                provision_data["sub_option"] = sub_opt.text()
                            else:
                                provision_data["sub_option"] = sub_opt.isChecked()
                        elif isinstance(sub_opt, QComboBox):
                            provision_data["sub_option"] = sub_opt.currentText()
                        elif isinstance(sub_opt, QButtonGroup):
                            checked_btn = sub_opt.checkedButton()
                            if checked_btn:
                                provision_data["sub_option"] = checked_btn.text()
                                if key == "yas_kucuklugu":
                                    provision_data["yas_date_regime"] = "new" if self.is_yas_kucuklugu_new_regime() else "old"
                                    apply_313 = getattr(self, "yas_kucuklugu_31_4_apply_313_cb", None)
                                    no_313 = getattr(self, "yas_kucuklugu_31_4_no_313_cb", None)
                                    if apply_313 is not None and not apply_313.isHidden() and apply_313.isChecked():
                                        provision_data["tck_31_4_mode"] = "apply_31_3"
                                        provision_data["ratio"] = self.get_ratio_default("common:yas_kucuklugu:TCK 31/3", "1/3")
                                    elif no_313 is not None and not no_313.isHidden() and no_313.isChecked():
                                        provision_data["tck_31_4_mode"] = "no_31_3"
                                        provision_data["ratio"] = "0"
                    
                    provisions.append(provision_data)
                    
            return provisions
        except Exception as e:
            print(f"Hata: {e}")
            return []

    def get_other_provisions(self):
        """Diğer Hükümler seçimlerini al."""
        out = []
        for key, cb in self.other_checkboxes.items():
            if not cb.isChecked():
                continue
            item = {"key": key}
            sub = self.other_sub_options.get(key)
            if key == "kazanilmis_hak" and isinstance(sub, QButtonGroup):
                checked = sub.checkedButton()
                item["mode"] = checked.text() if checked else "İstinaf"
            if key == "secenek_yaptirim":
                if isinstance(sub, QButtonGroup):
                    checked = sub.checkedButton()
                    item["gunluk_tutar"] = int(checked.text().split()[0]) if checked else None
                elif isinstance(sub, dict):
                    daily_group = sub.get("daily_group")
                    daily_custom = sub.get("daily_custom")
                    custom_rate = self._get_numeric_input(daily_custom) if daily_custom is not None else 0
                    checked_daily = daily_group.checkedButton() if isinstance(daily_group, QButtonGroup) else None
                    item["gunluk_tutar"] = (
                        int(custom_rate)
                        if custom_rate > 0
                        else (int(checked_daily.text().split()[0]) if checked_daily else None)
                    )
                    apply_toggle = sub.get("apply_toggle")
                    apply_enabled = bool(isinstance(apply_toggle, QCheckBox) and apply_toggle.isChecked())
                    item["uygulama_aktif"] = apply_enabled
                    apply_group = sub.get("apply_group")
                    checked_apply = apply_group.checkedButton() if isinstance(apply_group, QButtonGroup) else None
                    item["uygulama"] = checked_apply.text() if (apply_enabled and checked_apply) else ""
            elif key == "tekerrur" and isinstance(sub, QButtonGroup):
                checked = sub.checkedButton()
                item["secim"] = checked.text() if checked else "1. kez"
            elif key == "erteleme" and isinstance(sub, dict):
                choice_group = sub.get("choice_group")
                checked = choice_group.checkedButton() if choice_group else None
                item["mode"] = checked.text() if checked else ""
                reasons = []
                for rid, rcb in sub.get("reasons", {}).items():
                    if rcb.isChecked():
                        reasons.append(rid)
                item["reasons"] = reasons
            elif key == "esya_musaderesi" and isinstance(sub, dict):
                reasons = []
                for rid, rcb in sub.get("options", {}).items():
                    if rcb.isChecked():
                        reasons.append(rid)
                item["options"] = reasons
                item["counts"] = {
                    rid: max(1, int(sub.get("counts", {}).get(rid, 1)))
                    for rid in reasons
                }
            elif key == "hagb" and isinstance(sub, dict):
                mode_group = sub.get("mode_group")
                checked = mode_group.checkedButton() if mode_group else None
                item["mode"] = checked.text() if checked else "HAGB Yap"
                direction_group = sub.get("direction_group")
                direction_checked = direction_group.checkedButton() if direction_group else None
                direction_options = sub.get("direction_options", {})
                direction_key = ""
                if direction_checked is not None:
                    for did, rb in direction_options.items():
                        if rb is direction_checked:
                            direction_key = did
                            break
                item["direction_measure"] = direction_key
                reasons = []
                for rid, rcb in sub.get("reasons", {}).items():
                    if rcb.isChecked():
                        reasons.append(rid)
                item["reasons"] = reasons
            elif key == "ihbar_bildirimi" and isinstance(sub, dict):
                reasons = []
                for rid, rcb in sub.get("options", {}).items():
                    if rcb.isChecked():
                        reasons.append(rid)
                item["options"] = reasons
                item["counts"] = {
                    rid: max(1, int(sub.get("counts", {}).get(rid, 1)))
                    for rid in reasons
                }
            elif key == "hak_yoksunlugu" and isinstance(sub, dict):
                reasons = []
                for rid, rcb in sub.get("options", {}).items():
                    if rcb.isChecked():
                        reasons.append(rid)
                item["options"] = reasons
                ref_group = sub.get("53_5_group")
                if isinstance(ref_group, QButtonGroup):
                    checked = ref_group.checkedButton()
                    item["53_5_ref"] = checked.text().replace("TCK ", "") if checked else "53/1-e"
            out.append(item)
        return out

    def get_litigation_costs(self):
        """Yargılama Giderleri seçimlerini al."""
        out = []
        for key, cb in self.litigation_checkboxes.items():
            if not cb.isChecked():
                continue
            item = {"key": key}
            sub = self.litigation_sub_options.get(key)
            if isinstance(sub, QButtonGroup):
                checked = sub.checkedButton()
                if key == "vekalet_ucreti":
                    item["mode"] = checked.text() if checked else "Tek Sanıklı"
                elif key == "yargilama_gideri":
                    item["mode"] = checked.text() if checked else "Tek Sanık"
            out.append(item)
        return out

    def get_protective_measures(self):
        """Koruma tedbirleri seçimlerini al."""
        out = []
        for key, cb in self.protective_checkboxes.items():
            if not cb.isChecked():
                continue
            item = {"key": key}
            sub = self.protective_sub_options.get(key)
            if key == "tutukluluk" and isinstance(sub, QButtonGroup):
                checked = sub.checkedButton()
                item["option"] = checked.text() if checked else "Tutukluluk Devam Kararı"
            elif key == "adli_kontrol" and isinstance(sub, dict):
                mode_group = sub.get("mode_group")
                checked_mode = mode_group.checkedButton() if isinstance(mode_group, QButtonGroup) else None
                item["mode"] = checked_mode.text() if checked_mode else "Adli Tedbir Devamına"
                options = []
                for opt_key, opt_cb in (sub.get("options", {}) or {}).items():
                    if opt_cb.isChecked():
                        options.append({"key": opt_key, "label": opt_cb.text()})
                item["options"] = options
            out.append(item)
        return out

    def get_kanun_yollari(self):
        """Kanun Yolları seçimlerini al."""
        controls = self.kanun_yollari_controls or {}
        cb = controls.get("checkbox")
        if not isinstance(cb, QCheckBox) or not cb.isChecked():
            return {"enabled": False}

        court = "Asliye Ceza Mahkemesi"
        option = "İstinaf"
        court_group = controls.get("court_group")
        if isinstance(court_group, QButtonGroup):
            checked_court = court_group.checkedButton()
            if checked_court:
                court = checked_court.text()

        if "Ağır" in court:
            group = controls.get("agir_group")
        else:
            group = controls.get("asliye_group")
        if isinstance(group, QButtonGroup):
            checked_opt = group.checkedButton()
            if checked_opt:
                option = checked_opt.text()

        return {"enabled": True, "court": court, "option": option}

    def _set_button_group_checked_by_text(self, group, text):
        """QButtonGroup içinde metni eşleşen düğmeyi seç."""
        if not isinstance(group, QButtonGroup) or text is None:
            return False
        wanted = str(text)
        for btn in group.buttons():
            if btn.text() == wanted:
                btn.setChecked(True)
                return True
        return False

    def _set_combo_data(self, combo, data):
        """Combobox seçimini itemData değerine göre yap."""
        if not isinstance(combo, QComboBox):
            return False
        for idx in range(combo.count()):
            if combo.itemData(idx) == data:
                combo.setCurrentIndex(idx)
                return True
        return False

    def _restore_sub_options(self, code, selected_options):
        """Nitelikli hal alt seçeneklerini geri yükle."""
        sub_opts = self.qualified_sub_options.get(code)
        if not sub_opts:
            return
        if isinstance(sub_opts, dict):
            selected = set(selected_options or [])
            for key, cb in sub_opts.items():
                if isinstance(cb, QCheckBox):
                    cb.setChecked(key in selected)
        elif isinstance(sub_opts, QComboBox) and isinstance(selected_options, str):
            sub_opts.setCurrentText(selected_options)

    def _restore_aggravated_sub_options(self, code, aggr_data):
        """Neticesi sebebiyle ağırlaşmış hal alt seçeneklerini geri yükle."""
        sub_opts = getattr(self, "aggravated_sub_options", {}).get(code)
        if not sub_opts:
            return

        if code == "87/3" and isinstance(sub_opts, dict):
            selected = set(aggr_data.get("selected_bents", []) or [])
            for key, rb in sub_opts.items():
                if isinstance(rb, QRadioButton) and key in selected:
                    rb.setChecked(True)
            degree = int(aggr_data.get("degree") or 1)
            type_key = next(iter(selected), "kirik")
            degree_buttons = getattr(self, "aggravated_87_3_degree_buttons", {}).get(type_key, {})
            rb = degree_buttons.get(degree)
            if isinstance(rb, QRadioButton):
                rb.setChecked(True)
            return

        if code == "87/4" and isinstance(sub_opts, dict):
            base_article = aggr_data.get("base_article")
            for key, rb in sub_opts.items():
                if isinstance(rb, QRadioButton) and key == base_article:
                    rb.setChecked(True)
            return

        if isinstance(sub_opts, dict):
            selected = set(aggr_data.get("selected_bents", []) or aggr_data.get("sub_options", []) or [])
            for key, cb in sub_opts.items():
                if isinstance(cb, QCheckBox):
                    cb.setChecked(key in selected)
                elif isinstance(cb, QRadioButton) and key in selected:
                    cb.setChecked(True)
        elif isinstance(sub_opts, QComboBox):
            value = aggr_data.get("sub_options")
            if isinstance(value, str):
                sub_opts.setCurrentText(value)

    def _restore_aggravated_circumstance(self, aggr_data):
        code = aggr_data.get("code")
        cb = getattr(self, "aggravated_checkboxes", {}).get(code)
        if isinstance(cb, QCheckBox):
            cb.setChecked(True)
        ratio_edit = getattr(self, "aggravated_ratios", {}).get(code)
        if ratio_edit is not None and aggr_data.get("ratio") is not None:
            ratio_edit.setText(str(aggr_data.get("ratio")))
        self._restore_aggravated_sub_options(code, aggr_data)

    def _restore_common_provision(self, provision):
        key = provision.get("key")
        cb = self.common_checkboxes.get(key)
        if not isinstance(cb, QCheckBox):
            return
        cb.setChecked(True)

        ratio_edit = self.common_ratios.get(key)
        if ratio_edit is not None and provision.get("ratio") is not None:
            ratio_edit.setText(str(provision.get("ratio")))

        sub_opt = self.common_sub_options.get(key)
        if isinstance(sub_opt, QCheckBox):
            sub_opt.setChecked(bool(provision.get("sub_option")))
        elif isinstance(sub_opt, QComboBox):
            sub_opt.setCurrentText(str(provision.get("sub_option", "")))
        elif isinstance(sub_opt, QButtonGroup):
            self._set_button_group_checked_by_text(sub_opt, provision.get("sub_option"))

        if key == "yas_kucuklugu":
            regime = provision.get("yas_date_regime")
            if regime == "old" and getattr(self, "yas_kucuklugu_old_rb", None) is not None:
                self.yas_kucuklugu_old_rb.setChecked(True)
            elif regime == "new" and getattr(self, "yas_kucuklugu_new_rb", None) is not None:
                self.yas_kucuklugu_new_rb.setChecked(True)
            self.update_yas_kucuklugu_31_4_visibility()
            mode = provision.get("tck_31_4_mode")
            apply_cb = getattr(self, "yas_kucuklugu_31_4_apply_313_cb", None)
            no_cb = getattr(self, "yas_kucuklugu_31_4_no_313_cb", None)
            if mode == "apply_31_3" and isinstance(apply_cb, QCheckBox):
                apply_cb.setChecked(True)
            elif mode == "no_31_3" and isinstance(no_cb, QCheckBox):
                no_cb.setChecked(True)

    def _restore_other_provision(self, provision):
        key = provision.get("key")
        cb = self.other_checkboxes.get(key)
        if not isinstance(cb, QCheckBox):
            return
        cb.setChecked(True)
        sub = self.other_sub_options.get(key)

        if key == "kazanilmis_hak" and isinstance(sub, QButtonGroup):
            self._set_button_group_checked_by_text(sub, provision.get("mode"))
        elif key == "secenek_yaptirim":
            if isinstance(sub, QButtonGroup):
                self._set_button_group_checked_by_text(sub, f"{provision.get('gunluk_tutar')} TL")
            elif isinstance(sub, dict):
                gunluk = int(provision.get("gunluk_tutar") or 0)
                daily_custom = sub.get("daily_custom")
                daily_group = sub.get("daily_group")
                if gunluk and isinstance(daily_group, QButtonGroup):
                    found = self._set_button_group_checked_by_text(daily_group, f"{gunluk} TL")
                    if not found and daily_custom is not None:
                        self._set_numeric_input(daily_custom, gunluk)
                apply_toggle = sub.get("apply_toggle")
                if isinstance(apply_toggle, QCheckBox):
                    apply_toggle.setChecked(bool(provision.get("uygulama_aktif")))
                apply_group = sub.get("apply_group")
                if provision.get("uygulama"):
                    self._set_button_group_checked_by_text(apply_group, provision.get("uygulama"))
        elif key == "tekerrur" and isinstance(sub, QButtonGroup):
            self._set_button_group_checked_by_text(sub, provision.get("secim"))
        elif key == "erteleme" and isinstance(sub, dict):
            self._set_button_group_checked_by_text(sub.get("choice_group"), provision.get("mode"))
            selected_reasons = set(provision.get("reasons", []) or [])
            for rid, rcb in sub.get("reasons", {}).items():
                if isinstance(rcb, QCheckBox):
                    rcb.setChecked(rid in selected_reasons)
        elif key in {"esya_musaderesi", "ihbar_bildirimi"} and isinstance(sub, dict):
            selected_options = set(provision.get("options", []) or [])
            counts = provision.get("counts", {}) or {}
            for rid, rcb in sub.get("options", {}).items():
                if isinstance(rcb, QCheckBox):
                    rcb.setChecked(rid in selected_options)
            for rid in selected_options:
                sub.get("counts", {})[rid] = max(1, int(counts.get(rid, 1)))
                remove_btn = sub.get("remove_buttons", {}).get(rid)
                if remove_btn is not None:
                    remove_btn.setVisible(sub.get("counts", {}).get(rid, 1) > 1)
        elif key == "hagb" and isinstance(sub, dict):
            self._set_button_group_checked_by_text(sub.get("mode_group"), provision.get("mode"))
            direction = provision.get("direction_measure")
            if direction:
                direction_options = sub.get("direction_options", {}) or {}
                rb = direction_options.get(direction)
                if isinstance(rb, QRadioButton):
                    rb.setChecked(True)
            selected_reasons = set(provision.get("reasons", []) or [])
            for rid, rcb in sub.get("reasons", {}).items():
                if isinstance(rcb, QCheckBox):
                    rcb.setChecked(rid in selected_reasons)
        elif key == "hak_yoksunlugu" and isinstance(sub, dict):
            selected_options = set(provision.get("options", []) or [])
            for rid, rcb in sub.get("options", {}).items():
                if isinstance(rcb, QCheckBox):
                    rcb.setChecked(rid in selected_options)
            self._set_button_group_checked_by_text(sub.get("53_5_group"), f"TCK {provision.get('53_5_ref', '53/1-e')}")

    def _restore_litigation_cost(self, item):
        key = item.get("key")
        cb = self.litigation_checkboxes.get(key)
        if isinstance(cb, QCheckBox):
            cb.setChecked(True)
        self._set_button_group_checked_by_text(self.litigation_sub_options.get(key), item.get("mode"))

    def _restore_protective_measure(self, item):
        key = item.get("key")
        cb = self.protective_checkboxes.get(key)
        if isinstance(cb, QCheckBox):
            cb.setChecked(True)
        sub = self.protective_sub_options.get(key)
        if key == "tutukluluk" and isinstance(sub, QButtonGroup):
            self._set_button_group_checked_by_text(sub, item.get("option"))
        elif key == "adli_kontrol" and isinstance(sub, dict):
            self._set_button_group_checked_by_text(sub.get("mode_group"), item.get("mode"))
            selected = {opt.get("key") for opt in item.get("options", []) or []}
            for opt_key, opt_cb in (sub.get("options", {}) or {}).items():
                if isinstance(opt_cb, QCheckBox):
                    opt_cb.setChecked(opt_key in selected)

    def _restore_kanun_yollari(self, info):
        if not isinstance(info, dict) or not info.get("enabled"):
            return
        controls = self.kanun_yollari_controls or {}
        cb = controls.get("checkbox")
        if isinstance(cb, QCheckBox):
            cb.setChecked(True)
        court = info.get("court")
        self._set_button_group_checked_by_text(controls.get("court_group"), court)
        option_group = controls.get("agir_group") if court and "Ağır" in court else controls.get("asliye_group")
        self._set_button_group_checked_by_text(option_group, info.get("option"))

    def restore_form_data(self, form_data):
        """Sabit hüküm geri alındığında form seçimlerini mümkün olduğunca geri yükle."""
        try:
            data = form_data or {}
            self.clear_form()

            self._set_combo_data(self.article_combo, data.get("article"))
            penalty = data.get("penalty", {}) or {}
            self._set_numeric_input(self.year_spin, penalty.get("years", 0))
            self._set_numeric_input(self.month_spin, penalty.get("months", 0))
            self._set_numeric_input(self.day_spin, penalty.get("days", 0))
            self._set_numeric_input(self.fine_spin, penalty.get("fine", 0))
            daily_rate = int(penalty.get("fine_daily_rate") or 100)
            if daily_rate in {20, 100} and hasattr(self, "fine_daily_group"):
                self._set_button_group_checked_by_text(self.fine_daily_group, f"{daily_rate} TL")
            elif hasattr(self, "fine_daily_custom"):
                self._set_numeric_input(self.fine_daily_custom, daily_rate)

            self.threat_checkbox.setChecked(bool(data.get("threat")))
            if hasattr(self, "joint_perp_checkbox"):
                self.joint_perp_checkbox.setChecked(bool(data.get("joint_perpetration")))
            if hasattr(self, "legal_claim_checkbox"):
                self.legal_claim_checkbox.setChecked(bool(data.get("legal_claim_purpose")))

            for qual in data.get("qualified_circumstances", []) or []:
                code = qual.get("code")
                cb = self.qualified_checkboxes.get(code)
                if isinstance(cb, QCheckBox):
                    cb.setChecked(True)
                ratio_edit = self.qualified_ratios.get(code)
                if ratio_edit is not None and qual.get("ratio") is not None:
                    ratio_edit.setText(str(qual.get("ratio")))
                self._restore_sub_options(code, qual.get("sub_options"))

            for aggr in data.get("aggravated_circumstances", []) or []:
                self._restore_aggravated_circumstance(aggr)

            for intent in data.get("intent_provisions", []) or []:
                if intent.get("type") == "olasi_kast" and getattr(self, "possible_intent_cb", None) is not None:
                    self.possible_intent_cb.setChecked(True)
                    if getattr(self, "possible_intent_ratio", None) is not None and intent.get("ratio") is not None:
                        self.possible_intent_ratio.setText(str(intent.get("ratio")))
                elif intent.get("type") == "bilinçli_taksir" and getattr(self, "conscious_negligence_cb", None) is not None:
                    self.conscious_negligence_cb.setChecked(True)
                    if getattr(self, "conscious_negligence_ratio", None) is not None and intent.get("ratio") is not None:
                        self.conscious_negligence_ratio.setText(str(intent.get("ratio")))

            for provision in data.get("common_provisions", []) or []:
                self._restore_common_provision(provision)

            for provision in data.get("other_provisions", []) or []:
                self._restore_other_provision(provision)

            for item in data.get("litigation_costs", []) or []:
                self._restore_litigation_cost(item)

            for item in data.get("protective_measures", []) or []:
                self._restore_protective_measure(item)

            self._restore_kanun_yollari(data.get("kanun_yollari", {}))
            self.form_changed.emit()
        except Exception as e:
            print(f"Hata: {e}")

    def _other_role_tokens(self, form_data):
        yas_kucuklugu = any(p.get("key") == "yas_kucuklugu" for p in form_data.get("common_provisions", []))
        return {
            "saniga": "adli süreçteki çocuğa" if yas_kucuklugu else "sanığa",
            "Saniga": "Adli süreçteki çocuğa" if yas_kucuklugu else "Sanığa",
            "sanigin": "adli süreçteki çocuğun" if yas_kucuklugu else "sanığın",
            "Sanigin": "Adli süreçteki çocuğun" if yas_kucuklugu else "Sanığın",
            "Sanik": "Adli süreçteki çocuk" if yas_kucuklugu else "Sanık",
            "sanik": "adli süreçteki çocuk" if yas_kucuklugu else "sanık",
            "saniktan": "adli süreçteki çocuktan" if yas_kucuklugu else "sanıktan",
            "saniklardan": "adli süreçteki çocuklardan" if yas_kucuklugu else "sanıklardan",
            "yas_kucuklugu": yas_kucuklugu,
        }

    def _format_tr_int(self, number):
        return f"{int(number):,}".replace(",", ".")

    def _join_reason_phrases(self, phrases):
        """Birden fazla ret gerekçesini Türkçe bağlaç düzeniyle birleştir."""
        items = [str(item).strip() for item in (phrases or []) if str(item).strip()]
        if not items:
            return ""
        if len(items) == 1:
            joined = items[0]
        elif len(items) == 2:
            joined = " ve ".join(items)
        else:
            joined = ", ".join(items[:-1]) + " ve " + items[-1]
        return joined[:1].upper() + joined[1:]

    def _join_reason_phrases_with_additionally(self, phrases):
        """Bağımsız olgu tespitlerini sonuncudan önce 'ayrıca' kullanarak birleştir."""
        items = [str(item).strip() for item in (phrases or []) if str(item).strip()]
        if not items:
            return ""
        if len(items) == 1:
            joined = items[0]
        elif len(items) == 2:
            joined = f"{items[0]}, ayrıca {items[1]}"
        else:
            joined = ", ".join(items[:-1]) + ", ayrıca " + items[-1]
        return joined[:1].upper() + joined[1:]

    def _format_yil_ay_gun(self, days: int) -> str:
        days = max(0, int(days))
        yil = days // 365
        kalan = days % 365
        ay = kalan // 30
        gun = kalan % 30
        parts = []
        if yil:
            parts.append(f"{yil} yıl")
        if ay:
            parts.append(f"{ay} ay")
        if gun or not parts:
            parts.append(f"{gun} gün")
        return " ".join(parts)

    def build_auto_adli_para_cezasi_parts(self, form_data, penalty_result=None):
        """Ceza Miktarı > Adli Para Cezası (TCK 52) için otomatik metin."""
        parts = []
        roles = self._other_role_tokens(form_data)
        penalty = form_data.get("penalty", {})
        final_penalty = (penalty_result or {}).get("final_penalty", {}) if isinstance(penalty_result, dict) else {}
        adli_para_gun = int(final_penalty.get("fine", penalty.get("fine", 0)) or 0)
        if adli_para_gun <= 0:
            return parts

        gunluk_tutar = int(penalty.get("fine_daily_rate", 100) or 100)

        toplam_tutar = adli_para_gun * gunluk_tutar
        ana_metin = self.template_registry.render(
            "diger_hukumler/adli_para/52_2/v1",
            {
                "[sanığa]": roles["saniga"],
                "[sanığın]": roles["sanigin"],
                "[GUNLUK_TUTAR]": str(gunluk_tutar),
                "[TOPLAM_TL]": self._format_tr_int(toplam_tutar),
            },
            fallback=(
                f"TCK'nın 52/2 maddesi gereğince {roles['saniga']} verilen adli para cezasının günlüğü takdiren "
                f"{gunluk_tutar}-TL'den hesap edilerek {roles['sanigin']} <b>{self._format_tr_int(toplam_tutar)}-TL adli para cezası ile cezalandırılmasına,</b>"
            ),
        )

        if toplam_tutar < 10000:
            if roles.get("yas_kucuklugu"):
                ikinci_metin = self.template_registry.render(
                    "diger_hukumler/adli_para/52_4_notaksit_child/v1",
                    {"[Sanığa]": roles["Saniga"], "[sanığa]": roles["saniga"]},
                    fallback=(
                        f"{roles['Saniga']} verilen adli para cezasının miktarı dikkate alınarak taksitlendirilmesine yer olmadığına, "
                        "ödenmeyen adli para cezasının 5275 sayılı Kanun'un 106/4-11 maddeleri gereğince, 6183 sayılı "
                        f"Amme Alacaklarının Tahsil Usulü Hakkında Kanuna göre tahsil edileceği hususunda {roles['saniga']} "
                        "ihtarat yapılmasına <span style=\"color: #2563eb;\">(Yapıldı/Yapılamadı)</span>,"
                    ),
                )
            else:
                ikinci_metin = self.template_registry.render(
                    "diger_hukumler/adli_para/52_4_notaksit/v1",
                    {"[Sanığa]": roles["Saniga"], "[sanığa]": roles["saniga"]},
                    fallback=(
                        f"{roles['Saniga']} verilen adli para cezasının miktarı dikkate alınarak taksitlendirilmesine yer olmadığına, "
                        "ödenmeyen adli para cezasının hapse çevrileceği ya da 5275 sayılı Kanunun 106/3 maddesi uyarınca "
                        f"kamuya yararlı bir işte çalışma kararı verilebileceği hususunda {roles['saniga']} ihtarat yapılmasına "
                        "<span style=\"color: #2563eb;\">(Yapıldı/Yapılamadı)</span>,"
                    ),
                )
        else:
            import math
            taksit = math.ceil(toplam_tutar / 10000)
            taksit = max(4, min(24, taksit))
            if roles.get("yas_kucuklugu"):
                ikinci_metin = self.template_registry.render(
                    "diger_hukumler/adli_para/52_4_taksit_child/v1",
                    {"[sanığa]": roles["saniga"], "[TAKSIT]": str(taksit)},
                    fallback=(
                        f"TCK'nın 52/4 maddesi gereğince {roles['saniga']} verilen adli para cezasının ayda bir olmak üzere "
                        f"<b>{taksit} eşit taksitte tahsiline,</b> taksitlerden birinin süresinde ödenmemesi halinde geri kalan "
                        "kısmın tamamının 5275 sayılı Kanun'un 106/4-11 maddeleri gereğince 6183 sayılı Amme Alacaklarının "
                        f"Tahsil Usulü Hakkında Kanuna göre tahsil edileceği hususunda {roles['saniga']} ihtarat yapılmasına "
                        "<span style=\"color: #2563eb;\">(Yapıldı/Yapılamadı)</span>,"
                    ),
                )
            else:
                ikinci_metin = self.template_registry.render(
                    "diger_hukumler/adli_para/52_4_taksit/v1",
                    {"[sanığa]": roles["saniga"], "[TAKSIT]": str(taksit)},
                    fallback=(
                        f"TCK'nın 52/4 maddesi gereğince {roles['saniga']} verilen adli para cezasının ayda bir olmak üzere "
                        f"<b>{taksit} eşit taksitte tahsiline,</b> taksitlerden birinin süresinde ödenmemesi halinde geri kalan kısmın "
                        "tamamının tahsil edileceği, ödenmeyen adli para cezasının hapse çevrileceği ya da 5275 sayılı Kanunun "
                        f"106/3 maddesi uyarınca kamuya yararlı bir işte çalışma kararı verilebileceği hususunda {roles['saniga']} "
                        "ihtarat yapılmasına <span style=\"color: #2563eb;\">(Yapıldı/Yapılamadı)</span>,"
                    ),
                )

        parts.append({
            "type": "provision",
            "text": f"{ana_metin}<br>{ikinci_metin}",
            "description": "Adli Para Cezası (TCK 52)",
        })
        return parts

    def build_other_provision_parts(self, form_data, penalty_result):
        """Diğer Hükümler metinlerini UI sırasına göre üret."""
        parts = []
        selected = {p.get("key"): p for p in form_data.get("other_provisions", [])}
        if not selected:
            return parts

        roles = self._other_role_tokens(form_data)
        final_penalty = penalty_result.get("final_penalty", {})
        netice_yil = int(final_penalty.get("years", 0) or 0)
        netice_ay = int(final_penalty.get("months", 0) or 0)
        netice_gun = int(final_penalty.get("days", 0) or 0)
        toplam_gun = netice_yil * 365 + netice_ay * 30 + netice_gun

        if "kazanilmis_hak" in selected:
            mode = str(selected["kazanilmis_hak"].get("mode") or "İstinaf").strip()
            mode_lower = "temyiz" if "temyiz" in mode.lower() else "istinaf"
            madde_kodu = "307/5" if mode_lower == "temyiz" else "283/1"
            sonuc_ceza = ".... YIL .... AY ... GÜN HAPİS VE ... TL ADLİ PARA CEZASI"
            text = self.template_registry.render(
                "diger_hukumler/kazanilmis_hak/283_1/v1",
                {
                    "[YOL]": mode_lower,
                    "[MADDE]": madde_kodu,
                    "[SONUC_CEZA]": sonuc_ceza,
                },
                fallback=(
                    "Önceki hükümde <b>aleyhe [YOL] başvurusu olmadığından</b> "
                    "CMK'nın [MADDE] maddesi uyarınca ceza miktarı bakımından kazanılmış hak oluştuğu ve "
                    "daha ağır bir ceza verilemeyeceği anlaşılmakla; "
                    "<b>SONUÇ CEZANIN [SONUC_CEZA] ÜZERİNDEN İNFAZ EDİLMESİNE,</b>"
                ),
            )
            parts.append({"type": "other", "text": text, "description": "Kazanılmış hak"})

        if "secenek_yaptirim" in selected:
            secenek_data = selected["secenek_yaptirim"]
            gunluk_tutar = secenek_data.get("gunluk_tutar")
            uygulama = str(secenek_data.get("uygulama", "") or "").strip()

            if uygulama:
                mapping = {
                    "Ceza Miktarı": self.template_registry.render(
                        "diger_hukumler/secenek_yaptirim/uygulama_yok/ceza_miktari/v1",
                        {"[Sanık]": roles["Sanik"]},
                        fallback="[Sanık] hakkında netice ceza itibariyle yasa gereği şartları oluşmadığından TCK'nın 50. maddesinin <b>uygulanmasına yer olmadığına,</b>",
                    ),
                    "Suçlunun Kişiliği": self.template_registry.render(
                        "diger_hukumler/secenek_yaptirim/uygulama_yok/suclunun_kisiligi/v1",
                        {},
                        fallback="Suçlunun kişiliği ve suçun işlenmesindeki özellikler dikkate alınarak hakkında takdiren TCK'nın 50. maddesinin <b>uygulanmasına yer olmadığına,</b>",
                    ),
                    "Hapis Tercih Edilmesi": self.template_registry.render(
                        "diger_hukumler/secenek_yaptirim/uygulama_yok/hapis_tercih/v1",
                        {"[Sanık]": roles["Sanik"]},
                        fallback="[Sanık] hakkında seçimlik cezalardan hapis cezası tercih edildiğinden TCK'nın 50/2. maddesi de gözetilerek şartları oluşmadığından hakkında TCK'nin 50/1. maddesinin <b>uygulanmasına yer olmadığına,</b>",
                    ),
                }
                txt = mapping.get(uygulama, "")
                if txt:
                    parts.append({"type": "other", "text": txt, "description": "Seçenek Yaptırımlar"})
            elif toplam_gun == 0:
                pass
            elif not isinstance(gunluk_tutar, int) or gunluk_tutar <= 0:
                pass
            else:
                adli_para_cezasi = toplam_gun * gunluk_tutar
                ceza_sure = self.calculator.format_penalty_display({
                    "years": netice_yil,
                    "months": netice_ay,
                    "days": netice_gun,
                    "fine": 0,
                })
                text = self.template_registry.render(
                    "diger_hukumler/secenek_yaptirim/50_52/v1",
                    {
                        "[Sanığın]": roles["Sanigin"],
                        "[sanığa]": roles["saniga"],
                        "[CEZA_SURE]": ceza_sure,
                        "[GUNLUK_TUTAR]": str(gunluk_tutar),
                        "[TOPLAM_GUN]": str(toplam_gun),
                        "[TOPLAM_TL]": self._format_tr_int(adli_para_cezasi),
                    },
                    fallback=(
                        "[Sanığın] kişiliği, sosyal ve ekonomik durumu, yargılama sürecinde duyduğu pişmanlık ve suçun işlenmesindeki "
                        "özellikler gözönünde bulundurularak TCK'nın 50/1-a, 52/2 maddeleri gereğince [sanığa] verilen [CEZA_SURE] günlüğü "
                        "takdiren [GUNLUK_TUTAR]-TL'den adli para cezasına çevrilerek ([TOPLAM_GUN]x[GUNLUK_TUTAR]) "
                        "<b>[TOPLAM_TL]-TL adli para cezası ile cezalandırılmasına,</b><br>"
                        "TCK'nın 52/4 maddesi gereğince [sanığa] verilen adli para cezasının ayda bir olmak üzere <b>4 eşit taksitte</b> "
                        "tahsiline, taksitlerden birinin süresinde ödenmemesi halinde geri kalan kısmın tamamının tahsil edileceği yönünde "
                        "[sanığa] ihtarat yapılmasına <span style=\"color: #2563eb;\">(Yapıldı/Yapılamadı)</span>,"
                    ),
                )
                parts.append({"type": "other", "text": text, "description": "Seçenek Yaptırımlar"})
        if "erteleme" in selected:
            mode = selected["erteleme"].get("mode", "")
            reasons = selected["erteleme"].get("reasons", [])
            if mode == "Hapsi Ertele":
                denetim_suresi = self._calculate_erteleme_denetim_suresi(penalty_result)
                text = self.template_registry.render(
                    "diger_hukumler/erteleme/yap/v1",
                    {
                        "[Sanığın]": roles["Sanigin"],
                        "[sanığa]": roles["saniga"],
                        "[sanığın]": roles["sanigin"],
                        "[sanık]": roles["sanik"],
                        "[DENETIM_SURESI]": denetim_suresi,
                    },
                    fallback=(
                        "[Sanığın] daha önceden kasıtlı bir suçtan dolayı üç aydan fazla hapis cezasına mahkum edilmemiş olması ve suçu işledikten sonra yargılama sürecinde gösterdiği pişmanlık dolayısıyla tekrar suç işlemeyeceği konusunda kanaatin oluşması nedeniyle TCK'nın 51/1 maddesi gereğince [sanığa] verilen hapis cezasının <b>ERTELENMESİNE,</b><br>"
                        "TCK'nın 51/3 maddesi gereğince [sanığın] <b>[DENETIM_SURESI]</b> süre ile denetime tabi tutulmasına,<br>"
                        "Denetim süresi içerisinde [sanık] hakkında herhangi bir yükümlülük belirlenmesine ve uzman kişi görevlendirilmesine yer olmadığına,<br>"
                        "TCK'nın 51/7-8 maddesi yönünde [sanığa] denetim süresi içerisinde kasıtlı bir suç işlemesi halinde ertelenen hapis cezasının kısmen veya tamamen infaz kurumunda çektirileceğinin, denetim süresinin iyi halli olarak geçirilmesi halinde ise hapis cezasının infaz edilmiş sayılacağının <b>İHTARINA</b> <span style=\"color: #2563eb;\">(Yapıldı/Yapılamadı)</span>,"
                    ),
                )
                text = text.replace(
                    f"{roles['sanigin']} 2 yıl süre ile denetime tabi tutulmasına",
                    f"{roles['sanigin']} <b>{denetim_suresi}</b> süre ile denetime tabi tutulmasına",
                )
                parts.append({"type": "other", "text": text, "description": "Erteleme"})
            elif mode == "Erteleme Yapma":
                if not reasons:
                    pass
                else:
                    mapping = {
                        "ceza_miktari": self._enforce_erteleme_yer_olmadigina_bold(
                            self.template_registry.render(
                                "diger_hukumler/erteleme/yapma/ceza_miktari/v1",
                                {"[Sanık]": roles["Sanik"]},
                                fallback="[Sanık] hakkında verilen ceza miktarı gözetilerek yasal koşulları oluşmadığından hapis cezasının TCK'nın 51. maddesi gereğince ertelenmesine <b>yer olmadığına,</b>",
                            )
                        ),
                        "uc_aydan_fazla": self._enforce_erteleme_yer_olmadigina_bold(
                            self.template_registry.render(
                                "diger_hukumler/erteleme/yapma/uc_aydan_fazla/v1",
                                {"[Sanığın]": roles["Sanigin"], "[sanığın]": roles["sanigin"], "[sanığa]": roles["saniga"]},
                                fallback="[Sanığın] daha önce kasıtlı bir suçtan dolayı 3 aydan fazla hapis cezasına mahkum olması dikkate alınarak [sanığa] verilen hapis cezasının 5237 sayılı TCK'nın 51.maddesi gereğince ertelenmesine <b>yer olmadığına,</b>",
                            )
                        ),
                        "pismanlik": self._enforce_erteleme_yer_olmadigina_bold(
                            self._normalize_erteleme_pismanlik_red_text(
                                self.template_registry.render(
                                    "diger_hukumler/erteleme/yapma/pismanlik/v1",
                                    {"[sanığa]": roles["saniga"]},
                                    fallback="Suçu işledikten sonra yargılama sürecindeki davranışları dolayısıyla tekrar suç işlemeyeceği konusunda kanaat oluşmadığından [sanığa] verilen hapis cezasının 5237 sayılı TCK'nın 51.maddesi gereğince ertelenmesine <b>yer olmadığına,</b>",
                                )
                            )
                        ),
                    }
                    ordered_reasons = [rid for rid in ("ceza_miktari", "uc_aydan_fazla", "pismanlik") if rid in reasons]
                    if len(ordered_reasons) == 1:
                        rid = ordered_reasons[0]
                        parts.append({"type": "other", "text": self._enforce_erteleme_yer_olmadigina_bold(mapping[rid]), "description": "Erteleme Yapma"})
                    elif len(ordered_reasons) > 1:
                        reason_phrases = []
                        has_penalty_reason = "ceza_miktari" in ordered_reasons
                        for rid in ordered_reasons:
                            if rid == "ceza_miktari":
                                continue
                            is_first = not reason_phrases
                            prefix = f"{roles['Sanigin']} " if is_first else ""
                            if rid == "uc_aydan_fazla":
                                ending = "olduğu" if has_penalty_reason else "olması"
                                phrase = f"{prefix}daha önce kasıtlı bir suçtan dolayı 3 aydan fazla hapis cezasına mahkum {ending}"
                            else:
                                ending = "oluşmadığı" if has_penalty_reason else "oluşmaması"
                                phrase = f"{prefix}suçu işledikten sonra yargılama sürecindeki davranışları dolayısıyla tekrar suç işlemeyeceği konusunda kanaat {ending}"
                            reason_phrases.append(phrase)
                        tespitler = self._join_reason_phrases(reason_phrases)
                        if has_penalty_reason:
                            tespitler = tespitler[:1].lower() + tespitler[1:]
                            gerekceler = f"{roles['Sanik']} hakkında verilen ceza miktarı gözetilerek ve {tespitler} anlaşılmakla;"
                        else:
                            gerekceler = f"{tespitler} hususları birlikte değerlendirildiğinde;"
                        text = self.template_registry.render(
                            "diger_hukumler/erteleme/yapma/birlesik/v1",
                            {"[GEREKCELER]": gerekceler, "[sanığa]": roles["saniga"]},
                            fallback=(
                                "[GEREKCELER] [sanığa] verilen hapis cezasının "
                                "5237 sayılı TCK'nın 51.maddesi gereğince <b>ertelenmesine yer olmadığına,</b>"
                            ),
                        )
                        text = re.sub(r";\s*birlikte değerlendirildiğinde;", ";", text, flags=re.IGNORECASE)
                        parts.append({"type": "other", "text": self._enforce_erteleme_yer_olmadigina_bold(text), "description": "Erteleme Yapma"})

        if "hak_yoksunlugu" in selected:
            opts = selected["hak_yoksunlugu"].get("options", [])
            if opts:
                hak_535_ref = str(selected["hak_yoksunlugu"].get("53_5_ref") or "53/1-e")
                mapping = {
                    "53_1": self.template_registry.render(
                        "diger_hukumler/hak_yoksunlugu/53_1/v1",
                        {},
                        fallback=(
                            "Sanık hakkında 24/11/2015 tarih ve 29542 sayılı Resmi Gazete'de yayımlanan Anayasa Mahkemesi'nin 08/10/2015 gün ve "
                            "2014/140 E. , 2015/85 K. sayılı kararındaki iptal edilen hususlar ve 7242 sayılı Kanun ile yapılan değişiklik de "
                            "gözetilerek 5237 sayılı TCK'nın 53/1-2-3 madde fıkralarının <b>UYGULANMASINA,</b>"
                        ),
                    ),
                    "53_5": self.template_registry.render(
                        "diger_hukumler/hak_yoksunlugu/53_5/v1",
                        {
                            "[Sanığın]": roles["Sanigin"],
                            "[YARISI_SURE]": self._format_yil_ay_gun((toplam_gun + 1) // 2),
                            "[HAK_REFERANSI]": hak_535_ref,
                        },
                        fallback=(
                            "[Sanığın] TCK'nın [HAK_REFERANSI] maddesindeki hak ve yetkileri kötüye kullanmak suretiyle üzerine atılı suçu işlediği anlaşılmakla; "
                            "hakkında aynı Kanun'un 53/5 maddesinin uygulanması suretiyle TCK'nın [HAK_REFERANSI] maddesindeki hak ve yetkileri kullanmaktan "
                    "cezasının infazından sonra işlemek üzere takdiren ceza miktarının yarısı kadar olan <b>[YARISI_SURE] YASAKLANMASINA,</b>"
                        ),
                    ).replace("53/1-e", hak_535_ref),
                    "53_6": self.template_registry.render(
                        "diger_hukumler/hak_yoksunlugu/53_6/v1",
                        {"[Sanığın]": roles["Sanigin"], "[sanığa]": roles["saniga"]},
                        fallback=(
                            "[Sanığın] olaydaki kusur durumu, suçun işlenmesindeki özellikler ve tüm dosya kapsamı gözetilerek [sanığa] ........ ilinden verilme ........... tarihli, ................. ehliyet nolu <b>...... sınıfı</b> sürücü belgesinin takdiren TCK'nın 53/6 maddesi gereğince <b>2 YIL SÜRE İLE GERİ ALINMASINA,</b> geri alma süresinin cezanın tümüyle infazından itibaren işlemeye başlamasına,"
                        ),
                    ),
                }
                ordered = [rid for rid in ["53_1", "53_5", "53_6"] if rid in opts]
                lines = [self.apply_child_actor_roles(mapping[rid], form_data) for rid in ordered if rid in mapping]
                if len(lines) == 1:
                    parts.append({"type": "other", "text": lines[0], "description": "Hak Yoksunluğu"})
                elif len(lines) > 1:
                    parts.append({"type": "other", "text": "<br>".join(lines), "description": "Hak Yoksunluğu"})

        if "esya_musaderesi" in selected:
            options = selected["esya_musaderesi"].get("options", [])
            if options:
                counts = selected["esya_musaderesi"].get("counts", {})
                mapping = {
                    "54_1": self.template_registry.render(
                        "diger_hukumler/esya_musaderesi/54_1/v1",
                        {},
                        fallback="\t................. Adli Emanet Memurluğu'nun ....... sırasında kayıtlı; ....................ın suçta kullanıldığı anlaşılmakla, TCK'nın 54/1 maddesi uyarınca <b>MÜSADERESİNE</b>,",
                    ),
                    "54_4": self.template_registry.render(
                        "diger_hukumler/esya_musaderesi/54_4/v1",
                        {},
                        fallback="\t................. Adli Emanet Memurluğu'nun ....... sırasında kayıtlı; ....................ın TCK'nın 54/4 maddesi gereğince <b>MÜSADERESİNE</b>,",
                    ),
                    "sahibine_iade": self.template_registry.render(
                        "diger_hukumler/esya_musaderesi/sahibine_iade/v1",
                        {},
                        fallback="\t................. Adli Emanet Memurluğu'nun ....... sırasında kayıtlı; ....................ın karar kesinleştiğinde <b>SAHİBİNE İADESİNE</b>,",
                    ),
                    "delil": self.template_registry.render(
                        "diger_hukumler/esya_musaderesi/delil/v1",
                        {},
                        fallback="\t................. Adli Emanet Memurluğu'nun ....... sırasında kayıtlı; ....................ın <b>DOSYADA DELİL OLARAK SAKLANMASINA</b>,",
                    ),
                    "imha": self.template_registry.render(
                        "diger_hukumler/esya_musaderesi/imha/v1",
                        {},
                        fallback="\t................. Adli Emanet Memurluğu'nun ....... sırasında kayıtlı; ....................ın <b>İMHASINA</b>,",
                    ),
                    "idare": self.template_registry.render(
                        "diger_hukumler/esya_musaderesi/idare/v1",
                        {},
                        fallback="\t................. Adli Emanet Memurluğu'nun ....... sırasında kayıtlı; ....................ın <b>İDAREYE TESLİMİNE</b>,",
                    ),
                }
                lines = []
                for rid in options:
                    if rid not in mapping:
                        continue
                    repeat_count = max(1, int(counts.get(rid, 1)))
                    lines.extend([mapping[rid]] * repeat_count)
                if len(lines) == 1:
                    parts.append({"type": "other", "text": lines[0], "description": "Eşya Müsaderesi"})
                elif len(lines) > 1:
                    labeled = []
                    for idx, line in enumerate(lines):
                        label = chr(ord('a') + idx) + ")"
                        labeled.append(f"{label}{line}")
                    parts.append({"type": "other", "text": "<br>".join(labeled), "description": "Eşya Müsaderesi"})

        if "cezada_mahsup" in selected:
            text = self.template_registry.render(
                "diger_hukumler/cezada_mahsup/63_1/v1",
                {"[Sanığın]": roles["Sanigin"]},
                fallback="[Sanığın] gözaltında ve tutuklulukta geçirdiği sürenin TCK'nın 63/1 maddesi gereğince verilen cezadan <b>MAHSUBUNA,</b>",
            )
            parts.append({"type": "other", "text": text, "description": "Cezada Mahsup"})

        if "tekerrur" in selected:
            secim = selected["tekerrur"].get("secim", "1. kez")
            if "2." in secim:
                text = self.template_registry.render(
                    "diger_hukumler/tekerrur/ikinci/v1",
                    {},
                    fallback=(
                        "Sanığın ........... Ceza Mahkemesi'ne ait ..../..... E. ...../.... K. sayılı ilamı ile ............. suçundan ................... cezası ile cezalandırıldığı, bu kararın ................... tarihinde kesinleştiği anlaşılmakla, cezasının 5237 sayılı TCK'nın 58/6 madde gereğince <b>İKİNCİ KEZ MÜKERRİRLERE ÖZGÜ İNFAZ REJİMİNE GÖRE ÇEKTİRİLMESİNE,</b><br>\n[TAB]Sanık hakkında cezanın infazından sonra denetimli serbestlik tedbiri uygulanmasına,"
                    ),
                )
            else:
                text = self.template_registry.render(
                    "diger_hukumler/tekerrur/ilk/v1",
                    {},
                    fallback=(
                        "Sanığın ........... Ceza Mahkemesi'ne ait ..../..... E. ...../.... K. sayılı ilamı ile ............. suçundan ................... cezası ile cezalandırıldığı, bu kararın ................... tarihinde kesinleştiği anlaşılmakla, cezasının 5237 sayılı TCK'nın 58/6 madde gereğince <b>MÜKERRİRLERE ÖZGÜ İNFAZ REJİMİNE GÖRE ÇEKTİRİLMESİNE,</b><br>\n[TAB]Sanık hakkında TCK 58/7 maddesi gereğince cezanın infazından sonra denetimli serbestlik tedbiri uygulanmasına,"
                    ),
                )
            parts.append({"type": "other", "text": text, "description": "Tekerrür"})

        if "hagb" in selected:
            hagb = selected["hagb"]
            mode = hagb.get("mode", "HAGB Yap")
            if "Yapma" in mode:
                reasons = hagb.get("reasons", [])
                if not reasons:
                    pass
                else:
                    mapping = {
                        "ceza_miktari": self._enforce_hagb_yer_olmadigina_bold(
                            self.template_registry.render(
                                "diger_hukumler/hagb/yapma/ceza_miktari/v1",
                                {"[Sanık]": roles["Sanik"]},
                                fallback="[Sanık] hakkında verilen ceza miktarı gözetilerek CMK'nın 231.maddesi uyarınca şartları oluşmadığından verilen hükmün açıklanmasının geri bırakılmasına <b>yer olmadığına,</b>",
                            )
                        ),
                        "denetim_suresi_icinde": self.template_registry.render(
                            "diger_hukumler/hagb/yapma/denetim_suresi_icinde/v1",
                            {"[Sanık]": roles["Sanik"]},
                            fallback="[Sanık] hakkında daha önce hükmün açıklanmasının geri bırakılması kararı verildiği ve denetim süresi içinde bu suçu işlediği anlaşılmakla; CMK'nın 231.maddesi uyarınca şartları oluşmadığından verilen hükmün açıklanmasının geri bırakılmasına <b>yer olmadığına,</b>",
                        ),
                        "daha_once_kasitli_suc": self.template_registry.render(
                            "diger_hukumler/hagb/yapma/daha_once_kasitli_suc/v1",
                            {"[Sanığın]": roles["Sanigin"]},
                            fallback="[Sanığın] daha önce kasıtlı bir suçtan mahkum olduğu anlaşılmakla; CMK'nın 231.maddesi uyarınca şartları oluşmadığından verilen hükmün açıklanmasının geri bırakılmasına <b>yer olmadığına,</b>",
                        ),
                        "sanigin_kisiligi": self.template_registry.render(
                            "diger_hukumler/hagb/yapma/sanigin_kisiligi/v1",
                            {"[Sanığın]": roles["Sanigin"]},
                            fallback="[Sanığın] kişilik özellikleri, geçmişi, suç işlemeye yatkınlığı ile duruşmadaki tutum ve davranışları göz önünde bulundurularak yeniden suç işlemeyeceği hususunda kanaate varılamadığından verilen hükmün açıklanmasının geri bırakılmasına <b>yer olmadığına,</b>",
                        ),
                        "zararin_giderilmemesi": self.template_registry.render(
                            "diger_hukumler/hagb/yapma/zararin_giderilmemesi/v1",
                            {},
                            fallback="Suçun işlenmesiyle uğranılan zararın aynen iade, suçtan önceki hale getirme veya tazmin suretiyle giderilmediği anlaşılmakla; CMK'nın 231.maddesi uyarınca şartları oluşmadığından verilen hükmün açıklanmasının geri bırakılmasına <b>yer olmadığına,</b>",
                        ),
                    }
                    ordered_reasons = [
                        rid
                        for rid in (
                            "ceza_miktari",
                            "denetim_suresi_icinde",
                            "daha_once_kasitli_suc",
                            "sanigin_kisiligi",
                            "zararin_giderilmemesi",
                        )
                        if rid in reasons
                    ]
                    if len(ordered_reasons) == 1:
                        rid = ordered_reasons[0]
                        parts.append({"type": "other", "text": self._enforce_hagb_yer_olmadigina_bold(mapping[rid]), "description": "HAGB Yapma"})
                    elif len(ordered_reasons) > 1:
                        reason_phrases = []
                        for rid in ordered_reasons:
                            if rid == "ceza_miktari":
                                continue
                            if rid == "denetim_suresi_icinde":
                                phrase = f"{roles['sanik']} hakkında daha önce hükmün açıklanmasının geri bırakılması kararı verildiği ve denetim süresi içinde bu suçu işlediği"
                            elif rid == "daha_once_kasitli_suc":
                                phrase = f"{roles['sanigin']} daha önce kasıtlı bir suçtan mahkum olduğu"
                            elif rid == "sanigin_kisiligi":
                                phrase = f"{roles['sanigin']} kişilik özellikleri, geçmişi, suç işlemeye yatkınlığı ile duruşmadaki tutum ve davranışları gözetildiğinde yeniden suç işlemeyeceği hususunda kanaate varılamadığı"
                            else:
                                phrase = "suçun işlenmesiyle uğranılan zararın aynen iade, suçtan önceki hale getirme veya tazmin suretiyle giderilmediği"
                            reason_phrases.append(phrase)
                        tespitler = self._join_reason_phrases(reason_phrases)
                        if "ceza_miktari" in ordered_reasons:
                            tespitler = tespitler[:1].lower() + tespitler[1:]
                            gerekceler = f"{roles['Sanik']} hakkında verilen ceza miktarı gözetilerek ve {tespitler} anlaşılmakla;"
                        elif "sanigin_kisiligi" not in ordered_reasons:
                            tespitler = self._join_reason_phrases_with_additionally(reason_phrases)
                            gerekceler = f"{tespitler} anlaşılmakla;"
                        else:
                            gerekceler = f"{tespitler} hususları birlikte değerlendirildiğinde;"
                        text = self.template_registry.render(
                            "diger_hukumler/hagb/yapma/birlesik/v1",
                            {"[GEREKCELER]": gerekceler},
                            fallback=(
                                "[GEREKCELER] CMK'nın 231.maddesi uyarınca şartları oluşmadığından "
                                "verilen <b>hükmün açıklanmasının geri bırakılmasına yer olmadığına,</b>"
                            ),
                        )
                        text = re.sub(r";\s*birlikte değerlendirildiğinde;", ";", text, flags=re.IGNORECASE)
                        parts.append({"type": "other", "text": self._enforce_hagb_yer_olmadigina_bold(text), "description": "HAGB Yapma"})
            else:
                if roles["yas_kucuklugu"]:
                    default_child_obligation = "Denetim süresi içerisinde adli süreçteki çocuk hakkında CMK m.231/8 yönünden herhangi bir yükümlülük belirlenmesine yer olmadığına,"
                    child_direction_text = self._hagb_child_direction_measure_text(hagb.get("direction_measure", ""))
                    text = self.template_registry.render(
                        "diger_hukumler/hagb/yap_child/v1",
                        {},
                        fallback=(
                            "Adli süreçteki çocuğun daha önce kasıtlı bir suçtan mahkûm olmamış bulunması, adli süreçteki çocuğun kişilik özellikleri ile duruşmadaki tutum ve davranışları göz önünde bulundurulduğunda yeniden suç işlemeyeceği hususunda kanaate varılması, "
                            "<span style=\"color: #2563eb;\">zararın giderilmiş olması/suçtan kaynaklanan somut bir zararın bulunmaması/5395 sayılı Kanun'un 23/3 maddesi kapsamında suçun işlenmesi nedeniyle uğranılan zararın az olması</span> nazara alınarak CMK'nın 231/5, 5395 sayılı Yasa'nın 23/1 maddeleri gereğince adli süreçteki çocuk hakkındaki <b>HÜKMÜN AÇIKLANMASININ GERİ BIRAKILMASINA,</b><br>"
                            "CMK'nın 231/8, 5395 sayılı Yasa'nın 23/1 maddeleri gereğince adli süreçteki çocuğun 3 yıl süre ile denetime tabi tutulmasına,<br>"
                            f"{default_child_obligation}<br>"
                            "Adli süreçteki çocuğa denetimli serbestlik süresi içinde kasten yeni bir suç işlemesi halinde CMK'nın 231/11 maddesi gereğince geri bırakılan hükmün açıklanacağının, bu süre içinde kasten yeni bir suç işlenmediği takdirde CMK'nın 231/10 maddesi gereğince açıklanması geri bırakılan hükmün ortadan kaldırılarak düşmesine karar verileceğinin adli süreçteki çocuğa <b>İHTARINA</b> <span style=\"color: #2563eb;\">(yapıldı/yapılamadı.)</span>,"
                        ),
                    )
                    old_damage_text = (
                        '<span style="color: #2563eb;">zararın giderilmiş olması/suçtan kaynaklanan somut bir zararın bulunmaması</span>'
                    )
                    new_damage_text = (
                        '<span style="color: #2563eb;">zararın giderilmiş olması/suçtan kaynaklanan somut bir zararın bulunmaması/5395 sayılı Kanun\'un 23/3 maddesi kapsamında suçun işlenmesi nedeniyle uğranılan zararın az olması</span>'
                    )
                    text = text.replace(old_damage_text, new_damage_text)
                    if child_direction_text:
                        text = text.rstrip()
                        suffix = "<br>" if text.endswith(",") else ""
                        text = f"{text}{suffix}{child_direction_text}"
                    text = self.apply_child_actor_roles(text, form_data)
                else:
                    text = self.template_registry.render(
                        "diger_hukumler/hagb/yap_adult/v1",
                        {},
                        fallback=(
                            "Sanığın daha önce kasıtlı bir suçtan mahkûm olmamış bulunması, sanığın kişilik özellikleri ile duruşmadaki tutum ve davranışları göz önünde bulundurulduğunda yeniden suç işlemeyeceği hususunda kanaate varılması, "
                            "<span style=\"color: #2563eb;\">zararın giderilmiş olması/ suçtan kaynaklanan somut bir zararın bulunmaması</span> nazara alınarak CMK'nın 231/5 maddesi gereğince sanık hakkındaki <b>HÜKMÜN AÇIKLANMASININ GERİ BIRAKILMASINA,</b><br>"
                            "CMK'nın 231/8 maddesi gereğince sanığın 5 yıl süre ile denetime tabi tutulmasına,<br>"
                            "Denetim süresi içerisinde sanık hakkında herhangi bir yükümlülük belirlenmesine yer olmadığına,<br>"
                            "Sanığın denetimli serbestlik süresi içinde kasten yeni bir suç işlemesi halinde CMK'nın 231/11 maddesi gereğince geri bırakılan hükmün açıklanacağının, bu süre içinde kasten yeni bir suç işlenmediği takdirde CMK'nın 231/10 maddesi gereğince açıklanması geri bırakılan hükmün ortadan kaldırılarak düşmesine karar verileceğinin sanığa <b>İHTARINA</b> <span style=\"color: #2563eb;\">(yapıldı/yapılamadı.)</span>,"
                        ),
                    )
                parts.append({"type": "other", "text": text, "description": "HAGB"})

        if "hagb_bildirimi" in selected:
            pass

        if "ihbar_bildirimi" in selected:
            opts = selected["ihbar_bildirimi"].get("options", [])
            if opts:
                counts = selected["ihbar_bildirimi"].get("counts", {})
                mapping = {
                    "hagb": self.template_registry.render(
                        "diger_hukumler/ihbar_bildirimi/hagb/v1",
                        {"[sanık]": roles["sanik"]},
                        fallback="Karar kesinleştiğinde, <b>[sanık] ................'nın</b> adli sicil kaydında gözüken <b>........ Ceza Mahkemesi'nin .........E. ........K.</b> sayılı ilamına konu <b>hükmün açıklanmasının geri bırakılması</b> kararı yönünden gereğinin takdir ve ifası için <b>mahkemesine bilgi verilmesine,</b>",
                    ),
                    "sartli": self.template_registry.render(
                        "diger_hukumler/ihbar_bildirimi/sartli_tahliye/v1",
                        {"[sanığın]": roles["sanigin"]},
                        fallback="Karar kesinleştiğinde, [sanığın] adli sicil kaydında gözüken <b>................. İnfaz Hakimliği'nin ..../.... E. ..../.... K.</b> sayılı kararına konu <b>koşullu salıvermenin geri alınması</b> yönünden gereğinin takdir ve ifası için <b>bilgi verilmesine,</b>",
                    ),
                    "erteleme": self.template_registry.render(
                        "diger_hukumler/ihbar_bildirimi/erteleme/v1",
                        {"[sanığın]": roles["sanigin"]},
                        fallback="Karar kesinleştiğinde, [sanığın] adli sicil kaydında gözüken <b>......... Ceza Mahkemesi'nin ..../.... E. ..../.... K.</b> sayılı ilamına konu <b>erteleme kararın infazı</b> yönünden gereğinin takdir ve ifası için <b>mahkemesine bilgi verilmesine,</b>",
                    ),
                }
                mapping["erteleme"] = self._normalize_erteleme_ihbar_text(mapping["erteleme"])
                ordered = [rid for rid in ["hagb", "sartli", "erteleme"] if rid in opts]
                lines = []
                for rid in ordered:
                    if rid not in mapping:
                        continue
                    repeat_count = max(1, int(counts.get(rid, 1)))
                    lines.extend([mapping[rid]] * repeat_count)
                if len(lines) == 1:
                    parts.append({"type": "other", "text": lines[0], "description": "İhbar Bildirimi"})
                elif len(lines) > 1:
                    labeled = []
                    for idx, line in enumerate(lines):
                        label = chr(ord('a') + idx) + ")"
                        labeled.append(f"{label} {line}")
                    parts.append({"type": "other", "text": "<br>".join(labeled), "description": "İhbar Bildirimi"})

        if "para_iadesi" in selected:
            text = self.template_registry.render(
                "dolandiricilik/diger_hukumler/para_iadesi/v1",
                {},
                fallback="Karar kesinleştiğinde, mağdurun zararının giderimi için ............ Mahkemeler Veznesine yatırılan <b>.......... TL'nin</b>, mağdurun talebi halinde mağdura verilmesine,",
            )
            parts.append({"type": "other", "text": text, "description": "Para İadesi"})

        if "kolluga_bildirim" in selected:
            text = self.template_registry.render(
                "diger_hukumler/kolluga_bildirim/v1",
                {},
                fallback="Karar kesinleştiğinde 5320 sayılı Ceza Muhakemesi Kanununun Yürürlük ve Uygulama Şekli Hakkında Kanun'un 16. maddesi gereğince soruşturmayı yapan kolluk birimine bir suretinin gönderilmesine,",
            )
            parts.append({"type": "other", "text": text, "description": "Kolluğa Bildirim"})

        return parts

    def build_litigation_cost_parts(self, form_data):
        """Yargılama Giderleri bölümü metinleri."""
        parts = []
        selected = {p.get("key"): p for p in form_data.get("litigation_costs", [])}
        if not selected:
            return parts
        roles = self._other_role_tokens(form_data)

        if "vekalet_ucreti" in selected:
            mode = selected["vekalet_ucreti"].get("mode", "Tek Sanıklı")
            if "Çok" in mode:
                text = self.template_registry.render(
                    "yargilama_giderleri/vekalet/cok_sanikli/v1",
                    {"[sanıklardan]": roles["saniklardan"]},
                    fallback="Karar tarihine göre belirlenen ....000-TL maktu vekalet ücretinin <b>[sanıklardan] eşit oranda alınarak katılana verilmesine,</b>",
                )
            else:
                text = self.template_registry.render(
                    "yargilama_giderleri/vekalet/tek_sanikli/v1",
                    {"[sanıktan]": roles["saniktan"]},
                    fallback="Karar tarihine göre belirlenen ....000-TL maktu vekalet ücretinin [sanıktan] alınarak katılana verilmesine,",
                )
            parts.append({"type": "litigation", "text": text, "description": "Vekalet Ücreti"})

        if "yargilama_gideri" in selected:
            mode = selected["yargilama_gideri"].get("mode", "Tek Sanık")
            if "Lehe Bozma" in mode:
                text = self.template_registry.render(
                    "yargilama_giderleri/lehe_bozma_sonrasi/v1",
                    {
                        "[sanık]": roles["sanik"],
                        "[sanıktan]": roles["saniktan"],
                    },
                    fallback=(
                        "Bozma öncesi verilen hükmün [sanık] lehine bozulduğu anlaşılmakla; bozma sonrası yapılan "
                        "yargılama giderlerinin Hazine üzerinde bırakılarak, bozma öncesi ...adet tebligat gideri ...-TL, "
                        "...adet posta gideri ...-TL, ...adli tıp gideri ...-TL olmak üzere toplam ...-TL yargılama giderinin "
                        "<b>[sanıktan] tahsili ile Hazine'ye gelir kaydına,</b>"
                    ),
                )
                desc = "Lehe Bozma Sonrası"
            elif "Çok" in mode:
                text = self.template_registry.render(
                    "yargilama_giderleri/yargilama/cok_sanikli/v1",
                    {"[sanıklardan]": roles["saniklardan"]},
                    fallback="...adet tebligat gideri ...-TL, ...adet posta gideri ...-TL, ...adli tıp gideri ...-TL olmak üzere toplam ...-TL yargılama giderinin <b>[sanıklardan] eşit oranlarda tahsili ile Hazine'ye gelir kaydına,</b>",
                )
                desc = "Yargılama Gideri"
            else:
                text = self.template_registry.render(
                    "yargilama_giderleri/yargilama/tek_sanik/v1",
                    {"[sanıktan]": roles["saniktan"]},
                    fallback="...adet tebligat gideri ...-TL, ...adet posta gideri ...-TL, ...adli tıp gideri ...-TL olmak üzere toplam ...-TL yargılama giderinin <b>[sanıktan] tahsili ile Hazine'ye gelir kaydına,</b>",
                )
                desc = "Yargılama Gideri"
            parts.append({"type": "litigation", "text": text, "description": desc})

        return parts

    def build_protective_measure_parts(self, form_data):
        """Koruma tedbirleri bölümü metinleri."""
        parts = []
        selected = {p.get("key"): p for p in form_data.get("protective_measures", [])}
        if not selected:
            return parts

        roles = self._other_role_tokens(form_data)
        tahliye_secili = False
        combined_tahliye_yurtdisi = False

        if "tutukluluk" in selected:
            option = str(selected["tutukluluk"].get("option", "Tutukluluk Devam Kararı")).strip()
            if option == "Hükmen Tutukluluk Kararı":
                text = self.template_registry.render(
                    "koruma_tedbirleri/tutukluluk/hukmen_tutuklama/v1",
                    {"[Sanığın]": roles["Sanigin"], "[sanığın]": roles["sanigin"]},
                    fallback=(
                        "[Sanığın] mahkumiyetine konu suçun vasıf ve mahiyeti, mevcut delil durumu, hükmolunan ceza miktarı, "
                        "<span style=\"color: #dc2626;\">atılı suçun CMK'nın 100/3. maddesinde belirtilen tutuklama nedeni varsayılan suçlarda olması,</span> "
                        "[sanığın] kaçma şüphesinin bulunması, adli kontrol hükümlerinin yetersiz kalacağı ve hükmen tutuklama "
                        "tedbirinin ölçülü olduğu anlaşılmakla, 5271 sayılı CMK'nın 100 ve 101. maddeleri gereğince "
                        "<b>HÜKMEN TUTUKLANMASINA,</b>"
                    ),
                )
                desc = "Hükmen Tutukluluk Kararı"
            elif option in {"Tahliye", "Tahliye ve Yurtdışı Adli Kontrol"}:
                tahliye_secili = True
                combined_tahliye_yurtdisi = option == "Tahliye ve Yurtdışı Adli Kontrol"
                text = self.template_registry.render(
                    "koruma_tedbirleri/tutukluluk/tahliye/v1",
                    {"[Sanığın]": roles["Sanigin"]},
                    fallback=(
                        "[Sanığın] mevcut delil durumu, tutuklu kaldığı süre ve tutuklama tedbirinin ölçülülüğü birlikte "
                        "değerlendirilerek, 5271 sayılı CMK'nın 104/2 maddesi gereğince <b>TAHLİYESİNE,</b> başka suçtan "
                        "tutuklu veya hükümlü değilse derhal salıverilmesine,"
                    ),
                )
                desc = "Tahliye"
            else:
                text = self.template_registry.render(
                    "koruma_tedbirleri/tutukluluk/devam/v1",
                    {"[Sanığın]": roles["Sanigin"], "[sanığın]": roles["sanigin"]},
                    fallback=(
                        "[Sanığa] yüklenen suçun niteliği, mevcut delil durumu, dosya kapsamındaki bilgi ve belge içerikleri, "
                        "atılı suç bakımından kuvvetli suç şüphesinin varlığını gösteren somut deliller, "
                        "<span style=\"color: #dc2626;\">atılı suçun CMK'nın 100/3. maddesinde belirtilen tutuklama nedeni varsayılan suçlarda olması,</span> [sanığın] kaçma "
                        "şüphesi, adli kontrol hükümlerinin yetersiz kalacağı ve tutuklama tedbirinin ölçülü olduğu "
                        "anlaşıldığından, 5271 sayılı CMK'nın 100 ve devamı maddeleri gereğince <b>TUTUKLULUK HALİNİN "
                        "DEVAMINA,</b>"
                    ),
                )
                text = text.replace("[Sanığa]", roles["Saniga"])
                desc = "Tutukluluk Devam Kararı"

            parts.append({"type": "protective", "text": text, "description": desc})

            if option == "Hükmen Tutukluluk Kararı":
                yakin_text = self.template_registry.render(
                    "koruma_tedbirleri/tutukluluk/hukmen_tutuklama/yakina_bildirim/v1",
                    {},
                    fallback="CMK'nın 107/1. maddesi uyarınca sanığın hükmen tutuklanmasına ilişkin kararın yakınlarına derhal bildirilmesi için ilgili kolluk birimine yazı yazılmasına,",
                )
                yakin_text = yakin_text.replace("Sanığın", roles["Sanigin"]).replace("sanığın", roles["sanigin"])
                muzekkere_text = self.template_registry.render(
                    "koruma_tedbirleri/tutukluluk/hukmen_tutuklama/muzekkere/v1",
                    {},
                    fallback="Sanık hakkında yeteri kadar <b>tutuklama müzekkeresi düzenlenmesine,</b>",
                )
                muzekkere_text = muzekkere_text.replace("Sanık", roles["Sanik"]).replace("sanık", roles["sanik"])
                itiraz_text = self.template_registry.render(
                    "koruma_tedbirleri/tutukluluk/hukmen_tutuklama/itiraz/v1",
                    {},
                    fallback=(
                        "Hükmen tutuklama kararına karşı, kararın öğrenilmesinden itibaren <b>2 hafta</b> içinde mahkememize "
                        "verilecek bir dilekçe verilmesi veya zabıt kâtibine bir beyanda bulunulması ve bu beyanın tutanağa "
                        "geçirilip hâkime onaylatılması suretiyle, cezaevinde tutuklu ya da hükümlü bulunanlar için tutuklu "
                        "bulunduğu ceza infaz kurumu ve tutukevi müdürüne beyanda bulunmak suretiyle veya bu hususta bir "
                        "dilekçe vererek <b>...... Ağır Ceza Mahkemesi'ne itiraz</b> edilebileceğine,"
                    ),
                )
                parts.append({"type": "protective", "text": itiraz_text, "description": "Hükmen Tutuklama İtiraz"})
                parts.append({"type": "protective", "text": yakin_text, "description": "Hükmen Tutuklama Bildirim"})
                parts.append({"type": "protective", "text": muzekkere_text, "description": "Hükmen Tutuklama Müzekkere"})
                hukum_ozeti_text = self.template_registry.render(
                    "koruma_tedbirleri/tutukluluk/hukum_ozeti/v1",
                    {"[Sanık]": roles["Sanik"]},
                    fallback="[Sanık] hakkında <b>hüküm özeti</b> düzenlenerek hüküm özetinin <b>Cumhuriyet Başsavcılığına gönderilmesine,</b>",
                )
                parts.append({"type": "protective", "text": hukum_ozeti_text, "description": "Hüküm Özeti"})
            elif option == "Tutukluluk Devam Kararı":
                yakin_text = self.template_registry.render(
                    "koruma_tedbirleri/tutukluluk/devam/yakina_bildirim/v1",
                    {},
                    fallback="CMK'nın 107/1. maddesi uyarınca sanığın tutukluluk halinin devamına ilişkin kararın yakınlarına derhal bildirilmesi için ilgili kolluk birimine yazı yazılmasına,",
                )
                yakin_text = yakin_text.replace("Sanığın", roles["Sanigin"]).replace("sanığın", roles["sanigin"])
                itiraz_text = self.template_registry.render(
                    "koruma_tedbirleri/tutukluluk/devam/itiraz/v1",
                    {},
                    fallback=(
                        "Tutukluluk halinin devamına ilişkin karara, kararın öğrenilmesinden itibaren <b>2 hafta</b> içinde "
                        "mahkememize verilecek bir dilekçe verilmesi veya zabıt kâtibine bir beyanda bulunulması ve bu "
                        "beyanın tutanağa geçirilip hâkime onaylatılması suretiyle, cezaevinde tutuklu ya da hükümlü "
                        "bulunanlar için tutuklu bulunduğu ceza infaz kurumu ve tutukevi müdürüne beyanda bulunmak suretiyle "
                        "veya bu hususta bir dilekçe vererek <b>...... Ağır Ceza Mahkemesi'ne itiraz</b> edilebileceğine,"
                    ),
                )
                parts.append({"type": "protective", "text": itiraz_text, "description": "Tutukluluk Devamı İtiraz"})
                parts.append({"type": "protective", "text": yakin_text, "description": "Tutukluluk Devamı Bildirim"})
                hukum_ozeti_text = self.template_registry.render(
                    "koruma_tedbirleri/tutukluluk/hukum_ozeti/v1",
                    {"[Sanık]": roles["Sanik"]},
                    fallback="[Sanık] hakkında <b>hüküm özeti</b> düzenlenerek hüküm özetinin <b>Cumhuriyet Başsavcılığına gönderilmesine,</b>",
                )
                parts.append({"type": "protective", "text": hukum_ozeti_text, "description": "Hüküm Özeti"})
            elif option == "Tahliye":
                tahliye_itiraz_text = self.template_registry.render(
                    "koruma_tedbirleri/tutukluluk/tahliye/itiraz/v1",
                    {},
                    fallback=(
                        "Tahliyeye ilişkin karara, kararın öğrenilmesinden itibaren <b>2 hafta</b> içinde mahkememize verilecek bir "
                        "dilekçe verilmesi veya zabıt katibine bir beyanda bulunulması ve bu beyanın tutanağa geçirilip hakime "
                        "onaylatılması suretiyle, cezaevinde tutuklu ya da hükümlü bulunanlar için tutuklu bulunduğu ceza infaz "
                        "kurumu ve tutukevi müdürüne beyanda bulunmak suretiyle veya bu hususta bir dilekçe vererek "
                        "<b>...... Ağır Ceza Mahkemesi'ne itiraz</b> edilebileceğine,"
                    ),
                )
                tahliye_bildirim_text = self.template_registry.render(
                    "koruma_tedbirleri/tutukluluk/tahliye/bildirim/v1",
                    {},
                    fallback="Tahliyeye ilişkin karardan ilgili Cumhuriyet Başsavcılığı İlamat ve İnfaz Bürosu'na bilgi verilmesine,",
                )
                parts.append({"type": "protective", "text": tahliye_itiraz_text, "description": "Tahliye İtiraz"})
                parts.append({"type": "protective", "text": tahliye_bildirim_text, "description": "Tahliye Bildirim"})

        if "adli_kontrol" in selected or combined_tahliye_yurtdisi:
            adli_info = selected.get("adli_kontrol", {}) if isinstance(selected.get("adli_kontrol", {}), dict) else {}
            options = list(adli_info.get("options", []) or [])
            if combined_tahliye_yurtdisi and not any(str(opt.get("key", "")).strip() == "yurt_disina_cikamamak" for opt in options):
                options.insert(0, {"key": "yurt_disina_cikamamak", "label": "Yurt dışına çıkamamak"})
            mode_text = str(adli_info.get("mode", "Adli Tedbir Devamına")).strip()
            is_konulma = combined_tahliye_yurtdisi or ("Konulmasına" in mode_text)
            intro_word = "uygulanmasına" if is_konulma else "devamına"
            mapping = {
                "yurt_disina_cikamamak": (
                    "yurt_disina_cikamamak",
                    "109/3-a",
                    "yurt dışına çıkamamak",
                ),
                "belirli_yerlere_basvurmak": (
                    "belirli_yerlere_basvurmak",
                    "109/3-b",
                    "haftada bir gün pazar günleri saat 08.00 - 24.00 arasında İMZA ATMAK SURETİ İLE",
                ),
                "cagrilara_ve_kontrol_tedbirlerine_uymak": (
                    "cagrilara_ve_kontrol_tedbirlerine_uymak",
                    "109/3-c",
                    "çağrılara ve belirlenen kontrol tedbirlerine uymak",
                ),
                "tasit_kullanamamak": (
                    "tasit_kullanamamak",
                    "109/3-d",
                    "taşıt kullanamamak ve gerektiğinde sürücü belgesini teslim etmek",
                ),
                "tedavi_veya_muayene": (
                    "tedavi_veya_muayene",
                    "109/3-e",
                    "tedavi veya muayene tedbirine tâbi olmak",
                ),
                "guvence_miktari_yatirmak": (
                    "guvence_miktari_yatirmak",
                    "109/3-f",
                    "hâkimce belirlenecek güvence miktarını yatırmak",
                ),
                "silah_bulunduramamak": (
                    "silah_bulunduramamak",
                    "109/3-g",
                    "silâh bulunduramamak veya taşıyamamak",
                ),
                "magdur_haklari_icin_guvence": (
                    "magdur_haklari_icin_guvence",
                    "109/3-h",
                    "mağdurun haklarını güvence altına almak üzere aynî veya kişisel güvence göstermek",
                ),
                "aile_yukumlulukleri_nafaka_guvencesi": (
                    "aile_yukumlulukleri_nafaka_guvencesi",
                    "109/3-ı",
                    "aile yükümlülüklerini yerine getireceğine ve nafakayı düzenli ödeyeceğine dair güvence vermek",
                ),
                "konutunu_terk_etmemek": (
                    "konutunu_terk_etmemek",
                    "109/3-j",
                    "konutunu terk etmemek",
                ),
                "yerlesim_bolgesini_terk_etmemek": (
                    "yerlesim_bolgesini_terk_etmemek",
                    "109/3-k",
                    "belirli bir yerleşim bölgesini terk etmemek",
                ),
                "belirlenen_yerlere_gitmemek": (
                    "belirlenen_yerlere_gitmemek",
                    "109/3-l",
                    "belirlenen yer veya bölgelere gitmemek",
                ),
            }
            adli_intro_template = (
                "[Sanığa] yüklenen suçun niteliği, mevcut delil durumu, dosya kapsamındaki bilgi ve belge içerikleri, "
                "atılı suç bakımından kuvvetli suç şüphesinin varlığını gösteren somut deliller, "
                "[sanığın] kaçma şüphesi ve 100 üncü maddede belirtilen diğer tutuklama sebeplerinin varlığı ve "
                "adli kontrol tedbirinin ölçülü olduğu anlaşıldığından, "
            )

            lines = []
            for opt in options:
                opt_key = str(opt.get("key", "")).strip()
                if opt_key not in mapping:
                    continue
                template_key, code, measure_text = mapping[opt_key]
                if is_konulma:
                    template_id = f"koruma_tedbirleri/adli_kontrol/tam_metin/uygulama/{template_key}/v1"
                    result_text = (
                        "<b>ADLİ KONTROL ALTINA ALINMASINA,</b>"
                        if opt_key == "belirli_yerlere_basvurmak"
                        else "şeklinde <b>ADLİ KONTROL TEDBİRİ UYGULANMASINA,</b>"
                    )
                else:
                    template_id = f"koruma_tedbirleri/adli_kontrol/tam_metin/devam/{template_key}/v1"
                    result_text = (
                        "<b>ADLİ KONTROL TEDBİRİNİN DEVAMINA,</b>"
                        if opt_key == "belirli_yerlere_basvurmak"
                        else "şeklindeki <b>ADLİ KONTROL TEDBİRİNİN DEVAMINA,</b>"
                    )
                fallback = (
                    f"{adli_intro_template}"
                    f"CMK'nın <b>{code}</b> maddesi uyarınca <b>{measure_text}</b> {result_text}"
                )
                variables = {
                    "[Sanığa]": roles["Saniga"],
                    "[sanığın]": roles["sanigin"],
                }
                rendered_line = self.template_registry.render(template_id, variables, fallback=fallback)
                lines.append(rendered_line)

            if len(lines) == 1:
                parts.append({"type": "protective", "text": lines[0], "description": "Adli Kontrol"})
            elif len(lines) > 1:
                labeled = []
                for idx, line in enumerate(lines):
                    label = chr(ord("a") + idx) + ")"
                    labeled.append(f"{label} {line}")
                parts.append({"type": "protective", "text": "<br>".join(labeled), "description": "Adli Kontrol"})

            if lines:
                if combined_tahliye_yurtdisi:
                    objection_text = self.template_registry.render(
                        "koruma_tedbirleri/tutukluluk/tahliye_ve_adli_kontrol/itiraz/v1",
                        {},
                        fallback=(
                            "Tahliye ve adli kontrol tedbirinin uygulanmasına ilişkin karara, kararın öğrenilmesinden itibaren <b>2 hafta</b> içinde "
                            "mahkememize verilecek bir dilekçe verilmesi veya zabıt katibine bir beyanda bulunulması ve bu beyanın tutanağa geçirilip "
                            "hakime onaylatılması suretiyle, cezaevinde tutuklu ya da hükümlü bulunanlar için tutuklu bulunduğu ceza infaz kurumu ve "
                            "tutukevi müdürüne beyanda bulunmak suretiyle veya bu hususta bir dilekçe vererek <b>...... Ağır Ceza Mahkemesi'ne itiraz</b> "
                            "edilebileceğine,"
                        ),
                    )
                    notify_text = self.template_registry.render(
                        "koruma_tedbirleri/tutukluluk/tahliye_ve_adli_kontrol/bildirim/v1",
                        {},
                        fallback="Tahliye ve adli kontrol tedbirinin uygulanmasına ilişkin karardan ilgili Cumhuriyet Başsavcılığı İlamat ve İnfaz Bürosu'na bilgi verilmesine,",
                    )
                    objection_desc = "Tahliye ve Adli Kontrol İtiraz"
                    notify_desc = "Tahliye ve Adli Kontrol Bildirim"
                else:
                    objection_text = self.template_registry.render(
                        f"koruma_tedbirleri/adli_kontrol/itiraz/{'uygulama' if is_konulma else 'devam'}/v1",
                        {},
                        fallback=(
                            f"Adli kontrol tedbirinin {intro_word} ilişkin karara, kararın öğrenilmesinden itibaren <b>2 hafta</b> içinde "
                            "mahkememize verilecek bir dilekçe verilmesi veya zabıt kâtibine bir beyanda bulunulması ve bu "
                            "beyanın tutanağa geçirilip hakime onaylatılması suretiyle, cezaevinde tutuklu ya da hükümlü "
                            "bulunanlar için tutuklu bulunduğu ceza infaz kurumu ve tutukevi müdürüne beyanda bulunmak suretiyle "
                            "veya bu hususta bir dilekçe vererek <b>...... Ağır Ceza Mahkemesi'ne itiraz</b> edilebileceğine,"
                        ),
                    )
                    notify_text = self.template_registry.render(
                        f"koruma_tedbirleri/adli_kontrol/bildirim/{'uygulama' if is_konulma else 'devam'}/v1",
                        {},
                        fallback=f"Adli kontrol tedbirinin {intro_word} ilişkin karardan ilgili Cumhuriyet Başsavcılığı İlamat ve İnfaz Bürosu'na bilgi verilmesine,",
                    )
                    objection_desc = "Adli Kontrol İtiraz"
                    notify_desc = "Adli Kontrol Bildirim"
                warning_text = self.template_registry.render(
                    "koruma_tedbirleri/adli_kontrol/112_ihtar/v1",
                    {"[sanık]": roles["sanik"]},
                    fallback="CMK'nun 112. maddesi uyarınca adlî kontrol hükümlerini isteyerek yerine getirmediği takdirde [sanık] hakkında yetkili merci tarafından hemen tutuklama kararı verilebileceğinin ihtarına <span style=\"color: #2563eb;\">(edildi)</span>,",
                )
                warning_text = self.apply_child_actor_roles(warning_text, form_data)
                parts.append({"type": "protective", "text": objection_text, "description": objection_desc})
                parts.append({"type": "protective", "text": notify_text, "description": notify_desc})
                parts.append({"type": "protective", "text": warning_text, "description": "Adli Kontrol İhtar"})

        return parts

    def build_kanun_yollari_parts(self, form_data):
        """Kanun yolları metnini üret."""
        info = form_data.get("kanun_yollari", {}) or {}
        if not info.get("enabled"):
            return []
        court = info.get("court", "Asliye Ceza Mahkemesi")
        option = info.get("option", "İstinaf")
        key = ("agir" if "Ağır" in court else "asliye", option)

        mapping = {
            ("asliye", "İstinaf"): "Gerekçeli kararın tebliğden itibaren 2 hafta içerisinde, mahkememiz kalemine müracaatla zabıt katibine beyanla düzenlenecek tutanak veya dilekçe ile cezaevinde bulananlar yönünden aynı süre içerisinde tutuklu bulunduğu ceza infaz kurumu ve tutukevi müdürüne beyanda bulunmak suretiyle veya bu hususta bir dilekçe vererek <b>….. Bölge Adliye Mahkemesi'ne istinaf</b> başvurusunda bulunabileceğine ilişkin Cumhuriyet Savcısı huzurunda mütalaaya uygun olarak verilen karar açıkça okunup anlatıldı.",
            ("asliye", "Temyiz"): "Gerekçeli kararın tebliğden itibaren 2 hafta içerisinde, mahkememiz kalemine müracaatla zabıt katibine beyanla düzenlenecek tutanak veya dilekçe ile cezaevinde bulananlar yönünden aynı süre içerisinde tutuklu bulunduğu ceza infaz kurumu ve tutukevi müdürüne beyanda bulunmak suretiyle veya bu hususta bir dilekçe vererek <b>Yargıtay’a temyiz</b> başvurusunda bulunabileceğine ilişkin Cumhuriyet Savcısı huzurunda mütalaaya uygun olarak verilen karar açıkça okunup anlatıldı.",
            ("asliye", "İtiraz"): "Dair, kararın <b>öğrenildiği günden</b> itibaren <b>2 hafta</b> içinde Mahkememize veya bulunulan yer Asliye Ceza Mahkemesine yahut cezaevi idaresine verilecek bir dilekçe ile veya zabıt katibine beyanda bulunulup tutanağa geçirilmek ve tutanağın hakime onaylatılması yahut cezaevi katibine beyanda bulunup tutanağa geçirilmesi kaydıyla Cumhuriyet Savcısı huzurunda mütalaaya uygun olarak ………… Ağır Ceza Mahkemesi nezdinde <b>itiraz</b> kanun yoluna başvurulabileceklerine, yasal süresi içerisinde itiraz kanun yoluna başvurulmadığı takdirde hükmün bu şekilde kesinleştirilerek infazının yapılacağına dair karar verilerek okunup usulen anlatıldı.",
            ("asliye", "İtiraz ve İstinaf"): "Dair, Mahkememize veya bulunulan yer Asliye Ceza Mahkemesine yahut cezaevi idaresine verilecek bir dilekçe ile veya zabıt katibine beyanda bulunulup tutanağa geçirilmek ve tutanağın hakime onaylatılması yahut cezaevi katibine beyanda bulunup tutanağa geçirilmesi kaydıyla ……………. hükmü yönünden kararın <b>öğrenildiği günden</b> itibaren <b>2 hafta</b> içinde ………………… Ağır Ceza Mahkemesi nezdinde <b>itiraz</b> kanun yoluna, diğer hükümler yönünden ise gerekçeli kararın tebliğden itibaren <b>2 hafta</b> içinde <b>……. Bölge Adliye Mahkemesi'nde İSTİNAF</b> kanun yoluna başvurulabileceklerine, yasal süresi içerisinde itiraz ve istinaf kanun yoluna başvurulmadığı takdirde hükmün bu şekilde kesinleştirilerek infazının yapılacağına dair Cumhuriyet Savcısının mütalaasına uygun olarak karar verilerek okunup usulen anlatıldı.",
            ("asliye", "BYU"): "Dair, BYU seçeneği yönünden kanun yolu metni tanımlanacaktır.",
            ("asliye", "Kesin"): "Dair; Cumhuriyet Savcısının huzurunda doğrudan verilen adli para cezası yönünden cezanın miktarı ve mahiyeti gereği 5271 sayılı CMK'nın 272/3-a maddesi uyarınca <b>KESİN OLMAKLA</b> verilen karar açıkça okunup anlatıldı.",
            ("asliye", "Kesin ve İstinaf"): "Dair, iddia makamının huzuru ile <b>……………..</b> hükmü yönünden 5271 sayılı CMK’nın 272/3-a maddesi gereğince <b>KESİN</b> olmak üzere; diğer kararlar yönünden kararın <b>tebliğinden</b> itibaren <b>2 hafta</b> içinde Mahkememize veya bulunulan yer Asliye Ceza Mahkemesine yahut cezaevi idaresine verilecek bir dilekçe ile veya zabıt katibine beyanda bulunulup tutanağa geçirilmek ve tutanağın hakime onaylatılması yahut cezaevi katibine beyanda bulunup tutanağa geçirilmesi kaydıyla Cumhuriyet Savcısının mütalaasına uygun olarak <b>……. Bölge Adliye Mahkemesi'nde İSTİNAF</b> kanun yoluna başvurulabileceklerine, yasal süresi içerisinde istinaf kanun yoluna başvurulmadığı takdirde hükmün bu şekilde kesinleştirilerek infazının yapılacağına dair karar verilerek okunup usulen anlatıldı.",
            ("asliye", "Kesin ve İtiraz"): "Dair, iddia makamının huzuru ile <b>……………..</b> hükmü yönünden 5271 sayılı CMK’nın 272/3-a maddesi gereğince <b>KESİN</b> olmak üzere; diğer kararlar yönünden kararın <b>öğrenildiği günden</b> itibaren <b>2 hafta</b> içinde Mahkememize veya bulunulan yer Asliye Ceza Mahkemesine yahut cezaevi idaresine verilecek bir dilekçe ile veya zabıt katibine beyanda bulunulup tutanağa geçirilmek ve tutanağın hakime onaylatılması yahut cezaevi katibine beyanda bulunup tutanağa geçirilmesi kaydıyla Cumhuriyet Savcısı huzurunda mütalaaya uygun olarak ………… Ağır Ceza Mahkemesi nezdinde <b>itiraz</b> kanun yoluna başvurulabileceklerine, yasal süresi içerisinde itiraz kanun yoluna başvurulmadığı takdirde hükmün bu şekilde kesinleştirilerek infazının yapılacağına dair karar verilerek okunup usulen anlatıldı.",
            ("agir", "İstinaf"): "Gerekçeli kararın tebliğden itibaren 2 hafta içerisinde, mahkememiz kalemine müracaatla zabıt katibine beyanla düzenlenecek tutanak veya dilekçe ile cezaevinde bulananlar yönünden aynı süre içerisinde tutuklu bulunduğu ceza infaz kurumu ve tutukevi müdürüne beyanda bulunmak suretiyle veya bu hususta bir dilekçe vererek <b>….. Bölge Adliye Mahkemesi'ne istinaf</b> başvurusunda bulunabileceğine ilişkin Cumhuriyet Savcısı huzurunda mütalaaya uygun olarak oybirliğiyle verilen karar açıkça okunup anlatıldı.",
            ("agir", "Temyiz"): "Gerekçeli kararın tebliğden itibaren 2 hafta içerisinde, mahkememiz kalemine müracaatla zabıt katibine beyanla düzenlenecek tutanak veya dilekçe ile cezaevinde bulananlar yönünden aynı süre içerisinde tutuklu bulunduğu ceza infaz kurumu ve tutukevi müdürüne beyanda bulunmak suretiyle veya bu hususta bir dilekçe vererek <b>Yargıtay’a temyiz</b> başvurusunda bulunabileceğine ilişkin Cumhuriyet Savcısı huzurunda mütalaaya uygun olarak oybirliğiyle verilen karar açıkça okunup anlatıldı.",
            ("agir", "Re'sen"): "Dair, CMK’nın 272/1. maddesi gereğince <b>re’sen istinaf</b> kanun yoluna tabi olarak ve ayrıca mahkememiz kalemine müracaatla zabıt katibine beyanla düzenlenecek tutanak veya dilekçe ile cezaevinde bulunanlar yönünden aynı süre içerisinde tutuklu bulunduğu ceza infaz kurumu ve tutukevi müdürüne beyanda bulunmak suretiyle veya bu hususta bir dilekçe vererek <b>….. Bölge Adliye Mahkemesi'ne istinaf</b> başvurusunda bulunabileceğine ilişkin Cumhuriyet Savcısı huzurunda mütalaaya uygun olarak oybirliğiyle verilen karar açıkça okunup anlatıldı.",
            ("agir", "Re'sen ve İstinaf"): "Dair, <b>……………….</b> hükmü yönünden CMK’nın 272/1. maddesi gereğince <b>re’sen istinaf</b> kanun yoluna tabi olarak, diğer hükümler yönünden ise gerekçeli kararın <b>tebliğden</b> itibaren <b>2 hafta</b> içerisinde, mahkememiz kalemine müracaatla zabıt katibine beyanla düzenlenecek tutanak veya dilekçe ile cezaevinde bulunanlar yönünden aynı süre içerisinde bulunduğu ceza infaz kurumu ve tutukevi müdürüne beyanda bulunmak suretiyle veya bu hususta bir dilekçe vererek <b>….. Bölge Adliye Mahkemesi'ne istinaf</b> başvurusunda bulunabileceğine ilişkin Cumhuriyet Savcısı huzurunda mütalaaya uygun olarak oybirliğiyle verilen karar açıkça okunup anlatıldı.",
            ("agir", "Kesin"): "Dair, Cumhuriyet Savcısının huzurunda doğrudan verilen adli para cezası yönünden cezanın miktarı ve mahiyeti gereği 5271 sayılı CMK'nın 272/3-a maddesi uyarınca <b>KESİN OLMAKLA</b> oybirliğiyle verilen karar açıkça okunup anlatıldı.",
            ("agir", "Kesin ve İstinaf"): "Dair, Cumhuriyet Savcısının huzurunda <b>……………….</b> suçundan doğrudan verilen adli para cezası yönünden cezanın miktarı ve mahiyeti gereği 5271 sayılı CMK'nın 272/3-a maddesi uyarınca <b>KESİN</b>, diğer hükümler yönünden ise gerekçeli kararın <b>tebliğden</b> itibaren <b>2 hafta</b> içerisinde, mahkememiz kalemine müracaatla zabıt katibine beyanla düzenlenecek tutanak veya dilekçe ile cezaevinde bulunanlar yönünden aynı süre içerisinde bulunduğu ceza infaz kurumu ve tutukevi müdürüne beyanda bulunmak suretiyle veya bu hususta bir dilekçe vererek <b>….. Bölge Adliye Mahkemesi'ne istinaf</b> başvurusunda bulunabileceğine ilişkin Cumhuriyet Savcısı huzurunda mütalaaya uygun olarak oybirliğiyle verilen karar açıkça okunup anlatıldı.",
        }

        text = mapping.get(key, mapping.get(("asliye", "İstinaf")))
        text = self.template_registry.render(
            f"kanun_yollari/{key[0]}/{key[1].lower().replace(' ', '_')}/v2",
            {},
            fallback=text,
        )
        text = self._highlight_kanun_yollari_mutalaa(text)
        return [{
            "type": "kanun_yollari",
            "text": text,
            "description": "Kanun Yolları",
            "numbered": False,
        }]

    def _highlight_kanun_yollari_mutalaa(self, text):
        """Kanun yollarında mütalaa uygunluk ifadelerini kırmızıya boya."""
        s = str(text or "")
        patterns = [
            r"mütalaaya uygun",
            r"mütalaasına uygun",
        ]
        for pat in patterns:
            s = re.sub(
                pat,
                r'<span style="color: #dc2626;">\g<0></span>',
                s,
                flags=re.IGNORECASE,
            )
        return s

    def _hagb_child_direction_measure_text(self, measure_key):
        """HAGB çocuk yönlendirme tedbirini hüküm satırına çevir."""
        prefix = (
            "7593 sayılı Kanun'un 08/08/2026 tarih ve 12. maddesi ile eklenen 5395 sayılı Kanun'un 23/2. maddesi "
            "yollamasıyla adli süreçteki çocuk hakkında 5395 sayılı Kanun'un 5/A maddesindeki yönlendirme tedbirlerinden "
        )
        measures = {
            "sosyal_toplumsal": (
                "diger_hukumler/hagb/yonlendirme_tedbirleri/sosyal_toplumsal/v1",
                "<b>sosyal ve toplumsal hizmetler tedbiri kapsamında;</b> spor kulüpleri, gençlik merkezleri, spor tesisleri "
                "ile ilgili kamu kurum ve kuruluşlarında, Gençlik ve Spor Bakanlığı, Kültür ve Turizm Bakanlığı ile "
                "yerel yönetimler tarafından yerine getirilmek üzere psikososyal gelişimine katkı sağlayacak görevlerde "
                "20 saat süreyle görev almasına,"
            ),
            "dijital_risk": (
                "diger_hukumler/hagb/yonlendirme_tedbirleri/dijital_risk/v1",
                "<b>dijital risklerden korunma tedbiri kapsamında;</b> kullandığı telefon cihazı, telefon hattı veya her türlü "
                "bilgisayar, tablet ve benzeri dijital cihazı bildirerek cihazın tedbir kararından sonraki hareketlerini "
                "3 ay süreyle Bilgi Teknolojileri ve İletişim Kurumu ile Siber Güvenlik Başkanlığı tarafından çeşitli "
                "takip yazılımlarıyla ilgili kurum denetimine açmasına, riskli olarak tanımlı bazı dijital mecralar, "
                "uygulamalar ve dijital platformlara erişimin engellenmesine,"
            ),
            "kitap_kutuphane": (
                "diger_hukumler/hagb/yonlendirme_tedbirleri/kitap_kutuphane/v1",
                "<b>kitap ve kütüphane tedbiri kapsamında;</b> kütüphane ve okuma salonu gibi yerlerde Kültür ve Turizm "
                "Bakanlığı, Milli Eğitim Bakanlığı, üniversiteler ile yerel yönetimler tarafından yerine getirilmek "
                "üzere psikososyal gelişimine katkı sağlayacak görevlerde 20 saat süreyle görev almasına veya bu "
                "kuruluşların yetkililerince belirlenen eserleri okumasına,"
            ),
            "cevre": (
                "diger_hukumler/hagb/yonlendirme_tedbirleri/cevre/v1",
                "<b>çevreye saygı ve çevre temizliği tedbiri kapsamında;</b> Tarım ve Orman Bakanlığı, Çevre, Şehircilik ve "
                "İklim Değişikliği Bakanlığı, üniversiteler ile yerel yönetimler tarafından yerine getirilmek üzere "
                "park, bahçe, sahil gibi belirlenecek bir bölgede 20 saat süreyle çevre temizliği yapmasına, belirlenecek "
                "bitkilerin bakımı, ağaçlandırma ve çiçeklendirme faaliyetlerine katılmasına,"
            ),
            "bagimlilik": (
                "diger_hukumler/hagb/yonlendirme_tedbirleri/bagimlilik/v1",
                "<b>tütün, nikotin, alkol, kumar, uyuşturucu ve uyarıcı madde ile davranışsal bağımlılık tedbiri kapsamında;</b> "
                "Sağlık Bakanlığı, Aile ve Sosyal Hizmetler Bakanlığı ve Yeşilay tarafından yerine getirilmek üzere "
                "sağlığı için tehlike oluşturan bağımlılıklarının tedavi ve rehabilitasyonu için belirlenecek programları "
                "tamamlamasına,"
            ),
        }
        if measure_key not in measures:
            return ""
        template_id, measure_text = measures[measure_key]
        return self.template_registry.render(template_id, {}, fallback=prefix + measure_text)

    def append_shared_tail_parts(self, parts, form_data, penalty_result, include_auto_adli=True):
        """Tüm formlarda ortak son blokları ekle (tek kaynak)."""
        self._append_missing_tck_61_7_part(parts, penalty_result)
        self._force_tck_61_7_after_takdiri(parts)

        if include_auto_adli:
            parts.extend(self.build_auto_adli_para_cezasi_parts(form_data, penalty_result))

        other_parts = self.build_other_provision_parts(form_data, penalty_result)
        non_numbered_desc = {
            "Kazanılmış hak",
            "Seçenek Yaptırımlar",
            "Hak Yoksunluğu",
            "HAGB",
            "HAGB Yapma",
            "Erteleme",
            "Erteleme Yapma",
            "Tekerrür",
        }
        priority_order = {
            "Kazanılmış hak": 0,
            "Seçenek Yaptırımlar": 1,
            "Hak Yoksunluğu": 2,
            "HAGB": 3,
            "HAGB Yapma": 3,
            "Erteleme": 4,
            "Erteleme Yapma": 4,
            "Tekerrür": 5,
            "Cezada Mahsup": 6,
            "Eşya Müsaderesi": 7,
        }
        if other_parts:
            indexed = list(enumerate(other_parts))
            indexed.sort(key=lambda t: (priority_order.get(t[1].get("description", ""), 100), t[0]))
            other_parts = [p for _, p in indexed]
            for p in other_parts:
                desc = p.get("description", "")
                p["numbered"] = desc not in non_numbered_desc

        protective_parts = self.build_protective_measure_parts(form_data)
        if protective_parts:
            for idx, p in enumerate(protective_parts):
                p["numbered"] = idx == 0
        if protective_parts:
            insert_idx = next(
                (
                    idx for idx, p in enumerate(other_parts)
                    if p.get("description", "") in {"Cezada Mahsup", "Eşya Müsaderesi"}
                ),
                None,
            )
            if insert_idx is None:
                tekerrur_indexes = [
                    idx for idx, p in enumerate(other_parts)
                    if p.get("description", "") == "Tekerrür"
                ]
                insert_idx = tekerrur_indexes[-1] + 1 if tekerrur_indexes else len(other_parts)
            parts.extend(other_parts[:insert_idx])
            parts.extend(protective_parts)
            parts.extend(other_parts[insert_idx:])
        else:
            parts.extend(other_parts)
        parts.extend(self.build_litigation_cost_parts(form_data))
        parts.extend(self.build_kanun_yollari_parts(form_data))
        self._force_tck_61_7_after_takdiri(parts)
        return parts

    def _calculate_erteleme_denetim_suresi(self, penalty_result):
        """TCK 51/3 denetim süresi: 1 yıldan az, 3 yıldan fazla olamaz."""
        try:
            final_penalty = (penalty_result or {}).get("final_penalty", {}) if isinstance(penalty_result, dict) else {}
            years = int(final_penalty.get("years", 0) or 0)
            months = int(final_penalty.get("months", 0) or 0)
            days = int(final_penalty.get("days", 0) or 0)
            total_days = years * 365 + months * 30 + days
            if total_days <= 365:
                return "1 yıl"
            if total_days >= 3 * 365:
                return "3 yıl"
            rounded_months = months + (1 if days > 0 else 0)
            rounded_years = years + (rounded_months // 12)
            rounded_months = rounded_months % 12
            if rounded_years >= 3:
                return "3 yıl"
            parts = []
            if rounded_years:
                parts.append(f"{rounded_years} yıl")
            if rounded_months:
                parts.append(f"{rounded_months} ay")
            return " ".join(parts) or "1 yıl"
        except Exception:
            return "1 yıl"

    def _append_missing_tck_61_7_part(self, parts, penalty_result):
        """Sentetik TCK 61/7 adımını tüm override formlarda görünür kıl."""
        try:
            if any("Üst Sınır Denetimi (TCK 61/7)" in str(p.get("description", "")) for p in (parts or [])):
                return

            calculation_steps = (penalty_result or {}).get("calculation_steps", []) if isinstance(penalty_result, dict) else []
            target_step = None
            for step in calculation_steps[1:]:
                if "Üst Sınır Denetimi (TCK 61/7)" in str(step.get("description", "") or ""):
                    target_step = step
                    break
            if not target_step:
                return

            step_penalty = target_step.get("penalty", {}) or {}
            step_sentence = self.generate_provision_sentence(
                {
                    "key": "tck_61_7_ust_sinir",
                    "cap_years": str(step_penalty.get("years", 0)),
                },
                {"final_penalty": step_penalty},
            )
            if not step_sentence:
                return

            new_part = {
                "type": "provision",
                "text": step_sentence,
                "description": "Üst Sınır Denetimi (TCK 61/7)",
                "penalty": step_penalty.copy(),
            }

            insert_pos = len(parts)
            last_takdiri_idx = -1
            first_basit_idx = -1
            for idx, part in enumerate(parts):
                desc = str(part.get("description", ""))
                if "Takdiri İndirim" in desc:
                    last_takdiri_idx = idx
                if first_basit_idx < 0 and "Basit Yargılama Usulü" in desc:
                    first_basit_idx = idx

            if last_takdiri_idx >= 0:
                insert_pos = last_takdiri_idx + 1
            elif first_basit_idx >= 0:
                insert_pos = first_basit_idx

            parts.insert(insert_pos, new_part)
        except Exception as e:
            print(f"Hata: {e}")

    def _force_tck_61_7_after_takdiri(self, parts):
        """61/7 parçasını her koşulda Takdiri İndirim'den sonra konumlandır."""
        try:
            if not isinstance(parts, list) or not parts:
                return

            cap_parts = [p for p in parts if "Üst Sınır Denetimi (TCK 61/7)" in str(p.get("description", ""))]
            if not cap_parts:
                return

            remaining = [p for p in parts if "Üst Sınır Denetimi (TCK 61/7)" not in str(p.get("description", ""))]

            last_takdiri_idx = -1
            first_basit_idx = -1
            for idx, part in enumerate(remaining):
                desc = str(part.get("description", ""))
                if "Takdiri İndirim" in desc:
                    last_takdiri_idx = idx
                if first_basit_idx < 0 and "Basit Yargılama Usulü" in desc:
                    first_basit_idx = idx

            if last_takdiri_idx >= 0:
                insert_pos = last_takdiri_idx + 1
            elif first_basit_idx >= 0:
                insert_pos = first_basit_idx
            else:
                insert_pos = len(remaining)

            remaining[insert_pos:insert_pos] = cap_parts
            parts[:] = remaining
        except Exception as e:
            print(f"Hata: {e}")

    def apply_tck_61_7_manual_cap(self, steps, current_penalty):
        """Manuel step üreten formlar için TCK 61/7 tavanını uygula."""
        try:
            prison_days = (
                int(current_penalty.get("years", 0) or 0) * 360
                + int(current_penalty.get("months", 0) or 0) * 30
                + int(current_penalty.get("days", 0) or 0)
            )
            max_days = 30 * 360
            if prison_days <= max_days:
                return current_penalty

            capped_penalty = dict(current_penalty)
            capped_penalty["years"] = 30
            capped_penalty["months"] = 0
            capped_penalty["days"] = 0
            steps.append({
                "step": "Cap",
                "description": "Üst Sınır Denetimi (TCK 61/7)",
                "penalty": capped_penalty.copy(),
                "ratio": None,
            })
            return capped_penalty
        except Exception as e:
            print(f"Hata: {e}")
            return current_penalty

    def normalize_common_provision_part_order(self, parts):
        """
        Ortak hüküm parça sırası güvenliği:
        Takdiri indirim (veya uygulanmaması) her durumda TCK 61/7 ve
        Basit Yargılama Usulü'nden önce görünür.
        """
        ordered = list(parts or [])
        try:
            self._force_tck_61_7_after_takdiri(ordered)

            def _desc(part):
                return str((part or {}).get("description", ""))

            basit_parts = [p for p in ordered if "Basit Yargılama Usulü" in _desc(p)]
            cap_parts = [p for p in ordered if "Üst Sınır Denetimi (TCK 61/7)" in _desc(p)]
            if not basit_parts and not cap_parts:
                return ordered

            takdiri_exists = any("Takdiri İndirim" in _desc(p) for p in ordered)
            if not takdiri_exists:
                return ordered

            # Basit ve TCK 61/7 parçalarını çıkar
            ordered_core = [
                p for p in ordered
                if "Basit Yargılama Usulü" not in _desc(p)
                and "Üst Sınır Denetimi (TCK 61/7)" not in _desc(p)
            ]

            # Takdiri indirim(uygula/red) parçalarının sonrasına ekle
            insert_pos = -1
            for idx, p in enumerate(ordered_core):
                if "Takdiri İndirim" in _desc(p):
                    insert_pos = idx

            if insert_pos < 0:
                return ordered

            cursor = insert_pos + 1
            if cap_parts:
                ordered_core[cursor:cursor] = cap_parts
                cursor += len(cap_parts)
            if basit_parts:
                ordered_core[cursor:cursor] = basit_parts
            return ordered_core
        except Exception:
            return list(parts or [])


    def get_ordered_qualified_adjustments(self, qualified_circumstances):
        """Build qualified-circumstance adjustments as increase-first then decrease."""
        nitelik_by_code = {
            n.get("kod"): n for n in self.crime_data.get("nitelikli_haller", [])
            if isinstance(n, dict)
        }

        # 137/1-a ve 137/1-b birlikte seciliyse tek nitelikli hal adimi olarak uygula.
        merged_qualified = list(qualified_circumstances or [])
        code_set = {str(q.get("code", "")) for q in merged_qualified}
        if {"137/1-a", "137/1-b"}.issubset(code_set):
            merged_qualified = [q for q in merged_qualified if str(q.get("code", "")) not in {"137/1-a", "137/1-b"}]
            ratio_candidates = []
            for q in qualified_circumstances or []:
                if str(q.get("code", "")) in {"137/1-a", "137/1-b"}:
                    ratio_txt = str(q.get("ratio", "1/2")).strip() or "1/2"
                    ratio_candidates.append((self.calculator.parse_ratio(ratio_txt), ratio_txt))
            merged_ratio = "1/2"
            if ratio_candidates:
                merged_ratio = max(ratio_candidates, key=lambda t: t[0])[1]
            merged_qualified.append({
                "code": "137/1-a.b",
                "ratio": merged_ratio,
                "sub_options": []
            })

        # Suça özel ayar: birden fazla nitelikli hal tek adımda uygulansın.
        # Yalnızca tüm seçilenler aynı tipteyse (tamamı artırım ya da tamamı indirim)
        # tek adım üretilir; aksi durumda mevcut ayrık mantık korunur.
        if self.crime_data.get("nitelikli_haller_tek_adim", False) and len(merged_qualified) > 1:
            qual_types = []
            ratio_candidates = []
            for qual in merged_qualified:
                nitelik = nitelik_by_code.get(qual.get("code"), {})
                tip = str(nitelik.get("tip", "artırım")).strip().lower()
                qual_types.append("decrease" if tip == "indirim" else "increase")
                ratio_txt = str(qual.get("ratio", "")).strip()
                ratio_val = self.calculator.parse_ratio(ratio_txt)
                if ratio_val > 0:
                    ratio_candidates.append((ratio_val, ratio_txt))

            if qual_types and all(t == qual_types[0] for t in qual_types) and ratio_candidates:
                max_ratio_text = max(ratio_candidates, key=lambda t: t[0])[1]
                return [{
                    "type": qual_types[0],
                    "ratio": max_ratio_text,
                    "description": "Nitelikli hal (birleşik)"
                }]

        increases = []
        decreases = []
        for qual in merged_qualified:
            ratio_text = str(qual.get("ratio", "")).strip()
            ratio_val = self.calculator.parse_ratio(ratio_text)
            if ratio_val <= 0:
                continue

            nitelik = nitelik_by_code.get(qual.get("code"), {})
            if str(qual.get("code", "")) == "137/1-a.b":
                tip = "artırım"
            else:
                tip = str(nitelik.get("tip", "artırım")).lower()
            adjustment = {
                "type": "decrease" if tip == "indirim" else "increase",
                "ratio": ratio_text,
                "description": f"Nitelikli hal ({qual.get('code', '')})"
            }
            if adjustment["type"] == "increase":
                increases.append(adjustment)
            else:
                decreases.append(adjustment)

        return increases + decreases

    def get_ordered_common_provisions(self, common_provisions):
        """Order common provisions according to legal sequence (TCK 61/5)."""
        order_map = {
            "tesebbüs": 10,
            "tesebbus": 10,
            "istirak": 20,
            "iştirak": 20,
            "zincirleme_suc": 30,
            "haksiz_tahrik": 40,
            "yas_kucuklugu": 50,
            "akil_hastaligi": 60,
            "sahsi_sebepler": 70,
            "etkin_pismanlik_168": 75,
            "takdiri_indirim": 80,
            "basit_yargilama_usulu": 90,
        }
        return sorted(list(common_provisions or []), key=lambda p: order_map.get(p.get("key"), 999))

    def resolve_common_provision_adjustment(self, prov, prov_data):
        """Resolve adjustment type/ratio for a selected common provision."""
        adjustment_type = "decrease" if prov_data.get("tip", "indirim") == "indirim" else "increase"

        if prov.get("key") == "yas_kucuklugu":
            sub_option = str(prov.get("sub_option", ""))
            ratio = str(prov.get("ratio", "")).strip()
            if str(prov.get("tck_31_4_mode", "")) == "no_31_3":
                return {
                    "type": "no_change",
                    "ratio": "0",
                    "description": "Yaş Küçüklüğü Uygulanmaması (TCK 31/4)",
                }
            if not ratio:
                if str(prov.get("tck_31_4_mode", "")) == "apply_31_3":
                    ratio = self.get_ratio_default("common:yas_kucuklugu:TCK 31/3", "1/3")
                elif "12-15" in sub_option:
                    ratio = self.get_ratio_default("common:yas_kucuklugu:TCK 31/2", "1/2")
                elif "15-18" in sub_option:
                    ratio = self.get_ratio_default("common:yas_kucuklugu:TCK 31/3", "1/3")
                else:
                    ratio = self.get_ratio_default("common:yas_kucuklugu:TCK 31/3", "1/3")
        elif prov.get("key") == "etkin_pismanlik_168":
            sub_option = str(prov.get("sub_option", ""))
            crime = str(getattr(self, "crime_name", "") or "")
            if crime == "Yağma":
                ratio = "1/3" if "Kovuşturma" in sub_option else "1/2"
                description = "Etkin Pişmanlık (TCK 168) - 168/3"
            elif crime == "Karşılıksız Yararlanma":
                ratio = self.get_ratio_default("special:etkin_pismanlik_168_5", "2/3")
                description = "Etkin Pişmanlık (TCK 168) - 168/5"
            else:
                ratio = "1/2" if "Kovuşturma" in sub_option else "2/3"
                description = "Etkin Pişmanlık (TCK 168) - " + ("168/2" if "Kovuşturma" in sub_option else "168/1")
            return {
                "type": "decrease",
                "ratio": prov.get("ratio", ratio) or ratio,
                "description": description,
            }
        else:
            ratio = prov.get("ratio", prov_data.get("varsayilan_oran", "0"))

        return {
            "type": adjustment_type,
            "ratio": ratio,
            "description": prov_data.get("label", prov.get("key", ""))
        }

    def _get_yas_kucuklugu_cap_adjustment(self, prov):
        """TCK 31/2 ve 31/3 ikinci cümle hapis tavanlarını uygula."""
        try:
            sub_option = str(prov.get("sub_option", ""))
            if str(prov.get("tck_31_4_mode", "")) == "no_31_3":
                return None
            if str(prov.get("tck_31_4_mode", "")) == "apply_31_3":
                cap_code = "31/3-2.cümle"
                max_cfg = self.penalty_duration_registry.get_duration("Ortak Hükümler (Tüm Suçlar)", cap_code)
            elif "12-15" in sub_option or "31/2" in sub_option:
                cap_code = "31/2-2.cümle"
                max_cfg = self.penalty_duration_registry.get_duration("Ortak Hükümler (Tüm Suçlar)", cap_code)
            elif "15-18" in sub_option or "31/3" in sub_option:
                cap_code = "31/3-2.cümle"
                max_cfg = self.penalty_duration_registry.get_duration("Ortak Hükümler (Tüm Suçlar)", cap_code)
            else:
                return None

            max_years = int(max_cfg.get("yil", 0) or 0)
            max_months = int(max_cfg.get("ay", 0) or 0)
            max_days = int(max_cfg.get("gun", 0) or 0)
            if max_years <= 0 and max_months <= 0 and max_days <= 0:
                if cap_code == "31/2-2.cümle":
                    max_years = 9 if str(prov.get("yas_date_regime", "new")) == "new" else 7
                else:
                    max_years = 15 if str(prov.get("yas_date_regime", "new")) == "new" else 12
            elif str(prov.get("yas_date_regime", "new")) == "new":
                if cap_code == "31/2-2.cümle" and max_years == 7 and max_months == 0 and max_days == 0:
                    max_years = 9
                elif cap_code == "31/3-2.cümle" and max_years == 12 and max_months == 0 and max_days == 0:
                    max_years = 15

            return {
                "type": "cap_prison",
                "max_penalty": {"years": max_years, "months": max_months, "days": max_days},
                "description": f"Yaş Küçüklüğü Üst Sınır ({cap_code})",
                "yas_date_regime": str(prov.get("yas_date_regime", "new")),
            }
        except Exception:
            return None

    def _display_yas_kucuklugu_cap_code(self, cap_code):
        """Kullanıcıya görünen yaş küçüklüğü tavan referansını son cümle olarak yaz."""
        if str(cap_code) == "31/2-2.cümle":
            return "31/2-son cümle"
        if str(cap_code) == "31/3-2.cümle":
            return "31/3-son cümle"
        return str(cap_code or "")

    def _yas_kucuklugu_cap_years_for_display(self, raw_cap_code):
        """31/2 ve 31/3 üst sınır cümlesinde gösterilecek tavan yılı."""
        code = str(raw_cap_code or "").strip()
        if code in {"31/2-2.cümle", "31/2-son cümle"}:
            return 9 if self.is_yas_kucuklugu_new_regime() else 7
        if code in {"31/3-2.cümle", "31/3-son cümle"}:
            return 15 if self.is_yas_kucuklugu_new_regime() else 12
        return 0

    def _is_effective_yas_kucuklugu_cap_step(self, raw_cap_code, step_penalty):
        """Cap metnini yalnız gerçekten tavan uygulanmışsa üret."""
        code = str(raw_cap_code or "").strip()
        if code == "31/2-son cümle":
            code = "31/2-2.cümle"
        elif code == "31/3-son cümle":
            code = "31/3-2.cümle"

        if code not in {"31/2-2.cümle", "31/3-2.cümle"}:
            return False

        max_cfg = self.penalty_duration_registry.get_duration("Ortak Hükümler (Tüm Suçlar)", code) or {}
        max_years = int(max_cfg.get("yil", 0) or 0)
        max_months = int(max_cfg.get("ay", 0) or 0)
        max_days = int(max_cfg.get("gun", 0) or 0)
        if max_years <= 0 and max_months <= 0 and max_days <= 0:
            if code == "31/2-2.cümle":
                max_years = 9 if self.is_yas_kucuklugu_new_regime() else 7
            else:
                max_years = 15 if self.is_yas_kucuklugu_new_regime() else 12
        elif self.is_yas_kucuklugu_new_regime():
            if code == "31/2-2.cümle" and max_years == 7 and max_months == 0 and max_days == 0:
                max_years = 9
            elif code == "31/3-2.cümle" and max_years == 12 and max_months == 0 and max_days == 0:
                max_years = 15

        step_years = int((step_penalty or {}).get("years", 0) or 0)
        step_months = int((step_penalty or {}).get("months", 0) or 0)
        step_days = int((step_penalty or {}).get("days", 0) or 0)

        max_total = max_years * self.calculator.DAYS_PER_YEAR + max_months * self.calculator.DAYS_PER_MONTH + max_days
        step_total = step_years * self.calculator.DAYS_PER_YEAR + step_months * self.calculator.DAYS_PER_MONTH + step_days
        return max_total > 0 and step_total == max_total

    def _get_tck_61_7_cap_adjustment(self):
        """TCK 61/7 gereği süreli hapis cezası için 30 yıl tavanı."""
        return {
            "type": "cap_prison",
            "max_penalty": {"years": 30, "months": 0, "days": 0},
            "description": "Üst Sınır Denetimi (TCK 61/7)",
        }

    def _append_yas_kucuklugu_cap_part(self, parts, step_description, step_penalty):
        """Özel form akışlarında yaş küçüklüğü üst sınırı adımını metne düşür."""
        if "Yaş Küçüklüğü Üst Sınır" not in str(step_description or ""):
            return False

        cap_match = re.search(r"\(([^)]+)\)", str(step_description))
        cap_code = cap_match.group(1) if cap_match else ""
        if not self._is_effective_yas_kucuklugu_cap_step(cap_code, step_penalty):
            return False
        cap_years = self._yas_kucuklugu_cap_years_for_display(cap_code)
        if cap_years <= 0:
            return False
        sentence = self.generate_provision_sentence(
            {
                "key": "yas_kucuklugu_ust_sinir",
                "cap_code": self._display_yas_kucuklugu_cap_code(cap_code),
                "cap_years": str(cap_years),
            },
            {"final_penalty": step_penalty},
        )
        if sentence:
            parts.append({
                "type": "provision",
                "text": sentence,
                "description": step_description,
                "penalty": step_penalty.copy(),
            })
        return True

    def _is_matching_common_provision_step(self, prov, prov_data, step_description):
        """Ortak hüküm adımı eşleşmesini güvenli şekilde yap."""
        if not prov_data:
            return False
        if prov_data.get("label", "") not in str(step_description or ""):
            return False
        if (
            str((prov or {}).get("key", "")) == "yas_kucuklugu"
            and "Yaş Küçüklüğü Üst Sınır" in str(step_description or "")
        ):
            return False
        return True
        
    def calculate_penalty(self):
        """Cezayi hesapla - kanuni siraya gore."""
        try:
            form_data = self.get_form_data()
            base_penalty = form_data["penalty"]

            adjustments = []
            takdiri_selected = any(
                str(prov.get("key")) == "takdiri_indirim"
                for prov in form_data.get("common_provisions", [])
            )
            tck_61_7_inserted = False

            # 1) Olasi kast / bilincli taksir
            for intent in form_data["intent_provisions"]:
                adjustments.append({
                    "type": "decrease" if intent["adjustment_type"] == "indirim" else "increase",
                    "ratio": intent["ratio"],
                    "description": "Olası Kast" if intent["type"] == "olasi_kast" else "Bilinçli Taksir"
                })

            # 2) Nitelikli haller: once artirim, sonra indirim
            adjustments.extend(self.get_ordered_qualified_adjustments(form_data["qualified_circumstances"]))

            # 3) Ortak hukumler (kanuni sira)
            for prov in self.get_ordered_common_provisions(form_data["common_provisions"]):
                if prov["key"] == "basit_yargilama_usulu":
                    adjustments.append({
                        "type": "decrease",
                        "ratio": prov.get("ratio", "1/4"),
                        "description": "Basit Yargılama Usulü (CMK 251/3)"
                    })
                    continue

                prov_data = ORTAK_HUKUMLER.get(prov["key"], {})
                if not prov_data:
                    continue

                if prov["key"] == "takdiri_indirim":
                    sub_option = prov.get("sub_option", "")
                    if "Uygulanmasın" in sub_option:
                        if takdiri_selected and not tck_61_7_inserted:
                            adjustments.append(self._get_tck_61_7_cap_adjustment())
                            tck_61_7_inserted = True
                        continue
                    adjustments.append({
                        "type": "decrease",
                        "ratio": prov.get("ratio", self.get_ratio_default("common:takdiri_indirim", "1/6")),
                        "description": "Takdiri İndirim (TCK 62/1)"
                    })
                    if takdiri_selected and not tck_61_7_inserted:
                        adjustments.append(self._get_tck_61_7_cap_adjustment())
                        tck_61_7_inserted = True
                else:
                    if prov["key"] == "yas_kucuklugu":
                        if str(prov.get("tck_31_4_mode", "")) == "no_31_3":
                            continue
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
            return {
                "final_penalty": {"years": 0, "months": 0, "days": 0, "fine": 0},
                "calculation_steps": []
            }

    def generate_sentence_parts(self, form_data, penalty_result):
        """Hüküm parçalarını oluştur - DÜZELTME: Her adımda farklı ceza göster"""
        try:
            parts = []
            
            # calculation_steps'ten adım adım penalty'leri al
            calculation_steps = penalty_result.get("calculation_steps", [])
            
            # Temel suç cümlesi - ilk adımın penalty'sini kullan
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
            
            # Her adım için ayrı cümle oluştur (temel ceza adımını atla)
            for i, step in enumerate(calculation_steps[1:], 1):
                step_penalty = step["penalty"]
                step_description = step["description"]
                
                # Adım türüne göre cümle oluştur
                if "Olası Kast" in step_description or "Bilinçli Taksir" in step_description:
                    intent_data = {
                        "type": "olasi_kast" if "Olası Kast" in step_description else "bilinçli_taksir",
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
                        step_code = ""
                        try:
                            if "(" in step_description and ")" in step_description:
                                step_code = step_description.split("(", 1)[1].split(")", 1)[0].strip()
                        except Exception:
                            step_code = ""

                        if step_code == "137/1-a.b":
                            scoped_quals = [
                                q for q in qualified_circumstances
                                if str(q.get("code", "")) in {"137/1-a", "137/1-b"}
                            ]
                        elif step_code == "265/3":
                            scoped_quals = [
                                q for q in qualified_circumstances
                                if str(q.get("code", "")) in {"265/3-1", "265/3-2"}
                            ]
                        elif step_code == "265/4":
                            scoped_quals = [
                                q for q in qualified_circumstances
                                if str(q.get("code", "")) in {"265/4-1", "265/4-2"}
                            ]
                        elif step_code and "-" in step_code and "." in step_code.rsplit("-", 1)[-1]:
                            step_root, suffix_text = step_code.rsplit("-", 1)
                            grouped_codes = {
                                f"{step_root}-{suffix}"
                                for suffix in suffix_text.split(".")
                                if suffix
                            }
                            scoped_quals = [
                                q for q in qualified_circumstances
                                if str(q.get("code", "")) in grouped_codes
                            ]
                        elif step_code:
                            scoped_quals = [
                                q for q in qualified_circumstances
                                if str(q.get("code", "")) == step_code
                            ]
                        else:
                            scoped_quals = list(qualified_circumstances)

                        if not scoped_quals:
                            scoped_quals = list(qualified_circumstances)

                        try:
                            qualified_sentence = self.generate_combined_qualified_sentence(
                                scoped_quals,
                                {"final_penalty": step_penalty},
                                form_data=form_data,
                            )
                        except TypeError:
                            qualified_sentence = self.generate_combined_qualified_sentence(
                                scoped_quals,
                                {"final_penalty": step_penalty},
                            )
                        if qualified_sentence:
                            parts.append({
                                "type": "qualified",
                                "text": qualified_sentence,
                                "description": step_description,
                                "penalty": step_penalty.copy()
                                })
                            
                elif "Basit Yargılama Usulü" in step_description:
                    step_sentence = self.generate_provision_sentence(
                        {"key": "basit_yargilama_usulu", "ratio": step.get("ratio", "1/4")},
                        {"final_penalty": step_penalty}
                    )
                    if step_sentence:
                        parts.append({
                            "type": "provision",
                            "text": step_sentence,
                            "description": step_description,
                            "penalty": step_penalty.copy()
                        })

                elif "Yaş Küçüklüğü Üst Sınır" in step_description:
                    cap_match = re.search(r"\(([^)]+)\)", step_description)
                    cap_code = cap_match.group(1) if cap_match else ""
                    if not self._is_effective_yas_kucuklugu_cap_step(cap_code, step_penalty):
                        continue
                    cap_years = self._yas_kucuklugu_cap_years_for_display(cap_code)
                    if cap_years <= 0:
                        continue
                    step_sentence = self.generate_provision_sentence(
                        {
                            "key": "yas_kucuklugu_ust_sinir",
                            "cap_code": self._display_yas_kucuklugu_cap_code(cap_code),
                            "cap_years": str(cap_years),
                        },
                        {"final_penalty": step_penalty},
                    )
                    if step_sentence:
                        parts.append({
                            "type": "provision",
                            "text": step_sentence,
                            "description": step_description,
                            "penalty": step_penalty.copy()
                        })

                elif "Üst Sınır Denetimi (TCK 61/7)" in step_description:
                    step_sentence = self.generate_provision_sentence(
                        {
                            "key": "tck_61_7_ust_sinir",
                            "cap_years": str(step_penalty.get("years", 0)),
                        },
                        {"final_penalty": step_penalty},
                    )
                    if step_sentence:
                        parts.append({
                            "type": "provision",
                            "text": step_sentence,
                            "description": step_description,
                            "penalty": step_penalty.copy()
                        })

                elif "Ağırlaşmış" in step_description:
                    # Ağırlaşmış hal cümlesi
                    aggravated_circumstances = form_data.get("aggravated_circumstances", [])
                    for aggr in aggravated_circumstances:
                        if aggr["code"] in step_description or step_description in ["Ölüm Neticesi (TCK 87/4)", "Kemik Kırığı (TCK 87/3)"]:
                            aggr_sentence = self.generate_aggravated_sentence(aggr, {"final_penalty": step_penalty})
                            if aggr_sentence:
                                parts.append({
                                    "type": "aggravated",
                                    "text": aggr_sentence,
                                    "description": step_description,
                                    "penalty": step_penalty.copy()
                                })
                            break
                
                else:
                    # Ortak hükümler
                    for prov in form_data["common_provisions"]:
                        prov_data = ORTAK_HUKUMLER.get(prov["key"], {})
                        # "Yaş Küçüklüğü Üst Sınır (...)" adımını normal "Yaş Küçüklüğü" eşleşmesine düşürme.
                        if (
                            "Yaş Küçüklüğü Üst Sınır" in step_description
                            and str(prov.get("key", "")) == "yas_kucuklugu"
                        ):
                            continue
                        if self._is_matching_common_provision_step(prov, prov_data, step_description):
                            if prov["key"] == "takdiri_indirim":
                                sub_option = prov.get("sub_option", "")
                                if "Uygulanmasın" in sub_option:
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

            # TCK 61/7 sentetik bir üst sınır adımıdır; form_data common_provisions
            # listesinde bire bir karşılığı olmadığı için adım kaçmışsa burada manuel ekle.
            has_tck_61_7 = any("Üst Sınır Denetimi (TCK 61/7)" in str(p.get("description", "")) for p in parts)
            if not has_tck_61_7:
                for step in calculation_steps[1:]:
                    step_description = str(step.get("description", "") or "")
                    if "Üst Sınır Denetimi (TCK 61/7)" not in step_description:
                        continue
                    step_penalty = step.get("penalty", {}) or {}
                    step_sentence = self.generate_provision_sentence(
                        {
                            "key": "tck_61_7_ust_sinir",
                            "cap_years": str(step_penalty.get("years", 0)),
                        },
                        {"final_penalty": step_penalty},
                    )
                    if step_sentence:
                        parts.append({
                            "type": "provision",
                            "text": step_sentence,
                            "description": step_description,
                            "penalty": step_penalty.copy()
                        })
                    break

            self.append_shared_tail_parts(parts, form_data, penalty_result, include_auto_adli=True)
            return parts
        except Exception as e:
            print(f"Hata: {e}")
            return []

    def _apply_joint_perpetration_delalet(self, text, form_data):
        """Temel suç metninde müşterek faillik ve çoklu nitelikli hal ibarelerini normalize et."""
        try:
            sentence = str(text or "")
            if not sentence:
                return sentence

            # Eski temel suç gerekçe kalıbını standart kalıba normalize et.
            sentence = re.sub(
                r"suç konusunun önem ve değeri,\s*meydana gelen zarar ve tehlikenin ağırlığı,\s*"
                r"(sanığın|adli süreçteki çocuğun)\s*kasta dayalı kusurunun ağırlığı\s*ve\s*güttüğü amaç ve saik",
                r"suçun konusu ve önemi, \1 amaç ve saiki",
                sentence,
                count=1,
            )
            sentence = sentence.replace(
                "suç konusunun önem ve değeri, meydana gelen zarar ve tehlikenin ağırlığı, sanığın kasta dayalı kusurunun ağırlığı ve güttüğü amaç ve saik",
                "suçun konusu ve önemi, sanığın amaç ve saiki",
            )
            sentence = sentence.replace(
                "suç konusunun önem ve değeri, meydana gelen zarar ve tehlikenin ağırlığı, adli süreçteki çocuğun kasta dayalı kusurunun ağırlığı ve güttüğü amaç ve saik",
                "suçun konusu ve önemi, adli süreçteki çocuğun amaç ve saiki",
            )

            # Çoklu nitelikli hal ibaresini tek formatta tut.
            old_multi = "kanunda suç için belirlenen birden fazla nitelikli halin bir arada olması, "
            new_multi = "kanunda öngörülen nitelikli hallerden birden fazlasının birlikte bulunması, "
            sentence = sentence.replace(old_multi, new_multi)

            # Çoklu nitelikli hal seçilmiş ama metinde hiç ibare yoksa ekle.
            # (Örn. çocukların cinsel istismarı gibi özel formlar)
            try:
                qual_count = len(form_data.get("qualified_circumstances", []) or [])
            except Exception:
                qual_count = 0
            if (
                qual_count > 1
                and not self._is_taksirli_suc()
                and new_multi not in sentence
                and self._should_include_multi_qualified_clause(form_data)
            ):
                inserted = sentence
                # Standart kalıp: "... , göz önüne alınarak ..." / "... , dikkate alınarak ..."
                inserted = re.sub(
                    r",\s*(göz önüne alınarak|dikkate alınarak)",
                    r", " + new_multi + r"\1",
                    inserted,
                    count=1,
                )
                # Çocuğun cinsel istismarı gibi kalıp: "... , sanığın kasta dayalı ..."
                if inserted == sentence:
                    inserted = re.sub(
                        r",\s*(sanığın|adli süreçteki çocuğun)\s+kasta dayalı",
                        r", " + new_multi + r"\1 kasta dayalı",
                        inserted,
                        count=1,
                    )
                # Bazı özel formlar: "... , sanığın amaç ve saiki ..."
                if inserted == sentence:
                    inserted = re.sub(
                        r",\s*(sanığın|adli süreçteki çocuğun)\s+amaç ve saiki",
                        r", " + new_multi + r"\1 amaç ve saiki",
                        inserted,
                        count=1,
                    )
                # Son çare: "eylemine uyan" öncesine ekle.
                if inserted == sentence:
                    inserted = re.sub(
                        r"\s+eylemine uyan\s+",
                        " " + new_multi + "eylemine uyan ",
                        inserted,
                        count=1,
                    )
                sentence = inserted

            updated = sentence
            if form_data.get("joint_perpetration", False) and "TCK'nın 37/1" not in updated:
                updated = re.sub(
                    r"(eylemine uyan\s+)(TCK'nın\s+)",
                    r"\1TCK'nın 37/1 maddesi delaleti ile \2",
                    updated,
                    count=1,
                )

                # TCK dışı özel kanunlarda da "eylemine uyan 6136 sayılı..." kalıbına delalet ekle.
                if updated == sentence:
                    updated = re.sub(
                        r"(eylemine uyan\s+)(?!TCK'nın\s+)(?!TCK'nın 37/1 maddesi delaleti ile\s+)",
                        r"\1TCK'nın 37/1 maddesi delaleti ile ",
                        updated,
                        count=1,
                    )

                # Bazı özel formlarda "eylemine uyan" ifadesi yoksa ilk TCK referansının önüne ekle.
                if updated == sentence:
                    marker = "TCK'nın "
                    idx = updated.find(marker)
                    if idx >= 0:
                        updated = updated[:idx] + "TCK'nın 37/1 maddesi delaleti ile " + updated[idx:]

            # Delaletli bir temel suç zaten varsa iki ayrı delalet yazımını birleştir:
            # "TCK'nın 37/1 maddesi delaleti ile TCK'nın 158/2 maddesi delaleti ile"
            # -> "TCK'nın 37/1 ve TCK'nın 158/2 maddesi delaleti ile"
            updated = re.sub(
                r"TCK'nın 37/1 maddesi delaleti ile\s*"
                r"(TCK'nın [^ ]+ maddesi delaleti(?:yle| ile))",
                r"TCK'nın 37/1 ve \1",
                updated,
                count=1,
            )

            if form_data.get("legal_claim_purpose", False):
                if form_data.get("joint_perpetration", False):
                    combined_delalet = "TCK'nın 150/1 ve TCK'nın 37/1 maddesi delaleti ile "
                    combined_patterns = (
                        r"TCK'nın 150/1 maddesi delaleti(?:yle| ile)\s*"
                        r"TCK'nın 37/1 maddesi delaleti(?:yle| ile)\s*",
                        r"TCK'nın 37/1 maddesi delaleti(?:yle| ile)\s*"
                        r"TCK'nın 150/1 maddesi delaleti(?:yle| ile)\s*",
                        r"TCK'nın 37/1 ve (?:TCK'nın )?150/1 maddesi delaleti(?:yle| ile)\s*",
                    )
                    normalized = updated
                    for pattern in combined_patterns:
                        normalized = re.sub(pattern, combined_delalet, updated, count=1)
                        if normalized != updated:
                            break
                    if normalized == updated:
                        normalized = re.sub(
                            r"TCK'nın 37/1 maddesi delaleti(?:yle| ile)\s*",
                            combined_delalet,
                            updated,
                            count=1,
                        )
                    updated = normalized
                elif "TCK'nın 150/1 maddesi delaletiyle" not in updated:
                    before = updated
                    updated = re.sub(
                        r"(eylemine uyan\s+)(TCK'nın\s+)",
                        r"\1TCK'nın 150/1 maddesi delaletiyle \2",
                        updated,
                        count=1,
                    )
                    if updated == before:
                        marker = "TCK'nın "
                        idx = updated.find(marker)
                        if idx >= 0:
                            updated = updated[:idx] + "TCK'nın 150/1 maddesi delaletiyle " + updated[idx:]

            return updated
        except Exception:
            return text
        
    def generate_intent_sentence(self, intent_data, penalty_result):
        """Olası kast/bilinçli taksir cümlesini oluştur"""
        try:
            penalty_text = self.calculator.format_penalty_display(penalty_result["final_penalty"])
            roles = self.get_actor_roles()
            
            # Oran formatını düzelt (tam sayılar için "kat" ekle)
            formatted_ratio = self.format_ratio_with_kat(str(intent_data.get("ratio", "1/4")))
            
            variables = {
                "Sanığın": roles["Sanığın"],
                "sanığın": roles["sanığın"],
                "oran": formatted_ratio,
                "ceza_metni": f"<b>{penalty_text} ile cezalandırılmasına,</b>"
            }
            
            if intent_data["type"] == "olasi_kast":
                template = self.template_registry.render(
                    "ortak_hukumler/intent/olasi_kast/v1",
                    {
                        "[Sanığın]": variables["Sanığın"],
                        "[ORAN]": variables["oran"],
                        "[CEZA_METNI]": variables["ceza_metni"],
                    },
                    fallback=(
                        "{Sanığın}, suçun kanuni tanımındaki unsurların gerçekleşebileceğini öngörmesine rağmen, "
                        "eylemi gerçekleştirdiği ve olası kastla hareket ettiği anlaşılmakla; cezasında TCK'nın 21/2 "
                        "maddesi uyarınca takdiren {oran} oranında indirim yapılarak {ceza_metni}"
                    ),
                )
            else:  # bilinçli taksir
                template = self.template_registry.render(
                    "ortak_hukumler/intent/bilincli_taksir/v1",
                    {
                        "[Sanığın]": variables["Sanığın"],
                        "[ORAN]": variables["oran"],
                        "[CEZA_METNI]": variables["ceza_metni"],
                    },
                    fallback=(
                        "{Sanığın} eyleminin bilinçli taksirle işlendiği anlaşıldığından; cezasında TCK'nın 22/3 "
                        "maddesi uyarınca takdiren {oran} oranında artırım yapılarak {ceza_metni}"
                    ),
                )

            if "{Sanığın}" in template or "{oran}" in template or "{ceza_metni}" in template:
                return self.apply_child_actor_roles(self.safe_format(template, variables))
            return self.apply_child_actor_roles(template)
        except Exception as e:
            print(f"Hata: {e}")
            return "Cümle oluşturulamadı."
        
    def generate_combined_qualified_sentence(self, qualified_circumstances, penalty_result):
        """Birleşik nitelikli hal cümlesini oluştur"""
        try:
            penalty_text = self.calculator.format_penalty_display(penalty_result["final_penalty"])
            nitelik_by_code = {
                n.get("kod"): n for n in self.crime_data.get("nitelikli_haller", [])
                if isinstance(n, dict)
            }
            
            # En yüksek oranı bul
            max_ratio = 0
            max_ratio_text = "0"
            selected_texts = []
            max_qualified_code = ""
            max_qualified_tip = "artırım"
            selected_codes = []
            
            for qual in qualified_circumstances:
                ratio_val = self.calculator.parse_ratio(qual["ratio"])
                if ratio_val > max_ratio:
                    max_ratio = ratio_val
                    max_ratio_text = qual["ratio"]
                    max_qualified_code = qual["code"]
                    max_qualified_tip = str(
                        nitelik_by_code.get(qual.get("code"), {}).get("tip", "artırım")
                    ).strip().lower()
                selected_codes.append(qual.get("code", ""))
                
                # Nitelik metnini bul
                for nitelik in self.crime_data["nitelikli_haller"]:
                    if nitelik["kod"] == qual["code"]:
                        if qual["sub_options"]:
                            # Alt seçenekler varsa virgül + son "ve" ile birleştir
                            opts = [o for o in qual["sub_options"] if o]
                            if len(opts) >= 3:
                                selected_text = ", ".join(opts[:-1]) + " ve " + opts[-1]
                            elif len(opts) == 2:
                                selected_text = " ve ".join(opts)
                            elif len(opts) == 1:
                                selected_text = opts[0]
                            else:
                                selected_text = ""
                            if nitelik.get("karsi_eklenir", False) and selected_text:
                                selected_text += " karşı"
                        else:
                            selected_text = nitelik["text"]
                            # "karşı" ekleme kontrolü - çift eklemeyi önle
                            if nitelik.get("karsi_eklenir", False) and not selected_text.endswith(" karşı"):
                                selected_text += " karşı"

                        # Nitelikli hal metnini cümlede akıcı kullanıma normalize et.
                        # Örn:
                        # "suçun ... işlenmesi" -> "..."
                        # "fiilin ... işlenmesi" -> "..."
                        # "gizlilik ihlalinin ... gerçekleşmesi" -> "... suretiyle"
                        if isinstance(selected_text, str):
                            txt = selected_text.strip()
                            if txt.startswith("suçun ") and txt.endswith(" işlenmesi"):
                                txt = txt[len("suçun "):-len(" işlenmesi")].strip()
                            elif txt.startswith("fiilin ") and txt.endswith(" işlenmesi"):
                                txt = txt[len("fiilin "):-len(" işlenmesi")].strip()
                            elif txt.startswith("gizlilik ihlalinin ") and txt.endswith(" gerçekleşmesi"):
                                txt = txt[len("gizlilik ihlalinin "):-len(" gerçekleşmesi")].strip()
                                if txt:
                                    txt = f"{txt} suretiyle"
                            selected_text = txt

                        selected_texts.append(selected_text)
                        break
            
            # Metinleri birleştir: 2 öğe -> "a ve b", 3+ öğe -> "a, b ve c"
            if len(selected_texts) >= 3:
                combined_text = ", ".join(selected_texts[:-1]) + " ve " + selected_texts[-1]
            elif len(selected_texts) == 2:
                combined_text = " ve ".join(selected_texts)
            elif len(selected_texts) == 1:
                combined_text = selected_texts[0]
            else:
                combined_text = "nitelikli haller"
            
            roles = self.get_actor_roles()
            
            # Oran formatını düzelt (tam sayılar için "kat" ekle)
            formatted_ratio = self.format_ratio_with_kat(max_ratio_text)
            
            # Madde kodunu birlesik yaz (orn: 86/3-a.e)
            madde_kodu = max_qualified_code
            normalized_codes = [c for c in selected_codes if c]
            if len(normalized_codes) > 1:
                first_root, first_sep, first_suffix = normalized_codes[0].partition("-")
                if first_sep and all(code.startswith(first_root + "-") for code in normalized_codes):
                    suffixes = []
                    for code in normalized_codes:
                        _, _, suffix = code.partition("-")
                        if suffix and suffix not in suffixes:
                            suffixes.append(suffix)
                    if suffixes:
                        madde_kodu = f"{first_root}-" + ".".join(suffixes)
                else:
                    madde_kodu = " ve ".join(normalized_codes)

            variables = {
                "Sanığın": roles["Sanığın"],
                "suc_adi": self._default_crime_name_for_sentence(self.article_combo.currentData() if hasattr(self, "article_combo") else None),
                "seçilen_nitelikli_haller": combined_text,
                "oran": formatted_ratio,
                "islem": "indirim" if max_qualified_tip == "indirim" else "artırım",
                "madde_kodu": madde_kodu,
                "madde_eki": "" if "cümle" in str(madde_kodu) else " maddesi",
                "ceza_metni": f"<b>{penalty_text} ile cezalandırılmasına,</b>"
            }
            
            current_article = self.article_combo.currentData() if hasattr(self, "article_combo") else None
            if self.crime_name == "Cinsel Saldırı" and str(current_article).startswith("102/") and "tarafından" in str(combined_text):
                template = ("Suçun <b>{seçilen_nitelikli_haller}</b> işlendiği anlaşılmakla; "
                           "cezasında TCK'nın {madde_kodu}{madde_eki} uyarınca {oran} oranında {islem} yapılarak "
                           "{ceza_metni}")
            elif self.crime_name == "Cinsel Saldırı" and str(current_article).startswith("102/"):
                template = ("{Sanığın} suçu <b>{seçilen_nitelikli_haller}</b> işlediği anlaşılmakla; "
                           "cezasında TCK'nın {madde_kodu}{madde_eki} uyarınca {oran} oranında {islem} yapılarak "
                           "{ceza_metni}")
            elif self.crime_name == "Çocukların Cinsel İstismarı" and str(max_qualified_code).startswith("103/3") and "tarafından" in str(combined_text):
                template = ("Suçun <b>{seçilen_nitelikli_haller}</b> işlendiği anlaşılmakla; "
                           "cezasında TCK'nın {madde_kodu}{madde_eki} uyarınca {oran} oranında {islem} yapılarak "
                           "{ceza_metni}")
            elif self.crime_name == "Çocukların Cinsel İstismarı" and str(max_qualified_code).startswith("103/3"):
                template = ("{Sanığın} suçu <b>{seçilen_nitelikli_haller}</b> işlediği anlaşılmakla; "
                           "cezasında TCK'nın {madde_kodu}{madde_eki} uyarınca {oran} oranında {islem} yapılarak "
                           "{ceza_metni}")
            elif str(max_qualified_code) == "204/3":
                template = ("Resmi belgenin, kanun hükmü gereği sahteliği sabit oluncaya kadar geçerli olan belge niteliğinde olduğu anlaşılmakla; "
                           "cezasında TCK'nın {madde_kodu}{madde_eki} uyarınca {oran} oranında {islem} yapılarak "
                           "{ceza_metni}")
            elif str(max_qualified_code) == "205/1-2.cümle":
                template = ("Suçun kamu görevlisi tarafından işlendiği anlaşılmakla; "
                           "cezasında TCK'nın {madde_kodu}{madde_eki} uyarınca {oran} oranında {islem} yapılarak "
                           "{ceza_metni}")
            elif str(max_qualified_code) == "211":
                template = ("Suçun bir hukuki ilişkiye dayanan alacağın ispatı veya gerçek bir durumun belgelenmesi amacıyla işlendiği anlaşılmakla; "
                           "cezasında TCK'nın {madde_kodu}{madde_eki} uyarınca {oran} oranında {islem} yapılarak "
                           "{ceza_metni}")
            elif str(max_qualified_code) == "136/2":
                template = ("Suç konusunun <b>{seçilen_nitelikli_haller} olması</b> nedeniyle; "
                           "cezasında TCK'nın {madde_kodu}{madde_eki} uyarınca {oran} oranında {islem} yapılarak "
                           "{ceza_metni}")
            elif str(max_qualified_code) == "135/2":
                template = ("Kişisel verinin <b>{seçilen_nitelikli_haller} ilişkin</b> olduğu anlaşılmakla; "
                           "cezasında TCK'nın {madde_kodu}{madde_eki} uyarınca {oran} oranında {islem} yapılarak "
                           "{ceza_metni}")
            elif self.crime_name == "Cinsel Taciz" and "tarafından" in str(combined_text):
                template = ("Suçun <b>{seçilen_nitelikli_haller}</b> işlendiği anlaşılmakla; "
                           "cezasında TCK'nın {madde_kodu}{madde_eki} uyarınca {oran} oranında {islem} yapılarak "
                           "{ceza_metni}")
            elif str(max_qualified_code) in {"132/1-2.cümle", "134/1-2.cümle", "137/1-a", "137/1-b", "137/1-a.b"}:
                template = ("{Sanığın} suçu <b>{seçilen_nitelikli_haller}</b> işlediği anlaşılmakla; "
                           "cezasında TCK'nın {madde_kodu}{madde_eki} uyarınca {oran} oranında {islem} yapılarak "
                           "{ceza_metni}")
            elif "olması" in str(combined_text):
                template = ("{Sanığın} {suc_adi} suçunda <b>{seçilen_nitelikli_haller}</b> nedeniyle; "
                           "cezasında TCK'nın {madde_kodu}{madde_eki} uyarınca {oran} oranında {islem} yapılarak "
                           "{ceza_metni}")
            elif "tarafından" in str(combined_text):
                template = ("{Sanığın} {suc_adi} suçunun <b>{seçilen_nitelikli_haller}</b> işlendiği anlaşılmakla; "
                           "cezasında TCK'nın {madde_kodu}{madde_eki} uyarınca {oran} oranında {islem} yapılarak "
                           "{ceza_metni}")
            else:
                template = ("{Sanığın} {suc_adi} suçunu <b>{seçilen_nitelikli_haller}</b> işlediği anlaşılmakla; "
                           "cezasında TCK'nın {madde_kodu}{madde_eki} uyarınca {oran} oranında {islem} yapılarak "
                           "{ceza_metni}")
            
            sentence = self.safe_format(template, variables)
            # Nitelikli hal cümlelerinde suç adı kalın olmamalı; sadece nitelikli hal kalın kalır.
            crime_name = str(variables.get("suc_adi", "")).strip()
            if crime_name:
                for tag in ("b", "strong"):
                    sentence = sentence.replace(f"<{tag}>{crime_name}</{tag}>", crime_name)
                    sentence = sentence.replace(f"<{tag}>{crime_name.title()}</{tag}>", crime_name.title())
                    sentence = sentence.replace(f"<{tag}>{crime_name.upper()}</{tag}>", crime_name.upper())
            return sentence
        except Exception as e:
            print(f"Hata: {e}")
            return "Cümle oluşturulamadı."
        
    def generate_aggravated_sentence(self, aggr_data, penalty_result):
        """Ağırlaşmış hal cümlesini oluştur"""
        try:
            penalty_text = self.calculator.format_penalty_display(penalty_result["final_penalty"])
            roles = self.get_actor_roles()
            
            variables = {
                "Sanığın": roles["Sanığın"],
                "ceza_metni": f"<b>{penalty_text} ile cezalandırılmasına,</b>"
            }
            
            code = aggr_data["code"]
            
            if code == "87/1":
                template = ("{Sanığın} kasten yaralama suçunun neticesi sebebiyle ağırlaşmış halinin oluştuğu "
                          "anlaşılmakla; cezasında TCK'nın 87/1 maddesi uyarınca 1/2 kat oranında artırım yapılarak "
                          "{ceza_metni}")
            elif code == "87/2":
                template = ("{Sanığın} kasten yaralama suçunun neticesi sebebiyle ağırlaşmış halinin oluştuğu "
                          "anlaşılmakla; cezasında TCK'nın 87/2 maddesi uyarınca 1/2 kat oranında artırım yapılarak "
                          "{ceza_metni}")
            elif code == "87/3":
                formatted_ratio = self.format_ratio_with_kat(aggr_data.get("ratio", "1/4"))
                variables["oran"] = formatted_ratio
                template = ("{Sanığın} kasten yaralama suçunun kemik kırığı neticesi doğurması sebebiyle "
                          "cezasında TCK'nın 87/3 maddesi uyarınca {oran} oranında artırım yapılarak "
                          "{ceza_metni}")
            elif code == "87/4":
                template = ("{Sanığın} kasten yaralama suçunun ölüm neticesi doğurması sebebiyle "
                          "TCK'nın 87/4 maddesi uyarınca {ceza_metni}")
            else:
                template = f"Bilinmeyen ağırlaşmış hal: {code}"
            
            return self.apply_child_actor_roles(self.safe_format(template, variables))
        except Exception as e:
            print(f"Hata: {e}")
            return "Cümle oluşturulamadı."
        
    def generate_provision_sentence(self, provision_data, penalty_result):
        """Ortak hüküm cümlesini oluştur - Düzeltilmiş versiyon"""
        try:
            penalty_text = self.calculator.format_penalty_display(penalty_result["final_penalty"])
            roles = self.get_actor_roles()
            
            # Oran formatını düzelt (tam sayılar için "kat" ekle)
            formatted_ratio = self.format_ratio_with_kat(provision_data.get("ratio", ""))
            
            variables = {
                "Sanığın": roles["Sanığın"],
                "sanığın": roles["sanığın"],
                "sanık": roles["sanık"],
                "Sanık": roles["Sanık"],
                "oran": formatted_ratio,
                "ceza_metni": f"<b>{penalty_text} ile cezalandırılmasına,</b>",
                "ceza_türü": self.get_penalty_type_text(penalty_result["final_penalty"])
            }
            
            key = provision_data["key"]
            
            if key == "tesebbüs":
                template = self.template_registry.render(
                    "ortak_hukumler/provision/tesebbus/v1",
                    {
                        "[Sanık]": variables["Sanık"],
                        "[Sanığın]": variables["Sanığın"],
                        "[ORAN]": variables["oran"],
                        "[CEZA_METNI]": variables["ceza_metni"],
                    },
                    fallback=(
                        "{Sanığın} eylemi teşebbüs aşamasında kaldığından, meydana gelen zarar ve tehlikenin ağırlığı, "
                        "suçun icra hareketlerinin ulaştığı aşama dikkate alınarak cezasında TCK'nın 35/2. maddesi uyarınca takdiren "
                        "{oran} oranında indirim yapılarak {ceza_metni}"
                    ),
                )
            
            elif key == "zincirleme_suc":
                sub_option = provision_data.get("sub_option", "TCK 43/1")
                if sub_option == "TCK 43/1":
                    template = self.template_registry.render(
                        "ortak_hukumler/provision/zincirleme_43_1/v1",
                        {
                            "[sanığın]": variables["sanığın"],
                            "[ORAN]": variables["oran"],
                            "[CEZA_METNI]": variables["ceza_metni"],
                        },
                        fallback=(
                            "Bir suç işleme kararının icrası kapsamında, {sanığın} değişik zamanlarda aynı suçu "
                            "birden fazla işlediği anlaşılmakla, cezasında TCK'nın 43/1 maddesi uyarınca takdiren "
                            "{oran} oranında artırım yapılarak {ceza_metni}"
                        ),
                    )
                else:  # TCK 43/2
                    template = self.template_registry.render(
                        "ortak_hukumler/provision/zincirleme_43_2/v1",
                        {"[ORAN]": variables["oran"], "[CEZA_METNI]": variables["ceza_metni"]},
                        fallback=(
                            "Aynı suçun birden fazla kişiye karşı tek bir fiille işlendiği anlaşılmakla, TCK'nın 43/2 "
                            "delaletiyle TCK'nın 43/1 maddesi uyarınca cezasında takdiren {oran} oranında artırım "
                            "yapılarak {ceza_metni}"
                        ),
                    )
            
            elif key == "haksiz_tahrik":
                sub_option = provision_data.get("sub_option", False)
                if isinstance(sub_option, str) and "Belli Değilse" in sub_option:
                    template = self.template_registry.render(
                        "ortak_hukumler/provision/haksiz_tahrik_belli_degil/v1",
                        {
                            "[Sanık]": variables["Sanık"],
                            "[sanık]": variables["sanık"],
                            "[sanığın]": variables["sanığın"],
                            "[ORAN]": variables["oran"],
                            "[CEZA_METNI]": variables["ceza_metni"],
                        },
                        fallback=(
                            "{Sanık} ile mağdur arasında gerçekleşen olayda, ilk haksız hareketin kimden kaynaklandığı "
                            "tespit edilemediğinden, bu durum {sanık} lehine haksız tahrik nedeni kabul edilmekle; "
                            "cezasında TCK'nın 29/1 maddesi uyarınca takdiren {oran} oranında indirim yapılarak "
                            "{ceza_metni}"
                        ),
                    )
                else:
                    template = self.template_registry.render(
                        "ortak_hukumler/provision/haksiz_tahrik_magdur/v1",
                        {
                            "[Sanık]": variables["Sanık"],
                            "[sanık]": variables["sanık"],
                            "[sanığın]": variables["sanığın"],
                            "[ORAN]": variables["oran"],
                            "[CEZA_METNI]": variables["ceza_metni"],
                        },
                        fallback=(
                            "{Sanık} ile mağdur arasında gerçekleşen olayda, ilk haksız hareketin mağdurdan "
                            "kaynaklandığı ve {sanığın} eylemini bu haksız hareketin etkisi altında gerçekleştirdiği "
                            "anlaşılmakla; cezasında TCK'nın 29/1 maddesi uyarınca takdiren {oran} oranında indirim "
                            "yapılarak {ceza_metni}"
                        ),
                    )
            
            elif key == "yas_kucuklugu":
                sub_option = provision_data.get("sub_option", "")
                tck_31_4_mode = str(provision_data.get("tck_31_4_mode", ""))
                if tck_31_4_mode == "no_31_3":
                    template = self.render_form_template(
                        template_id="ortak_hukumler/provision/yas_kucuklugu_31_4_no_31_3/v1",
                        variables={
                            "{ceza_metni}": variables["ceza_metni"],
                        },
                        fallback=(
                            "Somut olayda <span style=\"color:#2563eb;\">kasta dayalı kusurun ağırlığı, güdülen amaç ve saik, suçun işleniş şekli, daha önceden kasıtlı bir suçtan dolayı hapis cezasına mahkûm edilmiş olması</span> hususları göz önünde bulundurularak "
                            "adli süreçteki çocuk hakkında TCK'nın 31/3. maddesinin <b>uygulanmasına yer olmadığına,</b>"
                        ),
                        group="Ortak Hükümler",
                        title="Yaş Küçüklüğü (TCK 31/4)",
                        rules_ref="provision_yas_kucuklugu_31_4_no_31_3",
                    )
                    return template

                ratio_value = str(provision_data.get("ratio", "")).strip()
                use_31_4_apply_313 = tck_31_4_mode == "apply_31_3"
                if "12-15" in sub_option:
                    variables.update({
                        "yas": "12-15",
                        "madde": "31/3" if use_31_4_apply_313 else "31/2",
                        "oran": ratio_value or self.get_ratio_default(
                            "common:yas_kucuklugu:TCK 31/3" if use_31_4_apply_313 else "common:yas_kucuklugu:TCK 31/2",
                            "1/3" if use_31_4_apply_313 else "1/2",
                        ),
                    })
                elif "15-18" in sub_option:
                    variables.update({
                        "yas": "15-18",
                        "madde": "31/3",
                        "oran": ratio_value or self.get_ratio_default("common:yas_kucuklugu:TCK 31/3", "1/3"),
                    })
                
                if use_31_4_apply_313:
                    template = self.render_form_template(
                        template_id="ortak_hukumler/provision/yas_kucuklugu_31_4_apply_31_3/v1",
                        variables={
                            "{YAS}": variables.get("yas", ""),
                            "{MADDE_REF}": "TCK'nın 31/4. maddesi delaletiyle TCK'nın 31/3. maddesi uyarınca",
                            "{ORAN}": variables["oran"],
                            "{CEZA_METNI}": variables["ceza_metni"],
                        },
                        fallback=(
                            "Somut olayda <span style=\"color:#2563eb;\">kasta dayalı kusurun ağırlığı, güdülen amaç ve saik, suçun işleniş şekli, daha önceden kasıtlı bir suçtan dolayı hapis cezasına mahkûm edilmiş olması</span> hususları göz önünde bulundurularak "
                            "fiili işlediği sırada {YAS} yaş grubunda bulunan adli süreçteki çocuk hakkında TCK'nın 31/2. maddesi yerine "
                            "TCK'nın 31/3. maddesi uygulanmak suretiyle cezasında {MADDE_REF} {ORAN} oranında indirim yapılarak {CEZA_METNI}"
                        ),
                        group="Ortak Hükümler",
                        title="Yaş Küçüklüğü (TCK 31/4)",
                        rules_ref="provision_yas_kucuklugu_31_4_apply_31_3",
                    )
                else:
                    template = self.template_registry.render(
                    "ortak_hukumler/provision/yas_kucuklugu/v1",
                    {
                        "[YAS]": variables.get("yas", ""),
                        "[MADDE]": variables.get("madde", ""),
                        "[ORAN]": variables["oran"],
                        "[CEZA_METNI]": variables["ceza_metni"],
                    },
                    fallback=(
                        "Adli süreçteki çocuğun suç tarihinde {yas} yaş grubunda bulunduğu anlaşılmakla, "
                        "cezasında TCK'nın {madde} maddesi uyarınca {oran} oranında indirim yapılarak "
                        "{ceza_metni}"
                    ),
                    )

            elif key == "yas_kucuklugu_ust_sinir":
                cap_code = str(provision_data.get("cap_code", "")).strip()
                cap_years = str(provision_data.get("cap_years", "")).strip()
                template = self.render_form_template(
                    template_id=f"ortak_hukumler/provision/yas_kucuklugu_ust_sinir/{cap_code.replace('/', '_').replace('.', '_')}/v1",
                    variables={
                        "{cap_code}": cap_code,
                        "{cap_years}": cap_years,
                        "{sanığın}": variables["sanığın"],
                        "{ceza_metni}": variables["ceza_metni"],
                    },
                    fallback=(
                        "Ancak, TCK'nın {cap_code} uyarınca adli süreçteki çocuk hakkında her fiil için verilecek ceza "
                        "{cap_years} yıldan fazla olamayacağından {sanığın} {ceza_metni}"
                    ),
                    group="Ortak Hükümler",
                    title=f"Yaş Küçüklüğü Üst Sınır ({cap_code})",
                    rules_ref="provision_yas_kucuklugu_ust_sinir",
                )

            elif key == "tck_61_7_ust_sinir":
                cap_years = str(provision_data.get("cap_years", "")).strip() or "30"
                template = self.render_form_template(
                    template_id="ortak_hukumler/provision/tck_61_7_ust_sinir/v1",
                    variables={
                        "{cap_years}": cap_years,
                        "{sanığın}": variables["sanığın"],
                        "{ceza_metni}": variables["ceza_metni"],
                    },
                    fallback=(
                        "Ancak, TCK'nın 61/7 maddesi uyarınca süreli hapis cezasına ilişkin sonuç ceza "
                        "{cap_years} yıldan fazla olamayacağından {sanığın} {ceza_metni}"
                    ),
                    group="Ortak Hükümler",
                    title="Üst Sınır Denetimi (TCK 61/7)",
                    rules_ref="provision_tck_61_7_ust_sinir",
                )

            elif key == "basit_yargilama_usulu":
                template = self.template_registry.render(
                    "ortak_hukumler/provision/basit_yargilama_usulu_251_3/v1",
                    {
                        "[Sanık]": variables["Sanık"],
                        "[ORAN]": variables["oran"],
                        "[CEZA_METNI]": variables["ceza_metni"],
                    },
                    fallback=(
                        "[Sanık] hakkında basit yargılama usulü uygulanması nedeniyle "
                        "CMK'nın 251/3. maddesi gereğince [ORAN] oranında indirim yapılarak [CEZA_METNI]"
                    ),
                )

            elif key == "etkin_pismanlik_168":
                sub_option = str(provision_data.get("sub_option", ""))
                crime = str(getattr(self, "crime_name", "") or "")
                oran = variables["oran"] if variables["oran"] else "1/2"

                if crime == "Yağma":
                    if "Kovuşturma" in sub_option:
                        ratio_text = "1/3" if oran == "1/3" else oran
                        template = self.render_form_template(
                            template_id="yagma/provision/etkin_pismanlik_168_3_kovusturma/v1",
                            variables={
                                "{oran}": ratio_text,
                                "{ceza_metni}": variables["ceza_metni"],
                            },
                            fallback=(
                                "<b>Kovuşturma</b> aşamasında mağdurun uğradığı zararın tamamen giderildiği anlaşılmakla; "
                                "cezasında TCK'nın 168/3 maddesi uyarınca {oran} oranında indirim yapılarak {ceza_metni}"
                            ),
                            group="Ortak Hükümler",
                            title="Etkin Pişmanlık (TCK 168/3) - Kovuşturma",
                            rules_ref="provision_etkin_pismanlik_168_3_kovusturma_yagma",
                        )
                    else:
                        ratio_text = "yarı" if oran in {"1/2", "0.5"} else oran
                        suffix = " oranında" if ratio_text != "yarı" else " oranında"
                        template = self.render_form_template(
                            template_id="yagma/provision/etkin_pismanlik_168_3_sorusturma/v1",
                            variables={
                                "{oran_metni}": f"{ratio_text}{suffix}",
                                "{ceza_metni}": variables["ceza_metni"],
                            },
                            fallback=(
                                "<b>Soruşturma</b> aşamasında mağdurun uğradığı zararın tamamen giderildiği anlaşılmakla; "
                                "cezasında TCK'nın 168/3 maddesi uyarınca {oran_metni} indirim yapılarak {ceza_metni}"
                            ),
                            group="Ortak Hükümler",
                            title="Etkin Pişmanlık (TCK 168/3) - Soruşturma",
                            rules_ref="provision_etkin_pismanlik_168_3_sorusturma_yagma",
                        )
                elif crime == "Dolandırıcılık":
                    if "Kovuşturma" in sub_option:
                        template = (
                            "<b>Kovuşturma</b> aşamasında mağdurun zararının aynen tazmin sureti ile giderildiği anlaşılmakla; "
                            "cezasında TCK'nın 168/2 maddesi uyarınca yarı oranında indirim yapılarak {ceza_metni}"
                        )
                    else:
                        template = (
                            "<b>Soruşturma</b> aşamasında mağdurun zararının aynen tazmin sureti ile giderildiği anlaşılmakla; "
                            "cezasında TCK'nın 168/1 maddesi uyarınca 2/3 oranında indirim yapılarak {ceza_metni}"
                        )
                elif crime == "Banka veya Kredi Kartlarının Kötüye Kullanılması":
                    if "Kovuşturma" in sub_option:
                        template = self.render_form_template(
                            template_id="banka_kredi_karti/provision/etkin_pismanlik_245_5_168_2/v1",
                            variables={
                                "{ceza_metni}": variables["ceza_metni"],
                            },
                            fallback=(
                                "<b>Kovuşturma</b> aşamasında mağdurun zararının aynen tazmin sureti ile giderildiği anlaşılmakla; "
                                "cezasında TCK'nın 245/5 maddesi delaletiyle TCK'nın 168/2 maddesi uyarınca yarı oranında indirim yapılarak {ceza_metni}"
                            ),
                            group="Ortak Hükümler",
                            title="Etkin Pişmanlık (TCK 245/5 delaletiyle 168/2)",
                            rules_ref="provision_etkin_pismanlik_245_5_168_2",
                        )
                    else:
                        template = self.render_form_template(
                            template_id="banka_kredi_karti/provision/etkin_pismanlik_245_5_168_1/v1",
                            variables={
                                "{ceza_metni}": variables["ceza_metni"],
                            },
                            fallback=(
                                "<b>Soruşturma</b> aşamasında mağdurun zararının aynen tazmin sureti ile giderildiği anlaşılmakla; "
                                "cezasında TCK'nın 245/5 maddesi delaletiyle TCK'nın 168/1 maddesi uyarınca 2/3 oranında indirim yapılarak {ceza_metni}"
                            ),
                            group="Ortak Hükümler",
                            title="Etkin Pişmanlık (TCK 245/5 delaletiyle 168/1)",
                            rules_ref="provision_etkin_pismanlik_245_5_168_1",
                        )
                elif crime == "Karşılıksız Yararlanma":
                    template = self.render_form_template(
                        template_id="karsiliksiz_yararlanma/provision/etkin_pismanlik_168_5/v1",
                        variables={
                            "{oran}": variables["oran"],
                            "{ceza_metni}": variables["ceza_metni"],
                        },
                        fallback=(
                            "<b>Kovuşturma</b> aşamasında mağdurun/kamunun/özel hukuk tüzel kişisinin uğradığı zararın tamamen giderildiği anlaşılmakla; "
                            "TCK'nın 168/5 maddesi uyarınca {oran} oranında indirim yapılarak {ceza_metni}"
                        ),
                        group="Ortak Hükümler",
                        title="Etkin Pişmanlık (TCK 168/5)",
                        rules_ref="provision_etkin_pismanlik_168_5",
                    )
                elif crime == "Hırsızlık":
                    if "Kovuşturma" in sub_option:
                        template = self.render_form_template(
                            template_id="hirsizlik/provision/etkin_pismanlik_168_2/v1",
                            variables={
                                "{oran}": variables["oran"],
                                "{ceza_metni}": variables["ceza_metni"],
                            },
                            fallback=(
                                "<b>Kovuşturma</b> aşamasında mağdurun uğradığı zararın tamamen giderildiği anlaşılmakla; "
                                "cezasında TCK'nın 168/2 maddesi uyarınca {oran} oranında indirim yapılarak {ceza_metni}"
                            ),
                            group="Ortak Hükümler",
                            title="Etkin Pişmanlık (TCK 168/2)",
                            rules_ref="provision_etkin_pismanlik_168_2_hirsizlik",
                        )
                    else:
                        template = self.render_form_template(
                            template_id="hirsizlik/provision/etkin_pismanlik_168_1/v1",
                            variables={
                                "{oran}": variables["oran"],
                                "{ceza_metni}": variables["ceza_metni"],
                            },
                            fallback=(
                                "<b>Soruşturma</b> aşamasında mağdurun uğradığı zararın tamamen giderildiği anlaşılmakla; "
                                "cezasında TCK'nın 168/1 maddesi uyarınca {oran} oranında indirim yapılarak {ceza_metni}"
                            ),
                            group="Ortak Hükümler",
                            title="Etkin Pişmanlık (TCK 168/1)",
                            rules_ref="provision_etkin_pismanlik_168_1_hirsizlik",
                        )
                else:
                    if "Kovuşturma" in sub_option:
                        template = (
                            "<b>Kovuşturma</b> aşamasında mağdurun uğradığı zararın tamamen giderildiği anlaşılmakla; "
                            "cezasında TCK'nın 168/2 maddesi uyarınca {oran} oranında indirim yapılarak {ceza_metni}"
                        )
                    else:
                        template = (
                            "<b>Soruşturma</b> aşamasında mağdurun uğradığı zararın tamamen giderildiği anlaşılmakla; "
                            "cezasında TCK'nın 168/1 maddesi uyarınca {oran} oranında indirim yapılarak {ceza_metni}"
                        )

            else:
                template = f"Ortak hüküm cümlesi: {key}"

            if "{" in template and "}" in template:
                return self.apply_child_actor_roles(self.safe_format(template, variables))
            return self.apply_child_actor_roles(template)
        except Exception as e:
            print(f"Hata: {e}")
            return "Cümle oluşturulamadı."
        
    def generate_takdiri_indirim_sentence(self, penalty_result):
        """Takdiri indirim cümlesini oluştur"""
        try:
            penalty_text = self.calculator.format_penalty_display(penalty_result["final_penalty"])
            roles = self.get_actor_roles()
            
            variables = {
                "sanığın": roles["sanığın"],
                "ceza_metni": f"<b>{penalty_text} ile cezalandırılmasına,</b>",
                "oran": self.format_ratio_with_kat(
                    self.common_ratios.get("takdiri_indirim").text()
                    if isinstance(self.common_ratios, dict) and self.common_ratios.get("takdiri_indirim")
                    else self.get_ratio_default("common:takdiri_indirim", "1/6")
                ),
            }
            
            template = self.template_registry.render(
                "ortak_hukumler/takdiri_indirim/uygula/v1",
                {
                    "[sanığın]": variables["sanığın"],
                    "[ORAN]": variables["oran"],
                    "[CEZA_METNI]": variables["ceza_metni"],
                },
                fallback=(
                    "Cezanın {sanığın} geleceği üzerindeki olası etkileri, fiilden sonraki ve yargılama sürecindeki "
                    "pişmanlığını gösteren davranışları dikkate alınarak {sanığın} cezasında TCK'nın 62/1 maddesi "
                    "gereğince takdiren {oran} oranında indirim yapılarak "
                    "{ceza_metni}"
                ),
            )

            # Geriye uyumluluk: eski özelleştirilmiş şablonlarda sabit 1/6 yazımı varsa güncel oranla değiştir.
            if "1/6" in template and variables["oran"] != "1/6":
                template = template.replace("1/6", variables["oran"])

            if "{sanığın}" in template or "{ceza_metni}" in template or "{oran}" in template:
                return self.apply_child_actor_roles(self.safe_format(template, variables))
            return self.apply_child_actor_roles(template)
        except Exception as e:
            print(f"Hata: {e}")
            return "Cümle oluşturulamadı."
        
    def generate_takdiri_indirim_red_sentence(self, penalty_result):
        """Takdiri indirim reddedilmesi cümlesini oluştur"""
        try:
            roles = self.get_actor_roles()
            
            variables = {
                "Sanığın": roles["Sanığın"],
                "sanık": roles["sanık"]
            }
            
            template = self.template_registry.render(
                "ortak_hukumler/takdiri_indirim/red/v1",
                {
                    "[Sanığın]": variables["Sanığın"],
                    "[sanık]": variables["sanık"],
                },
                fallback=(
                    "{Sanığın} geçmişi ve sosyal ilişkileri, fiilden sonraki ve yargılama sürecindeki davranışları "
                    "ile pişmanlığını ortaya koyar tavır ve davranışlar sergilememesi gözetilerek {sanık} hakkında "
                    "TCK'nın 62/1 maddesinin <b>uygulanmasına yer olmadığına,</b>"
                ),
            )

            if "{Sanığın}" in template or "{sanık}" in template:
                return self.apply_child_actor_roles(self.safe_format(template, variables))
            return self.apply_child_actor_roles(template)
        except Exception as e:
            print(f"Hata: {e}")
            return "Cümle oluşturulamadı."
        
    def format_ratio_with_kat(self, ratio_text):
        """Oran metnini formatla - tam sayılar için 'kat' ekle"""
        try:
            if not ratio_text:
                return ratio_text

            ratio_str = str(ratio_text).strip()

            # Zaten kesir olarak girildiyse doğrudan kullan
            if "/" in ratio_str:
                return ratio_str

            # Tam sayı kontrolü
            if ratio_str.isdigit() and int(ratio_str) >= 1:
                return f"{ratio_str} kat"

            # Ondalık oranları kesre çevir (örn: 0.25 -> 1/4)
            try:
                from fractions import Fraction
                value = float(ratio_str.replace(",", "."))
                if value <= 0:
                    return ratio_str

                frac = Fraction(value).limit_denominator(100)
                # Tam sayıya denk geldiyse kat olarak göster
                if frac.denominator == 1 and frac.numerator >= 1:
                    return f"{frac.numerator} kat"
                return f"{frac.numerator}/{frac.denominator}"
            except Exception:
                return ratio_str
        except:
            return ratio_text
        
    def get_penalty_type_text(self, penalty):
        """Ceza türü metnini al"""
        try:
            has_prison = penalty.get("years", 0) > 0 or penalty.get("months", 0) > 0 or penalty.get("days", 0) > 0
            has_fine = penalty.get("fine", 0) > 0
            
            if has_prison and has_fine:
                return "hapis ve adli para cezası"
            elif has_prison:
                return "hapis cezası"
            elif has_fine:
                return "adli para cezası"
            else:
                return "ceza"
        except Exception as e:
            print(f"Hata: {e}")
            return "ceza"
            
    def is_child_crime(self, form_data=None):
        """Yaş küçüklüğü hükmü seçilmişse çocuk fail rejimini döndür."""
        try:
            current_form_data = form_data if isinstance(form_data, dict) else self.get_form_data()
            for prov in current_form_data.get("common_provisions", []):
                if prov.get("key") == "yas_kucuklugu":
                    return True
        except Exception:
            pass
        return False

    def get_actor_roles(self, form_data=None):
        """Fail sıfatları için ortak metin eşleştirmesi."""
        is_child = self.is_child_crime(form_data)
        return {
            "Sanığın": "Sanığın" if not is_child else "Adli süreçteki çocuğun",
            "sanığın": "sanığın" if not is_child else "adli süreçteki çocuğun",
            "Sanık": "Sanık" if not is_child else "Adli süreçteki çocuk",
            "sanık": "sanık" if not is_child else "adli süreçteki çocuk",
            "sanığa": "sanığa" if not is_child else "adli süreçteki çocuğa",
            "sanıktan": "sanıktan" if not is_child else "adli süreçteki çocuktan",
            "sanıklardan": "sanıklardan" if not is_child else "adli süreçteki çocuklardan",
        }

    def apply_child_actor_roles(self, text, form_data=None):
        """Yaş küçüklüğünde eski/özelleştirilmiş metinlerde kalan sanık ifadelerini dönüştür."""
        if not self.is_child_crime(form_data):
            return str(text or "")

        replacements = (
            ("Suça sürüklenen çocuklardan", "Adli süreçteki çocuklardan"),
            ("suça sürüklenen çocuklardan", "adli süreçteki çocuklardan"),
            ("Suça sürüklenen çocukların", "Adli süreçteki çocukların"),
            ("suça sürüklenen çocukların", "adli süreçteki çocukların"),
            ("Suça sürüklenen çocuktan", "Adli süreçteki çocuktan"),
            ("suça sürüklenen çocuktan", "adli süreçteki çocuktan"),
            ("Suça sürüklenen çocuğa", "Adli süreçteki çocuğa"),
            ("suça sürüklenen çocuğa", "adli süreçteki çocuğa"),
            ("Suça sürüklenen çocuğun", "Adli süreçteki çocuğun"),
            ("suça sürüklenen çocuğun", "adli süreçteki çocuğun"),
            ("Suça sürüklenen çocuk", "Adli süreçteki çocuk"),
            ("suça sürüklenen çocuk", "adli süreçteki çocuk"),
            ("Sanıklardan", "Adli süreçteki çocuklardan"),
            ("sanıklardan", "adli süreçteki çocuklardan"),
            ("Sanıkların", "Adli süreçteki çocukların"),
            ("sanıkların", "adli süreçteki çocukların"),
            ("Sanıktan", "Adli süreçteki çocuktan"),
            ("sanıktan", "adli süreçteki çocuktan"),
            ("Sanığa", "Adli süreçteki çocuğa"),
            ("sanığa", "adli süreçteki çocuğa"),
            ("Sanığın", "Adli süreçteki çocuğun"),
            ("sanığın", "adli süreçteki çocuğun"),
            ("Sanık", "Adli süreçteki çocuk"),
            ("sanık", "adli süreçteki çocuk"),
        )
        result = str(text or "")
        for source, target in replacements:
            result = result.replace(source, target)
        return result

    def get_legal_claim_purpose_text(self, form_data):
        if form_data.get("legal_claim_purpose", False):
            return "<b>hukuki alacağın tahsili amacıyla</b> "
        return ""

    def apply_legal_claim_purpose_to_sentence(self, sentence, form_data):
        """150/1 seçiliyse eski/özelleştirilmiş şablonlara amaç ibaresini ekle."""
        if not form_data.get("legal_claim_purpose", False):
            return sentence
        purpose = "<b>hukuki alacağın tahsili amacıyla</b> "
        text = str(sentence or "")
        if "hukuki alacağın tahsili amacıyla" in text:
            return text
        roles = self.get_actor_roles(form_data)
        subjects = [
            re.escape(roles.get("Sanığın", "Sanığın")),
            re.escape("Sanığın"),
            re.escape("Adli süreçteki çocuğun"),
        ]
        subject_pattern = "(?:" + "|".join(dict.fromkeys(subjects)) + ")"
        text2 = re.sub(
            rf"^(\s*(?:\d+\.\s*)?{subject_pattern},?\s+)",
            rf"\1{purpose}",
            text,
            count=1,
        )
        if text2 != text:
            return text2
        return purpose + text

    def _should_include_multi_qualified_clause(self, form_data):
        """Birden fazla nitelikli hal ibaresini yalnız gerçekten birleşik uygulamada göster."""
        try:
            qualifieds = list((form_data or {}).get("qualified_circumstances", []) or [])
            if len(qualifieds) <= 1:
                return False

            selected_codes = {
                str(q.get("code", "")).strip()
                for q in qualifieds
                if str(q.get("code", "")).strip()
            }
            adjustments = self.get_ordered_qualified_adjustments(qualifieds)
            for adj in adjustments:
                desc = str(adj.get("description", "") or "").strip()
                if desc == "Nitelikli hal (birleşik)":
                    return True
                if desc.startswith("Nitelikli hal (") and desc.endswith(")"):
                    code = desc[len("Nitelikli hal ("):-1]
                    if code and code not in selected_codes and "." in code:
                        return True
            return False
        except Exception:
            return False
        
    def generate_base_sentence(self, form_data, penalty_result):
        """Temel suç cümlesini oluştur"""
        try:
            article = form_data.get("article")
            penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
            roles = self.get_actor_roles(form_data)
            birden_fazla_nitelikli_hal = ""
            if self._should_include_multi_qualified_clause(form_data):
                birden_fazla_nitelikli_hal = "kanunda öngörülen nitelikli hallerden birden fazlasının birlikte bulunması, "
            taksir_agirlik_ifadesi = "taksire dayalı kusurunun ağırlığı "
            if self.crime_name in {"Taksirle Yaralama", "Taksirle Öldürme"}:
                taksir_agirlik_ifadesi = "meydana gelen zararın ve taksire dayalı kusurunun ağırlığı "
            suc_ek = ""
            suc_on_ek = ""
            if self.crime_name == "Reşit Olmayanla Cinsel İlişki" and article == "104/2":
                suc_on_ek = "arasında evlenme yasağı bulunan mağdura karşı "
            elif self.crime_name == "Reşit Olmayanla Cinsel İlişki" and article == "104/3":
                suc_on_ek = "evlat edinme öncesi bakımını üstlendiği veya koruyucu aile ilişkisi çerçevesinde koruma, bakım ve gözetim yükümlülüğü bulunan mağdura karşı "

            fikra_data = self.crime_data.get("fikralar", {}).get(article, {}) if article else {}
            legal_article = str(fikra_data.get("kanun_maddesi") or article or "")

            variables = {
                "Sanığın": roles["Sanığın"],
                "sanığın": roles["sanığın"],
                "suc_adi": self._default_crime_name_for_sentence(article),
                "madde_kodu": legal_article,
                "madde_eki": "" if "cümle" in legal_article else " maddesi",
                "ceza_metni": f"<b>{penalty_text} ile cezalandırılmasına,</b>",
                "teşdit_varsa": self.get_tesdit_or_takdiren(form_data),
                "musterik_fail_delalet": "TCK'nın 37/1 maddesi delaleti ile " if form_data.get("joint_perpetration", False) else "",
                "birden_fazla_nitelikli_hal": birden_fazla_nitelikli_hal,
                "taksir_agirlik_ifadesi": taksir_agirlik_ifadesi,
                "suc_ek": suc_ek,
                "suc_on_ek": suc_on_ek,
            }
            if self.crime_name == "Reşit Olmayanla Cinsel İlişki":
                variables["suc_adi"] = "reşit olmayanla cinsel ilişki"
                if article == "104/3":
                    variables["madde_kodu"] = "104/3 maddesi delaleti ile TCK'nın 104/2"
                    variables["madde_eki"] = " maddesi"

            if self._is_taksirli_suc():
                template = (
                    "{Sanığın} {suc_on_ek}<b>{suc_adi}</b> suçunu{suc_ek} işlediği sabit olmakla; suçun işleniş biçimi, "
                    "suçun işlendiği yer ve zaman, suçun konusu ve önemi, {birden_fazla_nitelikli_hal}{taksir_agirlik_ifadesi}"
                    "göz önüne alınarak eylemine uyan {musterik_fail_delalet}TCK'nın {madde_kodu}{madde_eki} uyarınca "
                    "{teşdit_varsa}{ceza_metni}"
                )
            else:
                template = (
                    "{Sanığın} {suc_on_ek}<b>{suc_adi}</b> suçunu{suc_ek} işlediği sabit olmakla; suçun işleniş biçimi, "
                    "suçun işlendiği yer ve zaman, suçun konusu ve önemi, {birden_fazla_nitelikli_hal}{sanığın} amaç ve saiki "
                    "göz önüne alınarak eylemine uyan {musterik_fail_delalet}TCK'nın {madde_kodu}{madde_eki} uyarınca "
                    "{teşdit_varsa}{ceza_metni}"
                )
            return self.apply_child_actor_roles(self.safe_format(template, variables))
        except Exception as e:
            print(f"Hata: {e}")
            return "Temel suç cümlesi oluşturulamadı."
        
    def generate_qualified_sentence(self, qualified_data, penalty_result):
        """Nitelikli hal cümlesini oluştur"""
        # Alt sınıflarda override edilecek
        return f"Nitelikli hal cümlesi: {qualified_data['code']}"

    def _tr_lower(self, text):
        try:
            return str(text).translate(str.maketrans({"I": "ı", "İ": "i"})).lower()
        except Exception:
            return str(text).lower()

    def _default_crime_name_for_sentence(self, article_code=None):
        """Varsayılan suç adı ifadesini dinamik üret."""
        try:
            if article_code and article_code in self.crime_data.get("fikralar", {}):
                label = str(self.crime_data["fikralar"][article_code].get("label", "")).strip()
                # Sondaki "(123/1)" bölümünü at
                label = re.sub(r"\s*\([^)]*\)\s*$", "", label).strip()
                if label:
                    return self._tr_lower(label)
            if self.crime_name:
                return self._tr_lower(self.crime_name)
        except Exception:
            pass
        return "suç"

    def reset_ratio_inputs_to_defaults(self):
        """Formdaki oran kutularını registry varsayılanlarına döndür."""
        try:
            if getattr(self, "possible_intent_ratio", None) is not None:
                self.possible_intent_ratio.setText(self.get_ratio_default("intent:olasi_kast", "1/3"))
            if getattr(self, "conscious_negligence_ratio", None) is not None:
                self.conscious_negligence_ratio.setText(self.get_ratio_default("intent:bilincli_taksir", "1/3"))

            for code, ratio_edit in (self.qualified_ratios or {}).items():
                nitelik = (self.qualified_meta or {}).get(code, {})
                fallback = str(nitelik.get("varsayilan_oran", ratio_edit.text() if ratio_edit else "")).strip()
                if ratio_edit is not None:
                    ratio_edit.setText(self.get_ratio_default(f"qualified:{code}", fallback))

            for key, ratio_edit in (self.common_ratios or {}).items():
                if ratio_edit is None:
                    continue
                if key == "yas_kucuklugu":
                    selected_code = "31/3"
                    sub = (self.common_sub_options or {}).get("yas_kucuklugu")
                    if isinstance(sub, QButtonGroup):
                        checked = sub.checkedButton()
                        if checked:
                            m = re.search(r"\(([^)]+)\)", checked.text())
                            if m:
                                selected_code = m.group(1).strip()
                    ratio_edit.setText(self.get_ratio_default(f"common:yas_kucuklugu:{selected_code}", ratio_edit.text()))
                elif key == "etkin_pismanlik_168":
                    sub = (self.common_sub_options or {}).get("etkin_pismanlik_168")
                    checked = sub.checkedButton() if isinstance(sub, QButtonGroup) else None
                    meta = self.effective_remorse_168_map.get(checked.text(), {}) if checked else {}
                    ratio_edit.setText(str(meta.get("ratio", ratio_edit.text())))
                else:
                    ratio_edit.setText(self.get_ratio_default(f"common:{key}", ratio_edit.text()))

            # Suça özel oran kutuları
            if hasattr(self, "ep_192_3_ratio") and getattr(self, "ep_192_3_ratio", None) is not None:
                self.ep_192_3_ratio.setText(self.get_ratio_default("special:etkin_pismanlik_192_3", "1/2"))

            # Kasten Yaralama özel tarih rejimi oranları
            if hasattr(self, "_sync_87_ratio_inputs"):
                self._sync_87_ratio_inputs()
            if hasattr(self, "aggravated_ratios") and isinstance(self.aggravated_ratios, dict):
                ratio_873 = self.aggravated_ratios.get("87/3")
                if ratio_873 is not None:
                    ratio_873.setText(self.get_ratio_default("aggravated:87/3", "1/12"))
        except Exception as e:
            print(f"Hata: {e}")
        
    def clear_form(self):
        """Formu temizle"""
        try:
            # Ceza girişlerini sıfırla
            self._set_numeric_input(self.year_spin, 0)
            self._set_numeric_input(self.month_spin, 0)
            self._set_numeric_input(self.day_spin, 0)
            self._set_numeric_input(self.fine_spin, 0)
            if hasattr(self, "fine_daily_100"):
                self.fine_daily_100.setChecked(True)
            if hasattr(self, "fine_daily_custom"):
                self._set_numeric_input(self.fine_daily_custom, 0)
            if hasattr(self, "fine_daily_widget"):
                self.fine_daily_widget.setVisible(False)
            self.threat_checkbox.setChecked(False)
            if hasattr(self, "joint_perp_checkbox"):
                self.joint_perp_checkbox.setChecked(False)
            if hasattr(self, "legal_claim_checkbox"):
                self.legal_claim_checkbox.setChecked(False)
            
            # Nitelikli halleri temizle
            for cb in self.qualified_checkboxes.values():
                cb.setChecked(False)
            
            # Ortak hükümleri temizle
            for cb in self.common_checkboxes.values():
                cb.setChecked(False)

            # Di?er h?k?mleri temizle
            for cb in self.other_checkboxes.values():
                cb.setChecked(False)

            kazan_group = self.other_sub_options.get("kazanilmis_hak")
            if isinstance(kazan_group, QButtonGroup):
                for btn in kazan_group.buttons():
                    if btn.text() == "İstinaf":
                        btn.setChecked(True)
                        break

            sec_group = self.other_sub_options.get("secenek_yaptirim")
            if isinstance(sec_group, QButtonGroup):
                for btn in sec_group.buttons():
                    btn.setAutoExclusive(False)
                    btn.setChecked(False)
                    btn.setAutoExclusive(True)
                for btn in sec_group.buttons():
                    if "100 TL" in btn.text():
                        btn.setChecked(True)
                        break
            elif isinstance(sec_group, dict):
                daily_group = sec_group.get("daily_group")
                if isinstance(daily_group, QButtonGroup):
                    for btn in daily_group.buttons():
                        btn.setAutoExclusive(False)
                        btn.setChecked(False)
                        btn.setAutoExclusive(True)
                    for btn in daily_group.buttons():
                        if "100 TL" in btn.text():
                            btn.setChecked(True)
                            self._last_option_daily_radio = btn
                            break
                daily_custom = sec_group.get("daily_custom")
                if daily_custom is not None:
                    self._set_numeric_input(daily_custom, 0)
                apply_toggle = sec_group.get("apply_toggle")
                if isinstance(apply_toggle, QCheckBox):
                    apply_toggle.setChecked(False)
                apply_group = sec_group.get("apply_group")
                if isinstance(apply_group, QButtonGroup):
                    apply_group.setExclusive(False)
                    for btn in apply_group.buttons():
                        btn.setChecked(False)
                    apply_group.setExclusive(True)

            ertele_sub = self.other_sub_options.get("erteleme", {})
            ertele_group = ertele_sub.get("choice_group") if isinstance(ertele_sub, dict) else None
            if isinstance(ertele_group, QButtonGroup):
                ertele_group.setExclusive(False)
                for btn in ertele_group.buttons():
                    btn.setChecked(False)
                ertele_group.setExclusive(True)
            ertele_reasons = ertele_sub.get("reasons", {}) if isinstance(ertele_sub, dict) else {}
            for rcb in ertele_reasons.values():
                rcb.setChecked(False)

            musadere_sub = self.other_sub_options.get("esya_musaderesi", {})
            musadere_opts = musadere_sub.get("options", {}) if isinstance(musadere_sub, dict) else {}
            for rcb in musadere_opts.values():
                rcb.setChecked(False)

            tek_group = self.other_sub_options.get("tekerrur")
            if isinstance(tek_group, QButtonGroup):
                for btn in tek_group.buttons():
                    if "1. kez" in btn.text():
                        btn.setChecked(True)
                        break

            hagb_sub = self.other_sub_options.get("hagb", {})
            mode_group = hagb_sub.get("mode_group") if isinstance(hagb_sub, dict) else None
            if isinstance(mode_group, QButtonGroup):
                for btn in mode_group.buttons():
                    if "HAGB Yap" in btn.text():
                        btn.setChecked(True)
                        break

            reasons = hagb_sub.get("reasons", {}) if isinstance(hagb_sub, dict) else {}
            for rcb in reasons.values():
                rcb.setChecked(False)

            vekalet_group = self.litigation_sub_options.get("vekalet_ucreti")
            if isinstance(vekalet_group, QButtonGroup):
                for btn in vekalet_group.buttons():
                    if "Tek Sanıklı" in btn.text():
                        btn.setChecked(True)
                        break

            yargi_group = self.litigation_sub_options.get("yargilama_gideri")
            if isinstance(yargi_group, QButtonGroup):
                for btn in yargi_group.buttons():
                    if "Tek Sanık" in btn.text():
                        btn.setChecked(True)
                        break

            for cb in self.litigation_checkboxes.values():
                cb.setChecked(False)

            for cb in self.protective_checkboxes.values():
                cb.setChecked(False)

            tutuk_group = self.protective_sub_options.get("tutukluluk")
            if isinstance(tutuk_group, QButtonGroup):
                for btn in tutuk_group.buttons():
                    if btn.text() == "Tutukluluk Devam Kararı":
                        btn.setChecked(True)
                        break

            adli_kontrol = self.protective_sub_options.get("adli_kontrol")
            if isinstance(adli_kontrol, dict):
                mode_group = adli_kontrol.get("mode_group")
                if isinstance(mode_group, QButtonGroup):
                    mode_group.setExclusive(False)
                    for btn in mode_group.buttons():
                        btn.setChecked(False)
                    mode_group.setExclusive(True)
                for sub_cb in (adli_kontrol.get("options", {}) or {}).values():
                    sub_cb.setChecked(False)
                options_container = adli_kontrol.get("options_container")
                if isinstance(options_container, QWidget):
                    options_container.setVisible(False)

            ky = self.kanun_yollari_controls if isinstance(self.kanun_yollari_controls, dict) else {}
            ky_cb = ky.get("checkbox")
            if isinstance(ky_cb, QCheckBox):
                ky_cb.setChecked(False)
            court_group = ky.get("court_group")
            if isinstance(court_group, QButtonGroup):
                for btn in court_group.buttons():
                    if "Asliye" in btn.text():
                        btn.setChecked(True)
                        break
            asliye_group = ky.get("asliye_group")
            if isinstance(asliye_group, QButtonGroup):
                for btn in asliye_group.buttons():
                    if btn.text() == "İstinaf":
                        btn.setChecked(True)
                        break
            agir_group = ky.get("agir_group")
            if isinstance(agir_group, QButtonGroup):
                for btn in agir_group.buttons():
                    if btn.text() == "İstinaf":
                        btn.setChecked(True)
                        break
            
            # Olası kast/bilinçli taksir temizle
            if getattr(self, 'possible_intent_cb', None) is not None:
                self.possible_intent_cb.setChecked(False)
            if getattr(self, 'conscious_negligence_cb', None) is not None:
                self.conscious_negligence_cb.setChecked(False)
            
            # Takdiri indirim varsayılan duruma getir
            if hasattr(self, 'takdiri_uygula_radio'):
                self.takdiri_uygula_radio.setChecked(True)

            # Oran alanlarını kayıtlı varsayılanlara döndür
            self.reset_ratio_inputs_to_defaults()
            
            # Varsayılan değerleri yükle
            self.load_default_values()
        except Exception as e:
            print(f"Hata: {e}")
