"""coz7 testleri: ag ve claude cagrilari mock; ucretsiz zincir cagrilirsa test patlar."""
import csv, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import coz7
import kurulum_d2 as K


def yasak(*a, **k):
    raise AssertionError("ucretsiz zincir cagrildi")


def kur(monkeypatch, kod=None, bil=None, yerel=None, gh=None, npm=None, pip=None, hf=None, haiku="YOK", sonnet="EVET", cagri=None):
    monkeypatch.setattr(coz7, "gh_ara", lambda q: gh or [])
    monkeypatch.setattr(coz7, "npm_ara", lambda q: npm or [])
    monkeypatch.setattr(coz7, "pypi_ara", lambda q: pip or [])
    monkeypatch.setattr(coz7, "hf_ara", lambda q: hf or [])
    monkeypatch.setattr(coz7, "gh_kod_ara", lambda ad, slug: kod or [])
    monkeypatch.setattr(coz7, "bilesen_ara", lambda ad: bil or [])
    monkeypatch.setattr(coz7, "yerel_ara", lambda k: yerel)
    monkeypatch.setattr(coz7, "ozet_al", lambda key: "README: ornek")
    monkeypatch.setattr(K, "llm", yasak)
    monkeypatch.setattr(K, "llm_zincir", yasak)

    def sahte(istem, model="haiku"):
        if cagri is not None:
            cagri.append(model)
        return haiku if model == "haiku" else sonnet
    monkeypatch.setattr(K, "llm_claude", sahte)
    coz7.CAGRI["n"] = 0


def kalem(ad, sinif="PAKET", eski="", ozellik="", neden=""):
    return {"kalem": ad, "sinif": sinif, "eski_kaynak": eski, "eski_not": "", "ozellik": ozellik, "neden_kanit": neden}


def test_bilinen_dogru_eslesme(monkeypatch):
    kur(monkeypatch, npm=[{"key": "npm:daisyui", "aciklama": "daisyUI component library"}], haiku="npm:daisyui")
    s = coz7.isle(kalem("daisyUI"))
    assert s[2] == "DOGRULANDI" and s[3] == "npm:daisyui"


def test_reddedilmis_eski_kaynak_onerilmez(monkeypatch):
    kur(monkeypatch, gh=[{"key": "gh:old/repo", "aciklama": "x"}, {"key": "gh:yeni/repo", "aciklama": "y"}], haiku="gh:yeni/repo")
    adaylar = coz7.aday_uret(kalem("Foo", "SKILL", eski="gh:old/repo"))
    anahtarlar = [a["key"] for a in adaylar]
    assert "gh:old/repo" not in anahtarlar and "gh:yeni/repo" in anahtarlar


def test_hf_modeli_bulunur(monkeypatch):
    kur(monkeypatch, hf=[{"key": "hf:org/Llama-X", "aciklama": "model"}], haiku="hf:org/Llama-X")
    s = coz7.isle(kalem("Llama X", "MODEL"))
    assert s[3] == "hf:org/Llama-X" and s[2] in ("DOGRULANDI", "ADAY")


def test_olmayan_isim_YOK(monkeypatch):
    c = []
    kur(monkeypatch, cagri=c)
    s = coz7.isle(kalem("zzqxnonexistent"))
    assert s[2] == "YOK" and c == ["haiku"]  # aday yoksa yalniz kategori icin haiku; sonnet yok


def test_haiku_YOK_derse_sonnet_cagrilmaz(monkeypatch):
    c = []
    kur(monkeypatch, gh=[{"key": "gh:a/b", "aciklama": "alakasiz"}], haiku="YOK", cagri=c)
    s = coz7.isle(kalem("Bar"))
    assert s[2] == "YOK" and c == ["haiku"]


def test_sonnet_hayir_YOK(monkeypatch):
    kur(monkeypatch, gh=[{"key": "gh:a/b", "aciklama": "x"}], haiku="gh:a/b", sonnet="HAYIR bu baska arac")
    assert coz7.isle(kalem("Bar"))[2] == "YOK"


def test_devam_ettirme_yazilmis_kalemi_atlar(monkeypatch):
    d = Path(tempfile.mkdtemp())
    cikti = d / "o.tsv"
    cikti.write_text("\t".join(coz7.KOL) + "\nA\tPAKET\tYOK\t\t0\tx\n", encoding="utf-8")
    islenen = []
    monkeypatch.setattr(coz7, "isle", lambda x: (islenen.append(x["kalem"]) or [x["kalem"], x["sinif"], "YOK", "", "0", "g"]))
    coz7.calistir([kalem("A"), kalem("B")], cikti, log=d / "l.log", is_sayisi=1)
    assert islenen == ["B"]
    satirlar = list(csv.reader(open(cikti, encoding="utf-8"), delimiter="\t"))
    assert [r[0] for r in satirlar[1:]] == ["A", "B"]


