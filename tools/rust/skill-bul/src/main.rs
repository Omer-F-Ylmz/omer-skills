use rayon::prelude::*;
use std::collections::{HashMap, HashSet};
use std::fmt::Write as _;
use std::path::{Path, PathBuf};

const ES: &str = include_str!("es.txt");
const DURAK: &str = "the a an and or of to in on for with from by is are be this that it as at your you use when used skill skills any all into using via not do does how what which user asks wants bir ve ile icin bu su o da de mi mu ne nasil gibi daha en cok az her sey yap yapmak et etmek olan olarak bana benim bizim lazim istiyorum";

struct Kayit {
    ad: String,
    aciklama: String,
    yol: String,
}

fn sade(s: &str) -> String {
    s.chars()
        .flat_map(char::to_lowercase)
        .filter(|c| *c != '\u{307}')
        .map(|c| match c {
            'ı' | 'î' | 'í' => 'i',
            'ş' => 's',
            'ç' => 'c',
            'ğ' => 'g',
            'ö' => 'o',
            'ü' | 'û' => 'u',
            'â' | 'á' => 'a',
            'é' => 'e',
            _ => c,
        })
        .collect()
}

fn kok(w: &str) -> String {
    let mut w = w.to_owned();
    if w.is_ascii() && w.len() > 4 {
        for (e, y) in [
            ("ations", "at"),
            ("ation", "at"),
            ("ings", ""),
            ("ing", ""),
            ("ies", "y"),
            ("ers", "er"),
            ("ed", ""),
            ("es", ""),
            ("s", ""),
        ] {
            if w.ends_with(e) && w.len() - e.len() >= 3 && !w.ends_with("ss") {
                w.truncate(w.len() - e.len());
                w.push_str(y);
                break;
            }
        }
        if w.len() > 4 && w.ends_with('e') {
            w.pop();
        }
    }
    w
}

fn sozcukler(s: &str) -> Vec<String> {
    sade(s)
        .split(|c: char| !c.is_alphanumeric() && c != '#' && c != '+')
        .filter(|w| w.chars().count() > 1)
        .map(kok)
        .collect()
}

fn on_bilgi(yol: &Path) -> Option<Kayit> {
    let t = String::from_utf8_lossy(&std::fs::read(yol).ok()?).replace("\r\n", "\n");
    let klasor = yol.parent()?.file_name()?.to_string_lossy().into_owned();
    let blok = t
        .strip_prefix('\u{feff}')
        .unwrap_or(&t)
        .strip_prefix("---")?
        .split("\n---")
        .next()?
        .to_owned();
    let mut aciklama = String::new();
    let mut icinde = false;
    for s in blok.lines() {
        if let Some(d) = s.strip_prefix("description:") {
            icinde = true;
            let d = d.trim();
            if !matches!(d, ">" | ">-" | "|" | "|-" | ">+" | "|+") {
                aciklama.push_str(d);
            }
        } else if icinde && s.starts_with([' ', '\t']) {
            aciklama.push(' ');
            aciklama.push_str(s.trim());
        } else if icinde && !s.trim().is_empty() {
            break;
        }
    }
    let aciklama = aciklama.trim().trim_matches(['"', '\'']).replace('\t', " ");
    Some(Kayit {
        ad: klasor,
        aciklama,
        yol: yol.to_string_lossy().replace('\\', "/"),
    })
}

fn dizinle(kokler: &[PathBuf], dizin: &Path) -> std::io::Result<usize> {
    let yollar: Vec<PathBuf> = kokler
        .iter()
        .filter_map(|k| std::fs::read_dir(k).ok())
        .flatten()
        .flatten()
        .map(|d| d.path().join("SKILL.md"))
        .collect();
    let mut k: Vec<Kayit> = yollar.par_iter().filter_map(|y| on_bilgi(y)).collect();
    k.sort_by(|a, b| a.ad.cmp(&b.ad).then(a.yol.cmp(&b.yol)));
    let mut c = String::new();
    for x in &k {
        let _ = writeln!(c, "{}\t{}\t{}", x.ad, x.aciklama, x.yol);
    }
    let g = dizin.with_extension("tmp");
    std::fs::write(&g, c)?;
    std::fs::rename(&g, dizin)?;
    Ok(k.len())
}

