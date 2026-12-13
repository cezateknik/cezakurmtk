#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# Suç tanımları - TCK madde bazında yapılandırılmış veri

suc_tanimlari = {}

# KASTEN YARALAMA (TCK 86)
suc_tanimlari["Kasten Yaralama"] = {
    "madde": "TCK 86",
    "form_index": 0,
    "fikralar": {
        "86/1": {
            "label": "Kasten yaralama (86/1)",
            "alt_sinir": {"yil": 1, "ay": 0, "gun": 0},
            "alt_sinir_yeni": {"yil": 1, "ay": 6, "gun": 0},
            "ust_sinir": {"yil": 3, "ay": 0, "gun": 0}
        },
        "86/2": {
            "label": "Basit kasten yaralama (86/2)",
            "alt_sinir": {"yil": 0, "ay": 4, "gun": 0},
            "kadina_karsi_alt_sinir": {"yil": 0, "ay": 6, "gun": 0},
            "alt_sinir_yeni": {"yil": 0, "ay": 6, "gun": 0},
            "kadina_karsi_alt_sinir_yeni": {"yil": 0, "ay": 9, "gun": 0},
            "ust_sinir": {"yil": 2, "ay": 0, "gun": 0}
        }
    },
    "nitelikli_haller": [
        {
            "kod": "86/3-a",
            "label": "Üstsoya, altsoya, eşe, boşandığı eşe, kardeşe karşı (86/3-a)",
            "text": "üstsoya, altsoya, eşe, boşandığı eşe veya kardeşe karşı",
            "varsayilan_oran": "1/2",
            "secenekler": ["üstsoya", "altsoya", "eşe", "boşandığı eşe", "kardeşe"],
            "karsi_eklenir": True
        },
        {
            "kod": "86/3-b",
            "label": "Savunmasız kişiye karşı (86/3-b)",
            "text": "beden veya ruh bakımından kendisini savunamayacak durumda bulunan kişiye karşı",
            "varsayilan_oran": "1/2",
            "karsi_eklenir": True
        },
        {
            "kod": "86/3-c",
            "label": "Kamu görevi nedeniyle (86/3-c)",
            "text": "kişinin yerine getirdiği kamu görevi nedeniyle",
            "varsayilan_oran": "1/2",
            "karsi_eklenir": False
        },
        {
            "kod": "86/3-d",
            "label": "Kamu nüfuzu kullanılarak (86/3-d)",
            "text": "kamu görevlisinin sahip bulunduğu nüfuz kötüye kullanılmak suretiyle",
            "varsayilan_oran": "1/2",
            "karsi_eklenir": False
        },
        {
            "kod": "86/3-e",
            "label": "Silahla (86/3-e)",
            "text": "silahla",
            "varsayilan_oran": "1/2",
            "karsi_eklenir": False
        },
        {
            "kod": "86/3-f",
            "label": "Canavarca hisle (86/3-f)",
            "text": "canavarca hisle",
            "varsayilan_oran": "1",
            "karsi_eklenir": False
        }
    ],
    "agirlasmis_haller": {
        "87/1": {
            "label": "Neticesi Sebebiyle Ağırlaşmış Yaralama (87/1)",
            "bentler": [
                {"kod": "87/1-a", "text": "duyularından veya organlarından birinin işlevinin sürekli zayıflamasına"},
                {"kod": "87/1-b", "text": "konuşmasında sürekli zorluğa"},
                {"kod": "87/1-c", "text": "yüzünde sabit ize"},
                {"kod": "87/1-d", "text": "yaşamını tehlikeye sokan bir duruma"},
                {"kod": "87/1-e", "text": "gebe bir kadına karşı işlenip de çocuğunun vaktinden önce doğmasına"}
            ],
            "artirim_orani": "1",
            "artirim_orani_eski": "1",
            "artirim_orani_yeni": "1",
            "asgari_ceza": {
                "86/1": {"yil": 4, "ay": 0, "gun": 0},
                "86/3": {"yil": 6, "ay": 0, "gun": 0}
            },
            "asgari_ceza_eski": {
                "86/1": {"yil": 3, "ay": 0, "gun": 0},
                "86/3": {"yil": 5, "ay": 0, "gun": 0}
            },
            "asgari_ceza_yeni": {
                "86/1": {"yil": 4, "ay": 0, "gun": 0},
                "86/3": {"yil": 6, "ay": 0, "gun": 0}
            }
        },
        "87/2": {
            "label": "Neticesi Sebebiyle Ağırlaşmış Yaralama (87/2)",
            "bentler": [
                {"kod": "87/2-a", "text": "iyileşmesi olanağı bulunmayan bir hastalığa veya bitkisel hayata girmesine"},
                {"kod": "87/2-b", "text": "duyularından veya organlarından birinin işlevinin yitirilmesine"},
                {"kod": "87/2-c", "text": "konuşma ya da çocuk yapma yeteneklerinin kaybolmasına"},
                {"kod": "87/2-d", "text": "yüzünün sürekli değişikliğine"},
                {"kod": "87/2-e", "text": "gebe bir kadına karşı işlenip de çocuğunun düşmesine"}
            ],
            "artirim_orani": "2",
            "artirim_orani_eski": "2",
            "artirim_orani_yeni": "2",
            "asgari_ceza": {
                "86/1": {"yil": 6, "ay": 0, "gun": 0},
                "86/3": {"yil": 9, "ay": 0, "gun": 0}
            },
            "asgari_ceza_eski": {
                "86/1": {"yil": 5, "ay": 0, "gun": 0},
                "86/3": {"yil": 8, "ay": 0, "gun": 0}
            },
            "asgari_ceza_yeni": {
                "86/1": {"yil": 6, "ay": 0, "gun": 0},
                "86/3": {"yil": 9, "ay": 0, "gun": 0}
            }
        },
        "87/3": {
            "label": "Kemik Kırığı veya Çıkığı (87/3)",
            "text": "vücutta kemik kırığına veya çıkığına neden olması",
            "artirim_orani_max": "1/2",
            "artirim_orani_degisken": True
        },
        "87/4": {
            "label": "Ölüm Neticesi (87/4)",
            "secmeli_aralik": {
                "86/1": {"min_yil": 10, "max_yil": 14},
                "86/3": {"min_yil": 14, "max_yil": 18}
            },
            "secmeli_aralik_eski": {
                "86/1": {"min_yil": 8, "max_yil": 12},
                "86/3": {"min_yil": 12, "max_yil": 16}
            },
            "secmeli_aralik_yeni": {
                "86/1": {"min_yil": 10, "max_yil": 14},
                "86/3": {"min_yil": 14, "max_yil": 18}
            },
            "sabit_ceza": True
        }
    },
    "takdiri_indirim": True,
    "etkin_pismanlik": False,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False
}

# TEHDİT (TCK 106)
suc_tanimlari["Tehdit"] = {
    "madde": "TCK 106",
    "form_index": 1,
    "fikralar": {
        "106/1": {
            "label": "Basit Tehdit (TCK 106/1)",
            "alt_sinir": {"yil": 0, "ay": 6, "gun": 0},
            "kadina_karsi_alt_sinir": {"yil": 0, "ay": 9, "gun": 0},
            "malvarlik_alt_sinir": {"yil": 0, "ay": 2, "gun": 0},
            "ust_sinir": {"yil": 2, "ay": 0, "gun": 0}
        },
        "106/2": {
            "label": "Nitelikli tehdit (106/2)",
            "alt_sinir": {"yil": 2, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 5, "ay": 0, "gun": 0},
            "degisiklik_notu": "Değişik fıkra: 4/06/2025 t. 7550 s. K. m.11"
        }
    },
    "nitelikli_haller": [
        {
            "kod": "106/2-a",
            "label": "Silahla",
            "text": "silahla",
            "varsayilan_oran": "-",
            "karsi_eklenir": False,
            "fikra_degistir": "106/2"
        },
        {
            "kod": "106/2-b",
            "label": "Tanınmaz hale koyma / imzasız mektup / özel işaret",
            "text": "kişinin kendisini tanınmayacak hale koyması, imzasız mektup ya da özel işaret kullanması suretiyle",
            "varsayilan_oran": "-",
            "karsi_eklenir": False,
            "fikra_degistir": "106/2"
        },
        {
            "kod": "106/2-c",
            "label": "Birden fazla kişi tarafından birlikte",
            "text": "birden fazla kişi tarafından birlikte",
            "varsayilan_oran": "-",
            "karsi_eklenir": False,
            "fikra_degistir": "106/2"
        },
        {
            "kod": "106/2-d",
            "label": "Suç örgütünün korkutucu gücünden yararlanarak",
            "text": "var olan veya var sayılan suç örgütlerinin oluşturdukları korkutucu güçten yararlanılarak",
            "varsayilan_oran": "-",
            "karsi_eklenir": False,
            "fikra_degistir": "106/2"
        }
    ],
    "takdiri_indirim": True,
    "etkin_pismanlik": False,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False,
    "uyari_metni": ""
}

# ŞANTAJ (TCK 107)
suc_tanimlari["Şantaj"] = {
    "madde": "TCK 107",
    "form_index": 2,
    "fikralar": {
        "107/1": {
            "label": "Kanuna aykırı şeyi yapmaya/yapmamaya zorlama (107/1)",
            "alt_sinir": {"yil": 1, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 3, "ay": 0, "gun": 0},
            "alt_sinir_adli_para_gun": 5,
            "ust_sinir_adli_para_gun": 5000
        },
        "107/2": {
            "label": "Şeref/saygınlığa zarar verecek hususlarla tehdit (107/2)",
            "alt_sinir": {"yil": 1, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 3, "ay": 0, "gun": 0},
            "alt_sinir_adli_para_gun": 5,
            "ust_sinir_adli_para_gun": 5000
        }
    },
    "nitelikli_haller": [],
    "takdiri_indirim": True,
    "etkin_pismanlik": False,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False
}

# KONUT DOKUNULMAZLIININ İHLALİ (TCK 116)
suc_tanimlari["Konut Dokunulmazlığının İhlali"] = {
    "madde": "TCK 116",
    "nitelikli_haller_madde": "119/1",
    "form_index": 3,
    "fikralar": {
        "116/1": {
            "label": "Konut dokunulmazlığının ihlali (116/1)",
            "alt_sinir": {"yil": 0, "ay": 6, "gun": 0},
            "ust_sinir": {"yil": 2, "ay": 0, "gun": 0}
        },
        "116/2": {
            "label": "İşyeri dokunulmazlığının ihlali (116/2)",
            "alt_sinir": {"yil": 0, "ay": 6, "gun": 0},
            "ust_sinir": {"yil": 2, "ay": 0, "gun": 0}
        },
        "116/4": {
            "label": "Cebir/tehdit - Gece vakti (116/4)",
            "alt_sinir": {"yil": 1, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 3, "ay": 0, "gun": 0},
            "ozel_secenekler": ["Cebir suretiyle", "Tehdit suretiyle", "Gece vakti"]
        }
    },
    "nitelikli_haller": [
        {
            "kod": "119/1-a",
            "label": "Silahla",
            "text": "silahla",
            "varsayilan_oran": "1",
            "karsi_eklenir": False
        },
        {
            "kod": "119/1-b",
            "label": "Kendisini tanınmayacak hale koyarak, imzasız mektup/özel işaret",
            "text": "kişinin kendisini tanınmayacak bir hale koyması, imzasız mektupla veya özel işaretlerle",
            "varsayilan_oran": "1",
            "karsi_eklenir": False
        },
        {
            "kod": "119/1-c",
            "label": "Birden fazla kişi tarafından birlikte",
            "text": "birden fazla kişi tarafından birlikte",
            "varsayilan_oran": "1",
            "karsi_eklenir": False
        },
        {
            "kod": "119/1-d",
            "label": "Suç örgütünün korkutucu gücünden yararlanarak",
            "text": "var olan veya var sayılan suç örgütlerinin oluşturdukları korkutucu güçten yararlanılarak",
            "varsayilan_oran": "1",
            "karsi_eklenir": False
        },
        {
            "kod": "119/1-e",
            "label": "Kamu görevinin sağladığı nüfuz kötüye kullanılarak",
            "text": "kamu görevinin sağladığı nüfuz kötüye kullanılmak suretiyle",
            "varsayilan_oran": "1",
            "karsi_eklenir": False
        }
    ],
    "takdiri_indirim": True,
    "etkin_pismanlik": False,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False
}

# Ortak TCK 61 madde hükümleri
suc_tanimlari["Kişiyi Hürriyetinden Yoksun Kılma"] = {
    "madde": "TCK 109",
    "form_index": 4,
    "fikralar": {
        "109/1": {
            "label": "Kişiyi hürriyetinden yoksun kılma (109/1)",
            "alt_sinir": {"yil": 1, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 5, "ay": 0, "gun": 0}
        },
        "109/2": {
            "label": "Cebir/Tehdit/Hile suretiyle (109/2)",
            "alt_sinir": {"yil": 2, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 7, "ay": 0, "gun": 0}
        }
    },
    "ozel_durumlar": True,
    "nitelikli_haller": [
        {
            "kod": "109/3",
            "label": "Nitelikli Haller (109/3)",
            "text": "nitelikli hallerle",
            "varsayilan_oran": "1",
            "secenekler": [
                "silahla",
                "birden fazla kişi tarafından birlikte",
                "kişinin yerine getirdiği kamu görevi nedeniyle",
                "kamu görevinin sağladığı nüfuz kötüye kullanılmak suretiyle",
                "üstsoy, altsoy, eş veya boşandığı eşe karşı",
                "çocuğa ya da beden veya ruh bakımından kendini savunamayacak durumda bulunan kişiye karşı"
            ],
            "karsi_eklenir": False
        },
        {
            "kod": "109/5",
            "label": "Cinsel Amaçla İşlenmesi (109/5)",
            "text": "cinsel amaçla",
            "varsayilan_oran": "1/2",
            "karsi_eklenir": False
        }
    ],
    "takdiri_indirim": True,
    "etkin_pismanlik": False,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False,
    "uyari_metni": ""
}