def test_ucretsiz_zincir_cagrilmaz(monkeypatch):
    kur(monkeypatch, gh=[{"key": "gh:a/b", "aciklama": "x"}], haiku="gh:a/b")
    coz7.isle(kalem("Bar"))  # K.llm / K.llm_zincir yasak; patlamazsa gecer


def test_cagri_tavani(monkeypatch):
    kur(monkeypatch, gh=[{"key": "gh:a/b", "aciklama": "x"}], haiku="gh:a/b")
    coz7.CAGRI["n"] = coz7.CAGRI_TAVAN
    assert coz7.isle(kalem("Bar")) is None  # tavan asildi: satir yazilmaz


def test_yerel_ara_gercek_fonksiyon(monkeypatch):
    monkeypatch.setattr(coz7, "yerel_indeks", lambda: {"docx": "C:/x/docx", "ab-test-setup": "C:/x/ab", "pdf": "C:/x/pdf"})
    assert coz7.yerel_ara("docx-writer")[0] == "docx"
    assert coz7.yerel_ara("zzqx nonexistent") is None
    assert coz7.yerel_ara("sh") is None
    monkeypatch.setattr(coz7, "yerel_indeks", lambda: {"test": "C:/x/test", "agents": "C:/x/agents", "x-writer": "C:/x/xw"})
    assert coz7.yerel_ara("A/B Tester") is None  # 'test' kapsama sahte eslesmesi
    assert coz7.yerel_ara("ElevenAgents") is None
    assert coz7.yerel_ara("docx-writer") is None


def test_isle_yerel_ZATEN(monkeypatch):
    c = []
    kur(monkeypatch, yerel=("docx", "C:/x/docx"), cagri=c)
    s = coz7.isle(kalem("docx-writer", "PAKET"))
    assert s[2] == "ZATEN" and "C:/x/docx" in s[5] and c == []


def test_ab_tester_marketing_paketinden_BILESEN(monkeypatch):
    kur(monkeypatch, bil=[{"key": "gh:coreyhaines31/marketingskills#skills/ab-test-setup", "aciklama": "bilesen"}],
        haiku="gh:coreyhaines31/marketingskills#skills/ab-test-setup")
    s = coz7.isle(kalem("A/B Tester", "SKILL"))
    assert s[2] == "BILESEN" and s[3].startswith("gh:coreyhaines31/marketingskills#")


def test_light_rays_react_bits_BILESEN(monkeypatch):
    kur(monkeypatch, bil=[{"key": "gh:DavidHDev/react-bits#src/content/Backgrounds/LightRays", "aciklama": "bilesen"}],
        haiku="gh:DavidHDev/react-bits#src/content/Backgrounds/LightRays")
    s = coz7.isle(kalem("Light Rays", "PAKET"))
    assert s[2] == "BILESEN" and "react-bits" in s[3]


def test_api_model_gemini(monkeypatch):
    kur(monkeypatch, haiku="API-MODEL", sonnet="EVET | GEMINI_API_KEY | Google bulut API'si, indirilemez")
    s = coz7.isle(kalem("Gemini 1.5 Pro", "MODEL"))
    assert s[2] == "API-MODEL" and s[3] == "env:GEMINI_API_KEY"


def test_uygulama_monsterinsights(monkeypatch):
    kur(monkeypatch, haiku="UYGULAMA", sonnet="EVET | WordPress eklentisi | analitik eklentisi")
    s = coz7.isle(kalem("MonsterInsights", "SKILL"))
    assert s[2] == "UYGULAMA" and "WordPress" in s[3]


def test_kategori_sonnet_hayir_YOK_ve_gerekce(monkeypatch):
    kur(monkeypatch, haiku="HESAP", sonnet="HAYIR tanimiyorum")
    s = coz7.isle(kalem("ChachiBT", "MODEL"))
    assert s[2] == "YOK" and "denendi" in s[5]


def web_kur(monkeypatch, haiku_json, sonnet="EVET dogru", yerel=None):
    monkeypatch.setattr(coz7, "yerel_indeks", lambda: yerel or {"docs-writer": "C:/x/dw", "docx": "C:/x/docx"})
    monkeypatch.setitem(coz7.WEB, "on", True)
    cagri = []

    def sahte(istem, model):
        cagri.append(model)
        return (haiku_json, 0.01) if model == "haiku" else (sonnet, 0.05)
    monkeypatch.setattr(coz7, "llm_web", sahte)
    coz7.CAGRI["n"] = 0
    return cagri


def test_web_docx_writer_docs_writere_eslesmez(monkeypatch):
    c = web_kur(monkeypatch, '{"sonuc": "YOK", "kaynak": "", "kanit_url": "", "gerekce": "bulunamadi"}')
    assert coz7.yerel_birebir("docx-writer") is None
    s = coz7.isle(kalem("docx-writer", "SKILL"))
    assert s[2] == "YOK" and c == ["haiku"]


