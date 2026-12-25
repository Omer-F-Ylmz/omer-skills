use rayon::prelude::*;
use regex::Regex;
use serde_json::{json, Map, Value};
use std::collections::{BTreeSet, HashMap, HashSet};
use std::io::Write;
use std::path::{Path, PathBuf};

const CEKIRDEK: [&str; 10] = [
    "rea", "replica-skill", "design-extractor", "arac-ara", "ertele_katalog", "claude-mem", "obsidian", "mcp-filesystem", "mcp-git", "cc-kopru",
];
const UI_KUME: [&str; 4] = ["frontend-craft", "impeccable", "ui-ux-pro-max", "taste"];
const KOTA: [(&str, usize, usize); 6] =
    [("skill", 6, 45), ("ajan", 3, 15), ("mcp", 4, 12), ("plugin", 3, 10), ("cli", 3, 8), ("arac", 2, 10)];
const DURAK: &str = "ile ve veya icin bir bu su da de mi ne gibi olarak the and or with for to of in on an my is are how";
const RRF_BOLUM: f64 = 0.3;
const GENIS: f64 = 0.5;

#[derive(Clone)]
struct Kart {
    ad: String,
    tur: String,
    metin: String,
    birlikte: Vec<String>,
}

struct Sozluk {
    es: Vec<(String, String)>,
    durak: HashSet<&'static str>,
}

fn gecerli_utf8(b: &[u8]) -> String {
    let mut s = String::with_capacity(b.len());
    for p in b.utf8_chunks() {
        s.push_str(p.valid());
    }
    if s.contains('\r') {
        s = s.replace("\r\n", "\n").replace('\r', "\n");
    }
    s
}

fn alan(o: &Map<String, Value>, ad: &str) -> String {
    match o.get(ad) {
        None => String::new(),
        Some(Value::String(s)) => s.clone(),
        Some(Value::Null) => "None".into(),
        Some(v) => v.to_string(),
    }
}

fn ham(ad: &str) -> &str {
    ad.split(" [").next().unwrap_or(ad)
}

fn ailesiz(ad: &str) -> String {
    ham(ad).rsplit(':').next().unwrap_or("").to_lowercase()
}

fn sade(c: char) -> char {
    match c {
        'ç' | 'Ç' => 'c',
        'ğ' | 'Ğ' => 'g',
        'ı' | 'İ' | 'î' => 'i',
        'ö' | 'Ö' => 'o',
        'ş' | 'Ş' => 's',
        'ü' | 'Ü' => 'u',
        'â' => 'a',
        _ => c,
    }
}

fn kelime_karakteri(c: Option<char>) -> bool {
    c.is_some_and(|c| c.is_alphanumeric() || c == '_')
}

fn ab_birlestir(s: &str) -> String {
    if !s.contains("a/b") {
        return s.to_string();
    }
    let mut o = String::with_capacity(s.len());
    let mut i = 0;
    while let Some(p) = s[i..].find("a/b") {
        let j = i + p;
        let sinir = !kelime_karakteri(s[..j].chars().next_back()) && !kelime_karakteri(s[j + 3..].chars().next());
        o.push_str(&s[i..j]);
        o.push_str(if sinir { "ab" } else { "a/b" });
        i = j + 3;
    }
    o.push_str(&s[i..]);
    o
}

fn kelimeler(s: &str) -> Vec<String> {
    let d = ab_birlestir(&s.to_lowercase());
    let mut t: Vec<String> = Vec::new();
    let mut k = String::new();
    for c in d.chars().map(sade).chain(std::iter::once(' ')) {
        if c.is_ascii_lowercase() || c.is_ascii_digit() {
            k.push(c);
        } else if !k.is_empty() {
            if k.len() > 1 {
                t.push(std::mem::take(&mut k));
            } else {
                k.clear();
            }
        }
    }
    let n = t.len();
    for i in 0..n {
        if t[i].len() >= 5 {
            let o = format!("{}~", &t[i][..5]);
            t.push(o);
        }
    }
    t
}

fn ileri(t: &[String], z: &Sozluk) -> Vec<String> {
    let mut o = Vec::new();
    for w in t {
        for (k, v) in &z.es {
            if w.starts_with(k.as_str()) && w.len() - k.len() <= 4 {
                o.extend(v.split_whitespace().map(str::to_string));
            }
        }
    }
    o
}

fn genislet(q: &str, z: &Sozluk) -> Vec<(String, f64)> {
    let t = kelimeler(q);
    let mut o: Vec<(String, f64)> = Vec::new();
    let mut yer: HashMap<String, usize> = HashMap::new();
    let acilim = kelimeler(&ileri(&t, z).join(" "));
    for (liste, agirlik) in [(acilim, GENIS), (t, 1.0)] {
        for w in liste {
            match yer.get(&w) {
                Some(&i) => o[i].1 = agirlik,
                None => {
                    yer.insert(w.clone(), o.len());
                    o.push((w, agirlik));
                }
            }
        }
    }
    o
}

