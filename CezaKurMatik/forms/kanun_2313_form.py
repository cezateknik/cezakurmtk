#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from data.suc_tanimlari import kanun_2313_base_template
from forms.base_form import BaseCrimeForm


class Kanun2313Form(BaseCrimeForm):
    def generate_base_sentence(self, form_data, penalty_result):
        article_code = form_data.get("article", "23/4")
        article = self.crime_data["fikralar"][article_code]
        template_id = f"2313_sayili_kanuna_muhalefet/base_crime/{article_code.replace('/', '_').replace('-', '_')}/v1"
        penalty = self.calculator.format_penalty_text(penalty_result["final_penalty"])
        return self.render_form_template(
            template_id,
            {
                "[Sanığın]": self.get_actor_roles(form_data)["Sanığın"],
                "[TEŞDİT]": self.get_tesdit_or_takdiren(form_data),
                "[CEZA_METNI]": f"<b>{penalty} ile cezalandırılmasına,</b>",
            },
            kanun_2313_base_template(article),
            title=f"Temel Suç - {article['label']}",
            rules_ref="kanun_2313_base_sentence",
        )