suc_tanimlari["Hakaret"] = {
    "madde": "TCK 125",
    "form_index": 5,
    "fikralar": {
        "125/1": {
            "label": "Hakaret (125/1)",
            "alt_sinir": {"yil": 0, "ay": 3, "gun": 0},
            "ust_sinir": {"yil": 2, "ay": 0, "gun": 0}
        },
        "125/2": {
            "label": "İleti ile hakaret (125/2)",
            "alt_sinir": {"yil": 0, "ay": 3, "gun": 0},
            "ust_sinir": {"yil": 2, "ay": 0, "gun": 0}
        },
        "125/3": {
            "label": "Nitelikli Hakaret (125/3)",
            "alt_sinir": {"yil": 1, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 2, "ay": 0, "gun": 0}
        },
        
    },
    "ozel_durumlar": True,
    "nitelikli_haller": [
        {
            "kod": "125/4",
            "label": "Alenen işlenmesi",
            "text": "alenen",
            "varsayilan_oran": "1/6",
            "tip": "artırım",
            "karsi_eklenir": False
        },
        {
            "kod": "129/1",
            "label": "Haksız Fiile Tepki (TCK m.129/1)",
            "text": "haksız fiile tepki",
            "varsayilan_oran": "1/3",
            "tip": "indirim",
            "karsi_eklenir": False
        },
        {
            "kod": "129/3",
            "label": "Karşılıklı Hakaret (TCK m.129/3)",
            "text": "karşılıklı hakaret",
            "varsayilan_oran": "1/3",
            "tip": "indirim",
            "karsi_eklenir": False
        }
    ],
    "takdiri_indirim": True,
    "etkin_pismanlik": False,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False
}

suc_tanimlari["Kişinin Hatırasına Hakaret"] = {
    "madde": "TCK 130",
    "form_index": 6,
    "fikralar": {
        "130/1": {
            "label": "Kişinin hatırasına hakaret (130/1)",
            "alt_sinir": {"yil": 0, "ay": 3, "gun": 0},
            "ust_sinir": {"yil": 2, "ay": 0, "gun": 0}
        },
        "130/2": {
            "label": "Ölünün ceset/kemikleri hakkında fiiller (130/2)",
            "alt_sinir": {"yil": 0, "ay": 3, "gun": 0},
            "ust_sinir": {"yil": 2, "ay": 0, "gun": 0}
        }
    },
    "ozel_durumlar": True,
    "nitelikli_haller": [
        {
            "kod": "130/1-2.cümle",
            "label": "Alenen işlenmesi",
            "text": "alenen",
            "varsayilan_oran": "1/6",
            "tip": "artırım",
            "karsi_eklenir": False
        }
    ],
    "takdiri_indirim": True,
    "etkin_pismanlik": False,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False
}

suc_tanimlari["Hırsızlık"] = {
    "madde": "TCK 141-146",
    "form_index": 7,
    "fikralar": {
        "141/1": {
            "label": "Basit hırsızlık (141/1)",
            "alt_sinir": {"yil": 1, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 3, "ay": 0, "gun": 0}
        },
        "142/1-a": {
            "label": "Kamu kurumu/ibadethane/kamu hizmetine tahsis eşya (142/1-a)",
            "alt_sinir": {"yil": 3, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 7, "ay": 0, "gun": 0},
            "degisiklik_notu": "Değişik fıkra: 18/6/2014 t. 6545 s. K. m.62"
        },
        "142/1-c": {
            "label": "Ulaşım aracında veya varış-kalkış yerinde eşya (142/1-c)",
            "alt_sinir": {"yil": 3, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 7, "ay": 0, "gun": 0},
            "degisiklik_notu": "Değişik fıkra: 18/6/2014 t. 6545 s. K. m.62"
        },
        "142/1-d": {
            "label": "Afet/felaket zararını önleme eşyası (142/1-d)",
            "alt_sinir": {"yil": 3, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 7, "ay": 0, "gun": 0},
            "degisiklik_notu": "Değişik fıkra: 18/6/2014 t. 6545 s. K. m.62"
        },
        "142/1-e": {
            "label": "Adet/tahsis/kullanımı gereği açıkta bırakılmış eşya (142/1-e)",
            "alt_sinir": {"yil": 3, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 7, "ay": 0, "gun": 0},
            "degisiklik_notu": "Değişik fıkra: 18/6/2014 t. 6545 s. K. m.62"
        },
        "142/2-a": {
            "label": "Malı koruyamayacak durumda olmadan/ölümden yararlanma (142/2-a)",
            "alt_sinir": {"yil": 5, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 10, "ay": 0, "gun": 0}
        },
        "142/2-b": {
            "label": "Elde/üstte taşınan eşyayı çekip alma veya özel beceri (142/2-b)",
            "alt_sinir": {"yil": 5, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 10, "ay": 0, "gun": 0}
        },
        "142/2-c": {
            "label": "Afet veya sosyal olayların korku/kargaşasından yararlanma (142/2-c)",
            "alt_sinir": {"yil": 5, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 10, "ay": 0, "gun": 0}
        },
        "142/2-d": {
            "label": "Haksız anahtar/taklit anahtar/aletle kilit açma (142/2-d)",
            "alt_sinir": {"yil": 5, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 10, "ay": 0, "gun": 0},
            "degisiklik_notu": "Değişiklik bendi: 18/6/2014 t. 6545 s. K. m.62"
        },
        "142/2-e": {
            "label": "Bilişim sistemlerinin kullanılması suretiyle (142/2-e)",
            "alt_sinir": {"yil": 5, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 10, "ay": 0, "gun": 0}
        },
        "142/2-f": {
            "label": "Tanınmamak için tedbir veya yetkisiz resmi sıfat (142/2-f)",
            "alt_sinir": {"yil": 5, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 10, "ay": 0, "gun": 0}
        },
        "142/2-g": {
            "label": "Büyük/küçükbaş hayvan hakkında (142/2-g)",
            "alt_sinir": {"yil": 5, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 10, "ay": 0, "gun": 0},
            "degisiklik_notu": "Değişiklik bendi: 18/6/2014 t. 6545 s. K. m.62"
        },
        "142/2-h": {
            "label": "Kilitlenmiş veya bina/eklenti içinde muhafaza edilen eşya (142/2-h)",
            "alt_sinir": {"yil": 5, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 10, "ay": 0, "gun": 0},
            "degisiklik_notu": "Ek bent: 18/6/2014 t. 6545 s. K. m.62"
        },
        "142/3": {
            "label": "Sıvı/gaz enerji ve tesisleri hakkında (142/3)",
            "alt_sinir": {"yil": 5, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 12, "ay": 0, "gun": 0},
            "degisiklik_notu": "Değişik fıkra: 02/07/2012 t. 6352 s. K. m.82"
        },
        "144/1-a": {
            "label": "Paydaş/elbirliği malik olunan mal üzerinde (144/1-a)",
            "alt_sinir": {"yil": 0, "ay": 2, "gun": 0},
            "ust_sinir": {"yil": 1, "ay": 0, "gun": 0}
        },
        "144/1-b": {
            "label": "Hukuki ilişkiye dayalı alacağı tahsil amacıyla (144/1-b)",
            "alt_sinir": {"yil": 0, "ay": 2, "gun": 0},
            "ust_sinir": {"yil": 1, "ay": 0, "gun": 0}
        }
    },
    "nitelikli_haller_madde": "TCK 143, 145, 142/2-b son cümle, 142/3 son cümle, 142/5",
    "nitelikli_haller": [
        {
            "kod": "143",
            "label": "Gece vakti işlenmesi (143)",
            "text": "gece vakti",
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "degisiklik_notu": "Değişik fıkra: 18/6/2014 t. 6545 s. K. m.63",
            "karsi_eklenir": False
        },
        {
            "kod": "145",
            "label": "Malın değerinin az olması (145)",
            "text": "malın değerinin az olması",
            "varsayilan_oran": "1/2",
            "tip": "indirim",
            "karsi_eklenir": False
        },
        {
            "kod": "146/1",
            "label": "Kullanma hırsızlığı (146/1)",
            "text": "malın geçici süre kullanılıp zilyedine iade edilmek üzere işlenmesi",
            "varsayilan_oran": "1/2",
            "tip": "indirim",
            "karsi_eklenir": False
        },
        {
            "kod": "142/2-b-son",
            "label": "142/2-b'de savunmasız kişiye karşı işlenmesi",
            "text": "142/2-b bendindeki şekilde, beden veya ruh bakımından kendisini savunamayacak durumda olan kişiye karşı",
            "varsayilan_oran": "1/3",
            "tip": "artırım",
            "karsi_eklenir": False
        },
        {
            "kod": "142/3-orgut",
            "label": "142/3'ün örgüt faaliyeti çerçevesinde işlenmesi",
            "text": "bir örgütün faaliyeti çerçevesinde",
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "karsi_eklenir": False
        },
        {
            "kod": "142/5",
            "label": "Kamu hizmetinin aksaması sonucu (142/5)",
            "text": "haberleşme, enerji veya demiryolu/havayolu ulaşımı kamu hizmetinin aksamasına neden olacak şekilde",
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "degisiklik_notu": "Ek fıkra: 18/6/2014 t. 6545 s. K. m.62",
            "oran_aciklamasi": "Artırım aralığı: 1/2 - 2 kat",
            "kompakt_not_araligi": True,
            "karsi_eklenir": False
        }
    ],
    "takdiri_indirim": True,
    "etkin_pismanlik": True,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False
}

suc_tanimlari["Yağma"] = {
    "madde": "TCK 148-150",
    "form_index": 8,
    "fikralar": {
        "148/1": {
            "label": "Yağma (148/1)",
            "alt_sinir": {"yil": 6, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 10, "ay": 0, "gun": 0}
        },
        "148/2": {
            "label": "Senedin verilmesine/borç altına sokmaya zorlama (148/2)",
            "alt_sinir": {"yil": 6, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 10, "ay": 0, "gun": 0}
        },
        "149/1": {
            "label": "Nitelikli yağma (149/1)",
            "alt_sinir": {"yil": 10, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 15, "ay": 0, "gun": 0},
            "degisiklik_notu": "Değişiklik bendi: 18/6/2014 t. 6545 s. K. m.64"
        }
    },
    "ozel_durumlar": True,
    "nitelikli_haller_madde": "TCK 150/2",
    "nitelikli_haller": [
        {
            "kod": "150/2",
            "label": "Malın değerinin azlığı (150/2)",
            "text": "yağma suçunun konusunu oluşturan malın değerinin azlığı",
            "varsayilan_oran": "1/3",
            "tip": "indirim",
            "oran_aciklamasi": "İndirim aralığı: 1/3 - 1/2",
            "karsi_eklenir": False
        }
    ],
    "takdiri_indirim": True,
    "etkin_pismanlik": True,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False
}

suc_tanimlari["Mala Zarar Verme"] = {
    "madde": "TCK 151-152",
    "form_index": 9,
    "fikralar": {
        "151/1": {
            "label": "Mala zarar verme (151/1)",
            "alt_sinir": {"yil": 0, "ay": 4, "gun": 0},
            "ust_sinir": {"yil": 3, "ay": 0, "gun": 0}
        },
        "152/1": {
            "label": "Nitelikli mala zarar verme (152/1)",
            "alt_sinir": {"yil": 1, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 4, "ay": 0, "gun": 0},
            "degisiklik_notu": "Değişik fıkra: 18/6/2014 t. 6545 s. K. m.65"
        }
    },
    "ozel_durumlar": True,
    "nitelikli_haller_madde": "TCK 152/2-3",
    "nitelikli_haller": [
        {
            "kod": "152/2",
            "label": "Yakarak/patlayıcı/toprak kayması/radyasyon vb. (152/2)",
            "text": "yakıcı, patlayıcı, afet veya radyasyon/nükleer-biyolojik-kimyasal yöntemlerle",
            "varsayilan_oran": "1",
            "tip": "artırım",
            "secenek_dizilim": "dikey",
            "secenekler": [
                "yakarak, yakıcı veya patlayıcı madde kullanarak",
                "toprak kaymasına, çığ düşmesine, sel veya taşkına neden olmak suretiyle",
                "radyasyona maruz bırakarak, nükleer, biyolojik veya kimyasal silah kullanarak"
            ],
            "degisiklik_notu": "Değişik fıkra: 18/6/2014 t. 6545 s. K. m.65",
            "karsi_eklenir": False
        },
        {
            "kod": "152/3",
            "label": "Kamu hizmetinin aksaması (152/3)",
            "text": "haberleşme, enerji veya demiryolu/havayolu ulaşımı alanında kamu hizmetinin aksaması sonucu",
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "degisiklik_notu": "Ek fıkra: 18/6/2014 t. 6545 s. K. m.65",
            "karsi_eklenir": False
        }
    ],
    "takdiri_indirim": True,
    "etkin_pismanlik": True,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False
}