fn fts(sorgu: &str, z: &Sozluk) -> String {
    let mut k: BTreeSet<String> = BTreeSet::new();
    let genis = genislet(sorgu, z).into_iter().map(|(w, _)| w.trim_end_matches('~').to_string());
    for w in genis.chain(kelimeler(sorgu)) {
        if w.len() >= 3 && !z.durak.contains(w.as_str()) {
            let s: String = w.chars().filter(|c| *c != '~').take(6).collect();
            if !s.is_empty() {
                k.insert(s);
            }
        }
    }
    k.iter().map(|w| format!("\"{w}\"*")).collect::<Vec<_>>().join(" OR ")
}

fn tekil(l: Vec<String>) -> Vec<String> {
    let mut g = HashSet::new();
    l.into_iter().filter(|x| g.insert(x.clone())).collect()
}

fn bolum_adaylari(db: &Path, sorgu: &str, z: &Sozluk) -> Vec<String> {
    let q = fts(sorgu, z);
    if q.is_empty() || !db.exists() {
        return vec![];
    }
    let oku = || -> rusqlite::Result<Vec<String>> {
        let b = rusqlite::Connection::open_with_flags(db, rusqlite::OpenFlags::SQLITE_OPEN_READ_ONLY)?;
        let mut s = b.prepare("SELECT ad FROM b WHERE b MATCH ?1 ORDER BY bm25(b, 0.0, 3.0, 1.0) LIMIT ?2")?;
        let r = s.query_map(rusqlite::params![q, 900], |r| r.get::<_, String>(0))?.collect();
        r
    };
    let mut l = tekil(oku().unwrap_or_default());
    l.truncate(300);
    l
}

fn sirala(sorgu: &[(String, f64)], ks: &[Kart]) -> Vec<usize> {
    let yer: HashMap<&str, usize> = sorgu.iter().enumerate().map(|(i, (w, _))| (w.as_str(), i)).collect();
    let belge: Vec<(Vec<u32>, usize)> = ks
        .par_iter()
        .map(|k| {
            let mut tf = vec![0u32; sorgu.len()];
            let a = kelimeler(&k.ad);
            let m = kelimeler(&k.metin);
            for (l, kat) in [(&a, 2), (&m, 1)] {
                for w in l {
                    if let Some(&i) = yer.get(w.as_str()) {
                        tf[i] += kat;
                    }
                }
            }
            (tf, a.len() * 2 + m.len())
        })
        .collect();
    let n = belge.len() as f64;
    let ort = belge.iter().map(|b| b.1).sum::<usize>() as f64 / n.max(1.0);
    let df: Vec<f64> = (0..sorgu.len()).map(|i| belge.iter().filter(|b| b.0[i] > 0).count() as f64).collect();
    let mut p: Vec<(f64, usize)> = Vec::new();
    for (j, (tf, uz)) in belge.iter().enumerate() {
        let mut s = 0.0;
        for (i, (_, qn)) in sorgu.iter().enumerate() {
            if tf[i] > 0 {
                let t = tf[i] as f64;
                let idf = (1.0 + (n - df[i] + 0.5) / (df[i] + 0.5)).ln();
                s += qn * idf * t * 2.2 / (t + 1.2 * (0.25 + 0.75 * *uz as f64 / ort));
            }
        }
        if s > 0.0 {
            p.push((s, j));
        }
    }
    p.sort_by(|a, b| b.0.total_cmp(&a.0));
    p.into_iter().map(|x| x.1).collect()
}

fn adaylar(sorgu: &[(String, f64)], bolum: &[String], ks: &[Kart], n: usize) -> Vec<(usize, Vec<usize>)> {
    let por: HashMap<&str, usize> = ks.iter().enumerate().map(|(i, k)| (k.ad.as_str(), i)).collect();
    let mut sira: Vec<(&str, f64)> = Vec::new();
    let mut yer: HashMap<&str, usize> = HashMap::new();
    let kart: Vec<&str> = sirala(sorgu, ks).into_iter().map(|i| ks[i].ad.as_str()).collect();
    let bolum: Vec<&str> = bolum.iter().map(String::as_str).collect();
    for (agirlik, liste) in [(1.0, &kart), (RRF_BOLUM, &bolum)] {
        for (i, ad) in liste.iter().enumerate() {
            if por.contains_key(ad) {
                let j = *yer.entry(ad).or_insert_with(|| {
                    sira.push((ad, 0.0));
                    sira.len() - 1
                });
                sira[j].1 += agirlik / (60 + i) as f64;
            }
        }
    }
    sira.sort_by(|a, b| b.1.total_cmp(&a.1));
    let mut gruplar: Vec<(usize, Vec<usize>)> = Vec::new();
    let mut ana: HashMap<String, usize> = HashMap::new();
    for (ad, _) in sira {
        let k = por[ad];
        let t = ailesiz(ad);
        if let Some(&g) = ana.get(&t) {
            gruplar[g].1.push(k);
        } else {
            ana.insert(t, gruplar.len());
            gruplar.push((k, vec![]));
        }
        if gruplar.len() >= n {
            break;
        }
    }
    gruplar
}

