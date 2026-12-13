#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import csv
import json
import os
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from data.suc_tanimlari import suc_tanimlari


@dataclass
class PenaltyDurationRow:
    crime_name: str
    article_code: str
    article_label: str
    default_year: int
    default_month: int
    default_day: int
    default_fine_days: int
    year: int
    month: int
    day: int
    fine_days: int
    customized: bool
    updated_at: str
    special_rule_note: str
    editable: bool


class PenaltyDurationRegistry:
    DOLANDIRICILIK_158_1_SON_CUMLE_CODE = "158/1-son cümle"
    COMMON_SCOPE = "Ortak Hükümler (Tüm Suçlar)"
    YAS_KUCUKLUGU_31_2_CAP_CODE = "31/2-2.cümle"
    YAS_KUCUKLUGU_31_3_CAP_CODE = "31/3-2.cümle"

    SPECIAL_DURATION_FIELDS = {
        "alt_sinir_yeni": {
            "label_suffix": "04.06.2025+ alt sınır",
            "note": "Bu satır yeni suç tarihi (04.06.2025 ve sonrası) seçildiğinde uygulanır.",
        },
        "kadina_karsi_alt_sinir": {
            "label_suffix": "Kadına karşı alt sınır",
            "note": "Bu satır yalnız kadına karşı seçeneği işaretlendiğinde uygulanır.",
        },
        "kadina_karsi_alt_sinir_yeni": {
            "label_suffix": "Kadına karşı alt sınır (04.06.2025+)",
            "note": "Bu satır yeni suç tarihi + kadına karşı seçeneğinde uygulanır.",
        },
        "malvarlik_alt_sinir": {
            "label_suffix": "Malvarlığı tehdidi alt sınır",
            "note": "Bu satır yalnız malvarlığı tehdidi seçeneği işaretlendiğinde uygulanır.",
        },
        "cocuga_alt_sinir": {
            "label_suffix": "Çocuğa karşı alt sınır",
            "note": "Bu satır yalnız çocuğa karşı özel durum seçeneği işaretlendiğinde uygulanır.",
        },
    }

    def __init__(self, base_dir: Path):
        self.base_dir = base_dir
        self.source_templates_dir = self.base_dir / "templates"
        self.templates_dir = self._user_templates_dir()
        self.overrides_path = self.templates_dir / "penalty_duration_overrides.json"
        self.templates_dir.mkdir(parents=True, exist_ok=True)
        self._migrate_local_overrides_if_needed()
        self.overrides: Dict[str, Dict[str, int]] = {}
        self.load()

    def _user_templates_dir(self) -> Path:
        appdata = os.environ.get("APPDATA")
        if appdata:
            return Path(appdata) / "CezaKurMatik" / "templates"
        return Path.home() / ".CezaKurMatik" / "templates"

    def _migrate_local_overrides_if_needed(self) -> None:
        old_path = self.source_templates_dir / "penalty_duration_overrides.json"
        if self.overrides_path.exists() or not old_path.exists():
            return
        old_data = self._read_json(old_path, {})
        if isinstance(old_data, dict):
            self._write_json(self.overrides_path, old_data)

    def load(self) -> None:
        self.overrides = self._read_json(self.overrides_path, {})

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

    def _key(self, crime_name: str, article_code: str) -> str:
        return f"{crime_name}|{article_code}"

    def _coerce_int(self, value, default=0):
        try:
            return int(value)
        except Exception:
            return default

    def _sanitize_duration(self, year: int, month: int, day: int, fine_days: int) -> Dict[str, int]:
        return {
            "yil": max(0, self._coerce_int(year, 0)),
            "ay": max(0, self._coerce_int(month, 0)),
            "gun": max(0, self._coerce_int(day, 0)),
            "fine_gun": max(0, self._coerce_int(fine_days, 0)),
        }

    def _parse_special_article_code(self, article_code: str):
        if "__" not in str(article_code):
            return None
        base_article, field_name = str(article_code).split("__", 1)
        if field_name in self.SPECIAL_DURATION_FIELDS:
            return base_article, field_name
        return None

    def _make_special_article_code(self, base_article: str, field_name: str) -> str:
        return f"{base_article}__{field_name}"

    def _is_known_duration_key(self, crime_name: str, article_code: str) -> bool:
        if (
            crime_name == self.COMMON_SCOPE
            and article_code in {self.YAS_KUCUKLUGU_31_2_CAP_CODE, self.YAS_KUCUKLUGU_31_3_CAP_CODE}
        ):
            return True
        if (
            crime_name == "Dolandırıcılık"
            and article_code == self.DOLANDIRICILIK_158_1_SON_CUMLE_CODE
        ):
            return True
        crime = suc_tanimlari.get(crime_name, {})
        fikralar = crime.get("fikralar", {})
        if article_code in fikralar:
            return True
        parsed = self._parse_special_article_code(article_code)
        if not parsed:
            return False
        base_article, field_name = parsed
        article = fikralar.get(base_article, {})
        return field_name in article

    def is_editable_key(self, crime_name: str, article_code: str) -> bool:
        if not self._is_known_duration_key(crime_name, article_code):
            return False
        return True

    def _default_for(self, crime_name: str, article_code: str) -> Dict[str, int]:
        if crime_name == self.COMMON_SCOPE:
            if article_code == self.YAS_KUCUKLUGU_31_2_CAP_CODE:
                return self._sanitize_duration(7, 0, 0, 0)
            if article_code == self.YAS_KUCUKLUGU_31_3_CAP_CODE:
                return self._sanitize_duration(12, 0, 0, 0)
        if (
            crime_name == "Dolandırıcılık"
            and article_code == self.DOLANDIRICILIK_158_1_SON_CUMLE_CODE
        ):
            return self._sanitize_duration(4, 0, 0, 0)

        parsed = self._parse_special_article_code(article_code)
        if parsed:
            base_article, field_name = parsed
            crime = suc_tanimlari.get(crime_name, {})
            article = crime.get("fikralar", {}).get(base_article, {})
            alt = article.get(field_name, {})
            return self._sanitize_duration(
                alt.get("yil", 0),
                alt.get("ay", 0),
                alt.get("gun", 0),
                0,
            )

        crime = suc_tanimlari.get(crime_name, {})
        article = crime.get("fikralar", {}).get(article_code, {})
        alt = article.get("alt_sinir", {})
        fine = article.get("alt_sinir_adli_para_gun", 0)
        return self._sanitize_duration(
            alt.get("yil", 0),
            alt.get("ay", 0),
            alt.get("gun", 0),
            fine,
        )

    def get_duration(self, crime_name: str, article_code: str) -> Dict[str, int]:
        default = self._default_for(crime_name, article_code)
        key = self._key(crime_name, article_code)
        ov = self.overrides.get(key)
        if not ov:
            return default
        merged = self._sanitize_duration(
            ov.get("yil", default["yil"]),
            ov.get("ay", default["ay"]),
            ov.get("gun", default["gun"]),
            ov.get("fine_gun", default["fine_gun"]),
        )
        return merged

    def set_duration(self, crime_name: str, article_code: str, year: int, month: int, day: int, fine_days: int) -> None:
        default = self._default_for(crime_name, article_code)
        data = self._sanitize_duration(year, month, day, fine_days)
        key = self._key(crime_name, article_code)

        if data == default:
            self.overrides.pop(key, None)
        else:
            self.overrides[key] = {
                "yil": data["yil"],
                "ay": data["ay"],
                "gun": data["gun"],
                "fine_gun": data["fine_gun"],
                "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
        self._write_json(self.overrides_path, self.overrides)

    def reset_duration(self, crime_name: str, article_code: str) -> None:
        key = self._key(crime_name, article_code)
        self.overrides.pop(key, None)
        self._write_json(self.overrides_path, self.overrides)

    def reset_all(self) -> None:
        self.overrides = {}
        self._write_json(self.overrides_path, self.overrides)

    def list_rows(self) -> List[PenaltyDurationRow]:
        rows: List[PenaltyDurationRow] = []
        for crime_name, crime in suc_tanimlari.items():
            fikralar = crime.get("fikralar", {})
            for article_code, article in fikralar.items():
                default = self._default_for(crime_name, article_code)
                current = self.get_duration(crime_name, article_code)
                key = self._key(crime_name, article_code)
                updated_at = self.overrides.get(key, {}).get("updated_at", "")
                rows.append(
                    PenaltyDurationRow(
                        crime_name=crime_name,
                        article_code=article_code,
                        article_label=article.get("label", article_code),
                        default_year=default["yil"],
                        default_month=default["ay"],
                        default_day=default["gun"],
                        default_fine_days=default["fine_gun"],
                        year=current["yil"],
                        month=current["ay"],
                        day=current["gun"],
                        fine_days=current["fine_gun"],
                        customized=key in self.overrides,
                        updated_at=updated_at,
                        special_rule_note=(
                            "(e,f,j,k,l) bentleri seçilirse hapis alt sınırı 4 yıl uygulanır."
                            if (crime_name == "Dolandırıcılık" and article_code == "158/1")
                            else ""
                        ),
                        editable=True,
                    )
                )

                for field_name, meta in self.SPECIAL_DURATION_FIELDS.items():
                    if field_name not in article:
                        continue
                    special_code = self._make_special_article_code(article_code, field_name)
                    special_default = self._default_for(crime_name, special_code)
                    special_current = self.get_duration(crime_name, special_code)
                    special_key = self._key(crime_name, special_code)
                    special_updated_at = self.overrides.get(special_key, {}).get("updated_at", "")
                    rows.append(
                        PenaltyDurationRow(
                            crime_name=crime_name,
                            article_code=special_code,
                            article_label=f"{article.get('label', article_code)} - {meta['label_suffix']}",
                            default_year=special_default["yil"],
                            default_month=special_default["ay"],
                            default_day=special_default["gun"],
                            default_fine_days=special_default["fine_gun"],
                            year=special_current["yil"],
                            month=special_current["ay"],
                            day=special_current["gun"],
                            fine_days=special_current["fine_gun"],
                            customized=special_key in self.overrides,
                            updated_at=special_updated_at,
                            special_rule_note=meta["note"],
                            editable=True,
                        )
                    )

                if crime_name == "Dolandırıcılık" and article_code == "158/1":
                    special_code = self.DOLANDIRICILIK_158_1_SON_CUMLE_CODE
                    special_default = self._default_for(crime_name, special_code)
                    special_current = self.get_duration(crime_name, special_code)
                    special_key = self._key(crime_name, special_code)
                    special_updated_at = self.overrides.get(special_key, {}).get("updated_at", "")
                    rows.append(
                        PenaltyDurationRow(
                            crime_name=crime_name,
                            article_code=special_code,
                            article_label="(e,f,j,k,l)",
                            default_year=special_default["yil"],
                            default_month=special_default["ay"],
                            default_day=special_default["gun"],
                            default_fine_days=0,
                            year=special_current["yil"],
                            month=special_current["ay"],
                            day=special_current["gun"],
                            fine_days=0,
                            customized=special_key in self.overrides,
                            updated_at=special_updated_at,
                            special_rule_note="Bu satır 158/1'de (e,f,j,k,l) bentleri seçildiğinde uygulanır.",
                            editable=True,
                        )
                    )
        for article_code, article_label in (
            (self.YAS_KUCUKLUGU_31_2_CAP_CODE, "Yaş Küçüklüğü Üst Sınır (31/2-2.cümle)"),
            (self.YAS_KUCUKLUGU_31_3_CAP_CODE, "Yaş Küçüklüğü Üst Sınır (31/3-2.cümle)"),
        ):
            default = self._default_for(self.COMMON_SCOPE, article_code)
            current = self.get_duration(self.COMMON_SCOPE, article_code)
            key = self._key(self.COMMON_SCOPE, article_code)
            updated_at = self.overrides.get(key, {}).get("updated_at", "")
            rows.append(
                PenaltyDurationRow(
                    crime_name=self.COMMON_SCOPE,
                    article_code=article_code,
                    article_label=article_label,
                    default_year=default["yil"],
                    default_month=default["ay"],
                    default_day=default["gun"],
                    default_fine_days=0,
                    year=current["yil"],
                    month=current["ay"],
                    day=current["gun"],
                    fine_days=0,
                    customized=key in self.overrides,
                    updated_at=updated_at,
                    special_rule_note="Bu satır yaş küçüklüğü indirimi sonrası hapis cezası üst sınırı için uygulanır.",
                    editable=True,
                )
            )
        rows.sort(key=lambda x: (x.crime_name, x.article_code))
        return rows

    def export_csv(self, out_path: Path) -> None:
        rows = self.list_rows()
        with out_path.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f, delimiter=";")
            writer.writerow(
                [
                    "Suç",
                    "Fıkra",
                    "Fıkra Adı",
                    "Varsayılan Yıl",
                    "Varsayılan Ay",
                    "Varsayılan Gün",
                    "Varsayılan Adli Para (Gün)",
                    "Geçerli Yıl",
                    "Geçerli Ay",
                    "Geçerli Gün",
                    "Geçerli Adli Para (Gün)",
                    "Özel Kural",
                    "Durum",
                    "Son Güncelleme",
                ]
            )
            for r in rows:
                writer.writerow(
                    [
                        r.crime_name,
                        r.article_code,
                        r.article_label,
                        r.default_year,
                        r.default_month,
                        r.default_day,
                        r.default_fine_days,
                        r.year,
                        r.month,
                        r.day,
                        r.fine_days,
                        r.special_rule_note,
                        "Özelleştirilmiş" if r.customized else "Varsayılan",
                        r.updated_at,
                    ]
                )

    def export_overrides(self, out_path: Path) -> None:
        self._write_json(out_path, self.overrides)

    def import_overrides(self, in_path: Path) -> int:
        data = self._read_json(in_path, {})
        if not isinstance(data, dict):
            return 0
        applied = 0
        for key, obj in data.items():
            if not isinstance(obj, dict):
                continue
            parts = key.split("|", 1)
            if len(parts) != 2:
                continue
            crime_name, article_code = parts
            if crime_name != self.COMMON_SCOPE and crime_name not in suc_tanimlari:
                continue
            if not self._is_known_duration_key(crime_name, article_code):
                continue
            cleaned = self._sanitize_duration(
                obj.get("yil", 0),
                obj.get("ay", 0),
                obj.get("gun", 0),
                obj.get("fine_gun", 0),
            )
            self.overrides[key] = {
                "yil": cleaned["yil"],
                "ay": cleaned["ay"],
                "gun": cleaned["gun"],
                "fine_gun": cleaned["fine_gun"],
                "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
            applied += 1
        self._write_json(self.overrides_path, self.overrides)
        return applied


_REGISTRY: Optional[PenaltyDurationRegistry] = None


def get_penalty_duration_registry() -> PenaltyDurationRegistry:
    global _REGISTRY
    if _REGISTRY is None:
        base_dir = Path(__file__).resolve().parent
        _REGISTRY = PenaltyDurationRegistry(base_dir)
    return _REGISTRY