suc_tanimlari["Hakkı Olmayan Yere Tecavüz"] = {
    "madde": "TCK 154",
    "form_index": 10,
    "fikralar": {
        "154/1": {
            "label": "Hakkı olmayan yere tecavüz (154/1)",
            "alt_sinir": {"yil": 0, "ay": 6, "gun": 0},
            "ust_sinir": {"yil": 3, "ay": 0, "gun": 0},
            "alt_sinir_adli_para_gun": 5,
            "ust_sinir_adli_para_gun": 1000,
            "degisiklik_notu": "Değişik fıkra: 25/2/2009-5841 s. Kanun 1 md."
        },
        "154/2": {
            "label": "Mera/harman/yol/sulak taşınmazlarda zapt/tasarruf/sürme-ekme (154/2)",
            "alt_sinir": {"yil": 0, "ay": 6, "gun": 0},
            "ust_sinir": {"yil": 3, "ay": 0, "gun": 0},
            "alt_sinir_adli_para_gun": 5,
            "ust_sinir_adli_para_gun": 1000,
        },
        "154/3": {
            "label": "Kamuya/özel kişilere ait suların mecrasını değiştirme (154/3)",
            "alt_sinir": {"yil": 0, "ay": 6, "gun": 0},
            "ust_sinir": {"yil": 3, "ay": 0, "gun": 0},
            "alt_sinir_adli_para_gun": 5,
            "ust_sinir_adli_para_gun": 1000,
        },
    },
    "nitelikli_haller": [],
    "takdiri_indirim": True,
    "etkin_pismanlik": False,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False,
    "uyari_metni": ""
}

suc_tanimlari["Güveni Kötüye Kullanma"] = {
    "madde": "TCK 155",
    "form_index": 11,
    "fikralar": {
        "155/1": {
            "label": "Güveni kötüye kullanma (155/1)",
            "alt_sinir": {"yil": 0, "ay": 6, "gun": 0},
            "ust_sinir": {"yil": 2, "ay": 0, "gun": 0},
            "alt_sinir_adli_para_gun": 5,
            "ust_sinir_adli_para_gun": 730,
            "degisiklik_notu": "Değişik fıkra: 29/6/2005-5377 s. Kanun 18 md."
        },
        "155/2": {
            "label": "Meslek/ticaret/hizmet ilişkisi veya idare yetkisi gereği tevdi edilen eşya (155/2)",
            "alt_sinir": {"yil": 1, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 7, "ay": 0, "gun": 0},
            "alt_sinir_adli_para_gun": 5,
            "ust_sinir_adli_para_gun": 3000,
        },
    },
    "nitelikli_haller_madde": "TCK 155/3",
    "nitelikli_haller": [
        {
            "kod": "155/3",
            "label": "Konunun motorlu kara/deniz/hava taşıtı olması (155/3)",
            "text": "suçun konusunun motorlu kara, deniz veya hava taşıtı olması",
            "varsayilan_oran": "1",
            "tip": "artırım",
            "degisiklik_notu": "Ek fıkra: 24/12/2025-7571 s. Kanun 18 md.",
            "karsi_eklenir": False
        }
    ],
    "takdiri_indirim": True,
    "etkin_pismanlik": True,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False,
    "uyari_metni": ""
}

suc_tanimlari["Bedelsiz Senedi Kullanma"] = {
    "madde": "TCK 156",
    "form_index": 12,
    "fikralar": {
        "156/1": {
            "label": "Bedelsiz senedi kullanma (156/1)",
            "alt_sinir": {"yil": 0, "ay": 6, "gun": 0},
            "ust_sinir": {"yil": 2, "ay": 0, "gun": 0},
            "alt_sinir_adli_para_gun": 5,
            "ust_sinir_adli_para_gun": 730,
        }
    },
    "nitelikli_haller": [],
    "takdiri_indirim": True,
    "etkin_pismanlik": True,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False
}

suc_tanimlari["Resmi Belgede Sahtecilik"] = {
    "madde": "TCK 204",
    "form_index": 28,
    "fikralar": {
        "204/1": {
            "label": "Resmi belgede sahtecilik (204/1)",
            "alt_sinir": {"yil": 2, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 5, "ay": 0, "gun": 0},
        },
        "204/2": {
            "label": "Kamu görevlisinin resmi belgede sahteciliği (204/2)",
            "alt_sinir": {"yil": 3, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 8, "ay": 0, "gun": 0},
        },
    },
    "nitelikli_haller_madde": "TCK 204/3, 211",
    "ozel_durumlar": True,
    "nitelikli_haller": [
        {
            "kod": "204/3",
            "label": "Sahteliği sabit oluncaya kadar geçerli belge niteliği (204/3)",
            "text": "resmi belgenin, kanun hükmü gereği sahteliği sabit oluncaya kadar geçerli olan belge niteliğinde olması",
            "target_articles": ["204/1", "204/2"],
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "karsi_eklenir": False,
        },
        {
            "kod": "211",
            "label": "Daha az cezayı gerektiren hal (211)",
            "text": "bir hukuki ilişkiye dayanan alacağın ispatı veya gerçek bir durumun belgelenmesi amacıyla",
            "secenekler": [
                "bir hukuki ilişkiye dayanan alacağın ispatı",
                "gerçek bir durumun belgelenmesi"
            ],
            "secenek_dizilim": "dikey",
            "target_articles": ["204/1", "204/2"],
            "varsayilan_oran": "1/2",
            "tip": "indirim",
            "karsi_eklenir": False,
        },
    ],
    "takdiri_indirim": True,
    "etkin_pismanlik": False,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False,
}

suc_tanimlari["Resmi Belgeyi Bozmak, Yok Etmek veya Gizlemek"] = {
    "madde": "TCK 205",
    "form_index": 29,
    "fikralar": {
        "205/1": {
            "label": "Resmi belgeyi bozmak, yok etmek veya gizlemek (205/1)",
            "alt_sinir": {"yil": 2, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 5, "ay": 0, "gun": 0},
        },
    },
    "nitelikli_haller_madde": "TCK 205/1-2.cümle",
    "nitelikli_haller": [
        {
            "kod": "205/1-2.cümle",
            "label": "Suçun kamu görevlisi tarafından işlenmesi (205/1-2.cümle)",
            "text": "suçun kamu görevlisi tarafından işlenmesi",
            "target_articles": ["205/1"],
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "karsi_eklenir": False,
        },
    ],
    "takdiri_indirim": True,
    "etkin_pismanlik": False,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False,
}

suc_tanimlari["Resmi Belgenin Düzenlenmesinde Yalan Beyan"] = {
    "madde": "TCK 206",
    "form_index": 30,
    "fikralar": {
        "206/1": {
            "label": "Resmi belgenin düzenlenmesinde yalan beyan (206/1)",
            "alt_sinir": {"yil": 0, "ay": 3, "gun": 0},
            "ust_sinir": {"yil": 2, "ay": 0, "gun": 0},
        },
    },
    "nitelikli_haller": [],
    "takdiri_indirim": True,
    "etkin_pismanlik": False,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False,
}

suc_tanimlari["Özel Belgede Sahtecilik"] = {
    "madde": "TCK 207",
    "form_index": 31,
    "fikralar": {
        "207/1": {
            "label": "Özel belgede sahtecilik (207/1)",
            "alt_sinir": {"yil": 1, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 3, "ay": 0, "gun": 0},
        },
        "207/2": {
            "label": "Sahte özel belgeyi bilerek kullanma (207/2)",
            "alt_sinir": {"yil": 1, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 3, "ay": 0, "gun": 0},
        },
    },
    "nitelikli_haller_madde": "TCK 211",
    "nitelikli_haller": [
        {
            "kod": "211",
            "label": "Daha az cezayı gerektiren hal (211)",
            "text": "bir hukuki ilişkiye dayanan alacağın ispatı veya gerçek bir durumun belgelenmesi amacıyla",
            "target_articles": ["207/1", "207/2"],
            "varsayilan_oran": "1/2",
            "tip": "indirim",
            "karsi_eklenir": False,
        },
    ],
    "takdiri_indirim": True,
    "etkin_pismanlik": False,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False,
}

suc_tanimlari["Özel Belgeyi Bozmak, Yok Etmek veya Gizlemek"] = {
    "madde": "TCK 208",
    "form_index": 32,
    "fikralar": {
        "208/1": {
            "label": "Özel belgeyi bozmak, yok etmek veya gizlemek (208/1)",
            "alt_sinir": {"yil": 1, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 3, "ay": 0, "gun": 0},
        },
    },
    "nitelikli_haller": [],
    "takdiri_indirim": True,
    "etkin_pismanlik": False,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False,
}

suc_tanimlari["Açığa İmzanın Kötüye Kullanılması"] = {
    "madde": "TCK 209",
    "form_index": 33,
    "fikralar": {
        "209/1": {
            "label": "Açığa imzanın kötüye kullanılması (209/1)",
            "alt_sinir": {"yil": 0, "ay": 3, "gun": 0},
            "ust_sinir": {"yil": 1, "ay": 0, "gun": 0},
        },
        "209/2": {
            "label": "Hukuka aykırı ele geçirilen açık imzalı kağıdı doldurma (209/2)",
            "alt_sinir": {"yil": 1, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 3, "ay": 0, "gun": 0},
            "kanun_maddesi": "209/2 maddesi delaletiyle TCK'nın 207/1",
        },
    },
    "nitelikli_haller_madde": "TCK 211",
    "nitelikli_haller": [
        {
            "kod": "211",
            "label": "Daha az cezayı gerektiren hal (211)",
            "text": "bir hukuki ilişkiye dayanan alacağın ispatı veya gerçek bir durumun belgelenmesi amacıyla",
            "target_articles": ["209/2"],
            "varsayilan_oran": "1/2",
            "tip": "indirim",
            "karsi_eklenir": False,
        },
    ],
    "takdiri_indirim": True,
    "etkin_pismanlik": False,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False,
}

suc_tanimlari["Dolandırıcılık"] = {
    "madde": "TCK 157-159",
    "form_index": 13,
    "fikralar": {
        "157/1": {
            "label": "Dolandırıcılık (157/1)",
            "alt_sinir": {"yil": 1, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 5, "ay": 0, "gun": 0},
            "alt_sinir_adli_para_gun": 5,
            "ust_sinir_adli_para_gun": 5000,
        },
        "158/1": {
            "label": "Nitelikli dolandırıcılık (158/1)",
            "alt_sinir": {"yil": 3, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 10, "ay": 0, "gun": 0},
            "alt_sinir_adli_para_gun": 5,
            "ust_sinir_adli_para_gun": 5000,
        },
        "158/2": {
            "label": "Kamu görevlileriyle ilişki/hatırdan bahisle menfaat temini (158/2)",
            "alt_sinir": {"yil": 3, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 10, "ay": 0, "gun": 0},
            "alt_sinir_adli_para_gun": 5,
            "ust_sinir_adli_para_gun": 5000,
        },
        "159/1": {
            "label": "Hukuki ilişkiye dayanan alacağı tahsil amacıyla dolandırıcılık (159/1)",
            "alt_sinir": {"yil": 0, "ay": 6, "gun": 0},
            "ust_sinir": {"yil": 1, "ay": 0, "gun": 0},
        },
    },
    "ozel_durumlar": True,
    "nitelikli_haller_madde": "TCK 158/3-4",
    "nitelikli_haller": [
        {
            "kod": "158/3-birlikte",
            "label": "Üç veya daha fazla kişi tarafından birlikte işlenmesi (158/3)",
            "text": "suçun üç veya daha fazla kişi tarafından birlikte işlenmesi",
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "karsi_eklenir": False
        },
        {
            "kod": "158/3-orgut",
            "label": "Örgüt faaliyeti çerçevesinde işlenmesi (158/3)",
            "text": "suç işlemek için teşkil edilmiş bir örgütün faaliyeti çerçevesinde işlenmesi",
            "varsayilan_oran": "1",
            "tip": "artırım",
            "karsi_eklenir": False
        },
        {
            "kod": "158/4",
            "label": "İştirakin ödeme aracı veya hesap bilgilerini vermekle sınırlı olması (158/4)",
            "text": "suça iştirakin ödeme aracı veya hesap kullanımını sağlayan zorunlu bilgi ya da araçları başkasına vermek fiiliyle sınırlı olması",
            "secenekler": [
                "TCK m.158/4 kapsamında",
                "Sanık lehine şüphe var",
                "158/4 uygulama şartı yok",
            ],
            "secenek_tipi": "radio",
            "secenek_dizilim": "dikey",
            "varsayilan_secenek_index": 0,
            "varsayilan_oran": "1/2",
            "tip": "indirim",
            "target_articles": ["157/1", "158/1", "158/2"],
            "karsi_eklenir": False
        }
    ],
    "takdiri_indirim": True,
    "etkin_pismanlik": True,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False,
    "uyari_metni": ""
}

