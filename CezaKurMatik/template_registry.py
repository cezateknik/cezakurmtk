#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
import os
import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from data.suc_tanimlari import kanun_2313_base_template, suc_tanimlari


PLACEHOLDER_RE = re.compile(r"\[[^\]]+\]")
# Unicode uyumlu: {teşdit_varsa}, {sanığın}, {Sanığın} gibi Türkçe karakterli
# format değişkenlerini de yakalar.
BRACE_VAR_RE = re.compile(r"\{[^\W][\w]*\}", re.UNICODE)
LOCK_RE = re.compile(r"\{\{LOCK:(.*)\}\}", re.DOTALL)
TAG_RE = re.compile(r"</?\s*([a-zA-Z0-9]+)(?:\s+[^>]*)?/?>")
ALLOWED_RICH_TAGS = {"b", "i", "br", "span"}


@dataclass
class TemplateRecord:
    template_id: str
    module: str
    group: str
    title: str
    version: int
    format: str
    template_text: str
    placeholders: List[str]
    protected_tokens: List[str]
    rules_ref: str


class TemplateRegistry:
    def __init__(self, base_dir: Path):
        self.base_dir = base_dir
        self.templates_dir = self.base_dir / "templates"
        self.defaults_path = self.templates_dir / "defaults.json"
        self.user_templates_dir = self._user_templates_dir()
        self.overrides_path = self.user_templates_dir / "user_overrides.json"
        self.templates_dir.mkdir(parents=True, exist_ok=True)
        self.user_templates_dir.mkdir(parents=True, exist_ok=True)
        self._migrate_local_overrides_if_needed()
        self.defaults: Dict[str, TemplateRecord] = {}
        self.overrides: Dict[str, Dict[str, str]] = {}
        self.load()

    def _user_templates_dir(self) -> Path:
        """Kullanıcı değişikliklerini exe içi/geçici dizin yerine kalıcı alanda tut."""
        appdata = os.environ.get("APPDATA")
        if appdata:
            return Path(appdata) / "CezaKurMatik" / "templates"
        return Path.home() / ".CezaKurMatik" / "templates"

    def _migrate_local_overrides_if_needed(self) -> None:
        old_path = self.templates_dir / "user_overrides.json"
        if not old_path.exists():
            return
        try:
            old_data = self._read_json(old_path, {})
            new_data = self._read_json(self.overrides_path, {}) if self.overrides_path.exists() else {}
            if isinstance(old_data, dict) and isinstance(new_data, dict):
                merged = dict(old_data)
                merged.update(new_data)
                self.overrides_path.write_text(json.dumps(merged, ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception:
            pass

    def load(self) -> None:
        if not self.defaults_path.exists():
            self._write_seed_defaults()
        raw_defaults = self._read_json(self.defaults_path, {"templates": []})
        raw_defaults = self._merge_seed_templates(raw_defaults)
        self.defaults = {}
        for item in raw_defaults.get("templates", []):
            template_id = item["template_id"]
            rec = TemplateRecord(
                template_id=template_id,
                module=self._normalize_module_name(self._repair_text(item.get("module", "")), template_id),
                group=self._repair_text(item.get("group", "")),
                title=self._repair_text(item.get("title", template_id)),
                version=int(item.get("version", 1)),
                format=item.get("format", "plain"),
                template_text=self._repair_text(item.get("template_text", "")),
                placeholders=list(item.get("placeholders", [])),
                protected_tokens=list(item.get("protected_tokens", [])),
                rules_ref=item.get("rules_ref", ""),
            )
            rec.group, rec.title = self._normalize_group_and_title(rec.template_id, rec.group, rec.title)
            # "{sanigin}" gibi format değişkenlerini de kilitli token setine dahil et.
            dynamic_tokens = self._extract_protected_tokens(rec.template_text)
            rec.placeholders = sorted(set(rec.placeholders).union(dynamic_tokens))
            rec.protected_tokens = sorted(set(rec.protected_tokens).union(dynamic_tokens))
            self.defaults[rec.template_id] = rec
        self.overrides = self._read_json(self.overrides_path, {})

    def _repair_text(self, text: str) -> str:
        s = str(text or "")
        s = self._fix_mojibake(s)

        replacements = {
            "Kolluga": "Kolluğa",
            "Idare": "İdare",
            "Imha": "İmha",
            "Sahibine Iade": "Sahibine İade",
            "Itiraz": "İtiraz",
            "Istinaf": "İstinaf",
            "Temel Su?": "Temel Suç",
            "Temel Suç?": "Temel Suç",
            "Ortak H?k?mler": "Ortak Hükümler",
            "H?K?M": "Hüküm",
            "H?k?m": "Hüküm",
            "San???n": "Sanığın",
            "san???n": "sanığın",
            "San??n": "Sanığın",
            "san??n": "sanığın",
            "su?unu": "suçunu",
            "su?u": "suçu",
            "su?": "suç",
            "i?ledi?i": "işlediği",
            "i?ledi?i": "işlediği",
            "i?lendi?i": "işlendiği",
            "i?leni?": "işleniş",
            "bi?imi": "biçimi",
            "anla??ld???ndan": "anlaşıldığından",
            "anla??ld???": "anlaşıldığı",
            "cezas?nda": "cezasında",
            "TCK'n?n": "TCK'nın",
            "uyar?nca": "uyarınca",
            "oran?nda": "oranında",
            "yap?larak": "yapılarak",
            "?nemi": "önemi",
            "ama?": "amaç",
            "g?z ?n?ne al?narak": "göz önüne alınarak",
            "dÃ¼zenlenen": "düzenlenen",
            "suÃ§un": "suçun",
            "Ã¼Ã§": "üç",
            "kiÅŸi": "kişi",
            "tarafÄ±ndan": "tarafından",
            "birlikte iÅŸlendiÄŸi": "birlikte işlendiği",
            "anlaÅŸÄ±ldÄ±ÄŸÄ±ndan": "anlaşıldığından",
            "cezada TCK'nÄ±n": "cezada TCK'nın",
            "uyarÄ±nca": "uyarınca",
            "oranÄ±nda": "oranında",
            "artÄ±rÄ±m yapÄ±larak": "artırım yapılarak",
            "DolandÄ±rÄ±cÄ±lÄ±k": "Dolandırıcılık",
            "Ä°": "İ",
            "Ä±": "ı",
            "Ã§": "ç",
            "Ã¶": "ö",
            "Ã¼": "ü",
            "ÅŸ": "ş",
            "ÄŸ": "ğ",
        }
        for old, new in replacements.items():
            s = s.replace(old, new)
        return s

    def _fix_mojibake(self, text: str) -> str:
        s = str(text or "")
        if any(ch in s for ch in ("Ã", "Ä", "Å")):
            try:
                fixed = s.encode("latin1").decode("utf-8")
                if fixed:
                    s = fixed
            except Exception:
                pass
        return s

    def _normalize_module_name(self, module: str, template_id: str = "") -> str:
        """UI'da modül adlarını tekilleştir."""
        m = str(module or "").strip()
        if not m and template_id:
            m = str(template_id).split("/", 1)[0]

        alias_map = {
            "Hirsizlik": "Hırsızlık",
            "hirsizlik": "Hırsızlık",
            "KastenYaralama": "Kasten Yaralama",
            "kasten_yaralama": "Kasten Yaralama",
            "HurriyettenYoksun": "Kişiyi Hürriyetinden Yoksun Kılma",
            "hurriyetten_yoksun": "Kişiyi Hürriyetinden Yoksun Kılma",
            "HatirayaHakaret": "Kişinin Hatırasına Hakaret",
            "hatiraya_hakaret": "Kişinin Hatırasına Hakaret",
            "MalaZarar": "Mala Zarar Verme",
            "mala_zarar": "Mala Zarar Verme",
            "Santaj": "Şantaj",
            "santaj": "Şantaj",
            "DigerHukumler": "Diğer Hükümler",
            "OrtakHukumler": "Ortak Hükümler",
            "KanunYollari": "Kanun Yolları",
            "yargilama_giderleri": "Yargılama Giderleri",
        }
        if m in alias_map:
            return alias_map[m]

        prefix = str(template_id or "").split("/", 1)[0]
        prefix_map = {
            "hirsizlik": "Hırsızlık",
            "kasten_yaralama": "Kasten Yaralama",
            "hurriyetten_yoksun": "Kişiyi Hürriyetinden Yoksun Kılma",
            "hatiraya_hakaret": "Kişinin Hatırasına Hakaret",
            "mala_zarar": "Mala Zarar Verme",
            "santaj": "Şantaj",
            "diger_hukumler": "Diğer Hükümler",
            "ortak_hukumler": "Ortak Hükümler",
            "kanun_yollari": "Kanun Yolları",
            "yargilama_giderleri": "Yargılama Giderleri",
            "konut": "Konut Dokunulmazlığının İhlali",
            "tehdit": "Tehdit",
            "hakaret": "Hakaret",
            "yagma": "Yağma",
            "dolandiricilik": "Dolandırıcılık",
        }
        if prefix in prefix_map:
            return prefix_map[prefix]
        return m

    def _normalize_group_and_title(self, template_id: str, group: str, title: str) -> Tuple[str, str]:
        g = str(group or "")
        t = str(title or "")

        # Unicode birleşik karakter düzeltmesi (örn. IÌ‡)
        try:
            import unicodedata
            g = unicodedata.normalize("NFC", g)
            t = unicodedata.normalize("NFC", t)
        except Exception:
            pass

        # Bozuk "IÌ‡" dizilimini sadeleştir
        g = g.replace("IÌ‡", "İ")
        t = t.replace("IÌ‡", "İ")

        ascii_word_map = {
            "Uc": "Üç",
            "Iki": "İki",
            "Ikinci": "İkinci",
            "Imha": "İmha",
            "Iade": "İade",
            "Idare": "İdare",
            "Cocuk": "Çocuk",
            "Cocuga": "Çocuğa",
            "Cocugun": "Çocuğun",
            "Kucuklugu": "Küçüklüğü",
            "Pismanlik": "Pişmanlık",
            "Miktari": "Miktarı",
            "Yargilama": "Yargılama",
            "Gideri": "Gideri",
            "Giderleri": "Giderleri",
            "Yagma": "Yağma",
            "Hukum": "Hüküm",
            "Hukumler": "Hükümler",
            "Kolluga": "Kolluğa",
        }
        for old, new in ascii_word_map.items():
            g = re.sub(rf"\b{re.escape(old)}\b", new, g)
            t = re.sub(rf"\b{re.escape(old)}\b", new, t)

        g = g.replace("Temel Suc", "Temel Suç")
        g = g.replace("Temel Su?", "Temel Suç")
        g = g.replace("Agirlasmis", "Ağırlaşmış Yaralama")
        g = g.replace("Base Crime", "Temel Suç")
        g = g.replace("Qualified", "Nitelikli Haller")
        g = g.replace("Intent", "Kast ve Taksir")
        g = g.replace("Ortak H?k?mler", "Ortak Hükümler")
        g = g.replace("H?K?M", "Hüküm")

        t = t.replace("Temel Suc", "Temel Suç")
        t = t.replace("Temel Su?", "Temel Suç")
        t = t.replace("Temel Suç?", "Temel Suç")
        t = t.replace("Agirlasmis", "Ağırlaşmış")
        t = t.replace(" Ve ", " ve ")
        t = t.replace("Temel Su", "Temel Suç")
        t = t.replace("Olas Kast", "Olası Kast")
        t = t.replace("H?K?M", "Hüküm")
        t = t.replace("H?k?m", "Hüküm")
        t = t.replace("Imha", "İmha")
        t = t.replace("Iade", "İade")
        t = re.sub(r"\s{2,}", " ", t).strip()

        # Yazım hatası kaynaklı aşırı tekrarlar: "Suçççç", "İİİ" vb.
        # 3+ tekrar eden aynı harfi teke indir.
        g = re.sub(r"([A-Za-zÇĞİÖŞÜçğıöşü])\1{2,}", r"\1", g)
        t = re.sub(r"([A-Za-zÇĞİÖŞÜçğıöşü])\1{2,}", r"\1", t)
        # Kalan özel hata: "Suçç" / "SUÇÇ" vb.
        g = re.sub(r"Suçç+", "Suç", g, flags=re.IGNORECASE)
        t = re.sub(r"Suçç+", "Suç", t, flags=re.IGNORECASE)
        g = re.sub(r"\s{2,}", " ", g).strip(" -_")
        t = re.sub(r"\s{2,}", " ", t).strip(" -_")

        # Madde/fıkra numarası görünümü: "54 1" -> "54/1"
        t = re.sub(r"\b(\d{2,3})\s+(\d{1,2})\b", r"\1/\2", t)

        # Başlıklardaki bozuk title-case düzeltmesi (İTiraz -> İtiraz vb.)
        def _tr_lower(s: str) -> str:
            # Avoid maketrans crashes with mojibake keys.
            return str(s).replace("I", "ı").replace("İ", "i").lower()

        def _tr_upper_first(s: str) -> str:
            if not s:
                return s
            first = s[0].replace("i", "İ").replace("ı", "I").upper()
            return first + s[1:]

        acronyms = {"TCK", "CMK", "HAGB", "BYU", "TL", "UDF"}

        def _fix_word(m):
            w = m.group(0)
            core = w.strip()
            if not core:
                return w
            # Tümü büyük ve kısa kısaltmaları koru
            if core.upper() in acronyms:
                return core.upper()
            lowered = _tr_lower(core)
            return _tr_upper_first(lowered)

        t = re.sub(r"[A-Za-zÇĞİÖŞÜçğıöşü]+", _fix_word, t)

        if str(template_id or "").startswith("kasten_yaralama/agirlasmis/"):
            t = re.sub(r"\b87\s+1\b", "87/1", t)
            t = re.sub(r"\b87\s+2\b", "87/2", t)
            t = re.sub(r"\b87\s+3\b", "87/3", t)
            t = re.sub(r"\b87\s+4\b", "87/4", t)

        if str(template_id or "").startswith("yagma/base_crime/temel_su__1"):
            g = "Temel Suç"
            t = "Temel Suç"
        if str(template_id or "").startswith("yagma/intent/olas_kast_2"):
            g = "Kast ve Taksir"
            t = "Olası Kast"
        if "/fallback/" in str(template_id or ""):
            if "base_crime" in str(template_id or ""):
                g = "Temel Suç"
            elif "qualified" in str(template_id or ""):
                g = "Nitelikli Haller"
            t = "Genel Şablon"

        return g, t

    @staticmethod
    def _is_deprecated_template_id(template_id: str) -> bool:
        """Özel form akışlarının yerini aldığı, artık hiç render edilmeyen taslaklar."""
        tid = str(template_id or "")

        if re.match(r"^koruma_tedbirleri/adli_kontrol/109_3_[a-z]/v1$", tid):
            return True

        if tid.startswith("banka_kredi_karti/base_crime/245_") and tid.endswith(("/v1", "/v2")):
            return True
        if tid.startswith("dolandiricilik/base_crime/159_1/") and not tid.endswith("/v4"):
            return True
        if tid.startswith("gorevi_yaptirmamak_icin_direnme/") and tid.endswith("/v1"):
            return True

        deprecated_prefixes = (
            "banka_veya_kredi_kartlarinin_kotuye_kullanilmasi/",
            "bedelsiz_senedi_kullanma/",
            "hukumlu_veya_tutuklunun_kacmasi/qualified/",
            "kisiyi_hurriyetinden_yoksun_kilma/",
            "kullanmak_icin_uyusturucu_veya_uyarici_madde_bulundurma_kullanma/",
            "mala_zarar_verme/",
            "santaj/base_crime/",
            "suc_esyasinin_satin_alinmasi_veya_kabul_edilmesi/",
            "tehdit/base_crime/",
            "tehdit/qualified/",
            "trafik_guvenligini_tehlikeye_sokma/",
            "imar_kirliligine_neden_olma/",
            "uyusturucu_veya_uyarici_madde_ticareti_yapma/",
            "kasten_oldurme/qualified/",
            "kasten_yaralama/base_crime/",
            "kasten_yaralama/qualified/",
        )
        if tid.startswith(deprecated_prefixes):
            return True

        deprecated_exact = {
            "dolandiricilik/qualified/159_1/v1",
            "genel_guvenligin_kasten_tehlikeye_sokulmasi/base_crime/170_1/v1",
            "genel_guvenligin_kasten_tehlikeye_sokulmasi/base_crime/170_1_2_c_mle/v1",
            "genel_guvenligin_kasten_tehlikeye_sokulmasi/base_crime/170_3/v1",
            "hirsizlik/base_crime/144_1_a/v1",
            "hirsizlik/base_crime/144_1_b/v1",
            "hukumlu_veya_tutuklunun_kacmasi/base_crime/292_2/v1",
            "kasten_oldurme/base_crime/81_1/v1",
            "kisinin_hatirasina_hakaret/base_crime/130_1/v1",
            "kisinin_hatirasina_hakaret/base_crime/130_2/v1",
            "konut_dokunulmazliginin_ihlali/base_crime/116_4/v1",
        }
        return tid in deprecated_exact

    def _merge_seed_templates(self, raw_defaults: Dict) -> Dict:
        changed = False
        deprecated_ids = {
            # 85/2 artık iki ayrı seçenekli şablonla yönetiliyor.
            "taksirle_oldurme/base_crime/85_2/v1",
            # Yağmada eski base hattı bırakıldı; base_crime hattı kullanılıyor.
            "yagma/base/148_1/v1",
            "yagma/base/148_1_default/v1",
            "yagma/base/148_2/v1",
            "yagma/base/149_1/v1",
        }
        templates_list = [t for t in raw_defaults.get("templates", []) if isinstance(t, dict)]
        cleaned_list = [
            t for t in templates_list
            if t.get("template_id") not in deprecated_ids
            and not self._is_deprecated_template_id(t.get("template_id"))
        ]
        if len(cleaned_list) != len(templates_list):
            raw_defaults["templates"] = cleaned_list
            changed = True

        existing = {t.get("template_id"): t for t in raw_defaults.get("templates", []) if isinstance(t, dict)}
        merged_seed = (
            self._seed_templates()
            + self._adli_kontrol_full_sentence_templates()
            + self._auto_templates_from_crime_definitions()
        )
        for seed_tpl in merged_seed:
            tid = seed_tpl["template_id"]
            if tid in deprecated_ids or self._is_deprecated_template_id(tid):
                continue
            if (
                tid in existing
                and seed_tpl.get("rules_ref") == "adli_kontrol_full_sentence"
                and any(token in str(existing[tid].get("template_text", "")) for token in ("[CODE]", "[MEASURE]", "[RESULT]"))
            ):
                existing[tid].update(seed_tpl)
                changed = True
            elif tid not in existing:
                raw_defaults.setdefault("templates", []).append(seed_tpl)
                changed = True
        if changed:
            self._write_json(self.defaults_path, raw_defaults)
        return raw_defaults

    def _slugify(self, text: str) -> str:
        # Avoid maketrans length errors when mojibake chars appear in source strings.
        s = str(text or "")
        repl = (
            ("ç", "c"), ("ğ", "g"), ("ı", "i"), ("ö", "o"), ("ş", "s"), ("ü", "u"),
            ("Ç", "C"), ("Ğ", "G"), ("İ", "I"), ("Ö", "O"), ("Ş", "S"), ("Ü", "U"),
            # Common mojibake fallbacks
            ("ç", "c"), ("ğ", "g"), ("ı", "i"), ("ö", "o"), ("ş", "s"), ("ü", "u"),
            ("Ç", "C"), ("Ğ", "G"), ("İ", "I"), ("Ö", "O"), ("Ş", "S"), ("Ü", "U"),
        )
        for old, new in repl:
            s = s.replace(old, new)
        s = re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_").lower()
        return s or "genel"

    def _norm_article(self, article_code: str) -> str:
        return re.sub(r"[^A-Za-z0-9]+", "_", str(article_code or "")).strip("_").lower() or "madde"

    def _adli_kontrol_full_sentence_templates(self) -> List[Dict]:
        measures = [
            ("yurt_disina_cikamamak", "109/3-a", "Yurt dışına çıkamamak", "yurt dışına çıkamamak"),
            ("belirli_yerlere_basvurmak", "109/3-b", "Belirli yerlere başvurmak", "haftada bir gün pazar günleri saat 08.00 - 24.00 arasında İMZA ATMAK SURETİ İLE"),
            ("cagrilara_ve_kontrol_tedbirlerine_uymak", "109/3-c", "Çağrılara ve kontrol tedbirlerine uymak", "çağrılara ve belirlenen kontrol tedbirlerine uymak"),
            ("tasit_kullanamamak", "109/3-d", "Taşıt kullanamamak", "taşıt kullanamamak ve gerektiğinde sürücü belgesini teslim etmek"),
            ("tedavi_veya_muayene", "109/3-e", "Tedavi veya muayene tedbiri", "tedavi veya muayene tedbirine tâbi olmak"),
            ("guvence_miktari_yatirmak", "109/3-f", "Güvence miktarı yatırmak", "hâkimce belirlenecek güvence miktarını yatırmak"),
            ("silah_bulunduramamak", "109/3-g", "Silah bulunduramamak", "silâh bulunduramamak veya taşıyamamak"),
            ("magdur_haklari_icin_guvence", "109/3-h", "Mağdur hakları için güvence", "mağdurun haklarını güvence altına almak üzere aynî veya kişisel güvence göstermek"),
            ("aile_yukumlulukleri_nafaka_guvencesi", "109/3-ı", "Aile yükümlülükleri / nafaka güvencesi", "aile yükümlülüklerini yerine getireceğine ve nafakayı düzenli ödeyeceğine dair güvence vermek"),
            ("konutunu_terk_etmemek", "109/3-j", "Konutunu terk etmemek", "konutunu terk etmemek"),
            ("yerlesim_bolgesini_terk_etmemek", "109/3-k", "Belirli yerleşim bölgesini terk etmemek", "belirli bir yerleşim bölgesini terk etmemek"),
            ("belirlenen_yerlere_gitmemek", "109/3-l", "Belirlenen yer veya bölgelere gitmemek", "belirlenen yer veya bölgelere gitmemek"),
        ]
        intro = (
            "[Sanığa] yüklenen suçun niteliği, mevcut delil durumu, dosya kapsamındaki bilgi ve belge içerikleri, "
            "atılı suç bakımından kuvvetli suç şüphesinin varlığını gösteren somut deliller, "
            "[sanığın] kaçma şüphesi ve 100 üncü maddede belirtilen diğer tutuklama sebeplerinin varlığı ve "
            "adli kontrol tedbirinin ölçülü olduğu anlaşıldığından, "
        )
        templates = []
        for mode_key, mode_title, result_default, result_b in [
            ("uygulama", "Uygulama", "şeklinde <b>ADLİ KONTROL TEDBİRİ UYGULANMASINA,</b>", "<b>ADLİ KONTROL ALTINA ALINMASINA,</b>"),
            ("devam", "Devam", "şeklindeki <b>ADLİ KONTROL TEDBİRİNİN DEVAMINA,</b>", "<b>ADLİ KONTROL TEDBİRİNİN DEVAMINA,</b>"),
        ]:
            for key, code, title, measure in measures:
                result = result_b if key == "belirli_yerlere_basvurmak" else result_default
                templates.append({
                    "template_id": f"koruma_tedbirleri/adli_kontrol/tam_metin/{mode_key}/{key}/v1",
                    "module": "Koruma Tedbirleri",
                    "group": "Adli Kontrol",
                    "title": f"Adli Kontrol {mode_title} - {title}",
                    "version": 1,
                    "format": "rich",
                    "template_text": f"{intro}CMK'nın <b>{code}</b> maddesi uyarınca <b>{measure}</b> {result}",
                    "placeholders": ["[Sanığa]", "[sanığın]"],
                    "protected_tokens": ["[Sanığa]", "[sanığın]"],
                    "rules_ref": "adli_kontrol_full_sentence",
                })
        return templates

    def _auto_templates_from_crime_definitions(self) -> List[Dict]:
        """Suç tanımlarından otomatik şablon kayıtları üret.

        Böylece yeni eklenen suç/fıkralar Hüküm Metinlerini Değiştir ekranında
        önceden kullanılmamış olsa bile listelenir.
        """
        templates: List[Dict] = []
        for crime_name, crime in suc_tanimlari.items():
            if crime_name == "Kasten Öldürme":
                continue
            prefix = self._slugify(crime_name)

            for article_code, article in crime.get("fikralar", {}).items():
                label = str(article.get("label", article_code)).strip()
                if crime_name == "2313 sayılı Kanuna Muhalefet":
                    templates.append({
                        "template_id": f"{prefix}/base_crime/{self._norm_article(article_code)}/v1",
                        "module": crime_name,
                        "group": "Temel Suç",
                        "title": f"Temel Suç - {label}",
                        "version": 1,
                        "format": "rich",
                        "template_text": kanun_2313_base_template(article),
                        "placeholders": ["[Sanığın]", "[TEŞDİT]", "[CEZA_METNI]"],
                        "protected_tokens": ["[Sanığın]", "[TEŞDİT]", "[CEZA_METNI]"],
                        "rules_ref": "kanun_2313_base_sentence",
                    })
                    continue
                # Taksirle Öldürme 85/2 için iki ayrı seçenekli özel temel suç şablonu üret.
                if crime_name == "Taksirle Öldürme" and str(article_code) == "85/2":
                    templates.append(
                        {
                            "template_id": f"{prefix}/base_crime/85_2_cok_olum/v1",
                            "module": crime_name,
                            "group": "Temel Suç",
                            "title": "Temel Suç - 85/2 (Birden Fazla Ölüm)",
                            "version": 1,
                            "format": "rich",
                            "template_text": (
                                "[Sanığın] birden fazla insanın ölümüne neden olacak şekilde taksirle öldürme suçunu işlediği sabit olmakla; "
                                "suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, meydana gelen zararın ve taksire dayalı kusurunun "
                                "ağırlığı göz önüne alınarak eylemine uyan TCK'nın 85/2 maddesi uyarınca [TEŞDİT][CEZA_METNI]"
                            ),
                            "placeholders": ["[Sanığın]", "[TEŞDİT]", "[CEZA_METNI]"],
                            "protected_tokens": ["[Sanığın]", "[TEŞDİT]", "[CEZA_METNI]"],
                            "rules_ref": "taksirle_oldurme_85_2_cok_olum",
                        }
                    )
                    templates.append(
                        {
                            "template_id": f"{prefix}/base_crime/85_2_olum_yaralanma/v1",
                            "module": crime_name,
                            "group": "Temel Suç",
                            "title": "Temel Suç - 85/2 (Ölüm ve Yaralanma)",
                            "version": 1,
                            "format": "rich",
                            "template_text": (
                                "[Sanığın] [BIRDEN_FAZLA] kişinin ölümü ve [BIRDEN_FAZLA] kişinin yaralanmasına neden olacak şekilde "
                                "<b>taksirle ölüme ve yaralanmaya neden olma</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, "
                                "suçun işlendiği yer ve zaman, suçun konusu ve önemi, meydana gelen zararın ve taksire dayalı kusurunun ağırlığı "
                                "göz önüne alınarak eylemine uyan TCK'nın 85/2 maddesi uyarınca [TEŞDİT][CEZA_METNI]"
                            ),
                            "placeholders": ["[Sanığın]", "[BIRDEN_FAZLA]", "[TEŞDİT]", "[CEZA_METNI]"],
                            "protected_tokens": ["[Sanığın]", "[BIRDEN_FAZLA]", "[TEŞDİT]", "[CEZA_METNI]"],
                            "rules_ref": "taksirle_oldurme_85_2_olum_yaralanma",
                        }
                    )
                    continue

                template_id = f"{prefix}/base_crime/{self._norm_article(article_code)}/v1"
                text = (
                    "{Sanığın} <b>{suc_adi}</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, "
                    "suçun işlendiği yer ve zaman, suçun konusu ve önemi, {sanığın} amaç ve saiki "
                    "göz önüne alınarak eylemine uyan TCK'nın {kanun_maddesi} uyarınca {ceza_metni}"
                )
                templates.append(
                    {
                        "template_id": template_id,
                        "module": crime_name,
                        "group": "Temel Suç",
                        "title": f"Temel Suç - {label}",
                        "version": 1,
                        "format": "rich",
                        "template_text": text,
                        "placeholders": [
                            "{Sanığın}",
                            "{suc_adi}",
                            "{sanığın}",
                            "{kanun_maddesi}",
                            "{ceza_metni}",
                        ],
                        "protected_tokens": [
                            "{Sanığın}",
                            "{suc_adi}",
                            "{sanığın}",
                            "{kanun_maddesi}",
                            "{ceza_metni}",
                        ],
                        "rules_ref": "auto_seed_base_sentence",
                    }
                )

            for q in crime.get("nitelikli_haller", []):
                if not isinstance(q, dict):
                    continue
                code = str(q.get("kod", "")).strip()
                if not code:
                    continue
                q_label = str(q.get("label", code)).strip()
                template_id = f"{prefix}/qualified/{self._norm_article(code)}/v1"
                q_text = (
                    "{Sanığın} <b>{suc_adi}</b> suçunu {nitelikli_hal} işlediği anlaşıldığından; "
                    "cezasında TCK'nın {kod} uyarınca {oran} oranında indirim yapılarak {ceza_metni}"
                )
                templates.append(
                    {
                        "template_id": template_id,
                        "module": crime_name,
                        "group": "Nitelikli Haller",
                        "title": f"Nitelikli Hal - {q_label}",
                        "version": 1,
                        "format": "rich",
                        "template_text": q_text,
                        "placeholders": [
                            "{Sanığın}",
                            "{suc_adi}",
                            "{nitelikli_hal}",
                            "{kod}",
                            "{oran}",
                            "{ceza_metni}",
                        ],
                        "protected_tokens": [
                            "{Sanığın}",
                            "{suc_adi}",
                            "{nitelikli_hal}",
                            "{kod}",
                            "{oran}",
                            "{ceza_metni}",
                        ],
                        "rules_ref": "auto_seed_qualified_sentence",
                    }
                )

        return templates

    def _read_json(self, path: Path, fallback):
        try:
            if not path.exists():
                return fallback
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            return fallback

    def _write_json(self, path: Path, obj) -> None:
        path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")

    def _write_seed_defaults(self) -> None:
        seed = {"templates": self._seed_templates()}
        self._write_json(self.defaults_path, seed)

    def _record_to_dict(self, rec: TemplateRecord) -> Dict:
        return {
            "template_id": rec.template_id,
            "module": rec.module,
            "group": rec.group,
            "title": rec.title,
            "version": rec.version,
            "format": rec.format,
            "template_text": rec.template_text,
            "placeholders": list(rec.placeholders),
            "protected_tokens": list(rec.protected_tokens),
            "rules_ref": rec.rules_ref,
        }

    def _persist_defaults(self) -> None:
        payload = {"templates": [self._record_to_dict(r) for r in self.list_templates()]}
        self._write_json(self.defaults_path, payload)

    def ensure_template(
        self,
        template_id: str,
        fallback_text: str,
        module: Optional[str] = None,
        group: Optional[str] = None,
        title: Optional[str] = None,
        format_hint: Optional[str] = None,
        rules_ref: str = "",
    ) -> TemplateRecord:
        existing = self.get_record(template_id)
        if existing:
            return existing

        parts = [p for p in str(template_id).split("/") if p]
        module_val_raw = module or (parts[0].replace("_", " ").title() if parts else "Genel")
        module_val = self._normalize_module_name(module_val_raw, template_id)
        group_val = group or (parts[1].replace("_", " ").title() if len(parts) > 1 else "Genel")
        title_part = parts[-2] if len(parts) >= 2 and parts[-1].startswith("v") else (parts[-1] if parts else template_id)
        title_val = title or title_part.replace("_", " ").title()
        version = 1
        if parts and parts[-1].startswith("v"):
            try:
                version = int(parts[-1][1:])
            except Exception:
                version = 1

        inferred_format = "rich" if ("<b>" in fallback_text or "<br" in fallback_text or "<span" in fallback_text) else "plain"
        format_val = format_hint or inferred_format
        placeholders = self._extract_protected_tokens(fallback_text or "")

        rec = TemplateRecord(
            template_id=template_id,
            module=module_val,
            group=group_val,
            title=title_val,
            version=version,
            format=format_val,
            template_text=fallback_text or "",
            placeholders=placeholders,
            protected_tokens=list(placeholders),
            rules_ref=rules_ref,
        )
        self.defaults[template_id] = rec
        self._persist_defaults()
        return rec

    def promote_auto_seed_template(
        self,
        template_id: str,
        fallback_text: str,
        module: Optional[str] = None,
        group: Optional[str] = None,
        title: Optional[str] = None,
        format_hint: Optional[str] = None,
        rules_ref: str = "",
    ) -> Optional[TemplateRecord]:
        """auto_seed ile gelen jenerik şablonu formun gerçek fallback metniyle güncelle."""
        rec = self.get_record(template_id)
        if not rec:
            return None
        if not str(rec.rules_ref or "").startswith("auto_seed_"):
            return rec
        if not str(fallback_text or "").strip():
            return rec

        new_text = str(fallback_text)
        rec.template_text = new_text
        rec.module = self._normalize_module_name(module or rec.module, template_id)
        rec.group = group or rec.group
        rec.title = title or rec.title
        inferred_format = "rich" if ("<b>" in new_text or "<br" in new_text or "<span" in new_text) else "plain"
        rec.format = format_hint or inferred_format
        toks = self._extract_protected_tokens(new_text)
        rec.placeholders = sorted(set(toks))
        rec.protected_tokens = sorted(set(toks))
        if rules_ref:
            rec.rules_ref = rules_ref
        self.defaults[template_id] = rec
        self._persist_defaults()
        return rec

    def _extract_protected_tokens(self, text: str) -> List[str]:
        square_tokens = PLACEHOLDER_RE.findall(text or "")
        brace_tokens = BRACE_VAR_RE.findall(text or "")
        return sorted(set(square_tokens).union(brace_tokens))

    def _seed_templates(self) -> List[Dict]:
        return [
                {
                    "template_id": "karsiliksiz_yararlanma/provision/etkin_pismanlik_168_5/v1",
                    "module": "Karşılıksız Yararlanma",
                    "group": "Ortak Hükümler",
                    "title": "Etkin Pişmanlık (TCK 168/5)",
                    "version": 1,
                    "format": "plain",
                    "template_text": "<b>Kovuşturma</b> aşamasında mağdurun/kamunun/özel hukuk tüzel kişisinin uğradığı zararın tamamen giderildiği anlaşılmakla; TCK'nın 168/5 maddesi uyarınca {oran} oranında indirim yapılarak {ceza_metni}",
                    "placeholders": ["{oran}", "{ceza_metni}"],
                    "protected_tokens": ["{oran}", "{ceza_metni}"],
                    "rules_ref": "provision_etkin_pismanlik_168_5",
                },
                {
                    "template_id": "uyusturucu_ticareti/provision/192_3/v1",
                    "module": "Uyuşturucu veya Uyarıcı Madde Ticareti Yapma",
                    "group": "Ortak Hükümler",
                    "title": "Etkin Pişmanlık (192/3)",
                    "version": 1,
                    "format": "plain",
                    "template_text": "{Sanigin} suç haber alındıktan sonra gönüllü olarak {scope_text} hizmet ve yardım ederek etkin pişmanlık gösterdiği anlaşılmakla; yardımın niteliği de dikkate alınarak TCK'nın 192/3 maddesi uyarınca takdiren {oran} oranında indirim yapılarak {ceza_metni}",
                    "placeholders": ["{Sanigin}", "{scope_text}", "{oran}", "{ceza_metni}"],
                    "protected_tokens": ["{Sanigin}", "{scope_text}", "{oran}", "{ceza_metni}"],
                    "rules_ref": "uyusturucu_192_3_etkin",
                },
                {
                    "template_id": "kullanmak_icin_uyusturucu/provision/etkin_pismanlik_192_3/v1",
                    "module": "Kullanmak İçin Uyuşturucu veya Uyarıcı Madde Bulundurma/Kullanma",
                    "group": "Ortak Hükümler",
                    "title": "Etkin Pişmanlık (192/3)",
                    "version": 1,
                    "format": "plain",
                    "template_text": "[Sanığın] suç haber alındıktan sonra gönüllü olarak [KAPSAM] hizmet ve yardım ederek etkin pişmanlık gösterdiği anlaşılmakla; yardımın niteliği de dikkate alınarak TCK'nın 192/3 maddesi uyarınca takdiren [ORAN] oranında indirim yapılarak [CEZA_METNI]",
                    "placeholders": ["[Sanığın]", "[KAPSAM]", "[ORAN]", "[CEZA_METNI]"],
                    "protected_tokens": ["[Sanığın]", "[KAPSAM]", "[ORAN]", "[CEZA_METNI]"],
                    "rules_ref": "kullanmak_icin_uyusturucu_etkin_192_3",
                },
                {
                    "template_id": "diger_hukumler/adli_para/52_2/v1",
                    "module": "DigerHukumler",
                    "group": "Adli Para Cezası",
                    "title": "TCK 52/2 Ana Metin",
                    "version": 1,
                    "format": "rich",
                    "template_text": "TCK'nın 52/2 maddesi gereğince [sanığa] verilen adli para cezasının günlüğü takdiren [GUNLUK_TUTAR]-TL'den hesap edilerek [sanığın] <b>[TOPLAM_TL]-TL adli para cezası ile cezalandırılmasına,</b>",
                    "placeholders": ["[sanığa]", "[sanığın]", "[GUNLUK_TUTAR]", "[TOPLAM_TL]"],
                    "protected_tokens": ["[sanığa]", "[sanığın]", "[GUNLUK_TUTAR]", "[TOPLAM_TL]"],
                    "rules_ref": "compute_total_tutar",
                },
                {
                    "template_id": "yargilama_giderleri/lehe_bozma_sonrasi/v1",
                    "module": "Yargılama Giderleri",
                    "group": "Yargılama",
                    "title": "Lehe Bozma Sonrası",
                    "version": 1,
                    "format": "rich",
                    "template_text": "Bozma öncesi verilen hükmün [sanık] lehine bozulduğu anlaşılmakla; bozma sonrası yapılan yargılama giderlerinin Hazine üzerinde bırakılarak, bozma öncesi ...adet tebligat gideri ...-TL, ...adet posta gideri ...-TL, ...adli tıp gideri ...-TL olmak üzere toplam ...-TL yargılama giderinin <b>[sanıktan] tahsili ile Hazine'ye gelir kaydına,</b>",
                    "placeholders": ["[sanık]", "[sanıktan]"],
                    "protected_tokens": ["[sanık]", "[sanıktan]"],
                    "rules_ref": "lehe_bozma_sonrasi_yargilama_gideri",
                },
                {
                    "template_id": "diger_hukumler/adli_para/52_4_taksit/v1",
                    "module": "DigerHukumler",
                    "group": "Adli Para Cezası",
                    "title": "TCK 52/4 Taksit Metni",
                    "version": 1,
                    "format": "rich",
                    "template_text": "TCK'nın 52/4 maddesi gereğince [sanığa] verilen adli para cezasının ayda bir olmak üzere <b>[TAKSIT] eşit taksitte tahsiline,</b> taksitlerden birinin süresinde ödenmemesi halinde geri kalan kısmın tamamının tahsil edileceği, ödenmeyen adli para cezasının hapse çevrileceği ya da 5275 sayılı Kanunun 106/3 maddesi uyarınca kamuya yararlı bir işte çalışma kararı verilebileceği hususunda [sanığa] ihtarat yapılmasına <span style=\"color: #2563eb;\">(Yapıldı/Yapılamadı)</span>,",
                    "placeholders": ["[sanığa]", "[TAKSIT]"],
                    "protected_tokens": ["[sanığa]", "[TAKSIT]"],
                    "rules_ref": "compute_taksit",
                },
                {
                    "template_id": "diger_hukumler/adli_para/52_4_notaksit/v1",
                    "module": "DigerHukumler",
                    "group": "Adli Para Cezası",
                    "title": "Taksit Uygulanmama Metni",
                    "version": 1,
                    "format": "rich",
                    "template_text": "[Sanığa] verilen adli para cezasının miktarı dikkate alınarak taksitlendirilmesine yer olmadığına, ödenmeyen adli para cezasının hapse çevrileceği ya da 5275 sayılı Kanunun 106/3 maddesi uyarınca kamuya yararlı bir işte çalışma kararı verilebileceği hususunda [sanığa] ihtarat yapılmasına <span style=\"color: #2563eb;\">(Yapıldı/Yapılamadı)</span>,",
                    "placeholders": ["[Sanığa]", "[sanığa]"],
                    "protected_tokens": ["[Sanığa]", "[sanığa]"],
                    "rules_ref": "compute_taksit_threshold",
                },
                {
                    "template_id": "diger_hukumler/adli_para/52_4_taksit_child/v1",
                    "module": "DigerHukumler",
                    "group": "Adli Para Cezası",
                    "title": "TCK 52/4 Taksit Metni - Yaş Küçüklüğü",
                    "version": 1,
                    "format": "rich",
                    "template_text": "TCK'nın 52/4 maddesi gereğince [sanığa] verilen adli para cezasının ayda bir olmak üzere <b>[TAKSIT] eşit taksitte tahsiline,</b> taksitlerden birinin süresinde ödenmemesi halinde geri kalan kısmın tamamının 5275 sayılı Kanun'un 106/4-11 maddeleri gereğince 6183 sayılı Amme Alacaklarının Tahsil Usulü Hakkında Kanuna göre tahsil edileceği hususunda [sanığa] ihtarat yapılmasına <span style=\"color: #2563eb;\">(Yapıldı/Yapılamadı)</span>,",
                    "placeholders": ["[sanığa]", "[TAKSIT]"],
                    "protected_tokens": ["[sanığa]", "[TAKSIT]"],
                    "rules_ref": "compute_taksit_child",
                },
                {
                    "template_id": "diger_hukumler/adli_para/52_4_notaksit_child/v1",
                    "module": "DigerHukumler",
                    "group": "Adli Para Cezası",
                    "title": "Taksit Uygulanmama Metni - Yaş Küçüklüğü",
                    "version": 1,
                    "format": "rich",
                    "template_text": "[Sanığa] verilen adli para cezasının miktarı dikkate alınarak taksitlendirilmesine yer olmadığına, ödenmeyen adli para cezasının 5275 sayılı Kanun'un 106/4-11 maddeleri gereğince, 6183 sayılı Amme Alacaklarının Tahsil Usulü Hakkında Kanuna göre tahsil edileceği hususunda [sanığa] ihtarat yapılmasına <span style=\"color: #2563eb;\">(Yapıldı/Yapılamadı)</span>,",
                    "placeholders": ["[Sanığa]", "[sanığa]"],
                    "protected_tokens": ["[Sanığa]", "[sanığa]"],
                    "rules_ref": "compute_taksit_threshold_child",
                },
                {
                    "template_id": "diger_hukumler/erteleme/yap/v1",
                    "module": "DigerHukumler",
                    "group": "Erteleme",
                    "title": "Erteleme Yap",
                    "version": 1,
                    "format": "rich",
                    "template_text": "[Sanığın] daha önceden kasıtlı bir suçtan dolayı üç aydan fazla hapis cezasına mahkum edilmemiş olması ve suçu işledikten sonra yargılama sürecinde gösterdiği pişmanlık dolayısıyla tekrar suç işlemeyeceği konusunda kanaatin oluşması nedeniyle TCK'nın 51/1 maddesi gereğince [sanığa] verilen hapis cezasının <b>ERTELENMESİNE,</b><br>TCK'nın 51/3 maddesi gereğince [sanığın] <b>[DENETIM_SURESI]</b> süre ile denetime tabi tutulmasına,<br>Denetim süresi içerisinde [sanık] hakkında herhangi bir yükümlülük belirlenmesine ve uzman kişi görevlendirilmesine yer olmadığına,<br>TCK'nın 51/7-8 maddesi yönünde [sanığa] denetim süresi içerisinde kasıtlı bir suç işlemesi halinde ertelenen hapis cezasının kısmen veya tamamen infaz kurumunda çektirileceğinin, denetim süresinin iyi halli olarak geçirilmesi halinde ise hapis cezasının infaz edilmiş sayılacağının <b>İHTARINA</b> <span style=\"color: #2563eb;\">(Yapıldı/Yapılamadı)</span>,",
                    "placeholders": ["[sanığa]", "[sanığın]", "[sanık]", "[DENETIM_SURESI]"],
                    "protected_tokens": ["[sanığa]", "[sanığın]", "[sanık]", "[DENETIM_SURESI]"],
                    "rules_ref": "age_variant_replace",
                },
                {
                    "template_id": "diger_hukumler/erteleme/yapma/birlesik/v1",
                    "module": "DigerHukumler",
                    "group": "Erteleme",
                    "title": "Erteleme Yapma - Birleşik Gerekçeler",
                    "version": 1,
                    "format": "rich",
                    "template_text": "[GEREKCELER] [sanığa] verilen hapis cezasının 5237 sayılı TCK'nın 51.maddesi gereğince <b>ertelenmesine yer olmadığına,</b>",
                    "placeholders": ["[GEREKCELER]", "[sanığa]"],
                    "protected_tokens": ["[GEREKCELER]", "[sanığa]"],
                    "rules_ref": "combine_erteleme_rejection_reasons",
                },
                {
                    "template_id": "diger_hukumler/hagb/yapma/birlesik/v1",
                    "module": "DigerHukumler",
                    "group": "HAGB",
                    "title": "HAGB Yapma - Birleşik Gerekçeler",
                    "version": 1,
                    "format": "rich",
                    "template_text": "[GEREKCELER] CMK'nın 231.maddesi uyarınca şartları oluşmadığından verilen <b>hükmün açıklanmasının geri bırakılmasına yer olmadığına,</b>",
                    "placeholders": ["[GEREKCELER]"],
                    "protected_tokens": ["[GEREKCELER]"],
                    "rules_ref": "combine_hagb_rejection_reasons",
                },
                {
                    "template_id": "diger_hukumler/hagb/yap_adult/v1",
                    "module": "DigerHukumler",
                    "group": "HAGB",
                    "title": "HAGB Yap - Yetişkin",
                    "version": 1,
                    "format": "rich",
                    "template_text": "Sanığın daha önce kasıtlı bir suçtan mahkûm olmamış bulunması, sanığın kişilik özellikleri ile duruşmadaki tutum ve davranışları göz önünde bulundurulduğunda yeniden suç işlemeyeceği hususunda kanaate varılması, <span style=\"color: #2563eb;\">zararın giderilmiş olması/ suçtan kaynaklanan somut bir zararın bulunmaması</span> nazara alınarak CMK'nın 231/5 maddesi gereğince sanık hakkındaki <b>HÜKMÜN AÇIKLANMASININ GERİ BIRAKILMASINA,</b><br>CMK'nın 231/8 maddesi gereğince sanığın 5 yıl süre ile denetime tabi tutulmasına,<br>Denetim süresi içerisinde sanık hakkında herhangi bir yükümlülük belirlenmesine yer olmadığına,<br>Sanığın denetimli serbestlik süresi içinde kasten yeni bir suç işlemesi halinde CMK'nın 231/11 maddesi gereğince geri bırakılan hükmün açıklanacağının, bu süre içinde kasten yeni bir suç işlenmediği takdirde CMK'nın 231/10 maddesi gereğince açıklanması geri bırakılan hükmün ortadan kaldırılarak düşmesine karar verileceğinin sanığa <b>İHTARINA</b> <span style=\"color: #2563eb;\">(yapıldı/yapılamadı.)</span>,",
                    "placeholders": [],
                    "protected_tokens": [],
                    "rules_ref": "hagb_mode_adult",
                },
                {
                    "template_id": "diger_hukumler/hagb/yap_child/v1",
                    "module": "DigerHukumler",
                    "group": "HAGB",
                    "title": "HAGB Yap - Çocuk",
                    "version": 1,
                    "format": "rich",
                    "template_text": "Adli süreçteki çocuğun daha önce kasıtlı bir suçtan mahkûm olmamış bulunması, adli süreçteki çocuğun kişilik özellikleri ile duruşmadaki tutum ve davranışları göz önünde bulundurulduğunda yeniden suç işlemeyeceği hususunda kanaate varılması, <span style=\"color: #2563eb;\">zararın giderilmiş olması/suçtan kaynaklanan somut bir zararın bulunmaması/5395 sayılı Kanun'un 23/3 maddesi kapsamında suçun işlenmesi nedeniyle uğranılan zararın az olması</span> nazara alınarak CMK'nın 231/5, 5395 sayılı Yasa'nın 23/1 maddeleri gereğince adli süreçteki çocuk hakkındaki <b>HÜKMÜN AÇIKLANMASININ GERİ BIRAKILMASINA,</b><br>CMK'nın 231/8, 5395 sayılı Yasa'nın 23/1 maddeleri gereğince adli süreçteki çocuğun 3 yıl süre ile denetime tabi tutulmasına,<br>Denetim süresi içerisinde adli süreçteki çocuk hakkında CMK m.231/8 yönünden herhangi bir yükümlülük belirlenmesine yer olmadığına,<br>Adli süreçteki çocuğa denetimli serbestlik süresi içinde kasten yeni bir suç işlemesi halinde CMK'nın 231/11 maddesi gereğince geri bırakılan hükmün açıklanacağının, bu süre içinde kasten yeni bir suç işlenmediği takdirde CMK'nın 231/10 maddesi gereğince açıklanması geri bırakılan hükmün ortadan kaldırılarak düşmesine karar verileceğinin adli süreçteki çocuğa <b>İHTARINA</b> <span style=\"color: #2563eb;\">(yapıldı/yapılamadı.)</span>,",
                    "placeholders": [],
                    "protected_tokens": [],
                    "rules_ref": "hagb_mode_child",
                },
                {
                    "template_id": "diger_hukumler/hagb/yonlendirme_tedbirleri/sosyal_toplumsal/v1",
                    "module": "DigerHukumler",
                    "group": "HAGB Yönlendirme Tedbirleri",
                    "title": "Sosyal ve Toplumsal Hizmetler Tedbiri",
                    "version": 1,
                    "format": "rich",
                    "template_text": "7593 sayılı Kanun'un 08/08/2026 tarih ve 12. maddesi ile eklenen 5395 sayılı Kanun'un 23/2. maddesi yollamasıyla adli süreçteki çocuk hakkında 5395 sayılı Kanun'un 5/A maddesindeki yönlendirme tedbirlerinden <b>sosyal ve toplumsal hizmetler tedbiri kapsamında;</b> spor kulüpleri, gençlik merkezleri, spor tesisleri ile ilgili kamu kurum ve kuruluşlarında, Gençlik ve Spor Bakanlığı, Kültür ve Turizm Bakanlığı ile yerel yönetimler tarafından yerine getirilmek üzere psikososyal gelişimine katkı sağlayacak görevlerde 20 saat süreyle görev almasına,",
                    "placeholders": [],
                    "protected_tokens": [],
                    "rules_ref": "hagb_child_direction_measure",
                },
                {
                    "template_id": "diger_hukumler/hagb/yonlendirme_tedbirleri/dijital_risk/v1",
                    "module": "DigerHukumler",
                    "group": "HAGB Yönlendirme Tedbirleri",
                    "title": "Dijital Risklerden Korunma Tedbiri",
                    "version": 1,
                    "format": "rich",
                    "template_text": "7593 sayılı Kanun'un 08/08/2026 tarih ve 12. maddesi ile eklenen 5395 sayılı Kanun'un 23/2. maddesi yollamasıyla adli süreçteki çocuk hakkında 5395 sayılı Kanun'un 5/A maddesindeki yönlendirme tedbirlerinden <b>dijital risklerden korunma tedbiri kapsamında;</b> kullandığı telefon cihazı, telefon hattı veya her türlü bilgisayar, tablet ve benzeri dijital cihazı bildirerek cihazın tedbir kararından sonraki hareketlerini 3 ay süreyle Bilgi Teknolojileri ve İletişim Kurumu ile Siber Güvenlik Başkanlığı tarafından çeşitli takip yazılımlarıyla ilgili kurum denetimine açmasına, riskli olarak tanımlı bazı dijital mecralar, uygulamalar ve dijital platformlara erişimin engellenmesine,",
                    "placeholders": [],
                    "protected_tokens": [],
                    "rules_ref": "hagb_child_direction_measure",
                },
                {
                    "template_id": "diger_hukumler/hagb/yonlendirme_tedbirleri/kitap_kutuphane/v1",
                    "module": "DigerHukumler",
                    "group": "HAGB Yönlendirme Tedbirleri",
                    "title": "Kitap ve Kütüphane Tedbiri",
                    "version": 1,
                    "format": "rich",
                    "template_text": "7593 sayılı Kanun'un 08/08/2026 tarih ve 12. maddesi ile eklenen 5395 sayılı Kanun'un 23/2. maddesi yollamasıyla adli süreçteki çocuk hakkında 5395 sayılı Kanun'un 5/A maddesindeki yönlendirme tedbirlerinden <b>kitap ve kütüphane tedbiri kapsamında;</b> kütüphane ve okuma salonu gibi yerlerde Kültür ve Turizm Bakanlığı, Milli Eğitim Bakanlığı, üniversiteler ile yerel yönetimler tarafından yerine getirilmek üzere psikososyal gelişimine katkı sağlayacak görevlerde 20 saat süreyle görev almasına veya bu kuruluşların yetkililerince belirlenen eserleri okumasına,",
                    "placeholders": [],
                    "protected_tokens": [],
                    "rules_ref": "hagb_child_direction_measure",
                },
                {
                    "template_id": "diger_hukumler/hagb/yonlendirme_tedbirleri/cevre/v1",
                    "module": "DigerHukumler",
                    "group": "HAGB Yönlendirme Tedbirleri",
                    "title": "Çevreye Saygı ve Çevre Temizliği Tedbiri",
                    "version": 1,
                    "format": "rich",
                    "template_text": "7593 sayılı Kanun'un 08/08/2026 tarih ve 12. maddesi ile eklenen 5395 sayılı Kanun'un 23/2. maddesi yollamasıyla adli süreçteki çocuk hakkında 5395 sayılı Kanun'un 5/A maddesindeki yönlendirme tedbirlerinden <b>çevreye saygı ve çevre temizliği tedbiri kapsamında;</b> Tarım ve Orman Bakanlığı, Çevre, Şehircilik ve İklim Değişikliği Bakanlığı, üniversiteler ile yerel yönetimler tarafından yerine getirilmek üzere park, bahçe, sahil gibi belirlenecek bir bölgede 20 saat süreyle çevre temizliği yapmasına, belirlenecek bitkilerin bakımı, ağaçlandırma ve çiçeklendirme faaliyetlerine katılmasına,",
                    "placeholders": [],
                    "protected_tokens": [],
                    "rules_ref": "hagb_child_direction_measure",
                },
                {
                    "template_id": "diger_hukumler/hagb/yonlendirme_tedbirleri/bagimlilik/v1",
                    "module": "DigerHukumler",
                    "group": "HAGB Yönlendirme Tedbirleri",
                    "title": "Bağımlılık Tedbiri",
                    "version": 1,
                    "format": "rich",
                    "template_text": "7593 sayılı Kanun'un 08/08/2026 tarih ve 12. maddesi ile eklenen 5395 sayılı Kanun'un 23/2. maddesi yollamasıyla adli süreçteki çocuk hakkında 5395 sayılı Kanun'un 5/A maddesindeki yönlendirme tedbirlerinden <b>tütün, nikotin, alkol, kumar, uyuşturucu ve uyarıcı madde ile davranışsal bağımlılık tedbiri kapsamında;</b> Sağlık Bakanlığı, Aile ve Sosyal Hizmetler Bakanlığı ve Yeşilay tarafından yerine getirilmek üzere sağlığı için tehlike oluşturan bağımlılıklarının tedavi ve rehabilitasyonu için belirlenecek programları tamamlamasına,",
                    "placeholders": [],
                    "protected_tokens": [],
                    "rules_ref": "hagb_child_direction_measure",
                },
                {
                    "template_id": "diger_hukumler/tekerrur/ilk/v1",
                    "module": "DigerHukumler",
                    "group": "Tekerrür",
                    "title": "Tekerrür - 1. Kez",
                    "version": 1,
                    "format": "rich",
                    "template_text": "Sanığın ........... Ceza Mahkemesi'ne ait ..../..... E. ...../.... K. sayılı ilamı ile ............. suçundan ................... cezası ile cezalandırıldığı, bu kararın ................... tarihinde kesinleştiği anlaşılmakla, cezasının 5237 sayılı TCK'nın 58/6 madde gereğince <b>MÜKERRİRLERE ÖZGÜ İNFAZ REJİMİNE GÖRE ÇEKTİRİLMESİNE,</b><br>[TAB]Sanık hakkında TCK 58/7 maddesi gereğince cezanın infazından sonra denetimli serbestlik tedbiri uygulanmasına,",
                    "placeholders": ["[TAB]"],
                    "protected_tokens": ["[TAB]"],
                    "rules_ref": "tab_prefix_enforce",
                },
                {
                    "template_id": "diger_hukumler/tekerrur/ikinci/v1",
                    "module": "DigerHukumler",
                    "group": "Tekerrür",
                    "title": "Tekerrür - 2. Kez",
                    "version": 1,
                    "format": "rich",
                    "template_text": "Sanığın ........... Ceza Mahkemesi'ne ait ..../..... E. ...../.... K. sayılı ilamı ile ............. suçundan ................... cezası ile cezalandırıldığı, bu kararın ................... tarihinde kesinleştiği anlaşılmakla, cezasının 5237 sayılı TCK'nın 58/6 madde gereğince <b>İKİNCİ KEZ MÜKERRİRLERE ÖZGÜ İNFAZ REJİMİNE GÖRE ÇEKTİRİLMESİNE,</b><br>[TAB]Sanık hakkında cezanın infazından sonra denetimli serbestlik tedbiri uygulanmasına,",
                    "placeholders": ["[TAB]"],
                    "protected_tokens": ["[TAB]"],
                    "rules_ref": "tab_prefix_enforce",
                },
                {
                    "template_id": "ortak_hukumler/intent/olasi_kast/v1",
                    "module": "OrtakHukumler",
                    "group": "Kast ve Taksir",
                    "title": "Olası Kast (TCK 21/2)",
                    "version": 1,
                    "format": "rich",
                    "template_text": "[Sanığın], suçun kanuni tanımındaki unsurların gerçekleşebileceğini öngörmesine rağmen, eylemi gerçekleştirdiği ve olası kastla hareket ettiği anlaşılmakla; cezasında TCK'nın 21/2 maddesi uyarınca takdiren [ORAN] oranında indirim yapılarak [CEZA_METNI]",
                    "placeholders": ["[Sanığın]", "[ORAN]", "[CEZA_METNI]"],
                    "protected_tokens": ["[Sanığın]", "[ORAN]", "[CEZA_METNI]"],
                    "rules_ref": "intent_olasi_kast",
                },
                {
                    "template_id": "ortak_hukumler/intent/bilincli_taksir/v1",
                    "module": "OrtakHukumler",
                    "group": "Kast ve Taksir",
                    "title": "Bilinçli Taksir (TCK 22/3)",
                    "version": 1,
                    "format": "rich",
                    "template_text": "[Sanığın] eyleminin bilinçli taksirle işlendiği anlaşıldığından; cezasında TCK'nın 22/3 maddesi uyarınca takdiren [ORAN] oranında artırım yapılarak [CEZA_METNI]",
                    "placeholders": ["[Sanığın]", "[ORAN]", "[CEZA_METNI]"],
                    "protected_tokens": ["[Sanığın]", "[ORAN]", "[CEZA_METNI]"],
                    "rules_ref": "intent_bilincli_taksir",
                },
                {
                    "template_id": "ortak_hukumler/provision/tesebbus/v1",
                    "module": "OrtakHukumler",
                    "group": "Ortak Hükümler",
                    "title": "Teşebbüs (TCK 35)",
                    "version": 1,
                    "format": "rich",
                    "template_text": "[Sanığın] eylemi teşebbüs aşamasında kaldığından, meydana gelen zarar ve tehlikenin ağırlığı, suçun icra hareketlerinin ulaştığı aşama dikkate alınarak cezasında TCK'nın 35/2. maddesi uyarınca takdiren [ORAN] oranında indirim yapılarak [CEZA_METNI]",
                    "placeholders": ["[Sanık]", "[ORAN]", "[CEZA_METNI]"],
                    "protected_tokens": ["[Sanık]", "[ORAN]", "[CEZA_METNI]"],
                    "rules_ref": "provision_tesebbus",
                },
                {
                    "template_id": "ortak_hukumler/provision/zincirleme_43_1/v1",
                    "module": "OrtakHukumler",
                    "group": "Ortak Hükümler",
                    "title": "Zincirleme Suç (TCK 43/1)",
                    "version": 1,
                    "format": "rich",
                    "template_text": "Bir suç işleme kararının icrası kapsamında, [sanığın] değişik zamanlarda aynı suçu birden fazla işlediği anlaşılmakla, cezasında TCK'nın 43/1 maddesi uyarınca takdiren [ORAN] oranında artırım yapılarak [CEZA_METNI]",
                    "placeholders": ["[sanığın]", "[ORAN]", "[CEZA_METNI]"],
                    "protected_tokens": ["[sanığın]", "[ORAN]", "[CEZA_METNI]"],
                    "rules_ref": "provision_zincirleme_43_1",
                },
                {
                    "template_id": "ortak_hukumler/provision/zincirleme_43_2/v1",
                    "module": "OrtakHukumler",
                    "group": "Ortak Hükümler",
                    "title": "Zincirleme Suç (TCK 43/2)",
                    "version": 1,
                    "format": "rich",
                    "template_text": "Aynı suçun birden fazla kişiye karşı tek bir fiille işlendiği anlaşılmakla, TCK'nın 43/2 delaletiyle TCK'nın 43/1 maddesi uyarınca cezasında takdiren [ORAN] oranında artırım yapılarak [CEZA_METNI]",
                    "placeholders": ["[ORAN]", "[CEZA_METNI]"],
                    "protected_tokens": ["[ORAN]", "[CEZA_METNI]"],
                    "rules_ref": "provision_zincirleme_43_2",
                },
                {
                    "template_id": "ortak_hukumler/provision/haksiz_tahrik_belli_degil/v1",
                    "module": "OrtakHukumler",
                    "group": "Ortak Hükümler",
                    "title": "Haksız Tahrik (İlk Hareket Belli Değil)",
                    "version": 1,
                    "format": "rich",
                    "template_text": "[Sanık] ile mağdur arasında gerçekleşen olayda, ilk haksız hareketin kimden kaynaklandığı tespit edilemediğinden, bu durum [sanık] lehine haksız tahrik nedeni kabul edilmekle; cezasında TCK'nın 29/1 maddesi uyarınca takdiren [ORAN] oranında indirim yapılarak [CEZA_METNI]",
                    "placeholders": ["[Sanık]", "[sanık]", "[ORAN]", "[CEZA_METNI]"],
                    "protected_tokens": ["[Sanık]", "[sanık]", "[ORAN]", "[CEZA_METNI]"],
                    "rules_ref": "provision_haksiz_tahrik_unknown",
                },
                {
                    "template_id": "ortak_hukumler/provision/haksiz_tahrik_magdur/v1",
                    "module": "OrtakHukumler",
                    "group": "Ortak Hükümler",
                    "title": "Haksız Tahrik (Mağdurdan Kaynaklı)",
                    "version": 1,
                    "format": "rich",
                    "template_text": "[Sanık] ile mağdur arasında gerçekleşen olayda, ilk haksız hareketin mağdurdan kaynaklandığı ve [sanığın] eylemini bu haksız hareketin etkisi altında gerçekleştirdiği anlaşılmakla; cezasında TCK'nın 29/1 maddesi uyarınca takdiren [ORAN] oranında indirim yapılarak [CEZA_METNI]",
                    "placeholders": ["[Sanık]", "[sanık]", "[ORAN]", "[CEZA_METNI]"],
                    "protected_tokens": ["[Sanık]", "[sanık]", "[ORAN]", "[CEZA_METNI]"],
                    "rules_ref": "provision_haksiz_tahrik_victim",
                },
                {
                    "template_id": "ortak_hukumler/provision/yas_kucuklugu/v1",
                    "module": "OrtakHukumler",
                    "group": "Ortak Hükümler",
                    "title": "Yaş Küçüklüğü (TCK 31)",
                    "version": 1,
                    "format": "rich",
                    "template_text": "Adli süreçteki çocuğun suç tarihinde [YAS] yaş grubunda bulunduğu anlaşılmakla, cezasında TCK'nın [MADDE] maddesi uyarınca [ORAN] oranında indirim yapılarak [CEZA_METNI]",
                    "placeholders": ["[YAS]", "[MADDE]", "[ORAN]", "[CEZA_METNI]"],
                    "protected_tokens": ["[YAS]", "[MADDE]", "[ORAN]", "[CEZA_METNI]"],
                    "rules_ref": "provision_yas_kucuklugu",
                },
                {
                    "template_id": "ortak_hukumler/provision/tck_61_7_ust_sinir/v1",
                    "module": "OrtakHukumler",
                    "group": "Ortak Hükümler",
                    "title": "Üst Sınır Denetimi (TCK 61/7)",
                    "version": 1,
                    "format": "rich",
                    "template_text": "Ancak, TCK'nın 61/7 maddesi uyarınca süreli hapis cezasına ilişkin sonuç ceza [CAP_YEARS] yıldan fazla olamayacağından [sanığın] [CEZA_METNI]",
                    "placeholders": ["[CAP_YEARS]", "[sanığın]", "[CEZA_METNI]"],
                    "protected_tokens": ["[CAP_YEARS]", "[sanığın]", "[CEZA_METNI]"],
                    "rules_ref": "provision_tck_61_7_ust_sinir",
                },
                {
                    "template_id": "ortak_hukumler/takdiri_indirim/uygula/v1",
                    "module": "OrtakHukumler",
                    "group": "Takdiri İndirim",
                    "title": "Takdiri İndirim Uygula (TCK 62/1)",
                    "version": 1,
                    "format": "rich",
                    "template_text": "Cezanın [sanığın] geleceği üzerindeki olası etkileri, fiilden sonraki ve yargılama sürecindeki pişmanlığını gösteren davranışları dikkate alınarak [sanığın] cezasında TCK'nın 62/1 maddesi gereğince takdiren 1/6 oranında indirim yapılarak [CEZA_METNI]",
                    "placeholders": ["[sanığın]", "[CEZA_METNI]"],
                    "protected_tokens": ["[sanığın]", "[CEZA_METNI]"],
                    "rules_ref": "takdiri_indirim_apply",
                },
                {
                    "template_id": "ortak_hukumler/takdiri_indirim/red/v1",
                    "module": "OrtakHukumler",
                    "group": "Takdiri İndirim",
                    "title": "Takdiri İndirim Uygulanmaması",
                    "version": 1,
                    "format": "rich",
                    "template_text": "[Sanığın] geçmişi ve sosyal ilişkileri, fiilden sonraki ve yargılama sürecindeki davranışları ile pişmanlığını ortaya koyar tavır ve davranışlar sergilememesi gözetilerek [sanık] hakkında TCK'nın 62/1 maddesinin <b>uygulanmasına yer olmadığına,</b>",
                    "placeholders": ["[Sanığın]", "[sanık]"],
                    "protected_tokens": ["[Sanığın]", "[sanık]"],
                    "rules_ref": "takdiri_indirim_reject",
                },
                {
                    "template_id": "kasten_yaralama/minimum/87_1_86_1/v1",
                    "module": "KastenYaralama",
                    "group": "Alt Sınır",
                    "title": "87/1 + 86/1 Alt Sınır",
                    "version": 1,
                    "format": "rich",
                    "template_text": "Ancak, TCK'nın 87/1-son cümle düzenlemesi uyarınca, birinci fıkraya giren hallerde verilecek ceza dört yıldan az olamayacağından, [sanığın] [CEZA_METNI]",
                    "placeholders": ["[sanığın]", "[CEZA_METNI]"],
                    "protected_tokens": ["[sanığın]", "[CEZA_METNI]"],
                    "rules_ref": "minimum_87_1_86_1",
                },
                {
                    "template_id": "kasten_yaralama/minimum/87_1_86_3/v1",
                    "module": "KastenYaralama",
                    "group": "Alt Sınır",
                    "title": "87/1 + 86/3 Alt Sınır",
                    "version": 1,
                    "format": "rich",
                    "template_text": "Ancak, TCK'nın 87/1-son cümle düzenlemesi uyarınca, üçüncü fıkraya giren hallerde verilecek ceza altı yıldan az olamayacağından, [sanığın] [CEZA_METNI]",
                    "placeholders": ["[sanığın]", "[CEZA_METNI]"],
                    "protected_tokens": ["[sanığın]", "[CEZA_METNI]"],
                    "rules_ref": "minimum_87_1_86_3",
                },
                {
                    "template_id": "kasten_yaralama/minimum/87_2_86_1/v1",
                    "module": "KastenYaralama",
                    "group": "Alt Sınır",
                    "title": "87/2 + 86/1 Alt Sınır",
                    "version": 1,
                    "format": "rich",
                    "template_text": "Ancak, TCK'nın 87/2-son cümle düzenlemesi uyarınca, birinci fıkraya giren hallerde verilecek ceza altı yıldan az olamayacağından, [sanığın] [CEZA_METNI]",
                    "placeholders": ["[sanığın]", "[CEZA_METNI]"],
                    "protected_tokens": ["[sanığın]", "[CEZA_METNI]"],
                    "rules_ref": "minimum_87_2_86_1",
                },
                {
                    "template_id": "kasten_yaralama/minimum/87_2_86_3/v1",
                    "module": "KastenYaralama",
                    "group": "Alt Sınır",
                    "title": "87/2 + 86/3 Alt Sınır",
                    "version": 1,
                    "format": "rich",
                    "template_text": "Ancak, TCK'nın 87/2-son cümle düzenlemesi uyarınca, üçüncü fıkraya giren hallerde verilecek ceza dokuz yıldan az olamayacağından, [sanığın] [CEZA_METNI]",
                    "placeholders": ["[sanığın]", "[CEZA_METNI]"],
                    "protected_tokens": ["[sanığın]", "[CEZA_METNI]"],
                    "rules_ref": "minimum_87_2_86_3",
                },
                {
                    "template_id": "diger_hukumler/secenek_yaptirim/50_52/v1",
                    "module": "DigerHukumler",
                    "group": "Seçenek Yaptırımlar",
                    "title": "Hapis -> Adli Para (50/1-a, 52/2-4)",
                    "version": 1,
                    "format": "rich",
                    "template_text": "[Sanığın] kişiliği, sosyal ve ekonomik durumu, yargılama sürecinde duyduğu pişmanlık ve suçun işlenmesindeki özellikler gözönünde bulundurularak TCK'nın 50/1-a, 52/2 maddeleri gereğince [sanığa] verilen [CEZA_SURE] günlüğü takdiren [GUNLUK_TUTAR]-TL'den adli para cezasına çevrilerek ([TOPLAM_GUN]x[GUNLUK_TUTAR]) <b>[TOPLAM_TL]-TL adli para cezası ile cezalandırılmasına,</b><br>TCK'nın 52/4 maddesi gereğince [sanığa] verilen adli para cezasının ayda bir olmak üzere <b>4 eşit taksitte</b> tahsiline, taksitlerden birinin süresinde ödenmemesi halinde geri kalan kısmın tamamının tahsil edileceği yönünde [sanığa] ihtarat yapılmasına <span style=\"color: #2563eb;\">(Yapıldı/Yapılamadı)</span>,",
                    "placeholders": ["[Sanığın]", "[sanığa]", "[CEZA_SURE]", "[GUNLUK_TUTAR]", "[TOPLAM_GUN]", "[TOPLAM_TL]"],
                    "protected_tokens": ["[Sanığın]", "[sanığa]", "[CEZA_SURE]", "[GUNLUK_TUTAR]", "[TOPLAM_GUN]", "[TOPLAM_TL]"],
                    "rules_ref": "compute_total_tutar_legacy",
                },
                {
                    "template_id": "diger_hukumler/ihbar_bildirimi/hagb/v1",
                    "module": "DigerHukumler",
                    "group": "İhbar Bildirimi",
                    "title": "HAGB Bildirimi",
                    "version": 1,
                    "format": "rich",
                    "template_text": "Karar kesinleştiğinde, <b>[sanık] ................'nın</b> adli sicil kaydında gözüken <b>........ Ceza Mahkemesi'nin .........E. ........K.</b> sayılı ilamına konu <b>hükmün açıklanmasının geri bırakılması</b> kararı yönünden gereğinin takdir ve ifası için mahkemesine bilgi verilmesine,",
                    "placeholders": ["[sanık]"],
                    "protected_tokens": ["[sanık]"],
                    "rules_ref": "ihbar_hagb",
                },
                {
                    "template_id": "diger_hukumler/ihbar_bildirimi/sartli_tahliye/v1",
                    "module": "DigerHukumler",
                    "group": "İhbar Bildirimi",
                    "title": "Şartlı Tahliye Bildirimi",
                    "version": 1,
                    "format": "rich",
                    "template_text": "Karar kesinleştiğinde, [sanığın] adli sicil kaydında gözüken <b>................. İnfaz Hakimliği'nin ..../.... E. ..../.... K.</b> sayılı kararına konu <b>koşullu salıvermenin geri alınması</b> yönünden gereğinin takdir ve ifası için <b>bilgi verilmesine,</b>",
                    "placeholders": ["[sanığın]"],
                    "protected_tokens": ["[sanığın]"],
                    "rules_ref": "ihbar_sartli_tahliye",
                },
                {
                    "template_id": "diger_hukumler/ihbar_bildirimi/erteleme/v1",
                    "module": "DigerHukumler",
                    "group": "İhbar Bildirimi",
                    "title": "Erteleme Bildirimi",
                    "version": 1,
                    "format": "rich",
                    "template_text": "Karar kesinleştiğinde, [sanığın] adli sicil kaydında gözüken <b>......... Ceza Mahkemesi'nin ..../.... E. ..../.... K.</b> sayılı ilamına konu <b>erteleme kararın infazı</b> yönünden gereğinin takdir ve ifası için <b>mahkemesine bilgi verilmesine,</b>",
                    "placeholders": ["[sanığın]"],
                    "protected_tokens": ["[sanığın]"],
                    "rules_ref": "ihbar_erteleme",
                },
                {
                    "template_id": "dolandiricilik/diger_hukumler/para_iadesi/v1",
                    "module": "Dolandırıcılık",
                    "group": "Diğer Hükümler",
                    "title": "Para İadesi",
                    "version": 1,
                    "format": "rich",
                    "template_text": "Karar kesinleştiğinde, mağdurun zararının giderimi için ............ Mahkemeler Veznesine yatırılan <b>.......... TL'nin</b>, mağdurun talebi halinde mağdura verilmesine,",
                    "placeholders": [],
                    "protected_tokens": [],
                    "rules_ref": "dolandiricilik_para_iadesi",
                },
                {
                    "template_id": "koruma_tedbirleri/tutukluluk/hukum_ozeti/v1",
                    "module": "Koruma Tedbirleri",
                    "group": "Tutukluluk",
                    "title": "Hüküm Özeti",
                    "version": 1,
                    "format": "rich",
                    "template_text": "[Sanık] hakkında <b>hüküm özeti</b> düzenlenerek hüküm özetinin <b>Cumhuriyet Başsavcılığına gönderilmesine,</b>",
                    "placeholders": ["[Sanık]"],
                    "protected_tokens": ["[Sanık]"],
                    "rules_ref": "tutukluluk_hukum_ozeti",
                },
                {
                    "template_id": "dolandiricilik/qualified/158_4_sanik_lehine_suphe/v1",
                    "module": "Dolandırıcılık",
                    "group": "Nitelikli Haller",
                    "title": "158/4 - Sanık lehine şüphe var",
                    "version": 1,
                    "format": "rich",
                    "template_text": "{Sanığın} TCK'nın 158/4. maddesi kapsamında sayılan hallere ilişkin savunmasının aksini gösterir her türlü şüpheden uzak somut delilin bulunmadığı, bu şüpheden {sanığın} yararlanması gerektiği, bu suretle suça iştirakin TCK'nın 158/4. maddesinde belirtilen fiille sınırlı olduğunun kabulü gerekeceği anlaşıldığından; cezada TCK'nın 158/4 maddesi uyarınca {oran} oranında indirim yapılarak {ceza_metni}",
                    "placeholders": ["{Sanığın}", "{sanığın}", "{oran}", "{ceza_metni}"],
                    "protected_tokens": ["{Sanığın}", "{sanığın}", "{oran}", "{ceza_metni}"],
                    "rules_ref": "dolandiricilik_158_4_sanik_lehine_suphe",
                },
                {
                    "template_id": "dolandiricilik/qualified/158_4_uygulama_sarti_yok/v1",
                    "module": "Dolandırıcılık",
                    "group": "Nitelikli Haller",
                    "title": "158/4 - Uygulama şartı yok",
                    "version": 1,
                    "format": "rich",
                    "template_text": "Suça iştirakin, kendisine veya başkasına haksız bir menfaat sağlamak amacıyla kendisine veya başkasına ait banka veya kredi kartı gibi ödeme araçlarını ya da banka, aracı kurum, ödeme hizmeti sağlayıcıları veya kripto varlık hizmet sağlayıcıları nezdinde bulunan hesabın kullanılmasını sağlayan zorunlu bilgileri veya araçları başkasına vermek fiiliyle sınırlı olmadığı, söz konusu eylemi {sanığın} bizzat gerçekleştirdiği anlaşılmakla, hakkında <b>TCK'nın 158/4. maddesinin uygulanmasına yer olmadığına,</b>",
                    "placeholders": ["{sanığın}"],
                    "protected_tokens": ["{sanığın}"],
                    "rules_ref": "dolandiricilik_158_4_uygulama_sarti_yok",
                },
                {
                    "template_id": "diger_hukumler/vekalet_ucreti/v1",
                    "module": "DigerHukumler",
                    "group": "Vekalet Ücreti",
                    "title": "Maktu Vekalet Ücreti",
                    "version": 1,
                    "format": "rich",
                    "template_text": "Karar tarihine göre belirlenen ....000-TL maktu vekalet ücretinin<b> [sanıktan] alınarak katılana verilmesine,</b>",
                    "placeholders": ["[sanıktan]"],
                    "protected_tokens": ["[sanıktan]"],
                    "rules_ref": "vekalet_ucreti",
                },
                {
                    "template_id": "resmi_belgede_sahtecilik/base_crime/204_1/v1",
                    "module": "Resmi Belgede Sahtecilik",
                    "group": "Temel Suç",
                    "title": "Temel Suç - 204/1",
                    "version": 1,
                    "format": "rich",
                    "template_text": "[Sanığın] <b>resmi belgede sahtecilik</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 204/1 maddesi uyarınca [TEŞDİT][CEZA_METNI]",
                    "placeholders": ["[Sanığın]", "[sanığın]", "[TEŞDİT]", "[CEZA_METNI]"],
                    "protected_tokens": ["[Sanığın]", "[sanığın]", "[TEŞDİT]", "[CEZA_METNI]"],
                    "rules_ref": "resmi_belgede_sahtecilik_base_204_1",
                },
                {
                    "template_id": "resmi_belgede_sahtecilik/base_crime/204_2/v1",
                    "module": "Resmi Belgede Sahtecilik",
                    "group": "Temel Suç",
                    "title": "Temel Suç - 204/2",
                    "version": 1,
                    "format": "rich",
                    "template_text": "[Sanığın] <b>kamu görevlisinin resmi belgede sahteciliği</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 204/2 maddesi uyarınca [TEŞDİT][CEZA_METNI]",
                    "placeholders": ["[Sanığın]", "[sanığın]", "[TEŞDİT]", "[CEZA_METNI]"],
                    "protected_tokens": ["[Sanığın]", "[sanığın]", "[TEŞDİT]", "[CEZA_METNI]"],
                    "rules_ref": "resmi_belgede_sahtecilik_base_204_2",
                },
                {
                    "template_id": "resmi_belgede_sahtecilik/qualified/204_3/v1",
                    "module": "Resmi Belgede Sahtecilik",
                    "group": "Nitelikli Haller",
                    "title": "Nitelikli Hal - 204/3",
                    "version": 1,
                    "format": "rich",
                    "template_text": "Resmi belgenin, kanun hükmü gereği sahteliği sabit oluncaya kadar geçerli olan belge niteliğinde olduğu anlaşılmakla; cezasında TCK'nın 204/3 maddesi uyarınca [ORAN] oranında artırım yapılarak [CEZA_METNI]",
                    "placeholders": ["[ORAN]", "[CEZA_METNI]"],
                    "protected_tokens": ["[ORAN]", "[CEZA_METNI]"],
                    "rules_ref": "belgede_sahtecilik_qualified_204_3",
                },
                {
                    "template_id": "resmi_belgede_sahtecilik/qualified/211/v1",
                    "module": "Resmi Belgede Sahtecilik",
                    "group": "Nitelikli Haller",
                    "title": "Daha Az Cezayı Gerektiren Hal - 211",
                    "version": 1,
                    "format": "rich",
                    "template_text": "Suçun bir hukuki ilişkiye dayanan alacağın ispatı veya gerçek bir durumun belgelenmesi amacıyla işlendiği anlaşılmakla; cezasında TCK'nın 211 maddesi uyarınca [ORAN] oranında indirim yapılarak [CEZA_METNI]",
                    "placeholders": ["[ORAN]", "[CEZA_METNI]"],
                    "protected_tokens": ["[ORAN]", "[CEZA_METNI]"],
                    "rules_ref": "belgede_sahtecilik_qualified_211",
                },
                {
                    "template_id": "resmi_belgeyi_bozmak_yok_etmek_veya_gizlemek/base_crime/205_1/v1",
                    "module": "Resmi Belgeyi Bozmak, Yok Etmek veya Gizlemek",
                    "group": "Temel Suç",
                    "title": "Temel Suç - 205/1",
                    "version": 1,
                    "format": "rich",
                    "template_text": "[Sanığın] <b>resmi belgeyi bozmak, yok etmek veya gizlemek</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 205/1 maddesi uyarınca [TEŞDİT][CEZA_METNI]",
                    "placeholders": ["[Sanığın]", "[sanığın]", "[TEŞDİT]", "[CEZA_METNI]"],
                    "protected_tokens": ["[Sanığın]", "[sanığın]", "[TEŞDİT]", "[CEZA_METNI]"],
                    "rules_ref": "resmi_belgeyi_bozmak_base_205_1",
                },
                {
                    "template_id": "resmi_belgeyi_bozmak_yok_etmek_veya_gizlemek/qualified/205_1_2_cumle/v1",
                    "module": "Resmi Belgeyi Bozmak, Yok Etmek veya Gizlemek",
                    "group": "Nitelikli Haller",
                    "title": "Nitelikli Hal - 205/1-2.cümle",
                    "version": 1,
                    "format": "rich",
                    "template_text": "Suçun kamu görevlisi tarafından işlendiği anlaşılmakla; cezasında TCK'nın 205/1-2.cümle uyarınca [ORAN] oranında artırım yapılarak [CEZA_METNI]",
                    "placeholders": ["[ORAN]", "[CEZA_METNI]"],
                    "protected_tokens": ["[ORAN]", "[CEZA_METNI]"],
                    "rules_ref": "belgede_sahtecilik_qualified_205_1_2_cumle",
                },
                {
                    "template_id": "resmi_belgenin_duzenlenmesinde_yalan_beyan/base_crime/206_1/v1",
                    "module": "Resmi Belgenin Düzenlenmesinde Yalan Beyan",
                    "group": "Temel Suç",
                    "title": "Temel Suç - 206/1",
                    "version": 1,
                    "format": "rich",
                    "template_text": "[Sanığın] <b>resmi belgenin düzenlenmesinde yalan beyan</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 206/1 maddesi uyarınca [TEŞDİT][CEZA_METNI]",
                    "placeholders": ["[Sanığın]", "[sanığın]", "[TEŞDİT]", "[CEZA_METNI]"],
                    "protected_tokens": ["[Sanığın]", "[sanığın]", "[TEŞDİT]", "[CEZA_METNI]"],
                    "rules_ref": "resmi_belgenin_duzenlenmesinde_yalan_beyan_base_206_1",
                },
                {
                    "template_id": "ozel_belgede_sahtecilik/base_crime/207_1/v1",
                    "module": "Özel Belgede Sahtecilik",
                    "group": "Temel Suç",
                    "title": "Temel Suç - 207/1",
                    "version": 1,
                    "format": "rich",
                    "template_text": "[Sanığın] <b>özel belgede sahtecilik</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 207/1 maddesi uyarınca [TEŞDİT][CEZA_METNI]",
                    "placeholders": ["[Sanığın]", "[sanığın]", "[TEŞDİT]", "[CEZA_METNI]"],
                    "protected_tokens": ["[Sanığın]", "[sanığın]", "[TEŞDİT]", "[CEZA_METNI]"],
                    "rules_ref": "ozel_belgede_sahtecilik_base_207_1",
                },
                {
                    "template_id": "ozel_belgede_sahtecilik/base_crime/207_2/v1",
                    "module": "Özel Belgede Sahtecilik",
                    "group": "Temel Suç",
                    "title": "Temel Suç - 207/2",
                    "version": 1,
                    "format": "rich",
                    "template_text": "[Sanığın] <b>özel belgede sahtecilik</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 207/2 maddesi delaletiyle TCK'nın 207/1 maddesi uyarınca [TEŞDİT][CEZA_METNI]",
                    "placeholders": ["[Sanığın]", "[sanığın]", "[TEŞDİT]", "[CEZA_METNI]"],
                    "protected_tokens": ["[Sanığın]", "[sanığın]", "[TEŞDİT]", "[CEZA_METNI]"],
                    "rules_ref": "ozel_belgede_sahtecilik_base_207_2",
                },
                {
                    "template_id": "ozel_belgede_sahtecilik/qualified/211/v1",
                    "module": "Özel Belgede Sahtecilik",
                    "group": "Nitelikli Haller",
                    "title": "Daha Az Cezayı Gerektiren Hal - 211",
                    "version": 1,
                    "format": "rich",
                    "template_text": "Suçun bir hukuki ilişkiye dayanan alacağın ispatı veya gerçek bir durumun belgelenmesi amacıyla işlendiği anlaşılmakla; cezasında TCK'nın 211 maddesi uyarınca [ORAN] oranında indirim yapılarak [CEZA_METNI]",
                    "placeholders": ["[ORAN]", "[CEZA_METNI]"],
                    "protected_tokens": ["[ORAN]", "[CEZA_METNI]"],
                    "rules_ref": "belgede_sahtecilik_qualified_211",
                },
                {
                    "template_id": "ozel_belgeyi_bozmak_yok_etmek_veya_gizlemek/base_crime/208_1/v1",
                    "module": "Özel Belgeyi Bozmak, Yok Etmek veya Gizlemek",
                    "group": "Temel Suç",
                    "title": "Temel Suç - 208/1",
                    "version": 1,
                    "format": "rich",
                    "template_text": "[Sanığın] <b>özel belgeyi bozmak, yok etmek veya gizlemek</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 208/1 maddesi uyarınca [TEŞDİT][CEZA_METNI]",
                    "placeholders": ["[Sanığın]", "[sanığın]", "[TEŞDİT]", "[CEZA_METNI]"],
                    "protected_tokens": ["[Sanığın]", "[sanığın]", "[TEŞDİT]", "[CEZA_METNI]"],
                    "rules_ref": "ozel_belgeyi_bozmak_base_208_1",
                },
                {
                    "template_id": "aciga_imzanin_kotuye_kullanilmasi/base_crime/209_1/v1",
                    "module": "Açığa İmzanın Kötüye Kullanılması",
                    "group": "Temel Suç",
                    "title": "Temel Suç - 209/1",
                    "version": 1,
                    "format": "rich",
                    "template_text": "[Sanığın] <b>açığa imzanın kötüye kullanılması</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 209/1 maddesi uyarınca [TEŞDİT][CEZA_METNI]",
                    "placeholders": ["[Sanığın]", "[sanığın]", "[TEŞDİT]", "[CEZA_METNI]"],
                    "protected_tokens": ["[Sanığın]", "[sanığın]", "[TEŞDİT]", "[CEZA_METNI]"],
                    "rules_ref": "aciga_imzanin_kotuye_kullanilmasi_base_209_1",
                },
                {
                    "template_id": "aciga_imzanin_kotuye_kullanilmasi/base_crime/209_2/v1",
                    "module": "Açığa İmzanın Kötüye Kullanılması",
                    "group": "Temel Suç",
                    "title": "Temel Suç - 209/2",
                    "version": 1,
                    "format": "rich",
                    "template_text": "[Sanığın] <b>açığa imzanın kötüye kullanılması</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 209/2 maddesi delaletiyle TCK'nın 207/1 maddesi uyarınca [TEŞDİT][CEZA_METNI]",
                    "placeholders": ["[Sanığın]", "[sanığın]", "[TEŞDİT]", "[CEZA_METNI]"],
                    "protected_tokens": ["[Sanığın]", "[sanığın]", "[TEŞDİT]", "[CEZA_METNI]"],
                    "rules_ref": "aciga_imzanin_kotuye_kullanilmasi_base_209_2",
                },
                {
                    "template_id": "aciga_imzanin_kotuye_kullanilmasi/qualified/211/v1",
                    "module": "Açığa İmzanın Kötüye Kullanılması",
                    "group": "Nitelikli Haller",
                    "title": "Daha Az Cezayı Gerektiren Hal - 211",
                    "version": 1,
                    "format": "rich",
                    "template_text": "Suçun bir hukuki ilişkiye dayanan alacağın ispatı veya gerçek bir durumun belgelenmesi amacıyla işlendiği anlaşılmakla; cezasında TCK'nın 211 maddesi uyarınca [ORAN] oranında indirim yapılarak [CEZA_METNI]",
                    "placeholders": ["[ORAN]", "[CEZA_METNI]"],
                    "protected_tokens": ["[ORAN]", "[CEZA_METNI]"],
                    "rules_ref": "belgede_sahtecilik_qualified_211",
                },
                {
                    "template_id": "gocmen_kacakciligi/base_crime/79_1_a/v1",
                    "module": "Göçmen Kaçakçılığı",
                    "group": "Temel Suç",
                    "title": "Temel Suç - 79/1-a",
                    "version": 1,
                    "format": "rich",
                    "template_text": "[Sanığın] <b>göçmen kaçakçılığı</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 79/1-a maddesi uyarınca [TEŞDİT][CEZA_METNI]",
                    "placeholders": ["[Sanığın]", "[sanığın]", "[TEŞDİT]", "[CEZA_METNI]"],
                    "protected_tokens": ["[Sanığın]", "[sanığın]", "[TEŞDİT]", "[CEZA_METNI]"],
                    "rules_ref": "gocmen_kacakciligi_base_79_1_a",
                },
                {
                    "template_id": "gocmen_kacakciligi/base_crime/79_1_b/v1",
                    "module": "Göçmen Kaçakçılığı",
                    "group": "Temel Suç",
                    "title": "Temel Suç - 79/1-b",
                    "version": 1,
                    "format": "rich",
                    "template_text": "[Sanığın] <b>göçmen kaçakçılığı</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 79/1-b maddesi uyarınca [TEŞDİT][CEZA_METNI]",
                    "placeholders": ["[Sanığın]", "[sanığın]", "[TEŞDİT]", "[CEZA_METNI]"],
                    "protected_tokens": ["[Sanığın]", "[sanığın]", "[TEŞDİT]", "[CEZA_METNI]"],
                    "rules_ref": "gocmen_kacakciligi_base_79_1_b",
                },
                {
                    "template_id": "gocmen_kacakciligi/qualified/79_2_a/v1",
                    "module": "Göçmen Kaçakçılığı",
                    "group": "Nitelikli Haller",
                    "title": "Nitelikli Hal - 79/2-a",
                    "version": 1,
                    "format": "rich",
                    "template_text": "Suçun mağdurların hayatı bakımından bir tehlike oluşturduğu anlaşılmakla; cezasında TCK'nın 79/2-a maddesi uyarınca [ORAN] oranında artırım yapılarak [CEZA_METNI]",
                    "placeholders": ["[ORAN]", "[CEZA_METNI]"],
                    "protected_tokens": ["[ORAN]", "[CEZA_METNI]"],
                    "rules_ref": "gocmen_kacakciligi_qualified_79_2_a",
                },
                {
                    "template_id": "gocmen_kacakciligi/qualified/79_2_b/v1",
                    "module": "Göçmen Kaçakçılığı",
                    "group": "Nitelikli Haller",
                    "title": "Nitelikli Hal - 79/2-b",
                    "version": 1,
                    "format": "rich",
                    "template_text": "Suçun mağdurların onur kırıcı bir muameleye maruz bırakılarak işlendiği anlaşılmakla; cezasında TCK'nın 79/2-b maddesi uyarınca [ORAN] oranında artırım yapılarak [CEZA_METNI]",
                    "placeholders": ["[ORAN]", "[CEZA_METNI]"],
                    "protected_tokens": ["[ORAN]", "[CEZA_METNI]"],
                    "rules_ref": "gocmen_kacakciligi_qualified_79_2_b",
                },
                {
                    "template_id": "gocmen_kacakciligi/qualified/79_3_1_cumle/v1",
                    "module": "Göçmen Kaçakçılığı",
                    "group": "Nitelikli Haller",
                    "title": "Nitelikli Hal - 79/3-1.cümle",
                    "version": 1,
                    "format": "rich",
                    "template_text": "Suçun birden fazla kişi tarafından birlikte işlendiği anlaşılmakla; cezasında TCK'nın 79/3-1.cümle uyarınca [ORAN] oranında artırım yapılarak [CEZA_METNI]",
                    "placeholders": ["[ORAN]", "[CEZA_METNI]"],
                    "protected_tokens": ["[ORAN]", "[CEZA_METNI]"],
                    "rules_ref": "gocmen_kacakciligi_qualified_79_3_1_cumle",
                },
                {
                    "template_id": "gocmen_kacakciligi/qualified/79_3_2_cumle/v1",
                    "module": "Göçmen Kaçakçılığı",
                    "group": "Nitelikli Haller",
                    "title": "Nitelikli Hal - 79/3-2.cümle",
                    "version": 1,
                    "format": "rich",
                    "template_text": "Suçun bir örgütün faaliyeti çerçevesinde işlendiği anlaşılmakla; cezasında TCK'nın 79/3-2.cümle uyarınca [ORAN] oranında artırım yapılarak [CEZA_METNI]",
                    "placeholders": ["[ORAN]", "[CEZA_METNI]"],
                    "protected_tokens": ["[ORAN]", "[CEZA_METNI]"],
                    "rules_ref": "gocmen_kacakciligi_qualified_79_3_2_cumle",
                },
                {
                    "template_id": "gocmen_kacakciligi/special/79_4/v1",
                    "module": "Göçmen Kaçakçılığı",
                    "group": "Diğer Hükümler",
                    "title": "Tüzel Kişi Güvenlik Tedbiri - 79/4",
                    "version": 1,
                    "format": "rich",
                    "template_text": "Bu suçun bir tüzel kişinin faaliyeti çerçevesinde işlendiği anlaşılmakla, tüzel kişi hakkında bunlara özgü güvenlik tedbirlerine hükmolunmasına,",
                    "placeholders": [],
                    "protected_tokens": [],
                    "rules_ref": "gocmen_kacakciligi_special_79_4",
                },
                {
                    "template_id": "kasten_oldurme/base_crime/81_82/v1",
                    "module": "Kasten Öldürme",
                    "group": "Temel Suç",
                    "title": "Temel Suç - 81/82",
                    "version": 1,
                    "format": "rich",
                    "template_text": "[Sanığın] <b>[SUC_IFADESI]</b> suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, [sanığın] amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın [MADDE_KODU] maddesi uyarınca <b>[CEZA_METNI] ile cezalandırılmasına,</b>",
                    "placeholders": ["[Sanığın]", "[sanığın]", "[SUC_IFADESI]", "[MADDE_KODU]", "[CEZA_METNI]"],
                    "protected_tokens": ["[Sanığın]", "[sanığın]", "[SUC_IFADESI]", "[MADDE_KODU]", "[CEZA_METNI]"],
                    "rules_ref": "kasten_oldurme_base_81_82",
                },
                {
                    "template_id": "kasten_oldurme/provision/35_2/v1",
                    "module": "Kasten Öldürme",
                    "group": "Ortak Hükümler",
                    "title": "Teşebbüs (TCK 35/2)",
                    "version": 1,
                    "format": "rich",
                    "template_text": "[Sanığın] [SUC_IFADESI] suçuna teşebbüs ettiği sabit olmakla; meydana gelen zarar ve tehlikenin ağırlığı göz önüne alınarak TCK'nın 35/2 maddesi uyarınca <b>[CEZA_METNI] ile cezalandırılmasına,</b>",
                    "placeholders": ["[Sanığın]", "[SUC_IFADESI]", "[CEZA_METNI]"],
                    "protected_tokens": ["[Sanığın]", "[SUC_IFADESI]", "[CEZA_METNI]"],
                    "rules_ref": "kasten_oldurme_tesebbus_35_2",
                },
                {
                    "template_id": "kasten_oldurme/provision/29_1_special/v1",
                    "module": "Kasten Öldürme",
                    "group": "Ortak Hükümler",
                    "title": "Haksız Tahrik (TCK 29/1)",
                    "version": 1,
                    "format": "rich",
                    "template_text": "Sanığın haksız bir fiilin meydana getirdiği hiddet veya şiddetli elemin etkisi altında suçu işlediği kabul edilerek, TCK'nın 29/1 maddesi uyarınca [ONCEKI_CEZA] yerine <b>[CEZA_METNI] ile cezalandırılmasına,</b>",
                    "placeholders": ["[ONCEKI_CEZA]", "[CEZA_METNI]"],
                    "protected_tokens": ["[ONCEKI_CEZA]", "[CEZA_METNI]"],
                    "rules_ref": "kasten_oldurme_haksiz_tahrik_special_29_1",
                },
                {
                    "template_id": "kasten_oldurme/provision/29_1_term/v1",
                    "module": "Kasten Öldürme",
                    "group": "Ortak Hükümler",
                    "title": "Haksız Tahrik (TCK 29/1) - Süreli Ceza",
                    "version": 1,
                    "format": "rich",
                    "template_text": "Sanığın haksız bir fiilin meydana getirdiği hiddet veya şiddetli elemin etkisi altında suçu işlediği kabul edilerek, cezasında TCK'nın 29/1 maddesi uyarınca [ORAN] oranında indirim yapılarak <b>[CEZA_METNI] ile cezalandırılmasına,</b>",
                    "placeholders": ["[ORAN]", "[CEZA_METNI]"],
                    "protected_tokens": ["[ORAN]", "[CEZA_METNI]"],
                    "rules_ref": "kasten_oldurme_haksiz_tahrik_term_29_1",
                },
                {
                    "template_id": "kasten_oldurme/provision/31_special/v1",
                    "module": "Kasten Öldürme",
                    "group": "Ortak Hükümler",
                    "title": "Yaş Küçüklüğü (TCK 31)",
                    "version": 1,
                    "format": "rich",
                    "template_text": "Fiili işlediği sırada [YAS_ARALIGI] yaş aralığında bulunan [sanığın], işlediği suç [ONCEKI_CEZA] gerektirdiğinden, TCK'nın [MADDE_KODU] maddesi uyarınca <b>[CEZA_METNI] ile cezalandırılmasına,</b>",
                    "placeholders": ["[YAS_ARALIGI]", "[sanığın]", "[ONCEKI_CEZA]", "[MADDE_KODU]", "[CEZA_METNI]"],
                    "protected_tokens": ["[YAS_ARALIGI]", "[sanığın]", "[ONCEKI_CEZA]", "[MADDE_KODU]", "[CEZA_METNI]"],
                    "rules_ref": "kasten_oldurme_yas_kucuklugu_special_31",
                },
                {
                    "template_id": "kasten_oldurme/provision/31_term/v1",
                    "module": "Kasten Öldürme",
                    "group": "Ortak Hükümler",
                    "title": "Yaş Küçüklüğü (TCK 31) - Süreli Ceza",
                    "version": 1,
                    "format": "rich",
                    "template_text": "Fiili işlediği sırada [YAS_ARALIGI] yaş aralığında bulunan [sanığın] hakkında, cezasında TCK'nın [MADDE_KODU] maddesi uyarınca [ORAN] oranında indirim yapılarak <b>[CEZA_METNI] ile cezalandırılmasına,</b>",
                    "placeholders": ["[YAS_ARALIGI]", "[sanığın]", "[MADDE_KODU]", "[ORAN]", "[CEZA_METNI]"],
                    "protected_tokens": ["[YAS_ARALIGI]", "[sanığın]", "[MADDE_KODU]", "[ORAN]", "[CEZA_METNI]"],
                    "rules_ref": "kasten_oldurme_yas_kucuklugu_term_31",
                },
        ]

    def list_templates(self) -> List[TemplateRecord]:
        for rec in self.defaults.values():
            rec.module = self._normalize_module_name(rec.module, rec.template_id)
            rec.group, rec.title = self._normalize_group_and_title(rec.template_id, rec.group, rec.title)
        return sorted(self.defaults.values(), key=lambda x: (x.module, x.group, x.title))

    def get_record(self, template_id: str) -> Optional[TemplateRecord]:
        return self.defaults.get(template_id)

    def get_text(self, template_id: str, fallback: Optional[str] = None) -> str:
        rec = self.get_record(template_id)
        if not rec:
            return fallback or ""
        override = self.overrides.get(template_id, {})
        text = override.get("template_text", rec.template_text)
        return text

    def is_customized(self, template_id: str) -> bool:
        return template_id in self.overrides

    def last_updated(self, template_id: str) -> str:
        if template_id in self.overrides:
            return self.overrides[template_id].get("updated_at", "")
        return ""

    def reset_template(self, template_id: str) -> None:
        if template_id in self.overrides:
            self.overrides.pop(template_id, None)
            self._write_json(self.overrides_path, self.overrides)

    def reset_all(self) -> None:
        self.overrides = {}
        self._write_json(self.overrides_path, self.overrides)

    def export_overrides(self, out_path: Path) -> None:
        self._write_json(out_path, self.overrides)

    def import_overrides(self, in_path: Path) -> Tuple[int, List[str]]:
        data = self._read_json(in_path, {})
        applied = 0
        errors: List[str] = []
        for tid, obj in data.items():
            if not isinstance(obj, dict):
                errors.append(f"{tid}: Geçersiz override biçimi.")
                continue
            text = obj.get("template_text", "")
            rec = self.get_record(tid)
            if rec and rec.format == "rich":
                text = self.normalize_rich_text(text)
            ok, msg = self.validate_override(tid, text)
            if ok:
                self.overrides[tid] = {
                    "template_text": text,
                    "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                }
                applied += 1
            else:
                errors.append(f"{tid}: {msg}")
        self._write_json(self.overrides_path, self.overrides)
        return applied, errors

    def set_override(self, template_id: str, text: str) -> Tuple[bool, str]:
        rec = self.get_record(template_id)
        if rec and rec.format == "rich":
            text = self.normalize_rich_text(text)
        ok, msg = self.validate_override(template_id, text)
        if not ok:
            return False, msg
        self.overrides[template_id] = {
            "template_text": text,
            "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        self._write_json(self.overrides_path, self.overrides)
        return True, "Kaydedildi"

    def normalize_rich_text(self, text: str) -> str:
        """Kaydetmeden önce izinli rich etiketleri sadeleştir ve dengede tut."""
        raw = str(text or "").replace("\r\n", "\n").replace("\r", "\n")
        raw = re.sub(r"<br\s*/?>", "<br>", raw, flags=re.IGNORECASE)
        tag_re = re.compile(r"<(/)?\s*([a-zA-Z0-9]+)([^>]*)>", re.IGNORECASE)
        result: List[str] = []
        counts = {"b": 0, "i": 0, "span": 0}
        last = 0
        for match in tag_re.finditer(raw):
            result.append(raw[last:match.start()])
            last = match.end()
            closing = bool(match.group(1))
            name = match.group(2).lower()
            attrs = match.group(3) or ""

            if name not in ALLOWED_RICH_TAGS:
                continue
            if name == "br":
                if not closing:
                    result.append("<br>")
                continue
            if name in {"b", "i"}:
                if closing:
                    if counts[name] > 0:
                        result.append(f"</{name}>")
                        counts[name] -= 1
                else:
                    result.append(f"<{name}>")
                    counts[name] += 1
                continue
            if name == "span":
                if closing:
                    if counts["span"] > 0:
                        result.append("</span>")
                        counts["span"] -= 1
                else:
                    color_match = re.search(r"color\s*:\s*(#[0-9a-fA-F]{3,6})", attrs)
                    if color_match:
                        result.append(f'<span style="color:{color_match.group(1).lower()};">')
                        counts["span"] += 1

        result.append(raw[last:])
        for name in ("span", "i", "b"):
            while counts[name] > 0:
                result.append(f"</{name}>")
                counts[name] -= 1
        return "".join(result)

    def validate_override(self, template_id: str, text: str) -> Tuple[bool, str]:
        rec = self.get_record(template_id)
        if not rec:
            return False, "Şablon bulunamadı."

        if rec.format == "rich":
            text = self.normalize_rich_text(text)
            tags = [m.group(1) for m in TAG_RE.finditer(text or "")]
            for tag in tags:
                if tag.lower() not in ALLOWED_RICH_TAGS:
                    return False, f"İzin verilmeyen rich etiket: <{tag}>"
            if text.count("<b>") != text.count("</b>"):
                return False, "Rich format bozuldu: <b> etiketi kapanmıyor."
            if text.count("<i>") != text.count("</i>"):
                return False, "Rich format bozuldu: <i> etiketi kapanmıyor."

        for token in rec.protected_tokens:
            if token not in text:
                return False, f"Bu şablonda zorunlu placeholder eksik: {token}"

        default_text = rec.template_text
        for token in rec.protected_tokens:
            if default_text.count(token) != text.count(token):
                return False, f"Bu şablonda kilitli bölüm değiştirilemez: {token}"

        for ph in rec.placeholders:
            if ph not in text:
                return False, f"Bu şablonda zorunlu placeholder eksik: {ph}"

        return True, "Geçerli"

    def _strip_token_wrappers(self, key: str) -> str:
        k = str(key or "")
        if len(k) >= 3 and ((k.startswith("{") and k.endswith("}")) or (k.startswith("[") and k.endswith("]"))):
            return k[1:-1]
        return k

    def _expand_render_variables(self, variables: Dict[str, str]) -> Dict[str, str]:
        """Render sırasında olası token varyantlarını otomatik karşıla."""
        expanded: Dict[str, str] = {}
        for raw_key, raw_val in (variables or {}).items():
            key = str(raw_key or "")
            if not key:
                continue
            val = str(raw_val)

            # Doğrudan verilen anahtar her zaman öncelikli.
            expanded[key] = val

            base = self._strip_token_wrappers(key)
            if not base:
                continue

            seed_variants = {base}

            # Yaygın eşdeğer: {teşdit_varsa} -> [TEŞDİT]
            norm = base.lower()
            if norm in {"teşdit_varsa", "tesdit_varsa", "tehdit_varsa"}:
                seed_variants.update({"teşdit", "tesdit", "tehdit"})

            base_variants = set()
            for s in seed_variants:
                base_variants.update({s, s.lower(), s.upper(), s.capitalize()})

            for b in base_variants:
                expanded.setdefault("{" + b + "}", val)
                expanded.setdefault("[" + b + "]", val)

        return expanded

    def _norm_token_name(self, name: str) -> str:
        s = str(name or "")
        s = (
            s.replace("ç", "c").replace("ğ", "g").replace("ı", "i").replace("ö", "o").replace("ş", "s").replace("ü", "u")
             .replace("Ç", "c").replace("Ğ", "g").replace("İ", "i").replace("I", "i").replace("Ö", "o").replace("Ş", "s").replace("Ü", "u")
        )
        s = re.sub(r"[^a-zA-Z0-9]+", "", s).lower()
        return s

    def _infer_code_from_template_id(self, template_id: str) -> str:
        """template_id'den olası kanun kodunu (örn. 163/1, 142/2-b-son) türet."""
        parts = [p for p in str(template_id or "").split("/") if p]
        if len(parts) < 3:
            return ""
        raw = parts[2]
        if not re.match(r"^\d", raw):
            return ""
        if "_" not in raw:
            return raw
        segs = raw.split("_")
        if len(segs) == 1:
            return raw
        head = segs[0]
        tail = segs[1:]
        code = head + "/" + tail[0]
        if len(tail) > 1:
            code += "-" + "-".join(tail[1:])
        return code

    def _infer_qualified_label_from_title(self, title: str) -> str:
        t = str(title or "").strip()
        if not t:
            return ""
        prefixes = [
            "Nitelikli Hal - ",
            "Nitelikli hal - ",
            "Nitelikli Hal:",
            "Nitelikli hal:",
        ]
        for p in prefixes:
            if t.startswith(p):
                return t[len(p):].strip()
        return t

    def _infer_common_variables(self, template_id: str) -> Dict[str, str]:
        """Formdan gelmeyen sık kullanılan tokenları şablondan türet."""
        rec = self.get_record(template_id)
        if not rec:
            return {}
        inferred: Dict[str, str] = {}

        module_name = str(rec.module or "").strip()
        if module_name:
            inferred.setdefault("{suc_adi}", module_name.lower())
            inferred.setdefault("[suc_adi]", module_name.lower())

        code = self._infer_code_from_template_id(template_id)
        if code:
            inferred.setdefault("{kanun_maddesi}", code)
            inferred.setdefault("[kanun_maddesi]", code)
            inferred.setdefault("{kod}", code)
            inferred.setdefault("[kod]", code)

        qlabel = self._infer_qualified_label_from_title(rec.title)
        if qlabel and "nitelikli" in str(rec.group or "").lower():
            inferred.setdefault("{nitelikli_hal}", qlabel.lower())
            inferred.setdefault("[nitelikli_hal]", qlabel.lower())

        inferred.setdefault("{Sanığın}", "Sanığın")
        inferred.setdefault("[Sanığın]", "Sanığın")
        inferred.setdefault("{sanığın}", "sanığın")
        inferred.setdefault("[sanığın]", "sanığın")
        return inferred

    def render(self, template_id: str, variables: Dict[str, str], fallback: str = "") -> str:
        if fallback and not self.get_record(template_id):
            self.ensure_template(template_id, fallback)
        text = self._repair_text(self.get_text(template_id, fallback=fallback))
        text = text.replace("[TAB]", "\t")
        merged_vars = dict(self._infer_common_variables(template_id))
        merged_vars.update(variables or {})
        expanded_vars = self._expand_render_variables(merged_vars)
        for key, val in sorted(expanded_vars.items(), key=lambda kv: len(kv[0]), reverse=True):
            k = str(key or "")
            # Düz anahtarlarla (örn. "oran") global replace yapılırsa
            # "oranında" gibi normal kelimeler bozulabilir.
            if not (
                (len(k) >= 3 and k.startswith("{") and k.endswith("}")) or
                (len(k) >= 3 and k.startswith("[") and k.endswith("]"))
            ):
                continue
            text = text.replace(k, str(val))

        # 2. geçiş: kalan []/{ } token'ları normalize isim eşleşmesiyle tamamla.
        base_var_map: Dict[str, str] = {}
        norm_var_map: Dict[str, List[Tuple[str, str]]] = {}
        for k, v in expanded_vars.items():
            base = self._strip_token_wrappers(k)
            if base:
                sv = str(v)
                base_var_map.setdefault(base, sv)
            nb = self._norm_token_name(base)
            if nb:
                norm_var_map.setdefault(nb, []).append((base, str(v)))

        if norm_var_map:
            def _lookup(name: str) -> Optional[str]:
                if name in base_var_map:
                    return base_var_map[name]
                n = self._norm_token_name(name)
                if not n:
                    return None
                candidates = norm_var_map.get(n, [])
                if candidates:
                    name_s = str(name or "")
                    if name_s:
                        first = name_s[0]
                        want_lower = first.isalpha() and first == first.lower()
                        want_upper = first.isalpha() and first == first.upper()
                        for b, vv in candidates:
                            if not b:
                                continue
                            b0 = b[0]
                            if want_lower and b0.isalpha() and b0 == b0.lower():
                                return vv
                            if want_upper and b0.isalpha() and b0 == b0.upper():
                                return vv
                    return candidates[0][1]
                for nk, pairs in norm_var_map.items():
                    if nk.startswith(n) or n.startswith(nk):
                        return pairs[0][1]
                return None

            def _square_repl(m):
                val = _lookup(m.group(1))
                return val if val is not None else m.group(0)

            def _brace_repl(m):
                val = _lookup(m.group(1))
                return val if val is not None else m.group(0)

            text = re.sub(r"\[([^\[\]]+)\]", _square_repl, text)
            text = re.sub(r"\{([^\W][\w]*)\}", _brace_repl, text, flags=re.UNICODE)
        return text

    def to_segments(self, template_id: str) -> List[Dict[str, str]]:
        rec = self.get_record(template_id)
        if not rec:
            return []
        raw = self.get_text(template_id)
        segments: List[Dict[str, str]] = []

        idx = 0
        for m in LOCK_RE.finditer(raw):
            if m.start() > idx:
                self._append_with_placeholders(segments, raw[idx:m.start()])
            segments.append({"text": m.group(1), "editable": "false", "kind": "lock"})
            idx = m.end()
        if idx < len(raw):
            self._append_with_placeholders(segments, raw[idx:])
        return segments

    def _append_with_placeholders(self, segments: List[Dict[str, str]], txt: str) -> None:
        matches = list(PLACEHOLDER_RE.finditer(txt)) + list(BRACE_VAR_RE.finditer(txt))
        matches.sort(key=lambda m: (m.start(), m.end()))

        # Çakışan/tekrarlayan eşleşmeleri ele.
        filtered = []
        cursor = -1
        for m in matches:
            if m.start() >= cursor:
                filtered.append(m)
                cursor = m.end()

        last = 0
        for m in filtered:
            if m.start() > last:
                segments.append({"text": txt[last:m.start()], "editable": "true", "kind": "text"})
            segments.append({"text": m.group(0), "editable": "false", "kind": "placeholder"})
            last = m.end()
        if last < len(txt):
            segments.append({"text": txt[last:], "editable": "true", "kind": "text"})

    def from_segments(self, segments: List[Dict[str, str]]) -> str:
        return "".join(seg.get("text", "") for seg in segments)


_REGISTRY: Optional[TemplateRegistry] = None


def get_registry() -> TemplateRegistry:
    global _REGISTRY
    if _REGISTRY is None:
        base_dir = Path(__file__).resolve().parent
        _REGISTRY = TemplateRegistry(base_dir=base_dir)
    return _REGISTRY








