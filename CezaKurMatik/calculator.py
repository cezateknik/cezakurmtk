"""
Penalty calculator module for handling all penalty calculations.
"""

from fractions import Fraction


class PenaltyCalculator:
    def __init__(self):
        # Constants for time conversion
        self.DAYS_PER_MONTH = 30
        self.MONTHS_PER_YEAR = 12
        self.DAYS_PER_YEAR = 360  # 12 months * 30 days

    def _normalize_adjustment_order(self, adjustments):
        """Takdiri indirim basit yargılama usulünden önce uygulanır."""
        ordered = list(adjustments or [])
        try:
            basit_indices = [
                idx for idx, adj in enumerate(ordered)
                if "Basit Yargılama Usulü" in str(adj.get("description", ""))
            ]
            takdiri_indices = [
                idx for idx, adj in enumerate(ordered)
                if "Takdiri İndirim" in str(adj.get("description", ""))
            ]

            if not basit_indices or not takdiri_indices:
                return ordered

            first_basit = basit_indices[0]
            last_takdiri = takdiri_indices[-1]
            if first_basit > last_takdiri:
                return ordered

            basit_items = [
                adj for adj in ordered
                if "Basit Yargılama Usulü" in str(adj.get("description", ""))
            ]
            ordered = [
                adj for adj in ordered
                if "Basit Yargılama Usulü" not in str(adj.get("description", ""))
            ]

            last_takdiri = -1
            for idx, adj in enumerate(ordered):
                if "Takdiri İndirim" in str(adj.get("description", "")):
                    last_takdiri = idx

            insert_pos = last_takdiri + 1 if last_takdiri >= 0 else len(ordered)
            ordered[insert_pos:insert_pos] = basit_items
            return ordered
        except Exception:
            return list(adjustments or [])

    def _ensure_tck_61_7_cap_adjustment(self, adjustments):
        """TCK 61/7 üst sınır denetimini (tetikliyse) merkezi olarak uygula."""
        ordered = list(adjustments or [])
        try:
            if any(
                adj.get("type") == "cap_prison" and "61/7" in str(adj.get("description", ""))
                for adj in ordered
            ):
                return ordered

            takdiri_indices = [
                idx for idx, adj in enumerate(ordered)
                if "Takdiri İndirim" in str(adj.get("description", ""))
            ]
            cap_adjustment = {
                "type": "cap_prison",
                "max_penalty": {"years": 30, "months": 0, "days": 0},
                "description": "Üst Sınır Denetimi (TCK 61/7)",
            }
            # Takdiri indirim adımı varsa hemen sonrasına koy.
            if takdiri_indices:
                insert_pos = takdiri_indices[-1] + 1
                ordered[insert_pos:insert_pos] = [cap_adjustment]
                return ordered

            # Takdiri indirim seçili olup "uygulanmasın" seçeneğinde adım olmayabilir:
            # bu durumda basit yargılamadan önce, yoksa listenin sonuna ekle.
            basit_indices = [
                idx for idx, adj in enumerate(ordered)
                if "Basit Yargılama Usulü" in str(adj.get("description", ""))
            ]
            if basit_indices:
                insert_pos = basit_indices[0]
                ordered[insert_pos:insert_pos] = [cap_adjustment]
                return ordered

            ordered.append(cap_adjustment)
            return ordered
        except Exception:
            return list(adjustments or [])

    def convert_days_to_months_days(self, total_days):
        """Convert total days to months and days"""
        months = int(total_days // self.DAYS_PER_MONTH)
        remaining_days = int(total_days % self.DAYS_PER_MONTH)
        return months, remaining_days

    def calculate_penalty_with_steps(self, base_penalty, adjustments, include_auto_cap=True):
        """
        Calculate penalty with step-by-step tracking - DÜZELTME: Her adımda farklı ceza göster
        base_penalty: {"years": int, "months": int, "days": int, "fine": int}
        adjustments: [{"type": "increase/decrease", "ratio": str, "description": str}]
        """
        calculation_steps = []
        current_penalty = base_penalty.copy()
        
        # İlk adım - temel ceza
        calculation_steps.append({
            "step": "Temel Ceza",
            "description": "Başlangıç cezası",
            "penalty": current_penalty.copy(),
            "ratio": None
        })
        
        # Her ayarlamayı sırayla uygula ve kaydet
        ordered_adjustments = self._normalize_adjustment_order(adjustments)
        if include_auto_cap:
            ordered_adjustments = self._ensure_tck_61_7_cap_adjustment(ordered_adjustments)

        for adjustment in ordered_adjustments:
            try:
                if adjustment.get("type") == "cap_prison":
                    max_penalty = adjustment.get("max_penalty", {}) or {}
                    current_prison_days = (
                        current_penalty.get("years", 0) * self.DAYS_PER_YEAR
                        + current_penalty.get("months", 0) * self.DAYS_PER_MONTH
                        + current_penalty.get("days", 0)
                    )
                    max_prison_days = (
                        int(max_penalty.get("years", 0) or 0) * self.DAYS_PER_YEAR
                        + int(max_penalty.get("months", 0) or 0) * self.DAYS_PER_MONTH
                        + int(max_penalty.get("days", 0) or 0)
                    )
                    if max_prison_days > 0 and current_prison_days > max_prison_days:
                        new_penalty = current_penalty.copy()
                        new_penalty["years"] = int(max_penalty.get("years", 0) or 0)
                        new_penalty["months"] = int(max_penalty.get("months", 0) or 0)
                        new_penalty["days"] = int(max_penalty.get("days", 0) or 0)
                        calculation_steps.append({
                            "step": "Cap",
                            "description": adjustment.get("description", "Üst Sınır"),
                            "penalty": new_penalty.copy(),
                            "ratio": None
                        })
                        current_penalty = new_penalty.copy()
                    continue

                ratio = self.parse_ratio(adjustment["ratio"])
                is_reduction = adjustment["type"] == "decrease"
                
                # Yeni cezayı hesapla
                new_penalty = self.calculate_penalty(
                    current_penalty["years"],
                    current_penalty["months"], 
                    current_penalty["days"],
                    current_penalty.get("fine", 0),  # DÜZELTME: get ile varsayılan değer
                    ratio,
                    is_reduction
                )
                
                # Bu adımı kaydet
                calculation_steps.append({
                    "step": adjustment["type"].title(),
                    "description": adjustment["description"],
                    "penalty": new_penalty.copy(),  # DÜZELTME: Her adımın kendi cezası
                    "ratio": ratio
                })
                
                # Bir sonraki hesaplama için güncelle
                current_penalty = new_penalty.copy()
            except Exception as e:
                print(f"Hata: {e}")
                continue
        
        return {
            "final_penalty": current_penalty,
            "calculation_steps": calculation_steps
        }

    def calculate_penalty(self, years, months, days, fine, ratio, is_reduction):
        """
        Calculate the new penalty based on the provided inputs
        """
        try:
            ratio_fraction = Fraction(str(ratio)).limit_denominator(1_000_000)
            factor = Fraction(1) - ratio_fraction if is_reduction else Fraction(1) + ratio_fraction

            # Yüksek gün değerlerini hesaplamadan önce 30 günlük aylara aktar.
            normalized_months = int(months) + (int(days) // self.DAYS_PER_MONTH)
            normalized_days = int(days) % self.DAYS_PER_MONTH

            if is_reduction and factor <= 0:
                final_years = 0
                final_months = 0
                final_days = 0
            else:
                # Eski CezaMatik bileşen sırası korunur: oran önce yıl ve
                # ay+gün bölümlerine uygulanır, ardından bileşenler eklenir
                # veya çıkarılır.
                adjusted_year_days = int(years) * self.DAYS_PER_YEAR * ratio_fraction
                adjusted_years = adjusted_year_days // self.DAYS_PER_YEAR
                remaining_year_days = adjusted_year_days % self.DAYS_PER_YEAR

                adjusted_month_day_days = (
                    normalized_months * self.DAYS_PER_MONTH + normalized_days
                ) * ratio_fraction
                adjusted_months = adjusted_month_day_days // self.DAYS_PER_MONTH
                adjustment_days = (
                    remaining_year_days
                    + (adjusted_month_day_days % self.DAYS_PER_MONTH)
                )

                if is_reduction:
                    final_years = int(years) - adjusted_years
                    final_months = normalized_months - adjusted_months
                    final_days = Fraction(normalized_days) - adjustment_days

                    if final_days < 0:
                        missing_days = -final_days
                        divisor = self.DAYS_PER_MONTH * missing_days.denominator
                        borrow_months = (
                            missing_days.numerator + divisor - 1
                        ) // divisor
                        final_months -= borrow_months
                        final_days += borrow_months * self.DAYS_PER_MONTH

                    if final_months < 0:
                        borrow_years = (
                            -final_months + self.MONTHS_PER_YEAR - 1
                        ) // self.MONTHS_PER_YEAR
                        final_years -= borrow_years
                        final_months += borrow_years * self.MONTHS_PER_YEAR

                    final_years = max(0, final_years)
                    final_months = max(0, final_months)
                    final_days = max(Fraction(0), final_days)
                else:
                    final_years = int(years) + adjusted_years
                    final_months = normalized_months + adjusted_months
                    final_days = Fraction(normalized_days) + adjustment_days

                    extra_months = final_days // self.DAYS_PER_MONTH
                    final_months += extra_months
                    final_days %= self.DAYS_PER_MONTH

                final_days = final_days.numerator // final_days.denominator

            if fine > 0:
                scaled_fine = Fraction(int(fine)) * max(Fraction(0), factor)
                fine_result = scaled_fine.numerator // scaled_fine.denominator
                if is_reduction:
                    fine_result = max(1, fine_result)
            else:
                fine_result = 0

            return {
                "years": int(final_years),
                "months": int(final_months),
                "days": int(final_days),
                "fine": int(fine_result)
            }
        except Exception as e:
            print(f"Hata: {e}")
            # Hata durumunda orijinal değerleri döndür
            return {
                "years": years,
                "months": months,
                "days": days,
                "fine": fine
            }

    def check_minimum_penalty_87(self, penalty, article, aggravated_code, minimums_override=None):
        """
        TCK 87 için alt sınır kontrolü ve gerekirse düzeltme
        """
        try:
            # Alt sınır tanımları
            minimums = {
                "87/1": {
                    "86/1": {"years": 4, "months": 0, "days": 0},
                    "86/3": {"years": 6, "months": 0, "days": 0}
                },
                "87/2": {
                    "86/1": {"years": 6, "months": 0, "days": 0},
                    "86/3": {"years": 9, "months": 0, "days": 0}
                }
            }
            if isinstance(minimums_override, dict) and minimums_override:
                normalized = {}
                for aggr_code, per_article in minimums_override.items():
                    if not isinstance(per_article, dict):
                        continue
                    normalized[aggr_code] = {}
                    for art_code, val in per_article.items():
                        if not isinstance(val, dict):
                            continue
                        normalized[aggr_code][art_code] = {
                            "years": int(val.get("yil", val.get("years", 0)) or 0),
                            "months": int(val.get("ay", val.get("months", 0)) or 0),
                            "days": int(val.get("gun", val.get("days", 0)) or 0),
                        }
                if normalized:
                    minimums = normalized
            
            if aggravated_code not in minimums:
                return penalty, False
                
            if article not in minimums[aggravated_code]:
                return penalty, False
                
            required_min = minimums[aggravated_code][article]
            
            # TCK 87 son cümle alt sınır karşılaştırmasında yıl 365 gün,
            # ay 30 gün esas alınır. Oran hesaplarındaki 360 günlük yıl
            # temsilini burada kullanmak, 2 yıl 36 ay gibi cezaları hatalı
            # şekilde 5 yıl ile eşit sayar.
            legal_days_per_year = 365
            current_days = (
                penalty["years"] * legal_days_per_year
                + penalty["months"] * self.DAYS_PER_MONTH
                + penalty["days"]
            )

            required_days = (
                required_min["years"] * legal_days_per_year
                + required_min["months"] * self.DAYS_PER_MONTH
                + required_min["days"]
            )
            
            # Alt sınırın altında mı?
            if current_days < required_days:
                # Alt sınıra çek
                adjusted_penalty = {
                    "years": required_min["years"],
                    "months": required_min["months"], 
                    "days": required_min["days"],
                    "fine": penalty.get("fine", 0)
                }
                return adjusted_penalty, True
            
            return penalty, False
            
        except Exception as e:
            print(f"Alt sınır kontrolü hatası: {e}")
            return penalty, False

    def days_to_years_months_days(self, total_days):
        """
        Convert total days to years, months, and days
        """
        years = int(total_days) // self.DAYS_PER_YEAR
        remaining_days = int(total_days) % self.DAYS_PER_YEAR

        months = remaining_days // self.DAYS_PER_MONTH
        days = remaining_days % self.DAYS_PER_MONTH

        decimal_part = total_days - int(total_days)
        if decimal_part > 0:
            days += decimal_part

        return {
            "years": years,
            "months": months,
            "days": days
        }

    def parse_ratio(self, ratio_text):
        """
        Parse ratio text (e.g. "1/2", "1") to float
        DÜZELTME: Boş string kontrolü eklendi
        """
        try:
            # Boş string kontrolü
            if not ratio_text or ratio_text.strip() == "":
                return 0.0
            
            ratio_text = ratio_text.strip()
            # Kullanıcı yazarken oluşan geçici eksik kesirler: "1/" veya "/2"
            if ratio_text.endswith("/") or ratio_text.startswith("/"):
                return 0.0
            
            if "/" in ratio_text:
                parts = ratio_text.split("/")
                if len(parts) == 2:
                    numerator = float(parts[0].strip())
                    denominator = float(parts[1].strip())
                    if denominator != 0:
                        return numerator / denominator
                    else:
                        return 0.0
                else:
                    return 0.0
            else:
                return float(ratio_text)
        except (ValueError, TypeError):
            return 0.0

    def format_penalty_display(self, penalty):
        """Format penalty for display in sentence"""
        try:
            parts = []
            
            if penalty.get("years", 0) > 0:
                parts.append(f"{penalty['years']} yıl")
            if penalty.get("months", 0) > 0:
                parts.append(f"{penalty['months']} ay")
            if penalty.get("days", 0) > 0:
                parts.append(f"{penalty['days']} gün")
                
            if parts:
                prison_text = " ".join(parts) + " hapis"
                
            if penalty.get("fine", 0) > 0:
                fine_days = int(penalty.get("fine", 0) or 0)
                fine_text = f"{fine_days:,}".replace(",", ".") + " gün adli para"
                if parts:
                    return f"{prison_text} ve {fine_text} cezası"
                else:
                    return f"{fine_text} cezası"
            elif parts:
                return f"{prison_text} cezası"
            else:
                return "ceza"
        except Exception as e:
            print(f"Hata: {e}")
            return "ceza"

    def format_penalty_text(self, penalty):
        """Format penalty text - alias for format_penalty_display"""
        return self.format_penalty_display(penalty)