suc_tanimlari["Karşılıksız Yararlanma"] = {
    "madde": "TCK 163",
    "form_index": 14,
    "fikralar": {
        "163/1": {
            "label": "Otomat hizmetinden ödeme yapmadan yararlanma (163/1)",
            "alt_sinir": {"yil": 0, "ay": 2, "gun": 0},
            "ust_sinir": {"yil": 0, "ay": 6, "gun": 0}
        },
        "163/2": {
            "label": "Telefon/frekans/yayınlardan rıza olmadan yararlanma (163/2)",
            "alt_sinir": {"yil": 0, "ay": 6, "gun": 0},
            "ust_sinir": {"yil": 2, "ay": 0, "gun": 0}
        },
        "163/3": {
            "label": "Elektrik/su/doğal gazı ölçümü engelleyerek tüketme (163/3)",
            "alt_sinir": {"yil": 1, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 3, "ay": 0, "gun": 0},
            "degisiklik_notu": "Ek fıkra: 02/07/2012-6352 s. Kanun 83 md."
        }
    },
    "nitelikli_haller": [],
    "takdiri_indirim": True,
    "etkin_pismanlik": True,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False,
    "uyari_metni": ""
}

suc_tanimlari["Banka veya Kredi Kartlarının Kötüye Kullanılması"] = {
    "madde": "TCK 245",
    "form_index": 34,
    "fikralar": {
        "245/1": {
            "label": "Başkasına ait banka veya kredi kartını kullanarak yarar sağlama (245/1)",
            "alt_sinir": {"yil": 3, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 6, "ay": 0, "gun": 0},
            "alt_sinir_adli_para_gun": 5,
            "ust_sinir_adli_para_gun": 5000,
        },
        "245/2": {
            "label": "Sahte banka veya kredi kartı üretme/satma/devretme/satın alma/kabul etme (245/2)",
            "alt_sinir": {"yil": 3, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 7, "ay": 0, "gun": 0},
            "alt_sinir_adli_para_gun": 5,
            "ust_sinir_adli_para_gun": 10000,
        },
        "245/3": {
            "label": "Sahte banka veya kredi kartını kullanarak yarar sağlama (245/3)",
            "alt_sinir": {"yil": 4, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 8, "ay": 0, "gun": 0},
            "alt_sinir_adli_para_gun": 5,
            "ust_sinir_adli_para_gun": 5000,
        },
    },
    "nitelikli_haller": [],
    "takdiri_indirim": True,
    "etkin_pismanlik": True,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False,
}

suc_tanimlari["Görevi Yaptırmamak İçin Direnme"] = {
    "madde": "TCK 265",
    "form_index": 35,
    "fikralar": {
        "265/1": {
            "label": "Görevi yaptırmamak için direnme (265/1)",
            "alt_sinir": {"yil": 0, "ay": 6, "gun": 0},
            "ust_sinir": {"yil": 3, "ay": 0, "gun": 0},
        },
        "265/2": {
            "label": "Yargı görevi yapan kişiye karşı görevi yaptırmamak için direnme (265/2)",
            "alt_sinir": {"yil": 2, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 4, "ay": 0, "gun": 0},
        },
    },
    "nitelikli_haller_madde": "TCK 265/3-4",
    "nitelikli_haller": [
        {
            "kod": "265/3-1",
            "label": "Kendisini tanınmayacak hale koyması suretiyle işlenmesi (265/3)",
            "text": "suçun kişinin kendisini tanınmayacak bir hale koyması suretiyle işlenmesi",
            "varsayilan_oran": "1/3",
            "tip": "artırım",
            "karsi_eklenir": False,
        },
        {
            "kod": "265/3-2",
            "label": "Birden fazla kişi tarafından birlikte işlenmesi (265/3)",
            "text": "suçun birden fazla kişi tarafından birlikte işlenmesi",
            "varsayilan_oran": "1/3",
            "tip": "artırım",
            "karsi_eklenir": False,
        },
        {
            "kod": "265/4-1",
            "label": "Silahla işlenmesi (265/4)",
            "text": "suçun silahla işlenmesi",
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "karsi_eklenir": False,
        },
        {
            "kod": "265/4-2",
            "label": "Suç örgütlerinin korkutucu gücünden yararlanılarak işlenmesi (265/4)",
            "text": "suçun var olan veya var sayılan suç örgütlerinin oluşturdukları korkutucu güçten yararlanılarak işlenmesi",
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "karsi_eklenir": False,
        },
    ],
    "takdiri_indirim": True,
    "etkin_pismanlik": False,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False,
}

suc_tanimlari["Görevi Kötüye Kullanma"] = {
    "madde": "TCK 257",
    "form_index": 36,
    "fikralar": {
        "257/1": {
            "label": "Görevi kötüye kullanma (257/1)",
            "alt_sinir": {"yil": 0, "ay": 6, "gun": 0},
            "ust_sinir": {"yil": 2, "ay": 0, "gun": 0},
        },
        "257/2": {
            "label": "Görevi kötüye kullanma (257/2)",
            "alt_sinir": {"yil": 0, "ay": 3, "gun": 0},
            "ust_sinir": {"yil": 1, "ay": 0, "gun": 0},
        },
    },
    "nitelikli_haller": [],
    "takdiri_indirim": True,
    "etkin_pismanlik": False,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False,
}

suc_tanimlari["Suç Eşyasının Satın Alınması veya Kabul Edilmesi"] = {
    "madde": "TCK 165",
    "form_index": 15,
    "fikralar": {
        "165/1": {
            "label": "Suç eşyasının satın alınması veya kabul edilmesi (165/1)",
            "alt_sinir": {"yil": 0, "ay": 6, "gun": 0},
            "ust_sinir": {"yil": 3, "ay": 0, "gun": 0},
            "alt_sinir_adli_para_gun": 5,
            "ust_sinir_adli_para_gun": 10000
        }
    },
    "nitelikli_haller": [],
    "takdiri_indirim": True,
    "etkin_pismanlik": False,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False,
    "uyari_metni": "Değişiklik maddesi: 26/06/2009-5918 s. Kanun 3 md."
}

suc_tanimlari["Genel Güvenliğin Kasten Tehlikeye Sokulması"] = {
    "madde": "TCK 170",
    "form_index": 16,
    "fikralar": {
        "170/1": {
            "label": "Tehlikeli biçimde / korku-kaygı-panik yaratabilecek tarzda işleme (170/1)",
            "alt_sinir": {"yil": 1, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 5, "ay": 0, "gun": 0},
            "degisiklik_notu": "Değişik fıkra: 24/12/2025 t. 7571 s. K. m.19"
        },
        "170/1-2.cümle": {
            "label": "Ses ve gaz fişeği atabilen silahla ateş etme (170/1-2.cümle)",
            "alt_sinir": {"yil": 0, "ay": 6, "gun": 0},
            "ust_sinir": {"yil": 3, "ay": 0, "gun": 0},
            "degisiklik_notu": "Değişik fıkra: 24/12/2025 t. 7571 s. K. m.19"
        },
        "170/3": {
            "label": "Yangın/çökme/kayma/çığ/sel-taşkın tehlikesine neden olma (170/3)",
            "alt_sinir": {"yil": 0, "ay": 3, "gun": 0},
            "ust_sinir": {"yil": 1, "ay": 0, "gun": 0}
        }
    },
    "ozel_durumlar": True,
    "nitelikli_haller_madde": "TCK 170/2",
    "nitelikli_haller": [
        {
            "kod": "170/2",
            "label": "Suçun kişilerin toplu olarak bulundukları yerde işlenmesi (170/2)",
            "text": "suçun kişilerin toplu olarak bulundukları yerlerde işlenmesi",
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "degisiklik_notu": "Ek fıkra: 24/12/2025 t. 7571 s. K. m.19",
            "target_articles": ["170/1", "170/1-2.cümle"],
            "karsi_eklenir": False
        }
    ],
    "takdiri_indirim": True,
    "etkin_pismanlik": False,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False,
    "uyari_metni": ""
}

suc_tanimlari["Trafik Güvenliğini Tehlikeye Sokma"] = {
    "madde": "TCK 179",
    "form_index": 17,
    "ozel_durumlar": True,
    "fikralar": {
        "179/1": {
            "label": "İşaret/sistem müdahalesiyle ulaşım güvenliğini tehlikeye sokma (179/1)",
            "alt_sinir": {"yil": 1, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 6, "ay": 0, "gun": 0}
        },
        "179/2": {
            "label": "Ulaşım araçlarını tehlikeli şekilde sevk ve idare (179/2)",
            "alt_sinir": {"yil": 0, "ay": 3, "gun": 0},
            "alt_sinir_yeni": {"yil": 0, "ay": 4, "gun": 0},
            "ust_sinir": {"yil": 2, "ay": 0, "gun": 0},
            "degisiklik_notu": "Değişik fıkra: 4/06/2025-7550 s. Kanun 12 md."
        },
        "179/3": {
            "label": "Alkol/Uyuşturucu etkisinde araç kullanma (179/3)",
            "alt_sinir": {"yil": 0, "ay": 3, "gun": 0},
            "alt_sinir_yeni": {"yil": 0, "ay": 6, "gun": 0},
            "ust_sinir": {"yil": 2, "ay": 0, "gun": 0},
            "degisiklik_notu": "Değişik fıkra: 4/06/2025-7550 s. Kanun 12 md."
        }
    },
    "nitelikli_haller": [],
    "takdiri_indirim": True,
    "etkin_pismanlik": False,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False,
    "uyari_metni": ""
}

suc_tanimlari["İmar Kirliliğine Neden Olma"] = {
    "madde": "TCK 184",
    "form_index": 18,
    "fikralar": {
        "184/1": {
            "label": "Ruhsatsız veya ruhsata aykırı bina yapma/yaptırma (184/1)",
            "alt_sinir": {"yil": 1, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 5, "ay": 0, "gun": 0}
        },
        "184/2": {
            "label": "Ruhsatsız şantiyeye elektrik/su/telefon bağlantısına müsaade (184/2)",
            "alt_sinir": {"yil": 1, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 5, "ay": 0, "gun": 0}
        },
        "184/3": {
            "label": "Yapı kullanma izni olmayan binada sınai faaliyete müsaade (184/3)",
            "alt_sinir": {"yil": 2, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 5, "ay": 0, "gun": 0}
        }
    },
    "nitelikli_haller": [],
    "takdiri_indirim": True,
    "etkin_pismanlik": False,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False,
    "uyari_metni": ""
}

suc_tanimlari["Uyuşturucu veya Uyarıcı Madde Ticareti Yapma"] = {
    "madde": "TCK 188",
    "form_index": 19,
    "fikralar": {
        "188/1": {
            "label": "İmal/ithal/ihrac (188/1)",
            "alt_sinir": {"yil": 20, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 30, "ay": 0, "gun": 0},
            "alt_sinir_adli_para_gun": 2000
        },
        "188/3": {
            "label": "Satma/satışa arz etme/verme/sevk/nakil/depolama/satın alma/kabul/bulundurma (188/3)",
            "alt_sinir": {"yil": 10, "ay": 0, "gun": 0},
            "cocuga_alt_sinir": {"yil": 15, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 20, "ay": 0, "gun": 0},
            "alt_sinir_adli_para_gun": 1000
        },
        "188/7": {
            "label": "Uyuşturucu üretiminde kullanılan izne bağlı madde (188/7)",
            "alt_sinir": {"yil": 8, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 20, "ay": 0, "gun": 0},
            "alt_sinir_adli_para_gun": 1000
        }
    },
    "ozel_durumlar": True,
    "nitelikli_haller_madde": "TCK 188/4-5-6-8, 297/1-2.cümle, 44",
    "nitelikli_haller": [
        {
            "kod": "188/4-a",
            "label": "Madde türü: eroin/kokain/morfin vb. (188/4-a)",
            "text": "uyuşturucu veya uyarıcı maddenin eroin, kokain, morfin, bazmorfin, sentetik kannabinoid, sentetik katinon, sentetik opioid veya amfetamin olması",
            "secenekler": [
                "eroin",
                "kokain",
                "morfin",
                "bazmorfin",
                "sentetik kannabinoid",
                "sentetik katinon",
                "sentetik opioid",
                "amfetamin"
            ],
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "degisiklik_notu": "Değişik fıkra: 28/03/2023-7445 s. Kanun 17 md.",
            "karsi_eklenir": False
        },
        {
            "kod": "188/4-b",
            "label": "Okul/yurt/hastane/kışla/ibadethane çevresi 200 m (188/4-b)",
            "text": "fiilin okul, yurt, hastane, kışla veya ibadethane gibi toplu bulunulan bina ve tesisler ile bunların sınırlarına iki yüz metreden yakın mesafe içindeki umumi veya umuma açık yerlerde işlenmesi",
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "degisiklik_notu": "Değişik fıkra: 27/03/2015-6638 s. Kanun 11 md.",
            "karsi_eklenir": False
        },
        {
            "kod": "188/5-birlikte",
            "label": "Üç veya daha fazla kişi tarafından birlikte (188/5)",
            "text": "suçun üç veya daha fazla kişi tarafından birlikte işlenmesi",
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "degisiklik_notu": "Değişik fıkra: 18/6/2014-6545 s. Kanun 66 md.",
            "karsi_eklenir": False
        },
        {
            "kod": "188/5-orgut",
            "label": "Örgüt faaliyeti çerçevesinde işlenmesi (188/5)",
            "text": "suçun suç işlemek için teşkil edilmiş bir örgütün faaliyeti çerçevesinde işlenmesi",
            "varsayilan_oran": "1",
            "tip": "artırım",
            "degisiklik_notu": "Değişik fıkra: 18/6/2014-6545 s. Kanun 66 md.",
            "karsi_eklenir": False
        },
        {
            "kod": "188/6",
            "label": "Reçeteye/izne bağlı maddelerde indirim (188/6)",
            "text": "üretimi resmi makamların iznine veya satışı reçeteye bağlı ve uyuşturucu/uyarıcı etki doğuran maddeler hakkında",
            "varsayilan_oran": "1/2",
            "tip": "indirim",
            "karsi_eklenir": False
        },
        {
            "kod": "188/8",
            "label": "Failin sağlık mesleği mensubu vb. olması (188/8)",
            "text": "suçun tabip, diş tabibi, eczacı, kimyager, veteriner, sağlık memuru, laborant, ebe, hemşire, diş teknisyeni, hastabakıcı, sağlık hizmeti veren, kimyacılıkla veya ecza ticareti ile iştigal eden kişi tarafından işlenmesi",
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "karsi_eklenir": False
        },
        {
            "kod": "297/1-2.cümle_44",
            "label": "İnfaz kurumuna veya tutukevine yasak eşya sokmak (297/1-2.cümle, 44)",
            "text": "infaz kurumuna veya tutukevine yasak eşya sokma fiilinin ayrı bir suç oluşturması nedeniyle fikri içtima hükümlerinin uygulanması",
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "karsi_eklenir": False
        }
    ],
    "takdiri_indirim": True,
    "etkin_pismanlik": True,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False
}

