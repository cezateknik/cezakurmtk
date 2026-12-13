#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from qt_compat import *
from forms.base_form import BaseCrimeForm

class SantajForm(BaseCrimeForm):
    def __init__(self, crime_data, calculator, parent=None):
        super().__init__(crime_data, calculator, parent)
        self._normalize_templates_persist()

    def _normalize_santaj_template_text(self, template_id, text):
        s = str(text or "")
        s = s.replace("{SanÄ±ÄŸÄ±n}", "{Sanığın}")
        s = s.replace("{sanÄ±ÄŸÄ±n}", "{sanığın}")
        s = s.replace("{teÅŸdit_varsa}", "{teşdit_varsa}")
        s = s.replace("Sanığın, ", "{Sanığın}, ")
        s = s.replace(" sanığın amaç ve saiki", " {sanığın} amaç ve saiki")
        if template_id == "santaj/temel_suc/107_1/v1":
            s = s.replace(
                "mağduru kanuna aykırı veya yükümlü olmadığı bir şeyi yapmaya veya yapmamaya ya da haksız çıkar sağlamaya zorlamak suretiyle şantaj suçunu işlediği sabit olmakla;",
                "şantaj suçunu işlediği sabit olmakla;",
            )
        elif template_id == "santaj/temel_suc/107_2/v1":
            s = s.replace(
                "kendisine veya başkasına yarar sağlamak maksadıyla, mağdurun şeref veya saygınlığına zarar verecek nitelikteki hususları açıklayacağı veya isnat edeceği tehdidinde bulunmak suretiyle şantaj suçunu işlediği sabit olmakla;",
                "şantaj suçunu işlediği sabit olmakla;",
            )
            s = s.replace(
                "mağdurun şeref veya saygınlığına zarar verecek nitelikteki hususları açıklayacağı veya isnat edeceği tehdidinde bulunmak suretiyle şantaj suçunu işlediği sabit olmakla;",
                "şantaj suçunu işlediği sabit olmakla;",
            )
            s = s.replace(
                "TCK'nın 107/2. maddesi delaletiyle 107/1. maddesi",
                "TCK'nın 107/2. maddesi delaletiyle TCK'nın 107/1. maddesi",
            )
        return s

    def _normalize_templates_persist(self):
        self._persist_template_normalization(
            [
                "santaj/temel_suc/107_1/v1",
                "santaj/temel_suc/107_2/v1",
            ],
            self._normalize_santaj_template_text,
        )
        
    def create_qualified_circumstances(self, parent_layout):
        """Şantaj için nitelikli hal yok"""
        # Şantaj suçunda nitelikli hal bulunmadığı için bu bölümü atlıyoruz
        # Ancak boş dict'leri başlatıyoruz
        self.qualified_checkboxes = {}
        self.qualified_ratios = {}
        self.qualified_sub_options = {}
        
    def generate_base_sentence(self, form_data, penalty_result):
        """Temel şantaj cümlesini oluştur"""
        article = form_data["article"]
        penalty_text = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        
        # Çocuk suçluluğu kontrolü - DÜZELTME
        is_child = self.is_child_crime()
        
        # Değişkenler
        variables = {
            "Sanığın": "Sanığın" if not is_child else "Adli süreçteki çocuğun",
            "sanığın": "sanığın" if not is_child else "adli süreçteki çocuğun",
            "ceza_metni": f"<b>{penalty_text} ile cezalandırılmasına,</b>",
            "teşdit_varsa": self.get_tesdit_or_takdiren(form_data),
            "birden_fazla_nitelikli_hal": self.get_multiple_qualified_text(form_data)
        }
        
        # Şablon seçimi
        if article == "107/1":
            template = self.template_registry.get_text(
                "santaj/temel_suc/107_1/v1",
                fallback=(
                    "{Sanığın}, şantaj suçunu işlediği sabit olmakla; "
                    "suçun işleniş biçimi, suçun işlendiği yer ve zaman, suçun konusu ve önemi, "
                    "{birden_fazla_nitelikli_hal} {sanığın} amaç ve saiki göz önüne alınarak eylemine uyan "
                    "TCK'nın 107/1. maddesi uyarınca {teşdit_varsa}{ceza_metni}"
                ),
            )

        elif article == "107/2":
            return self.render_form_template(
                template_id="santaj/temel_suc/107_2/v1",
                variables={
                    "{Sanığın}": variables["Sanığın"],
                    "{sanığın}": variables["sanığın"],
                    "{birden_fazla_nitelikli_hal}": variables["birden_fazla_nitelikli_hal"],
                    "{teşdit_varsa}": variables["teşdit_varsa"],
                    "{ceza_metni}": variables["ceza_metni"],
                },
                fallback=(
                    "{Sanığın} şantaj suçunu işlediği sabit olmakla; suçun işleniş biçimi, suçun işlendiği yer ve zaman, "
                    "suçun konusu ve önemi, {birden_fazla_nitelikli_hal} "
                    "{sanığın} amaç ve saiki göz önüne alınarak eylemine uyan TCK'nın 107/2. maddesi "
                    "delaletiyle TCK'nın 107/1. maddesi uyarınca {teşdit_varsa}{ceza_metni}"
                ),
                group="Temel Suç",
                title="107/2",
                rules_ref="santaj_107_2_base",
            )
        else:
            template = "Geçersiz şantaj maddesi: {article}"
        return self.safe_format(template, variables)
        
    def get_multiple_qualified_text(self, form_data):
        """Birden fazla nitelikli hal kontrolü - DÜZELTME: Şantajda nitelikli hal yok"""
        # Şantajda nitelikli hal olmadığı için bu metni hiçbir zaman ekleme
        return ""