def test_web_slug_birebir_ZATEN(monkeypatch):
    c = web_kur(monkeypatch, "{}")
    s = coz7.isle(kalem("docs-writer", "SKILL"))
    assert s[2] == "ZATEN" and c == []


def test_web_dogrulandi_sonnet_teyit_ve_maliyet(monkeypatch):
    c = web_kur(monkeypatch, '{"sonuc": "DOGRULANDI", "kaynak": "gh:o/r", "kanit_url": "https://github.com/o/r", "gerekce": "resmi"}')
    s = coz7.isle(kalem("Foo", "SKILL"))
    assert s[2] == "DOGRULANDI" and s[3] == "gh:o/r" and c == ["haiku", "sonnet"] and s[6] == "0.0600"


def test_web_teyit_yoksa_ADAY(monkeypatch):
    web_kur(monkeypatch, '{"sonuc": "BILESEN", "kaynak": "gh:o/r/alt", "kanit_url": "u", "gerekce": "g"}', sonnet="HAYIR baska")
    assert coz7.isle(kalem("Foo", "SKILL"))[2] == "ADAY"


def test_web_kategori_sonnetsiz(monkeypatch):
    c = web_kur(monkeypatch, '{"sonuc": "API-MODEL", "kaynak": "url", "kanit_url": "u", "gerekce": "g"}')
    assert coz7.isle(kalem("Kimi X", "MODEL"))[2] == "API-MODEL" and c == ["haiku"]


def test_onsuzgec_bulut_modeli_API_MODEL_cagrisiz(monkeypatch):
    c = web_kur(monkeypatch, "{}")
    for ad in ("GPT-4o", "Gemini 2.5 Pro", "Claude Opus", "Sora", "Veo 3", "ElevenLabs v3", "o3-mini"):
        s = coz7.isle(kalem(ad, "MODEL"))
        assert s[2] == "API-MODEL" and s[5] == "on-suzgec"
    assert c == []


def test_onsuzgec_model_degil_ya_da_yerel_model_gecer(monkeypatch):
    c = web_kur(monkeypatch, '{"sonuc": "YOK", "kaynak": "", "kanit_url": "", "gerekce": "g"}')
    assert not coz7.on_suzgec("Gemini CLI", "PAKET")
    assert not coz7.on_suzgec("Studio Tools", "MODEL")
    assert coz7.isle(kalem("Qwen3", "MODEL"))[2] == "YOK" and c == ["haiku"]


def test_haiku_yuksek_puan_repo_sonnet_atlanir(monkeypatch):
    c = web_kur(monkeypatch, '{"sonuc": "DOGRULANDI", "kaynak": "gh:o/r", "kanit_url": "https://github.com/o/r", "puan": 0.95, "gerekce": "resmi"}')
    s = coz7.isle(kalem("Foo", "SKILL"))
    assert s[2] == "DOGRULANDI" and s[4] == "0.95" and c == ["haiku"]


def test_haiku_dusuk_puan_ya_da_repo_degil_sonnet(monkeypatch):
    c = web_kur(monkeypatch, '{"sonuc": "DOGRULANDI", "kaynak": "gh:o/r", "kanit_url": "https://github.com/o/r", "puan": 0.8, "gerekce": "g"}')
    coz7.isle(kalem("Foo", "SKILL"))
    assert c == ["haiku", "sonnet"]
    c = web_kur(monkeypatch, '{"sonuc": "DOGRULANDI", "kaynak": "url", "kanit_url": "https://foo.com/blog", "puan": 0.99, "gerekce": "g"}')
    coz7.isle(kalem("Foo", "SKILL"))
    assert c == ["haiku", "sonnet"]


def test_is_siniri_ram_esikleri(monkeypatch):
    for ram, beklenen in ((50, 6), (79, 6), (80, 5), (87, 5), (88, 2), (92, 2), (93, 1), (99, 1)):
        monkeypatch.setattr(coz7.K, "ram_yuzde", lambda r=ram: r)
        assert coz7.is_siniri() == beklenen


def test_girdi_suzgeci(tmp_path):
    g = tmp_path / "g.tsv"
    g.write_text("kalem\tsinif\tdurum\tkaynak\tnot\nFoo\tSKILL\tHATA\tgh:o/r\tn1\nFoo\tSKILL\tHATA\tgh:o/r\tn1\n\tSKILL\t\t\t\nBar\tMODEL\tHATA\t\t\n", encoding="utf-8")
    h = coz7.girdi_oku(g)
    assert [x["kalem"] for x in h] == ["Foo", "Bar"]
    assert h[0]["sinif"] == "SKILL" and h[0]["eski_kaynak"] == "gh:o/r" and h[0]["eski_not"] == "n1"