suc_tanimlari["Kullanmak İçin Uyuşturucu veya Uyarıcı Madde Bulundurma/Kullanma"] = {
    "madde": "TCK 191",
    "form_index": 20,
    "fikralar": {
        "191/1": {
            "label": "Kullanmak için satın alma/kabul/bulundurma/kullanma (191/1)",
            "alt_sinir": {"yil": 2, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 5, "ay": 0, "gun": 0}
        }
    },
    "nitelikli_haller_madde": "TCK 191/10",
    "nitelikli_haller": [
        {
            "kod": "191/10",
            "label": "Okul/yurt/hastane/kışla/ibadethane çevresi 200 m (191/10)",
            "text": "fiilin okul, yurt, hastane, kışla veya ibadethane gibi toplu bulunulan bina ve tesisler ile bunların sınırlarına iki yüz metreden yakın mesafe içindeki umumi veya umuma açık yerlerde işlenmesi",
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "karsi_eklenir": False
        }
    ],
    "takdiri_indirim": True,
    "etkin_pismanlik": True,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False,
    "uyari_metni": "Değişiklik maddesi: 18/6/2014-6545 s. Kanun 68 md."
}

suc_tanimlari["Özel Hayata ve Hayatın Gizli Alanına Karşı Suçlar"] = {
    "madde": "TCK 132-137",
    "form_index": 21,
    "fikralar": {
        "132/1": {
            "label": "Haberleşmenin gizliliğini ihlal (132/1)",
            "alt_sinir": {"yil": 1, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 3, "ay": 0, "gun": 0},
            "degisiklik_notu": "Değişik fıkra: 02/07/2012-6352 s. Kanun 79 md."
        },
        "132/2": {
            "label": "Kişiler arasındaki haberleşmenin gizliliğini alenen ifşa etme (132/2)",
            "alt_sinir": {"yil": 2, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 5, "ay": 0, "gun": 0},
            "degisiklik_notu": "Değişik fıkra: 02/07/2012-6352 s. Kanun 79 md."
        },
        "132/3": {
            "label": "Kendisiyle yapılan haberleşmenin gizliliğini alenen ifşa etme (132/3)",
            "alt_sinir": {"yil": 1, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 3, "ay": 0, "gun": 0},
            "degisiklik_notu": "Değişik fıkra: 02/07/2012-6352 s. Kanun 79 md."
        },
        "133/1": {
            "label": "Kişiler arasındaki konuşmaların dinlenmesi ve kayda alınması (133/1)",
            "alt_sinir": {"yil": 2, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 5, "ay": 0, "gun": 0},
            "degisiklik_notu": "Değişik fıkra: 02/07/2012-6352 s. Kanun 80 md."
        },
        "133/2": {
            "label": "Katıldığı aleni olmayan söyleşiyi kayda alma (133/2)",
            "alt_sinir": {"yil": 0, "ay": 6, "gun": 0},
            "ust_sinir": {"yil": 2, "ay": 0, "gun": 0},
            "degisiklik_notu": "Değişik fıkra: 02/07/2012-6352 s. Kanun 80 md."
        },
        "133/3": {
            "label": "Kişiler arasındaki aleni olmayan konuşmaların kaydedilmesi suretiyle elde edilen verileri hukuka aykırı olarak ifşa etme (133/3)",
            "ui_label": "Konuşma kayıt verilerinin ifşası (133/3)",
            "alt_sinir": {"yil": 2, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 5, "ay": 0, "gun": 0},
            "alt_sinir_adli_para_gun": 5,
            "ust_sinir_adli_para_gun": 4000,
            "degisiklik_notu": "Değişik fıkra: 02/07/2012-6352 s. Kanun 80 md."
        },
        "134/1": {
            "label": "Özel hayatın gizliliğini ihlal (134/1)",
            "alt_sinir": {"yil": 1, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 3, "ay": 0, "gun": 0},
            "degisiklik_notu": "Değişik fıkra: 02/07/2012-6352 s. Kanun 81 md."
        },
        "134/2": {
            "label": "Özel hayata ilişkin görüntü veya sesleri ifşa etme (134/2)",
            "alt_sinir": {"yil": 2, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 5, "ay": 0, "gun": 0},
            "degisiklik_notu": "Değişik fıkra: 02/07/2012-6352 s. Kanun 81 md."
        },
        "135/1": {
            "label": "Kişisel verilerin hukuka aykırı kaydedilmesi (135/1)",
            "alt_sinir": {"yil": 1, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 3, "ay": 0, "gun": 0},
            "degisiklik_notu": "Değişik fıkra: 21/02/2014-6526 s. Kanun 3 md."
        },
        "136/1": {
            "label": "Kişisel verileri hukuka aykırı olarak verme veya ele geçirme (136/1)",
            "alt_sinir": {"yil": 2, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 4, "ay": 0, "gun": 0},
            "degisiklik_notu": "Değişik fıkra: 21/02/2014-6526 s. Kanun 4 md."
        }
    },
    "nitelikli_haller_madde": "TCK 132/1-2.cümle, 134/1-2.cümle, 135/2, 136/2, 137/1",
    "nitelikli_haller": [
        {
            "kod": "132/1-2.cümle",
            "label": "Haberleşme içeriklerinin kaydı suretiyle (132/1-2.cümle)",
            "text": "haberleşme içeriklerinin kaydı suretiyle",
            "articles": ["132/1"],
            "varsayilan_oran": "1",
            "tip": "artırım",
            "karsi_eklenir": False
        },
        {
            "kod": "134/1-2.cümle",
            "label": "Görüntü veya seslerin kayda alınması suretiyle (134/1-2.cümle)",
            "text": "görüntü veya seslerin kayda alınması suretiyle",
            "articles": ["134/1"],
            "varsayilan_oran": "1",
            "tip": "artırım",
            "karsi_eklenir": False
        },
        {
            "kod": "135/2",
            "label": "Özel nitelikli kişisel veri olması (135/2)",
            "text": "siyasi, felsefi veya dini görüşe, ırki kökene, ahlaki eğilime, cinsel yaşama, sağlık durumuna veya sendikal bağlantıya",
            "articles": ["135/1"],
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "degisiklik_notu": "Değişik fıkra: 24/03/2016-6698 s. Kanun 30 md.",
            "karsi_eklenir": False
        },
        {
            "kod": "136/2",
            "label": "CMK 236/5-6 kapsamındaki beyan ve görüntüler (136/2)",
            "text": "CMK'nın 236/5-6 maddeleri uyarınca kayda alınan beyan ve görüntüler",
            "articles": ["136/1"],
            "varsayilan_oran": "1",
            "tip": "artırım",
            "degisiklik_notu": "Ek fıkra: 23/10/2019-7188 s. Kanun 17 md.",
            "karsi_eklenir": False
        },
        {
            "kod": "137/1-a",
            "label": "Kamu görevlisi tarafından ve görevin verdiği yetki kötüye kullanılarak (137/1-a)",
            "text": "kamu görevlisi tarafından ve görevinin verdiği yetki kötüye kullanılmak suretiyle",
            "articles": ["132/1", "132/2", "132/3", "133/1", "133/2", "133/3", "134/1", "134/2", "135/1", "136/1"],
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "karsi_eklenir": False
        },
        {
            "kod": "137/1-b",
            "label": "Belli bir meslek ve sanatın sağladığı kolaylıktan yararlanılarak (137/1-b)",
            "text": "belli bir meslek ve sanatın sağladığı kolaylıktan yararlanmak suretiyle",
            "articles": ["132/1", "132/2", "132/3", "133/1", "133/2", "133/3", "134/1", "134/2", "135/1", "136/1"],
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "karsi_eklenir": False
        }
    ],
    "takdiri_indirim": True,
    "etkin_pismanlik": False,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False
}

suc_tanimlari["Cinsel Saldırı"] = {
    "madde": "TCK 102",
    "form_index": 22,
    "fikralar": {
        "102/1": {
            "label": "Cinsel saldırı (102/1)",
            "alt_sinir": {"yil": 5, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 10, "ay": 0, "gun": 0},
        },
        "102/1-sarkintilik": {
            "label": "Sarkıntılık düzeyinde cinsel saldırı (102/1-2.cümle)",
            "kanun_maddesi": "102/1-2.cümle",
            "alt_sinir": {"yil": 2, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 5, "ay": 0, "gun": 0},
        },
        "102/2": {
            "label": "Nitelikli cinsel saldırı (102/2)",
            "alt_sinir": {"yil": 12, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 20, "ay": 0, "gun": 0}
        }
    },
    "nitelikli_haller_madde": "TCK 102/3",
    "nitelikli_haller": [
        {
            "kod": "102/3-a",
            "label": "Savunamayacak durumda bulunan kişiye karşı (102/3-a)",
            "text": "beden veya ruh bakımından kendisini savunamayacak durumda bulunan kişiye karşı",
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "karsi_eklenir": False
        },
        {
            "kod": "102/3-b",
            "label": "Kamu görevi/vesayet/hizmet nüfuzu kullanılarak (102/3-b)",
            "text": "kamu görevinin, vesayet veya hizmet ilişkisinin sağladığı nüfuz kötüye kullanılmak suretiyle",
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "karsi_eklenir": False
        },
        {
            "kod": "102/3-c",
            "label": "Hısımlık/üvey ilişki/evlatlık bağı (102/3-c)",
            "text": "üçüncü derece dahil kan veya kayın hısımlığı ilişkisi içinde bulunan bir kişiye karşı ya da üvey baba, üvey ana, üvey kardeş, evlat edinen veya evlatlık tarafından",
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "karsi_eklenir": False
        },
        {
            "kod": "102/3-d",
            "label": "Silahla veya birden fazla kişi tarafından birlikte (102/3-d)",
            "text": "silahla veya birden fazla kişi tarafından birlikte",
            "secenek_dizilim": "dikey",
            "secenekler": [
                "silahla",
                "birden fazla kişi tarafından birlikte"
            ],
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "karsi_eklenir": False
        },
        {
            "kod": "102/3-e",
            "label": "Toplu yaşama ortamının kolaylığından faydalanma (102/3-e)",
            "text": "insanların toplu olarak bir arada yaşama zorunluluğunda bulunduğu ortamların sağladığı kolaylıktan faydalanmak suretiyle",
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "karsi_eklenir": False
        }
    ],
    "nitelikli_haller_tek_adim": True,
    "takdiri_indirim": True,
    "etkin_pismanlik": False,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False,
    "uyari_metni": "Değişiklik maddesi: 18/6/2014-6545 s. Kanun 58 md."
}

