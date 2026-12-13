#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import csv
import json
import os
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from data.suc_tanimlari import ORTAK_HUKUMLER, suc_tanimlari


@dataclass
class RatioRow:
    crime_name: str
    ratio_code: str
    ratio_label: str
    default_ratio: str
    ratio: str
    customized: bool
    updated_at: str
    editable: bool


class PenaltyRatioRegistry:
    """Oran override kayıtlarını yöneten kalıcı registry."""
    COMMON_SCOPE = "__COMMON__"
    INTENT_SCOPE = "__INTENT__"

    def __init__(self, base_dir: Path):
        self.base_dir = base_dir
        self.source_templates_dir = self.base_dir / "templates"
        self.templates_dir = self._user_templates_dir()
        self.overrides_path = self.templates_dir / "ratio_overrides.json"
        self.templates_dir.mkdir(parents=True, exist_ok=True)
        self._migrate_local_overrides_if_needed()
        self.overrides: Dict[str, Dict[str, str]] = {}
        self.defaults: Dict[str, Dict[str, str]] = {}
        self.load()

    def _user_templates_dir(self) -> Path:
        appdata = os.environ.get("APPDATA")
        if appdata:
            return Path(appdata) / "CezaKurMatik" / "templates"
        return Path.home() / ".CezaKurMatik" / "templates"

    def _migrate_local_overrides_if_needed(self) -> None:
        old_path = self.source_templates_dir / "ratio_overrides.json"
        if self.overrides_path.exists() or not old_path.exists():
            return
        old_data = self._read_json(old_path, {})
        if isinstance(old_data, dict):
            self._write_json(self.overrides_path, old_data)

    def load(self) -> None:
        self.overrides = self._read_json(self.overrides_path, {})
        self.defaults = self._build_defaults()
        self.overrides = self._normalize_override_keys(self.overrides)

    def _read_json(self, path: Path, fallback):
        try:
            if not path.exists():
                return fallback
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            return fallback

    def _write_json(self, path: Path, obj) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")

    def _scope_for(self, crime_name: str, ratio_code: str) -> str:
        ratio_code = str(ratio_code)
        if ratio_code.startswith("common:"):
            return self.COMMON_SCOPE
        if ratio_code.startswith("intent:"):
            return self.INTENT_SCOPE
        return crime_name

    def _key(self, crime_name: str, ratio_code: str) -> str:
        scope = self._scope_for(crime_name, ratio_code)
        return f"{scope}|{ratio_code}"

    def _normalize_override_keys(self, raw: Dict[str, Dict[str, str]]) -> Dict[str, Dict[str, str]]:
        normalized: Dict[str, Dict[str, str]] = {}
        for key, value in (raw or {}).items():
            if not isinstance(key, str) or not isinstance(value, dict):
                continue
            if "|" in key:
                crime_name, ratio_code = key.split("|", 1)
                nkey = self._key(crime_name, ratio_code)
            else:
                nkey = key
            # Son gelen kayıt kazansın; aynı normalized key'e düşen eski kayıtlar tekilleşir.
            normalized[nkey] = value
        if normalized != (raw or {}):
            self._write_json(self.overrides_path, normalized)
        return normalized

    def _add_default(
        self,
        defaults: Dict[str, Dict[str, str]],
        crime_name: str,
        ratio_code: str,
        ratio_label: str,
        default_ratio: str,
    ) -> None:
        ratio = str(default_ratio or "").strip()
        if not ratio:
            return
        key = self._key(crime_name, ratio_code)
        if key in defaults:
            return
        defaults[key] = {
            "crime_name": crime_name,
            "ratio_code": ratio_code,
            "ratio_label": ratio_label,
            "default_ratio": ratio,
        }

    def _build_defaults(self) -> Dict[str, Dict[str, str]]:
        defaults: Dict[str, Dict[str, str]] = {}

        for crime_name, crime in suc_tanimlari.items():
            for nitelik in (crime.get("nitelikli_haller", []) or []):
                ratio = str(nitelik.get("varsayilan_oran", "")).strip()
                if not ratio:
                    continue
                code = str(nitelik.get("kod", "")).strip()
                label = str(nitelik.get("label", code)).strip()
                self._add_default(defaults, crime_name, f"qualified:{code}", f"Nitelikli Hal - {label}", ratio)

            for aggr_code, aggr in (crime.get("agirlasmis_haller", {}) or {}).items():
                label = str(aggr.get("label", aggr_code)).strip()
                base_ratio = str(aggr.get("artirim_orani", "")).strip()
                if not base_ratio and aggr_code == "87/3":
                    base_ratio = "1/12"
                if base_ratio:
                    self._add_default(defaults, crime_name, f"aggravated:{aggr_code}", f"Ağırlaşmış Hal - {label}", base_ratio)

                # 87/1 ve 87/2 için tarih rejimine göre ayrı düzenlenebilir oranlar.
                old_ratio = str(aggr.get("artirim_orani_eski", "")).strip()
                new_ratio = str(aggr.get("artirim_orani_yeni", "")).strip()
                if old_ratio:
                    self._add_default(
                        defaults,
                        crime_name,
                        f"aggravated:{aggr_code}:eski",
                        f"Ağırlaşmış Hal - {label} (eski tarih rejimi)",
                        old_ratio,
                    )
                if new_ratio:
                    self._add_default(
                        defaults,
                        crime_name,
                        f"aggravated:{aggr_code}:yeni",
                        f"Ağırlaşmış Hal - {label} (yeni tarih rejimi)",
                        new_ratio,
                    )

        # Kast/Taksir oranları tüm suçlar için tekil tutulur.
        intent_group = "Kast/Taksir (Tüm Suçlar)"
        self._add_default(defaults, intent_group, "intent:olasi_kast", "Olası Kast", "1/3")
        self._add_default(defaults, intent_group, "intent:bilincli_taksir", "Bilinçli Taksir", "1/3")

        # Ortak hükümler tüm suçlar için tekil tutulur.
        shared_group = "Ortak Hükümler (Tüm Suçlar)"
        self._add_default(
            defaults,
            shared_group,
            "common:zincirleme_suc",
            "Ortak Hüküm - Zincirleme Suç",
            ORTAK_HUKUMLER.get("zincirleme_suc", {}).get("varsayilan_oran", "1/4"),
        )
        self._add_default(
            defaults,
            shared_group,
            "common:haksiz_tahrik",
            "Ortak Hüküm - Haksız Tahrik",
            ORTAK_HUKUMLER.get("haksiz_tahrik", {}).get("varsayilan_oran", "1/4"),
        )
        self._add_default(
            defaults,
            shared_group,
            "common:etkin_pismanlik_168",
            "Ortak Hüküm - Etkin Pişmanlık (168)",
            ORTAK_HUKUMLER.get("etkin_pismanlik_168", {}).get("varsayilan_oran", "1/2"),
        )
        self._add_default(
            defaults,
            shared_group,
            "common:etkin_pismanlik_293",
            "Ortak Hüküm - Etkin Pişmanlık (293/1)",
            ORTAK_HUKUMLER.get("etkin_pismanlik_293", {}).get("varsayilan_oran", "3/6"),
        )
        self._add_default(
            defaults,
            shared_group,
            "common:takdiri_indirim",
            "Ortak Hüküm - Takdiri İndirim",
            ORTAK_HUKUMLER.get("takdiri_indirim", {}).get("varsayilan_oran", "1/6"),
        )
        self._add_default(
            defaults,
            shared_group,
            "common:basit_yargilama_usulu",
            "Ortak Hüküm - Basit Yargılama Usulü",
            "1/4",
        )
        for alt in ORTAK_HUKUMLER.get("yas_kucuklugu", {}).get("alt_secenekler", []):
            kod = str(alt.get("kod", "")).strip()
            yas = str(alt.get("yas", "")).strip()
            oran = str(alt.get("oran", "")).strip()
            self._add_default(
                defaults,
                shared_group,
                f"common:yas_kucuklugu:{kod}",
                f"Ortak Hüküm - Yaş Küçüklüğü ({yas})",
                oran,
            )

        special_192_3 = [
            "Uyuşturucu veya Uyarıcı Madde Ticareti Yapma",
            "Kullanmak İçin Uyuşturucu veya Uyarıcı Madde Bulundurma/Kullanma",
        ]
        for crime_name in special_192_3:
            if crime_name in suc_tanimlari:
                self._add_default(
                    defaults,
                    crime_name,
                    "special:etkin_pismanlik_192_3",
                    "Özel - Etkin Pişmanlık (192/3)",
                    "1/2",
                )

        if "Karşılıksız Yararlanma" in suc_tanimlari:
            self._add_default(
                defaults,
                "Karşılıksız Yararlanma",
                "special:etkin_pismanlik_168_5",
                "Özel - Etkin Pişmanlık (168/5)",
                "2/3",
            )

        return defaults

    def is_editable_key(self, crime_name: str, ratio_code: str) -> bool:
        return self._key(crime_name, ratio_code) in self.defaults

    def get_ratio(self, crime_name: str, ratio_code: str, fallback_default: str = "") -> str:
        key = self._key(crime_name, ratio_code)
        default_ratio = str((self.defaults.get(key) or {}).get("default_ratio", fallback_default)).strip()
        ov = self.overrides.get(key, {})
        ratio = str(ov.get("ratio", default_ratio)).strip()
        return ratio if ratio else default_ratio

    def set_ratio(self, crime_name: str, ratio_code: str, ratio: str) -> None:
        key = self._key(crime_name, ratio_code)
        if key not in self.defaults:
            return
        value = str(ratio or "").strip()
        default_ratio = str((self.defaults.get(key) or {}).get("default_ratio", "")).strip()
        if not value or value == default_ratio:
            self.overrides.pop(key, None)
        else:
            self.overrides[key] = {
                "ratio": value,
                "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
        self._write_json(self.overrides_path, self.overrides)

    def reset_ratio(self, crime_name: str, ratio_code: str) -> None:
        self.overrides.pop(self._key(crime_name, ratio_code), None)
        self._write_json(self.overrides_path, self.overrides)

    def reset_all(self) -> None:
        self.overrides = {}
        self._write_json(self.overrides_path, self.overrides)

    def list_rows(self) -> List[RatioRow]:
        rows: List[RatioRow] = []
        for key, meta in sorted(self.defaults.items(), key=lambda kv: (kv[1]["crime_name"], kv[1]["ratio_code"])):
            crime_name = meta["crime_name"]
            ratio_code = meta["ratio_code"]
            default_ratio = str(meta["default_ratio"])
            ov = self.overrides.get(key, {})
            ratio = str(ov.get("ratio", default_ratio)).strip() or default_ratio
            rows.append(
                RatioRow(
                    crime_name=crime_name,
                    ratio_code=ratio_code,
                    ratio_label=str(meta.get("ratio_label", ratio_code)),
                    default_ratio=default_ratio,
                    ratio=ratio,
                    customized=key in self.overrides,
                    updated_at=str(ov.get("updated_at", "")),
                    editable=True,
                )
            )
        return rows

    def export_overrides(self, out_path: Path) -> None:
        out_path.write_text(json.dumps(self.overrides, ensure_ascii=False, indent=2), encoding="utf-8")

    def import_overrides(self, in_path: Path) -> int:
        data = self._read_json(in_path, {})
        if not isinstance(data, dict):
            return 0
        applied = 0
        for key, val in data.items():
            normalized_key = key
            if normalized_key not in self.defaults and "|" in normalized_key:
                crime_name, ratio_code = normalized_key.split("|", 1)
                normalized_key = self._key(crime_name, ratio_code)
            if normalized_key not in self.defaults:
                continue
            if not isinstance(val, dict):
                continue
            ratio = str(val.get("ratio", "")).strip()
            if not ratio:
                continue
            self.overrides[normalized_key] = {
                "ratio": ratio,
                "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
            applied += 1
        self._write_json(self.overrides_path, self.overrides)
        return applied

    def export_csv(self, out_path: Path) -> None:
        rows = self.list_rows()
        with out_path.open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["Suç", "Kod", "Açıklama", "Oran", "Varsayılan Oran", "Durum", "Son Güncelleme"])
            for r in rows:
                writer.writerow(
                    [
                        r.crime_name,
                        r.ratio_code,
                        r.ratio_label,
                        r.ratio,
                        r.default_ratio,
                        "Özelleştirilmiş" if r.customized else "Varsayılan",
                        r.updated_at,
                    ]
                )


_REGISTRY: Optional[PenaltyRatioRegistry] = None


def get_penalty_ratio_registry() -> PenaltyRatioRegistry:
    global _REGISTRY
    if _REGISTRY is None:
        base_dir = Path(__file__).resolve().parent
        _REGISTRY = PenaltyRatioRegistry(base_dir=base_dir)
    return _REGISTRY