fn md_topla(d: &Path, o: &mut Vec<PathBuf>) {
    let Ok(l) = std::fs::read_dir(d) else { return };
    for e in l.flatten() {
        let y = e.path();
        if e.file_type().is_ok_and(|t| t.is_dir()) {
            md_topla(&y, o);
        } else if y.extension().is_some_and(|x| x.eq_ignore_ascii_case("md")) {
            o.push(y);
        }
    }
}

fn ajanlar(kok: &Path) -> Vec<Kart> {
    let mut l = Vec::new();
    md_topla(&kok.join("ajanlar"), &mut l);
    l.sort_by_cached_key(|y| y.components().map(|p| p.as_os_str().to_string_lossy().to_lowercase()).collect::<Vec<_>>());
    let ad = Regex::new(r"(?m)^name:\s*(.+)$").unwrap();
    let ne = Regex::new(r"(?m)^description:\s*(.+)$").unwrap();
    let okunan: Vec<Option<(String, String)>> = l
        .par_iter()
        .map(|y| {
            let ust: String = gecerli_utf8(&std::fs::read(y).ok()?).chars().take(3000).collect();
            let a = ad.captures(&ust)?[1].trim().to_string();
            Some((a, ne.captures(&ust).map(|m| m[1].trim().to_string()).unwrap_or_default()))
        })
        .collect();
    let mut var = HashSet::new();
    okunan
        .into_iter()
        .flatten()
        .filter(|(a, _)| var.insert(a.clone()))
        .map(|(a, n)| Kart { metin: format!("{n}    {n}"), ad: a, tur: "ajan".into(), birlikte: vec![] })
        .collect()
}

fn kartlar(kok: &Path) -> Vec<(String, Vec<Kart>)> {
    let ham_metin = gecerli_utf8(&std::fs::read(kok.join("docs/arac-kart/kart.jsonl")).unwrap_or_default());
    let satirlar: Vec<&str> = ham_metin
        .split(['\n', '\x0b', '\x0c', '\x1c', '\x1d', '\x1e', '\u{85}', '\u{2028}', '\u{2029}'])
        .collect();
    let hepsi: Vec<Option<Kart>> = satirlar
        .par_iter()
        .map(|s| {
            let Ok(Value::Object(o)) = serde_json::from_str::<Value>(s) else { return None };
            let ne = alan(&o, "ne");
            Some(Kart {
                metin: format!("{ne} {} {} {} {ne}", alan(&o, "tetik"), alan(&o, "ne_zaman"), alan(&o, "ba")),
                ad: alan(&o, "ad"),
                tur: alan(&o, "tur"),
                birlikte: o.get("birlikte").and_then(Value::as_array).map(|l| l.iter().filter_map(Value::as_str).map(str::to_string).collect()).unwrap_or_default(),
            })
        })
        .collect();
    let mut ks: Vec<(String, Vec<Kart>)> = Vec::new();
    for k in hepsi.into_iter().flatten() {
        match ks.iter_mut().find(|t| t.0 == k.tur) {
            Some(t) => t.1.push(k),
            None => ks.push((k.tur.clone(), vec![k])),
        }
    }
    if !ks.iter().any(|t| t.0 == "ajan") {
        ks.push(("ajan".into(), vec![]));
    }
    let t = ks.iter_mut().find(|t| t.0 == "ajan").unwrap();
    let var: HashSet<String> = t.1.iter().map(|k| ham(&k.ad).to_string()).collect();
    t.1.extend(ajanlar(kok).into_iter().filter(|a| !var.contains(&a.ad)));
    ks
}