suc_tanimlari["Çocukların Cinsel İstismarı"] = {
    "madde": "TCK 103",
    "form_index": 23,
    "fikralar": {
        "103/1-a": {
            "label": "Çocuğun cinsel istismarı (103/1-a)",
            "alt_sinir": {"yil": 8, "ay": 0, "gun": 0},
            "alt_sinir_12yas": {"yil": 10, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 15, "ay": 0, "gun": 0},
        },
        "103/1-b": {
            "label": "Diğer çocuğa karşı cebir/tehdit/hile ile cinsel davranış (103/1-b)",
            "alt_sinir": {"yil": 8, "ay": 0, "gun": 0},
            "alt_sinir_12yas": {"yil": 10, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 15, "ay": 0, "gun": 0},
            "degisiklik_notu": "Değişik fıkra: 24/11/2016-6763 s. Kanun 13 md."
        },
        "103/1-sarkintilik-a": {
            "label": "Sarkıntılık düzeyinde kalma (103/1-a delaleti, 2.cümle)",
            "alt_sinir": {"yil": 3, "ay": 0, "gun": 0},
            "alt_sinir_12yas": {"yil": 5, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 8, "ay": 0, "gun": 0},
        },
        "103/1-sarkintilik-b": {
            "label": "Sarkıntılık düzeyinde kalma (103/1-b delaleti, 2.cümle)",
            "alt_sinir": {"yil": 3, "ay": 0, "gun": 0},
            "alt_sinir_12yas": {"yil": 5, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 8, "ay": 0, "gun": 0},
        },
        "103/2": {
            "label": "Organ/sair cisim sokulması (103/2)",
            "alt_sinir": {"yil": 16, "ay": 0, "gun": 0},
            "alt_sinir_12yas": {"yil": 18, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 20, "ay": 0, "gun": 0},
            "degisiklik_notu": "Yeniden düzenleme: 24/11/2016-6763 s. Kanun 13 md."
        }
    },
    "nitelikli_haller_madde": "TCK 103/3-4",
    "nitelikli_haller": [
        {
            "kod": "103/3-a",
            "label": "Birden fazla kişi tarafından birlikte (103/3-a)",
            "text": "birden fazla kişi tarafından birlikte",
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "karsi_eklenir": False
        },
        {
            "kod": "103/3-b",
            "label": "Toplu yaşama ortamının kolaylığından faydalanma (103/3-b)",
            "text": "insanların toplu olarak bir arada yaşama zorunluluğunda bulunduğu ortamların sağladığı kolaylıktan faydalanmak suretiyle",
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "karsi_eklenir": False
        },
        {
            "kod": "103/3-c",
            "label": "Hısımlık/üvey ilişki/evlat edinen tarafından (103/3-c)",
            "text": "üçüncü derece dahil kan veya kayın hısımlığı ilişkisi içinde bulunan bir kişiye karşı ya da üvey baba, üvey ana, üvey kardeş veya evlat edinen tarafından",
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "karsi_eklenir": False
        },
        {
            "kod": "103/3-d",
            "label": "Vasi/eğitici/bakıcı/sağlık hizmeti veren tarafından (103/3-d)",
            "text": "vasi, eğitici, öğretici, bakıcı, koruyucu aile veya sağlık hizmeti veren ya da koruma, bakım veya gözetim yükümlülüğü bulunan kişiler tarafından",
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "karsi_eklenir": False
        },
        {
            "kod": "103/3-e",
            "label": "Kamu görevi/hizmet ilişkisinin nüfuzu (103/3-e)",
            "text": "kamu görevinin veya hizmet ilişkisinin sağladığı nüfuz kötüye kullanılmak suretiyle",
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "karsi_eklenir": False
        },
        {
            "kod": "103/4",
            "label": "Cebir-tehdit/silah kullanılması (103/4)",
            "text": "cinsel istismarın birinci fıkranın (a) bendindeki çocuklara karşı cebir veya tehditle ya da (b) bendindeki çocuklara karşı silah kullanmak suretiyle gerçekleştirilmesi",
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "karsi_eklenir": False
        }
    ],
    "nitelikli_haller_tek_adim": True,
    "takdiri_indirim": True,
    "etkin_pismanlik": False,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False,
    "uyari_metni": "Değişiklik maddesi: 18/6/2014-6545 s. Kanun 59 md."
}

suc_tanimlari["Reşit Olmayanla Cinsel İlişki"] = {
    "madde": "TCK 104",
    "form_index": 24,
    "fikralar": {
        "104/1": {
            "label": "15 yaşını bitirmiş çocukla cinsel ilişki (104/1)",
            "alt_sinir": {"yil": 2, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 5, "ay": 0, "gun": 0}
        },
        "104/2": {
            "label": "Evlenme yasağı bulunan kişi tarafından işlenmesi (104/2)",
            "alt_sinir": {"yil": 10, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 15, "ay": 0, "gun": 0},
            "degisiklik_notu": "Değişik fıkra: 18/6/2014-6545 s. Kanun 60 md."
        },
        "104/3": {
            "label": "Koruyucu aile/evlat edinme öncesi bakım ilişkisi (104/3)",
            "alt_sinir": {"yil": 10, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 15, "ay": 0, "gun": 0},
            "degisiklik_notu": "Ek fıkra: 18/6/2014-6545 s. Kanun 60 md."
        }
    },
    "nitelikli_haller": [],
    "takdiri_indirim": True,
    "etkin_pismanlik": False,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False
}

suc_tanimlari["Cinsel Taciz"] = {
    "madde": "TCK 105",
    "form_index": 25,
    "fikralar": {
        "105/1": {
            "label": "Cinsel taciz (105/1)",
            "alt_sinir": {"yil": 0, "ay": 3, "gun": 0},
            "ust_sinir": {"yil": 2, "ay": 0, "gun": 0},
            "alt_sinir_adli_para_gun": 0,
            "degisiklik_notu": "Değişik fıkra: 18/6/2014-6545 s. Kanun 61 md."
        },
        "105/1-cocuga_karsi": {
            "label": "Çocuğa karşı cinsel taciz (105/1-2.cümle)",
            "kanun_maddesi": "105/1-2.cümle",
            "alt_sinir": {"yil": 0, "ay": 6, "gun": 0},
            "ust_sinir": {"yil": 3, "ay": 0, "gun": 0},
            "degisiklik_notu": "Değişik fıkra: 18/6/2014-6545 s. Kanun 61 md."
        }
    },
    "nitelikli_haller_madde": "TCK 105/2",
    "nitelikli_haller": [
        {
            "kod": "105/2-a",
            "label": "Kamu görevi/hizmet/aile ilişkisi kolaylığı (105/2-a)",
            "text": "kamu görevinin veya hizmet ilişkisinin ya da aile içi ilişkinin sağladığı kolaylıktan faydalanmak suretiyle",
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "karsi_eklenir": False
        },
        {
            "kod": "105/2-b",
            "label": "Vasi/eğitici/bakıcı/sağlık hizmeti veren tarafından (105/2-b)",
            "text": "vasi, eğitici, öğretici, bakıcı, koruyucu aile veya sağlık hizmeti veren ya da koruma, bakım veya gözetim yükümlülüğü bulunan kişiler tarafından",
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "karsi_eklenir": False
        },
        {
            "kod": "105/2-c",
            "label": "Aynı işyerinde çalışmanın kolaylığından faydalanma (105/2-c)",
            "text": "aynı işyerinde çalışmanın sağladığı kolaylıktan faydalanmak suretiyle",
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "karsi_eklenir": False
        },
        {
            "kod": "105/2-d",
            "label": "Posta/elektronik haberleşme araçları kolaylığı (105/2-d)",
            "text": "posta veya elektronik haberleşme araçlarının sağladığı kolaylıktan faydalanmak suretiyle",
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "karsi_eklenir": False
        },
        {
            "kod": "105/2-e",
            "label": "Teşhir suretiyle (105/2-e)",
            "text": "teşhir suretiyle",
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "karsi_eklenir": False
        }
    ],
    "nitelikli_haller_tek_adim": True,
    "agirlasmis_nitelikli_hal_105_2_son": {
        "label": "Ağırlaşmış Nitelikli Hal (TCK 105/2-son)",
        "secenekler": [
            "Mağdur işi bıraktı",
            "Mağdur okuldan ayrıldı",
            "Mağdur ailesinden ayrıldı"
        ]
    },
    "takdiri_indirim": True,
    "etkin_pismanlik": False,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False,
    "uyari_metni": ""
}

suc_tanimlari["Taksirle Öldürme"] = {
    "madde": "TCK 85",
    "form_index": 26,
    "fikralar": {
        "85/1": {
            "label": "Taksirle bir insanın ölümüne neden olma (85/1)",
            "alt_sinir": {"yil": 2, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 6, "ay": 0, "gun": 0}
        },
        "85/2": {
            "label": "Birden fazla ölüm / ölüm + yaralanma (85/2)",
            "alt_sinir": {"yil": 2, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 15, "ay": 0, "gun": 0}
        }
    },
    "nitelikli_haller": [],
    "takdiri_indirim": True,
    "etkin_pismanlik": False,
    "zincirleme_suc": True,
    "tesebbus": False,
    "bilinclitaksir": True,
    "olasi_kast": False
}

suc_tanimlari["Taksirle Yaralama"] = {
    "madde": "TCK 89",
    "form_index": 27,
    "fikralar": {
        "89/1": {
            "label": "Taksirle yaralama (89/1)",
            "alt_sinir": {"yil": 0, "ay": 3, "gun": 0},
            "ust_sinir": {"yil": 1, "ay": 0, "gun": 0},
            "alt_sinir_yeni": {"yil": 0, "ay": 4, "gun": 0},
            "ust_sinir_yeni": {"yil": 2, "ay": 0, "gun": 0},
            "degisiklik_notu": "Değişik fıkra: 24/12/2025-7571 s. Kanun 17 md."
        },
        "89/4": {
            "label": "Birden fazla kişinin yaralanmasına neden olma (89/4)",
            "alt_sinir": {"yil": 0, "ay": 6, "gun": 0},
            "ust_sinir": {"yil": 3, "ay": 0, "gun": 0},
            "alt_sinir_yeni": {"yil": 0, "ay": 9, "gun": 0},
            "ust_sinir_yeni": {"yil": 5, "ay": 0, "gun": 0},
            "degisiklik_notu": "Değişik fıkra: 24/12/2025-7571 s. Kanun 17 md."
        }
    },
    "nitelikli_haller_madde": "TCK 89/2-3",
    "nitelikli_haller": [
        {
            "kod": "89/2",
            "label": "Netice 89/2 kapsamına giriyor (TCK 89/2)",
            "text": "89/2 kapsamında sayılan sonuçların meydana gelmesi",
            "secenek_dizilim": "dikey",
            "secenekler": [
                "duyularından veya organlarından birinin işlevinin sürekli zayıflamasına",
                "vücudunda kemik kırılmasına",
                "konuşmasında sürekli zorluğa",
                "yüzünde sabit ize",
                "yaşamını tehlikeye sokan bir duruma",
                "gebe bir kadının çocuğunun vaktinden önce doğmasına"
            ],
            "secenek_kodlari": ["89/2-a", "89/2-b", "89/2-c", "89/2-d", "89/2-e", "89/2-f"],
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "target_articles": ["89/1"],
            "karsi_eklenir": False
        },
        {
            "kod": "89/3",
            "label": "Netice 89/3 kapsamına giriyor (TCK 89/3)",
            "text": "89/3 kapsamında sayılan sonuçların meydana gelmesi",
            "secenek_dizilim": "dikey",
            "secenekler": [
                "iyileşmesi olanağı bulunmayan bir hastalığa veya bitkisel hayata girmesine",
                "duyularından veya organlarından birinin işlevinin yitirilmesine",
                "konuşma ya da çocuk yapma yeteneklerinin kaybolmasına",
                "yüzünün sürekli değişikliğine",
                "gebe bir kadının çocuğunun düşmesine"
            ],
            "secenek_kodlari": ["89/3-a", "89/3-b", "89/3-c", "89/3-d", "89/3-e"],
            "varsayilan_oran": "1",
            "tip": "artırım",
            "target_articles": ["89/1"],
            "karsi_eklenir": False
        }
    ],
    "nitelikli_haller_tek_adim": True,
    "takdiri_indirim": True,
    "etkin_pismanlik": False,
    "zincirleme_suc": True,
    "tesebbus": False,
    "bilinclitaksir": True,
    "olasi_kast": False,
    "uyari_metni": ""
}

suc_tanimlari["Göçmen Kaçakçılığı"] = {
    "madde": "TCK 79",
    "form_index": 28,
    "fikralar": {
        "79/1-a": {
            "label": "Yabancıyı ülkeye sokma veya ülkede kalmasına imkan sağlama (79/1-a)",
            "alt_sinir": {"yil": 5, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 8, "ay": 0, "gun": 0},
            "alt_sinir_adli_para_gun": 1000,
            "ust_sinir_adli_para_gun": 10000
        },
        "79/1-b": {
            "label": "Türk vatandaşı veya yabancının yurt dışına çıkmasına imkan sağlama (79/1-b)",
            "alt_sinir": {"yil": 5, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 8, "ay": 0, "gun": 0},
            "alt_sinir_adli_para_gun": 1000,
            "ust_sinir_adli_para_gun": 10000
        }
    },
    "nitelikli_haller_madde": "TCK 79/2-3",
    "nitelikli_haller": [
        {
            "kod": "79/2-a",
            "label": "Mağdurların hayatı bakımından tehlike oluşturması (79/2-a)",
            "text": "mağdurların hayatı bakımından bir tehlike oluşturduğu",
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "karsi_eklenir": False,
            "oran_aciklamasi": "Artırım aralığı: 1/2 - 2/3"
        },
        {
            "kod": "79/2-b",
            "label": "Onur kırıcı muameleye maruz bırakılarak işlenmesi (79/2-b)",
            "text": "mağdurların onur kırıcı bir muameleye maruz bırakılarak işlendiği",
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "karsi_eklenir": False,
            "oran_aciklamasi": "Artırım aralığı: 1/2 - 2/3"
        },
        {
            "kod": "79/3-1.cümle",
            "label": "Birden fazla kişi tarafından birlikte işlenmesi (79/3-1.cümle)",
            "text": "birden fazla kişi tarafından birlikte işlendiği",
            "varsayilan_oran": "1/4",
            "tip": "artırım",
            "karsi_eklenir": False,
            "oran_aciklamasi": "Ceza yarısına kadar artırılır."
        },
        {
            "kod": "79/3-2.cümle",
            "label": "Bir örgütün faaliyeti çerçevesinde işlenmesi (79/3-2.cümle)",
            "text": "bir örgütün faaliyeti çerçevesinde işlendiği",
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "karsi_eklenir": False,
            "oran_aciklamasi": "Artırım aralığı: 1/2 - 1 kat"
        }
    ],
    "takdiri_indirim": True,
    "etkin_pismanlik": False,
    "zincirleme_suc": True,
    "tesebbüs": False,
    "bilinclitaksir": False,
    "uyari_metni": "Suç, teşebbüs aşamasında kalmış olsa dahi tamamlanmış gibi cezaya hükmolunur."
}