fn ara(kayitlar: &[Kayit], sorgu: &str, n: usize) -> Vec<(f64, usize)> {
    let durak: HashSet<String> = DURAK.split(' ').map(kok).collect();
    let mut es: HashMap<String, Vec<String>> = HashMap::new();
    for s in ES.lines() {
        if let Some((a, b)) = s.split_once('=') {
            es.entry(kok(a.trim()))
                .or_default()
                .extend(b.split_whitespace().map(kok));
        }
    }
    let mut q: HashMap<String, f64> = HashMap::new();
    for w in sozcukler(sorgu) {
        if durak.contains(&w) {
            continue;
        }
        let mut ekle = |x: &str, a: f64| {
            let e = q.entry(x.to_owned()).or_insert(0.0);
            *e = e.max(a);
        };
        ekle(&w, 1.0);
        let anahtar = es
            .keys()
            .filter(|k| {
                w == **k || (k.len() >= 4 && w.starts_with(k.as_str()) && w.len() - k.len() <= 6)
            })
            .max_by_key(|k| k.len());
        for y in anahtar.and_then(|k| es.get(k)).into_iter().flatten() {
            ekle(y, 0.8);
        }
    }
    let belge: Vec<(HashMap<String, f64>, f64)> = kayitlar
        .par_iter()
        .map(|k| {
            let mut m: HashMap<String, f64> = HashMap::new();
            let (a, b) = (sozcukler(&k.ad), sozcukler(&k.aciklama));
            let boy = a.len() as f64 * 3.0 + b.len() as f64;
            for w in a {
                *m.entry(w).or_default() += 3.0;
            }
            for w in b {
                *m.entry(w).or_default() += 1.0;
            }
            (m, boy)
        })
        .collect();
    let ort = belge.iter().map(|b| b.1).sum::<f64>() / belge.len().max(1) as f64;
    let toplam = belge.len() as f64;
    let idf: HashMap<&String, f64> = q
        .keys()
        .map(|w| {
            let df = belge.par_iter().filter(|b| b.0.contains_key(w)).count() as f64;
            (w, ((toplam - df + 0.5) / (df + 0.5) + 1.0).ln())
        })
        .collect();
    let mut p: Vec<(f64, usize)> = belge
        .par_iter()
        .enumerate()
        .filter_map(|(i, (m, boy))| {
            let mut s = 0.0;
            let mut tutan = 0.0;
            for (w, a) in &q {
                if let Some(tf) = m.get(w) {
                    s += a * idf[w] * tf * 2.2 / (tf + 1.2 * (0.25 + 0.75 * boy / ort));
                    tutan += 1.0;
                }
            }
            (s > 0.0).then_some((s * (1.0 + 0.1 * tutan), i))
        })
        .collect();
    p.sort_by(|a, b| b.0.total_cmp(&a.0).then(a.1.cmp(&b.1)));
    let mut gorulen = HashSet::new();
    p.retain(|(_, i)| gorulen.insert(kayitlar[*i].aciklama.chars().take(90).collect::<String>()));
    p.truncate(n);
    p
}

fn main() {
    let mut a: Vec<String> = std::env::args().skip(1).collect();
    let ev = std::env::var_os("USERPROFILE")
        .or_else(|| std::env::var_os("HOME"))
        .map(PathBuf::from)
        .unwrap_or_default();
    let arsiv = ev.join(".claude/skill-arsiv");
    let dizin = ev.join(".claude/skill-bul/dizin.tsv");
    let _ = dizin.parent().map(std::fs::create_dir_all);
    let mut n = 12;
    if let Some(i) = a.iter().position(|x| x == "-n") {
        n = a.get(i + 1).and_then(|x| x.parse().ok()).unwrap_or(12);
        a.drain(i..(i + 2).min(a.len()));
    }
    if a.first().is_some_and(|x| x == "--dizinle") {
        match dizinle(&[arsiv], &dizin) {
            Ok(k) => println!("{k} skill dizinlendi"),
            Err(e) => println!("dizin yazılamadı: {e}"),
        }
        return;
    }
    if a.is_empty() {
        println!(
            "skill-bul \"<işin TR tarifi + 4-8 İngilizce anahtar sözcük>\" [-n 12]   |   skill-bul --dizinle"
        );
        return;
    }
    let tarih = |p: &Path| std::fs::metadata(p).and_then(|m| m.modified()).ok();
    if tarih(&dizin).is_none() || tarih(&arsiv) > tarih(&dizin) {
        let _ = dizinle(&[arsiv], &dizin);
    }
    let t = std::fs::read_to_string(&dizin).unwrap_or_default();
    let k: Vec<Kayit> = t
        .lines()
        .filter_map(|s| {
            let mut p = s.split('\t');
            Some(Kayit {
                ad: p.next()?.into(),
                aciklama: p.next()?.into(),
                yol: p.next()?.into(),
            })
        })
        .collect();
    let s = ara(&k, &a.join(" "), n);
    if s.is_empty() {
        println!("eşleşme yok; İngilizce eş anlamlılarla yeniden dene");
    }
    for (_, i) in s {
        let x = &k[i];
        let d: String = x.aciklama.chars().take(230).collect();
        println!(
            "{} — {}{}\n  {}",
            x.ad,
            d,
            if x.aciklama.chars().count() > 230 {
                "…"
            } else {
                ""
            },
            x.yol
        );
    }
}