fn sec(metin: &str, kok: &Path, z: &Sozluk) -> Vec<(&'static str, Vec<String>, Vec<String>)> {
    let (ks, bolum) = rayon::join(|| kartlar(kok), || bolum_adaylari(&kok.join(".kos/arac-kart/bolum.db"), metin, z));
    let sorgu: Vec<(String, f64)> = genislet(metin, z).into_iter().filter(|(w, _)| !z.durak.contains(w.as_str())).collect();
    let bos = Vec::new();
    let al = |t: &str| ks.iter().find(|x| x.0 == t).map(|x| &x.1).unwrap_or(&bos);
    let mut c: Vec<(&'static str, Vec<String>, Vec<String>)> = KOTA
        .par_iter()
        .map(|&(tur, on, aday)| {
            let k = al(tur);
            let gr = adaylar(&sorgu, &bolum, k, aday);
            let ad: Vec<String> = gr.iter().map(|g| ham(&k[g.0].ad).to_string()).collect();
            let kopya = gr.iter().flat_map(|g| g.1.iter().map(|&i| ham(&k[i].ad).to_string()));
            let kes = on.min(ad.len());
            (tur, ad[..kes].to_vec(), tekil(ad[kes..].iter().cloned().chain(kopya).collect()))
        })
        .collect();
    let dep = al("skill").iter().map(|k| ham(&k.ad).to_string()).filter(|a| a.starts_with("departman-"));
    c[0].2 = tekil(dep.chain(c[0].2.iter().cloned()).collect());
    let ui = r"(?i)\b(u[iıİ]|ux|css|react)\b|\b(s[iıİ]te|sayfa|land[iıİ]ng|frontend|aray[uü]z|tasar[iıİ]m)|\bweb uygulama";
    if Regex::new(ui).unwrap().is_match(metin) {
        c[0].1 = tekil(UI_KUME.iter().map(|s| s.to_string()).chain(c[0].1.iter().cloned()).collect());
    }
    let var: HashMap<&str, &Kart> = ks.iter().flat_map(|t| t.1.iter()).map(|k| (ham(&k.ad), k)).collect();
    for t in 0..c.len() {
        for ad in c[t].1.iter().take(2).cloned().collect::<Vec<_>>() {
            for b in var.get(ad.as_str()).map(|k| k.birlikte.as_slice()).unwrap_or_default() {
                let hb = ham(b);
                if let Some(h) = var.get(hb) {
                    if let Some(x) = c.iter_mut().find(|x| x.0 == h.tur) {
                        if !x.1.iter().any(|a| a == hb) {
                            x.2.push(hb.to_string());
                        }
                    }
                }
            }
        }
    }
    c
}

fn kok_bul() -> PathBuf {
    if let Some(k) = std::env::var_os("IS_SEC_KOK") {
        return k.into();
    }
    let var = |y: &Path| y.join("docs/arac-kart/kart.jsonl").exists();
    let aday = [std::env::current_exe().ok(), std::env::current_dir().ok(), Some(PathBuf::from(env!("CARGO_MANIFEST_DIR")))];
    for a in aday.into_iter().flatten() {
        if let Some(k) = a.ancestors().find(|y| var(y)) {
            return k.to_path_buf();
        }
    }
    PathBuf::from(".")
}

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let Some(metin) = a.first() else {
        println!("is-sec \"<iş metni>\" [--json | --mcp | --yalniz-mcp [n]]");
        return;
    };
    let ham_es: Vec<(String, String)> = serde_json::from_str(include_str!("es.json")).unwrap();
    let z = Sozluk { es: ham_es, durak: DURAK.split(' ').collect() };
    let kok = kok_bul();
    let bayrak = |b: &str| a.iter().any(|x| x == b);
    let mut c = String::new();
    if let Some(i) = a.iter().position(|x| x == "--yalniz-mcp") {
        let n = a.get(i + 1).and_then(|x| x.parse().ok()).unwrap_or(4);
        let (ks, bolum) = rayon::join(|| kartlar(&kok), || bolum_adaylari(&kok.join(".kos/arac-kart/bolum.db"), metin, &z));
        let sorgu: Vec<(String, f64)> = genislet(metin, &z).into_iter().filter(|(w, _)| !z.durak.contains(w.as_str())).collect();
        if let Some((_, k)) = ks.iter().find(|t| t.0 == "mcp") {
            c = adaylar(&sorgu, &bolum, k, n).iter().map(|g| ham(&k[g.0].ad)).collect::<Vec<_>>().join(" ");
        }
    } else {
        let s = sec(metin, &kok, &z);
        if bayrak("--mcp") {
            let m = &s[2];
            c = m.1.iter().chain(&m.2).cloned().collect::<Vec<_>>().join(" ");
        } else if bayrak("--json") {
            let mut o = Map::new();
            o.insert("cekirdek".into(), json!(CEKIRDEK));
            for (t, on, aday) in &s {
                o.insert(t.to_string(), json!({"on": on, "aday": aday}));
            }
            let mut b = Vec::new();
            let mut y = serde_json::Serializer::with_formatter(&mut b, serde_json::ser::PrettyFormatter::with_indent(b" "));
            serde::Serialize::serialize(&Value::Object(o), &mut y).unwrap();
            c = String::from_utf8(b).unwrap();
        } else {
            c = s.iter().map(|(t, on, aday)| format!("{t}: {}  (+{} aday)", on.join(" · "), aday.len())).collect::<Vec<_>>().join("\n");
        }
    }
    let _ = writeln!(std::io::stdout(), "{c}");
}