suc_tanimlari["Kasten Öldürme"] = {
    "madde": "TCK 81-82",
    "form_index": 29,
    "fikralar": {
        "81/1": {
            "label": "Kasten öldürme (81/1)",
            "ui_label": "Kasten öldürme (81/1)",
            "alt_sinir": {"yil": 0, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 0, "ay": 0, "gun": 0}
        }
    },
    "nitelikli_haller_madde": "TCK 82/1",
    "nitelikli_haller": [
        {
            "kod": "82/1-a",
            "label": "Tasarlayarak (82/1-a)",
            "text": "tasarlayarak",
            "karsi_eklenir": False
        },
        {
            "kod": "82/1-b",
            "label": "Canavarca hisle veya eziyet çektirerek (82/1-b)",
            "text": "canavarca hisle veya eziyet çektirerek",
            "secenekler": [
                "canavarca hisle",
                "eziyet çektirerek"
            ],
            "karsi_eklenir": False
        },
        {
            "kod": "82/1-c",
            "label": "Yangın, su baskını, tahrip, batırma, bombalama veya NBC silahla (82/1-c)",
            "text": "yangın, su baskını, tahrip, batırma veya bombalama ya da nükleer, biyolojik veya kimyasal silah kullanmak suretiyle",
            "karsi_eklenir": False
        },
        {
            "kod": "82/1-d",
            "label": "Üstsoy/altsoy/eş/boşandığı eş/kardeşe karşı (82/1-d)",
            "text": "üstsoy veya altsoydan birine ya da eş, boşandığı eş veya kardeşe karşı",
            "secenekler": [
                "üstsoya karşı",
                "altsoya karşı",
                "eşe karşı",
                "boşandığı eşe karşı",
                "kardeşe karşı"
            ],
            "secenek_uyari_notlari": {
                "boşandığı eşe karşı": "Değişik bent: 08/07/2021 t. 7331 s. K. m.6"
            },
            "karsi_eklenir": True
        },
        {
            "kod": "82/1-e",
            "label": "Çocuğa veya savunamayacak durumda bulunan kişiye karşı (82/1-e)",
            "text": "çocuğa ya da beden veya ruh bakımından kendisini savunamayacak durumda bulunan kişiye karşı",
            "secenekler": [
                "çocuğa karşı",
                "beden veya ruh bakımından kendisini savunamayacak durumda bulunan kişiye karşı"
            ],
            "karsi_eklenir": True
        },
        {
            "kod": "82/1-f",
            "label": "Kadına karşı (82/1-f)",
            "text": "kadına karşı",
            "degisiklik_notu": "Değişik bent: 12/05/2022 t. 7406 s. K. m.2",
            "karsi_eklenir": True
        },
        {
            "kod": "82/1-g",
            "label": "Kamu görevi nedeniyle (82/1-g)",
            "text": "kişinin yerine getirdiği kamu görevi nedeniyle",
            "karsi_eklenir": False
        },
        {
            "kod": "82/1-h",
            "label": "Suçu gizlemek/delilleri kaldırmak/kolaylaştırmak/yakalanmamak amacıyla (82/1-h)",
            "text": "bir suçu gizlemek, delillerini ortadan kaldırmak veya işlenmesini kolaylaştırmak ya da yakalanmamak amacıyla",
            "karsi_eklenir": False
        },
        {
            "kod": "82/1-i",
            "label": "Bir suçu işleyememekten doğan infialle (82/1-i)",
            "text": "bir suçu işleyememekten dolayı duyduğu infialle",
            "karsi_eklenir": False
        },
        {
            "kod": "82/1-j",
            "label": "Kan gütme saikiyle (82/1-j)",
            "text": "kan gütme saikiyle",
            "karsi_eklenir": False
        },
        {
            "kod": "82/1-k",
            "label": "Töre saikiyle (82/1-k)",
            "text": "töre saikiyle",
            "karsi_eklenir": False
        }
    ],
    "tesebbüs": False,
    "zincirleme_suc": False,
    "takdiri_indirim": False,
    "etkin_pismanlik": False,
    "bilinclitaksir": False,
    "olasi_kast": False,
    "uyari_metni": ""
}

def kanun_2313_base_template(article):
    return (
        "[Sanığın] <b>" + article["suc_adi"] + "</b> suçunu işlediği sabit olmakla; "
        "suçun işleniş biçimi, suç konusunun önem ve değeri, kök adedi dikkate alınarak "
        "eylemine uyan " + article["kanun_maddesi"] + " uyarınca [TEŞDİT][CEZA_METNI]"
    )


suc_tanimlari["2313 sayılı Kanuna Muhalefet"] = {
    "madde": "2313 sayılı Kanun 23",
    "form_index": 40,
    "fikralar": {
        "23/4": {
            "label": "2313 sayılı Kanun'a muhalefet (23/4)",
            "ui_label": "23/4 - 2313 sayılı Kanun'a muhalefet",
            "suc_adi": "2313 sayılı Kanun'a muhalefet",
            "kanun_maddesi": "2313 sayılı Kanun'un 23/4. maddesi",
            "alt_sinir": {"yil": 0, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 0, "ay": 0, "gun": 0},
            "alt_sinir_adli_para_gun": 50,
            "ust_sinir_adli_para_gun": 730,
        },
        "23/5-1": {
            "label": "Esrar elde etmek amacı ile kenevir ekimi yapma (23/5-1.cümle)",
            "ui_label": "23/5-1. cümle - Esrar elde etmek amacı ile kenevir ekimi yapma",
            "suc_adi": "esrar elde etmek amacı ile kenevir ekimi yapma",
            "kanun_maddesi": "2313 sayılı Kanun'un 23/5-1. cümlesi",
            "alt_sinir": {"yil": 4, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 12, "ay": 0, "gun": 0},
            "alt_sinir_adli_para_gun": 500,
            "ust_sinir_adli_para_gun": 10000,
        },
        "23/5-2": {
            "label": "Münhasıran kendi kullanımı için ihtiyaç duyduğu esrarı elde etmek amacıyla kenevir ekimi yapma (23/5-2.cümle)",
            "ui_label": "23/5-2. cümle - Kendi kullanımı için kenevir ekimi yapma",
            "suc_adi": "münhasıran kendi kullanımı için ihtiyaç duyduğu esrarı elde etmek amacıyla kenevir ekimi yapma",
            "kanun_maddesi": "2313 sayılı Kanun'un 23/5-2. cümlesi",
            "alt_sinir": {"yil": 1, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 3, "ay": 0, "gun": 0},
            "alt_sinir_adli_para_gun": 0,
            "ust_sinir_adli_para_gun": 0,
        },
    },
    "nitelikli_haller": [],
    "tesebbüs": True,
    "zincirleme_suc": True,
    "takdiri_indirim": True,
    "etkin_pismanlik": False,
    "bilinclitaksir": False,
    "olasi_kast": True,
    "uyari_metni": "",
}

suc_tanimlari["6136 sayılı Kanuna Muhalefet"] = {
    "madde": "6136 sayılı Kanun 12-15",
    "nitelikli_haller_madde": "6136 sayılı Kanun 12/3-6, 14/1-son-3-4, 15/2, Ek 5",
    "form_index": 30,
    "fikralar": {
        "13/1": {
            "label": "Ruhsatsız Ateşli Silahlarla Mermileri Satın Alma veya Taşıma veya Bulundurma (13/1)",
            "ui_label": "13/1 - Ruhsatsız Ateşli Silahlarla Mermileri Satın Alma veya Taşıma veya Bulundurma",
            "suc_adi": "ruhsatsız ateşli silahlarla mermileri satın alma veya taşıma veya bulundurma",
            "kanun_maddesi": "6136 sayılı Kanun'un 13/1. maddesi",
            "kanun_maddesi_eski": "7533 sayılı Kanun ile değişiklik öncesi lehe olan 6136 sayılı Kanun'un 13/1. maddesi",
            "alt_sinir": {"yil": 2, "ay": 0, "gun": 0},
            "alt_sinir_eski": {"yil": 1, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 4, "ay": 0, "gun": 0},
            "ust_sinir_eski": {"yil": 3, "ay": 0, "gun": 0},
            "alt_sinir_adli_para_gun": 100,
            "alt_sinir_adli_para_gun_eski": 30,
            "ust_sinir_adli_para_gun": 500,
            "ust_sinir_adli_para_gun_eski": 100,
            "degisiklik_notu": "Değişik fıkra: 21/11/2024 t. 7533 s. K. m.12",
            "tarih_secimi": True
        },
        "13/2": {
            "label": "Sayı ve Nitelik Bakımından Vahim Olan Silah veya Mermileri Satın Alınması Taşınması Bulundurulması (13/2)",
            "ui_label": "13/2 - Sayı/Nitelik Bakımından Vahim Olan Silah/Mermileri Satın Alınması Taşınması Bulundurulması",
            "suc_adi": "sayı ve nitelik bakımından vahim olan silah veya mermileri satın alınması taşınması bulundurulması",
            "kanun_maddesi": "6136 sayılı Kanun'un 13/2. maddesi",
            "alt_sinir": {"yil": 5, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 8, "ay": 0, "gun": 0},
            "alt_sinir_adli_para_gun": 500,
            "ust_sinir_adli_para_gun": 5000
        },
        "13/3": {
            "label": "Bir Adet Ateşli Silah ve Mutat Sayıdaki Mermileri Bulundurma (13/3)",
            "ui_label": "13/3 - Bir Adet Ateşli Silah ve Mutat Sayıdaki Mermileri Bulundurma",
            "suc_adi": "bir adet ateşli silah ve mutat sayıdaki mermileri bulundurma",
            "kanun_maddesi": "6136 sayılı Kanun'un 13/3. maddesi",
            "kanun_maddesi_eski": "7533 sayılı Kanun ile değişiklik öncesi lehe olan 6136 sayılı Kanun'un 13/3. maddesi",
            "alt_sinir": {"yil": 1, "ay": 0, "gun": 0},
            "alt_sinir_eski": {"yil": 1, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 3, "ay": 0, "gun": 0},
            "ust_sinir_eski": {"yil": 2, "ay": 0, "gun": 0},
            "alt_sinir_adli_para_gun": 100,
            "alt_sinir_adli_para_gun_eski": 25,
            "ust_sinir_adli_para_gun": 500,
            "ust_sinir_adli_para_gun_eski": 100,
            "degisiklik_notu": "Değişik fıkra: 21/11/2024 t. 7533 s. K. m.12",
            "tarih_secimi": True
        },
        "13/4": {
            "label": "Pek Az Sayıda Mermi Bulundurma veya Taşıma (13/4)",
            "ui_label": "13/4 - Pek Az Sayıda Mermi Bulundurma veya Taşıma",
            "suc_adi": "pek az sayıda mermi bulundurma veya taşıma",
            "kanun_maddesi": "6136 sayılı Kanun'un 13/4. maddesi",
            "kanun_maddesi_eski": "7533 sayılı Kanun ile değişiklik öncesi lehe olan 6136 sayılı Kanun'un 13/4. maddesi",
            "alt_sinir": {"yil": 0, "ay": 1, "gun": 0},
            "alt_sinir_eski": {"yil": 0, "ay": 1, "gun": 0},
            "ust_sinir": {"yil": 0, "ay": 6, "gun": 0},
            "ust_sinir_eski": {"yil": 0, "ay": 6, "gun": 0},
            "alt_sinir_adli_para_gun": 30,
            "alt_sinir_adli_para_gun_eski": 5,
            "ust_sinir_adli_para_gun": 500,
            "ust_sinir_adli_para_gun_eski": 100,
            "degisiklik_notu": "Değişik fıkra: 21/11/2024 t. 7533 s. K. m.12",
            "tarih_secimi": True
        },
        "12/1": {
            "label": "İzinsiz Olarak Ateşli Silah ve Mermileri Ülkeye Sokma İmal Etme Nakletme Satma (12/1)",
            "ui_label": "12/1 - İzinsiz Olarak Ateşli Silah ve Mermileri Ülkeye Sokma İmal Etme Nakletme Satma",
            "suc_adi": "izinsiz olarak ateşli silah ve mermileri ülkeye sokma imal etme nakletme satma",
            "kanun_maddesi": "6136 sayılı Kanun'un 12/1. maddesi",
            "alt_sinir": {"yil": 5, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 12, "ay": 0, "gun": 0},
            "alt_sinir_adli_para_gun": 500,
            "ust_sinir_adli_para_gun": 5000,
            "degisiklik_notu": "Değişik fıkra: 21/11/2024 t. 7533 s. K. m.11"
        },
        "12/2": {
            "label": "1.Fıkrada Yazılı Fiilleri İki Yada Daha Çok Kişinin Toplu Olarak İşlemesi (12/2)",
            "ui_label": "12/2 - 1.Fıkrada Yazılı Fiilleri İki Yada Daha Çok Kişinin Toplu Olarak İşlemesi",
            "suc_adi": "1.fıkrada yazılı fiilleri iki yada daha çok kişinin toplu olarak işlemesi",
            "kanun_maddesi": "6136 sayılı Kanun'un 12/2. maddesi",
            "alt_sinir": {"yil": 8, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 15, "ay": 0, "gun": 0},
            "alt_sinir_adli_para_gun": 1000,
            "ust_sinir_adli_para_gun": 10000
        },
        "12/6": {
            "label": "Kurusıkı Silahı 6136 Sayılı Kanun Hükümlerine Tabi Silah Haline Dönüştürme (12/6)",
            "ui_label": "12/6 - Kurusıkı Silahı 6136 Sayılı Kanun Hükümlerine Tabi Silah Haline Dönüştürme",
            "suc_adi": "kurusıkı silahı 6136 sayılı Kanun hükümlerine tabi silah haline dönüştürme",
            "kanun_maddesi": "6136 sayılı Kanun'un 12/6. fıkrası delaletiyle 12/1. maddesi",
            "alt_sinir": {"yil": 5, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 12, "ay": 0, "gun": 0},
            "alt_sinir_adli_para_gun": 500,
            "ust_sinir_adli_para_gun": 5000,
            "degisiklik_notu": "Ek fıkra: 21/11/2024 t. 7533 s. K. m.11"
        },
        "14/1": {
            "label": "İzinsiz Olarak Bıçak veya Diğer Aletleri Ülkeye Sokma İmal Etme veya Nakletme (14/1)",
            "ui_label": "14/1 - İzinsiz Olarak Bıçak veya Diğer Aletleri Ülkeye Sokma İmal Etme veya Nakletme",
            "suc_adi": "izinsiz olarak bıçak veya diğer aletleri ülkeye sokma imal etme veya nakletme",
            "kanun_maddesi": "6136 sayılı Kanun'un 14/1. maddesi",
            "alt_sinir": {"yil": 2, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 5, "ay": 0, "gun": 0},
            "alt_sinir_adli_para_gun": 200
        },
        "14/2": {
            "label": "1.fıkradaki Eylemleri Teşekkül Halinde İşleme (14/2)",
            "ui_label": "14/2 - 1.fıkradaki Eylemleri Teşekkül Halinde İşleme",
            "suc_adi": "6136 sayılı Kanun'a muhalefet",
            "kanun_maddesi": "6136 sayılı Kanun'un 14/2. maddesi",
            "alt_sinir": {"yil": 5, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 10, "ay": 0, "gun": 0},
            "alt_sinir_adli_para_gun": 1000,
            "ust_sinir_adli_para_gun": 10000
        },
        "15/1-1": {
            "label": "Bıçak veya Diğer Aletleri İzinsiz Olarak Satma Satın Alma Taşıma veya Bulundurma (15/1-1. fıkra)",
            "ui_label": "15/1-1. fıkra - Bıçak veya Diğer Aletleri İzinsiz Olarak Satma Satın Alma Taşıma veya Bulundurma",
            "suc_adi": "bıçak veya diğer aletleri izinsiz olarak satma satın alma taşıma veya bulundurma",
            "kanun_maddesi": "6136 sayılı Kanun'un 15/1. maddesi",
            "alt_sinir": {"yil": 0, "ay": 6, "gun": 0},
            "ust_sinir": {"yil": 1, "ay": 0, "gun": 0},
            "alt_sinir_adli_para_gun": 25
        },
        "15/1-2": {
            "label": "6136 sayılı Yasa'nın 15 maddesine aykırılık (15/1-2.fıkra)",
            "ui_label": "15/1-2.fıkra - 6136 sayılı Yasa'nın 15 maddesine aykırılık",
            "suc_adi": "6136 sayılı Yasa'nın 15 maddesine aykırılık",
            "kanun_maddesi": "6136 sayılı Kanun'un 15/1. maddesi",
            "alt_sinir": {"yil": 0, "ay": 6, "gun": 0},
            "ust_sinir": {"yil": 1, "ay": 0, "gun": 0},
            "alt_sinir_adli_para_gun": 25
        },
        "15/4": {
            "label": "Yivli ve yivsiz silahlarla,bıçak ve diğer aletleri sırf saldırıda kullanmak amacıyla taşımak (15/4)",
            "ui_label": "15/4 - Yivli ve yivsiz silahlarla,bıçak ve diğer aletleri sırf saldırıda kullanmak amacıyla taşımak",
            "suc_adi": "yivli ve yivsiz silahlarla,bıçak ve diğer aletleri sırf saldırıda kullanmak amacıyla taşımak",
            "kanun_maddesi": "6136 sayılı Kanun'un 15/4. maddesi",
            "alt_sinir": {"yil": 0, "ay": 1, "gun": 0},
            "ust_sinir": {"yil": 0, "ay": 3, "gun": 0}
        }
    },
    "nitelikli_haller": [
        {
            "kod": "12/3",
            "label": "Suç işlemek amacıyla kurulmuş örgüt faaliyeti çerçevesinde işlenmesi (12/3)",
            "text": "suç işlemek amacıyla kurulmuş bir örgütün faaliyeti çerçevesinde işlendiği",
            "varsayilan_oran": "1",
            "tip": "artırım",
            "target_articles": ["12/1"],
            "karsi_eklenir": False
        },
        {
            "kod": "12/4",
            "label": "Silahın 12/4'te sayılanlardan olması veya miktar bakımından vahimlik (12/4)",
            "text": "ateşli silahın tüfek veya seri ateşli, tam otomatik, dürbünlü, susturuculu veya hedef noktalayıcı aparat takılı tabanca ya da benzerlerinden olması veya silah, mermi ya da parçaların miktar bakımından vahim olması",
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "target_articles": ["12/1", "12/2"],
            "karsi_eklenir": False
        },
        {
            "kod": "12/5",
            "label": "12/4'te sayılan silahlar ile benzerlerinin miktar bakımından vahim olması (12/5)",
            "text": "6136 sayılı Kanun'un 12/4. maddesinde sayılan ateşli silahlar ile benzerlerinin miktar bakımından vahim olması",
            "varsayilan_oran": "1",
            "tip": "artırım",
            "target_articles": ["12/1", "12/2"],
            "karsi_eklenir": False
        },
        {
            "kod": "12/6-son",
            "label": "Dönüştürülen silahın sayı ve nitelik bakımından vahim olmaması (12/6-son)",
            "text": "dönüştürülen silahın sayı ve nitelik bakımından vahim olmaması",
            "varsayilan_oran": "1/2",
            "tip": "indirim",
            "target_articles": ["12/6"],
            "karsi_eklenir": False,
            "oran_aciklamasi": "İndirim aralığı: 1/3 - 1/2"
        },
        {
            "kod": "Ek-5",
            "label": "Askeri amaçlı savaş silahları veya mermilerine ilişkin olması (Ek 5)",
            "text": "eylemin top, havan, roketatar, uçaksavar, tanksavar, ağır ve hafif makinalı tüfekler ve benzeri askeri amaçlı savaş silahları veya mermilerine ilişkin olması",
            "varsayilan_oran": "1",
            "tip": "artırım",
            "target_articles": ["12/1", "12/2", "12/6", "13/1", "13/2", "13/3", "13/4"],
            "karsi_eklenir": False
        },
        {
            "kod": "14/1-son",
            "label": "Suç konusu bıçak ve aletlerin niteliği veya sayı olarak azlığı (14/1-son)",
            "text": "suç konusu bıçak ve aletlerin niteliği veya sayı olarak azlığı",
            "varsayilan_oran": "1/2",
            "tip": "indirim",
            "target_articles": ["14/1"],
            "karsi_eklenir": False
        },
        {
            "kod": "14/3",
            "label": "Fiilin iki veya daha çok kişi tarafından birlikte işlenmesi (14/3)",
            "text": "iki veya daha çok kişi tarafından birlikte işlendiği",
            "varsayilan_oran": "1",
            "tip": "artırım",
            "target_articles": ["14/1"],
            "karsi_eklenir": False
        },
        {
            "kod": "14/4",
            "label": "Bıçak ve başkaca aletlerin miktar bakımından vahim olması (14/4)",
            "text": "bıçak ve başkaca aletlerin veya benzerlerinin miktar bakımından vahim olması",
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "target_articles": ["14/1", "14/2"],
            "karsi_eklenir": False
        },
        {
            "kod": "15/2",
            "label": "Bıçak veya diğer aletlerin sayı veya nitelik bakımından vahim olması (15/2)",
            "text": "bıçak veya diğer aletlerin veya benzerlerinin sayı veya nitelik bakımından vahim olması",
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "target_articles": ["15/1-1", "15/1-2"],
            "karsi_eklenir": False,
            "oran_aciklamasi": "Artırım aralığı: 1/2 - 1 kat"
        }
    ],
    "takdiri_indirim": True,
    "etkin_pismanlik": False,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False,
    "olasi_kast": True,
    "uyari_metni": ""
}

suc_tanimlari["Hükümlü veya Tutuklunun Kaçması"] = {
    "madde": "TCK 292",
    "form_index": 32,
    "fikralar": {
        "292/1": {
            "label": "Hükümlü veya tutuklunun kaçması (292/1)",
            "ui_label": "292/1 - Hükümlü veya tutuklunun kaçması",
            "suc_adi": "hükümlü veya tutuklunun kaçması",
            "kanun_maddesi": "292/1",
            "alt_sinir": {"yil": 0, "ay": 6, "gun": 0},
            "ust_sinir": {"yil": 1, "ay": 0, "gun": 0}
        },
        "292/2": {
            "label": "Hükümlü veya tutuklunun kaçması (292/2)",
            "ui_label": "292/2 - Cebir veya tehdit kullanılarak hükümlü veya tutuklunun kaçması",
            "suc_adi": "hükümlü veya tutuklunun kaçması",
            "kanun_maddesi": "292/2",
            "alt_sinir": {"yil": 1, "ay": 0, "gun": 0},
            "ust_sinir": {"yil": 3, "ay": 0, "gun": 0}
        }
    },
    "ozel_durumlar": True,
    "nitelikli_haller_madde": "TCK 292/3",
    "nitelikli_haller": [
        {
            "kod": "292/3-1",
            "label": "Silahlı olarak işlenmesi (292/3)",
            "text": "suçun silahlı olarak işlenmesi",
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "target_articles": ["292/1", "292/2"],
            "karsi_eklenir": False,
            "oran_aciklamasi": "Ceza bir katına kadar artırılır."
        },
        {
            "kod": "292/3-2",
            "label": "Birden çok tutuklu veya hükümlü tarafından birlikte işlenmesi (292/3)",
            "text": "suçun birden çok tutuklu veya hükümlü tarafından birlikte işlenmesi",
            "varsayilan_oran": "1/2",
            "tip": "artırım",
            "target_articles": ["292/1", "292/2"],
            "karsi_eklenir": False,
            "oran_aciklamasi": "Ceza bir katına kadar artırılır."
        }
    ],
    "takdiri_indirim": True,
    "etkin_pismanlik": False,
    "zincirleme_suc": True,
    "tesebbüs": True,
    "bilinclitaksir": False,
    "olasi_kast": True,
    "uyari_metni": ""
}

ORTAK_HUKUMLER = {
    "olasi_kast": {
        "label": "Olası Kast (TCK 21/2)",
        "varsayilan_oran": "1/3",
        "ust_limit": "1/2",
        "tip": "indirim",
        "madde": "TCK 21/2"
    },
    "bilinçli_taksir": {
        "label": "Bilinçli Taksir (TCK 61/2)",
        "varsayilan_oran": "1/3",
        "ust_limit": "1/2",
        "tip": "artırım",
        "madde": "TCK 22/3"
    },
    "tesebbüs": {
        "label": "Teşebbüs (TCK 35)",
        "varsayilan_oran": "1/4",
        "ust_limit": "3/4",
        "tip": "indirim",
        "madde": "TCK 35"
    },
    "zincirleme_suc": {
        "label": "Zincirleme Suç",
        "alt_secenekler": ["TCK 43/1", "TCK 43/2"],
        "varsayilan_oran": "1/4",
        "ust_limit": "3/4",
        "tip": "artırım"
    },
    "haksiz_tahrik": {
        "label": "Haksız Tahrik (TCK 29/1)",
        "varsayilan_oran": "1/4",
        "ust_limit": "3/4",
        "tip": "indirim",
        "alt_secenek": "İlk Haksız Hareket Belli Değilse"
    },
    "yas_kucuklugu": {
        "label": "Yaş Küçüklüğü",
        "alt_secenekler": [
            {"kod": "TCK 31/2", "yas": "12-15", "oran": "1/2"},
            {"kod": "TCK 31/3", "yas": "15-18", "oran": "1/3"}
        ],
        "tip": "indirim"
    },
    "etkin_pismanlik_168": {
        "label": "Etkin Pişmanlık (TCK 168)",
        "varsayilan_oran": "1/2",
        "tip": "indirim",
        "madde": "TCK 168"
    },
    "etkin_pismanlik_293": {
        "label": "Etkin Pişmanlık (TCK 293/1)",
        "varsayilan_oran": "3/6",
        "alt_limit": "1/6",
        "ust_limit": "5/6",
        "tip": "indirim",
        "madde": "TCK 293/1"
    },
    "takdiri_indirim": {
        "label": "Takdiri İndirim (TCK 62/1)",
        "varsayilan_oran": "1/6",
        "tip": "indirim",
        "varsayilan_aktif": False,
        "ters_checkbox": True,
        "madde": "TCK 62/1"
    }
}
