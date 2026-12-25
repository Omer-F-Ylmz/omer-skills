#![cfg_attr(windows, windows_subsystem = "windows")]
use serde::{Deserialize, Serialize};
use serde_json::value::RawValue;
use serde_json::{Value, json};
use std::collections::{BTreeMap, HashMap};
use std::io::{BufRead, BufReader, Write};
use std::path::PathBuf;
use std::process::{Child, Command, Stdio};
use std::sync::mpsc::{Receiver, Sender, channel};
use std::sync::{Arc, Mutex, MutexGuard};
use std::thread;
use std::time::{Duration, Instant};

#[derive(Deserialize)]
struct Zarf<'a> {
    #[serde(borrow, default)]
    id: Option<&'a RawValue>,
    #[serde(default)]
    method: Option<String>,
    #[serde(borrow, default)]
    params: Option<&'a RawValue>,
    #[serde(borrow, default)]
    result: Option<&'a RawValue>,
    #[serde(borrow, default)]
    error: Option<&'a RawValue>,
}

#[derive(Serialize, Deserialize, Default, Clone)]
struct Kayit {
    init: Option<Box<RawValue>>,
    #[serde(default)]
    liste: BTreeMap<String, Box<RawValue>>,
    #[serde(default)]
    yok: BTreeMap<String, Box<RawValue>>,
}

#[derive(Serialize, Deserialize, Default)]
struct Onbellek {
    komut: Vec<String>,
    #[serde(default)]
    istemci: BTreeMap<String, Kayit>,
}

struct Ayar {
    ad: String,
    bos: Duration,
    acilis: Duration,
    agac: bool,
    komut: Vec<String>,
}

struct Cocuk {
    yaz: Sender<Vec<u8>>,
    surec: Child,
    #[cfg(windows)]
    is: Option<win32job::Job>,
}

enum Hal {
    Kapali,
    Aciliyor(Vec<Vec<u8>>),
    Acik,
}

struct Durum {
    hal: Hal,
    cocuk: Option<Cocuk>,
    nesil: u64,
    sayac: u64,
    ic: HashMap<String, Sender<Result<Box<RawValue>, String>>>,
    bekleyen: HashMap<String, (String, bool)>,
    son: Instant,
    init: Option<Box<RawValue>>,
    istemci: String,
    seviye: Option<Box<RawValue>>,
    kayit: Kayit,
}

struct Bekci {
    a: Ayar,
    d: Mutex<Durum>,
    cikis: Mutex<std::io::Stdout>,
}

const LISTELER: [&str; 4] = [
    "tools/list",
    "resources/list",
    "resources/templates/list",
    "prompts/list",
];

fn kok() -> PathBuf {
    std::env::var_os("MCP_TEMBEL_DIZIN")
        .map(PathBuf::from)
        .or_else(|| std::env::var_os("LOCALAPPDATA").map(|p| PathBuf::from(p).join("mcp-tembel")))
        .unwrap_or_else(std::env::temp_dir)
}

fn ozet(s: &str) -> String {
    let h = s.bytes().fold(0xcbf2_9ce4_8422_2325_u64, |h, b| {
        (h ^ u64::from(b)).wrapping_mul(0x0100_0000_01b3)
    });
    format!("{h:016x}")
}

fn dizi_adi(yontem: &str) -> &'static str {
    match yontem {
        "tools/list" => "tools",
        "resources/list" => "resources",
        "prompts/list" => "prompts",
        _ => "resourceTemplates",
    }
}

impl Bekci {
    fn kilit(&self) -> MutexGuard<'_, Durum> {
        self.d
            .lock()
            .unwrap_or_else(std::sync::PoisonError::into_inner)
    }

    fn istemciye(&self, satir: &[u8]) {
        let mut c = self
            .cikis
            .lock()
            .unwrap_or_else(std::sync::PoisonError::into_inner);
        let _ = c.write_all(satir);
        if !satir.ends_with(b"\n") {
            let _ = c.write_all(b"\n");
        }
        let _ = c.flush();
    }

    fn yanit(&self, id: &str, alan: &str, govde: &str) {
        self.istemciye(
            format!("{{\"jsonrpc\":\"2.0\",\"id\":{id},\"{alan}\":{govde}}}").as_bytes(),
        );
    }

    fn hata(&self, id: &str, metin: &str) {
        let g = json!({"code": -32000, "message": format!("{}: {metin}", self.a.ad)});
        self.yanit(id, "error", &g.to_string());
    }

    fn gunluk(&self, m: &str) {
        let s = std::time::SystemTime::now()
            .duration_since(std::time::UNIX_EPOCH)
            .map_or(0, |t| t.as_secs());
        if let Ok(mut f) = std::fs::OpenOptions::new()
            .create(true)
            .append(true)
            .open(kok().join("gunluk.log"))
        {
            let _ = writeln!(f, "{s}\t{}\t{m}", self.a.ad);
        }
    }

    fn onbellek_yolu(&self) -> PathBuf {
        kok().join(format!("{}.json", self.a.ad))
    }

    fn onbellek_oku(&self) -> Onbellek {
        std::fs::read(self.onbellek_yolu())
            .ok()
            .and_then(|b| serde_json::from_slice::<Onbellek>(&b).ok())
            .filter(|o| o.komut == self.a.komut)
            .unwrap_or_else(|| Onbellek {
                komut: self.a.komut.clone(),
                istemci: BTreeMap::new(),
            })
    }

    fn onbellek_yaz(&self, istemci: &str, k: &Kayit) {
        let mut o = self.onbellek_oku();
        o.istemci.insert(istemci.to_owned(), k.clone());
        let yol = self.onbellek_yolu();
        let gecici = yol.with_extension(format!("{}.tmp", std::process::id()));
        if let Ok(b) = serde_json::to_vec(&o)
            && std::fs::write(&gecici, b).is_ok()
            && std::fs::rename(&gecici, &yol).is_err()
        {
            let _ = std::fs::remove_file(&gecici);
        }
    }

    fn baslat(self: &Arc<Self>, d: &mut Durum, sebep: &str) -> Result<(), String> {
        let mut k = Command::new(&self.a.komut[0]);
        k.args(&self.a.komut[1..])
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .stderr(Stdio::inherit());
        #[cfg(windows)]
        std::os::windows::process::CommandExt::creation_flags(&mut k, 0x0800_0000);
        let mut surec = k.spawn().map_err(|e| format!("sunucu başlamadı: {e}"))?;
        let (Some(mut girdi), Some(cikti)) = (surec.stdin.take(), surec.stdout.take()) else {
            return Err("sunucu boruları açılamadı".into());
        };
        #[cfg(windows)]
        let is = self.a.agac.then(|| {
            use std::os::windows::io::AsRawHandle;
            let mut s = win32job::ExtendedLimitInfo::new();
            s.limit_kill_on_job_close();
            let j = win32job::Job::create_with_limit_info(&s).ok()?;
            j.assign_process(surec.as_raw_handle() as isize).ok()?;
            Some(j)
        });
        let (yaz, al): (Sender<Vec<u8>>, Receiver<Vec<u8>>) = channel();
        thread::spawn(move || {
            for m in al {
                if girdi.write_all(&m).and_then(|()| girdi.flush()).is_err() {
                    break;
                }
            }
        });
        d.nesil += 1;
        let (b, n) = (Arc::clone(self), d.nesil);
        thread::spawn(move || b.cocuk_oku(BufReader::new(cikti), n));
        self.gunluk(&format!("açıldı pid {} · {sebep}", surec.id()));
        d.cocuk = Some(Cocuk {
            yaz,
            surec,
            #[cfg(windows)]
            is: is.flatten(),
        });
        d.son = Instant::now();
        Ok(())
    }

    fn cocuga(d: &Durum, m: Vec<u8>) {
        if let Some(c) = &d.cocuk {
            let mut m = m;
            if !m.ends_with(b"\n") {
                m.push(b'\n');
            }
            let _ = c.yaz.send(m);
        }
    }

    fn ic_istek(
        &self,
        yontem: &str,
        params: &str,
        sure: Duration,
    ) -> Result<Box<RawValue>, String> {
        let (g, al) = channel();
        {
            let mut d = self.kilit();
            d.sayac += 1;
            let id = format!("\"tembel-{}\"", d.sayac);
            Self::cocuga(&d, format!("{{\"jsonrpc\":\"2.0\",\"id\":{id},\"method\":\"{yontem}\",\"params\":{params}}}").into_bytes());
            d.ic.insert(id, g);
        }
        al.recv_timeout(sure)
            .unwrap_or_else(|_| Err(format!("{yontem} yanıtı gelmedi")))
    }

    fn uyandir(self: Arc<Self>, sebep: &str) {
        let (init, sonuc) = {
            let mut d = self.kilit();
            let i = d
                .init
                .as_ref()
                .map_or_else(|| "{}".to_owned(), |p| p.get().to_owned());
            let s = self.baslat(&mut d, sebep);
            (i, s)
        };
        let sonuc = sonuc.and_then(|()| self.ic_istek("initialize", &init, self.a.acilis));
        let mut d = self.kilit();
        let Hal::Aciliyor(kuyruk) = std::mem::replace(&mut d.hal, Hal::Kapali) else {
            return;
        };
        if let Err(e) = sonuc {
            let bekleyen: Vec<String> = d.bekleyen.drain().map(|(k, _)| k).collect();
            let c = d.cocuk.take();
            d.nesil += 1;
            drop(d);
            Self::kapat(c, Duration::ZERO);
            for id in bekleyen {
                self.hata(&id, &e);
            }
            return;
        }
        Self::cocuga(
            &d,
            b"{\"jsonrpc\":\"2.0\",\"method\":\"notifications/initialized\"}".to_vec(),
        );
        if let Some(p) = &d.seviye {
            let m = format!(
                "{{\"jsonrpc\":\"2.0\",\"id\":\"tembel-seviye\",\"method\":\"logging/setLevel\",\"params\":{}}}",
                p.get()
            );
            Self::cocuga(&d, m.into_bytes());
        }
        for m in kuyruk {
            Self::cocuga(&d, m);
        }
        d.hal = Hal::Acik;
        drop(d);
        self.tazele();
    }

    fn tum_liste(&self, yontem: &str) -> Result<Box<RawValue>, String> {
        let ilk = self.ic_istek(yontem, "{}", self.a.acilis)?;
        let mut v: Value = serde_json::from_str(ilk.get()).map_err(|e| e.to_string())?;
        if v.get("nextCursor").is_none_or(Value::is_null) {
            return Ok(ilk);
        }
        while let Some(i) = v.get("nextCursor").filter(|x| !x.is_null()).cloned() {
            let s = self.ic_istek(yontem, &json!({"cursor": i}).to_string(), self.a.acilis)?;
            let mut s: Value = serde_json::from_str(s.get()).map_err(|e| e.to_string())?;
            let yeni = s.get_mut(dizi_adi(yontem)).map(Value::take);
            if let (Some(Value::Array(y)), Some(Value::Array(e))) =
                (yeni, v.get_mut(dizi_adi(yontem)))
            {
                e.extend(y);
            }
            v["nextCursor"] = s.get("nextCursor").cloned().unwrap_or(Value::Null);
        }
        if let Some(o) = v.as_object_mut() {
            o.remove("nextCursor");
        }
        RawValue::from_string(v.to_string()).map_err(|e| e.to_string())
    }

    fn tazele(&self) {
        let (istemci, eski) = {
            let d = self.kilit();
            (d.istemci.clone(), d.kayit.clone())
        };
        let mut yeni = eski.clone();
        let mut degisen = Vec::new();
        for (y, onceki) in &eski.liste {
            let Ok(s) = self.tum_liste(y) else { continue };
            let ayni = serde_json::from_str::<Value>(s.get()).ok()
                == serde_json::from_str::<Value>(onceki.get()).ok();
            if !ayni {
                degisen.push(y.clone());
                yeni.liste.insert(y.clone(), s);
            }
        }
        if degisen.is_empty() {
            return;
        }
        self.kilit().kayit = yeni.clone();
        self.onbellek_yaz(&istemci, &yeni);
        self.gunluk(&format!("liste değişti {}", degisen.join(" ")));
        let yetki: Value = yeni
            .init
            .as_ref()
            .and_then(|i| serde_json::from_str(i.get()).ok())
            .unwrap_or_default();
        for y in degisen {
            let tur = y.split('/').next().unwrap_or_default();
            if yetki["capabilities"][tur]["listChanged"] == Value::Bool(true) {
                self.istemciye(
                    format!(
                        "{{\"jsonrpc\":\"2.0\",\"method\":\"notifications/{tur}/list_changed\"}}"
                    )
                    .as_bytes(),
                );
            }
        }
    }

    fn cocuk_oku(&self, mut oku: impl BufRead, nesil: u64) {
        let mut s = Vec::new();
        loop {
            s.clear();
            if !matches!(oku.read_until(b'\n', &mut s), Ok(n) if n > 0) {
                break;
            }
            if !matches!(
                s.iter().find(|b| !b.is_ascii_whitespace()),
                Some(b'{' | b'[')
            ) {
                continue;
            }
            let Ok(z) = serde_json::from_slice::<Zarf>(&s) else {
                self.istemciye(&s);
                continue;
            };
            let (Some(id), None) = (z.id, &z.method) else {
                self.istemciye(&s);
                continue;
            };
            if id.get().starts_with("\"tembel-") {
                let g = self.kilit().ic.remove(id.get());
                if let Some(g) = g {
                    let _ = g.send(z.result.map_or_else(
                        || {
                            Err(z
                                .error
                                .map_or_else(|| "boş yanıt".to_owned(), |e| e.get().to_owned()))
                        },
                        |r| Ok(r.to_owned()),
                    ));
                }
                continue;
            }
            let yazilacak = {
                let mut d = self.kilit();
                d.son = Instant::now();
                match (d.bekleyen.remove(id.get()), z.result) {
                    (Some((y, false)), Some(r)) if y == "initialize" => {
                        d.kayit.init = Some(r.to_owned());
                        Some((d.istemci.clone(), d.kayit.clone()))
                    }
                    (Some((y, false)), Some(r))
                        if LISTELER.contains(&y.as_str()) && !sayfali(r) =>
                    {
                        let ayni = d.kayit.liste.get(&y).is_some_and(|e| e.get() == r.get());
                        d.kayit.liste.insert(y, r.to_owned());
                        (!ayni).then(|| (d.istemci.clone(), d.kayit.clone()))
                    }
                    (Some((y, _)), None)
                        if y == "server/discover" || z.error.is_some_and(bilinmiyor) =>
                    {
                        let e = z.error.map(ToOwned::to_owned);
                        d.kayit.yok.extend(e.map(|e| (y, e)));
                        Some((d.istemci.clone(), d.kayit.clone()))
                    }
                    _ => None,
                }
            };
            self.istemciye(&s);
            if let Some((i, k)) = yazilacak
                && (k.init.is_some() || i.is_empty())
            {
                self.onbellek_yaz(&i, &k);
            }
        }
        let mut d = self.kilit();
        if d.nesil != nesil {
            return;
        }
        d.ic.clear();
        if matches!(d.hal, Hal::Aciliyor(_)) {
            return;
        }
        d.hal = Hal::Kapali;
        let c = d.cocuk.take();
        let b: Vec<String> = d.bekleyen.drain().map(|(k, _)| k).collect();
        drop(d);
        self.gunluk("sunucu kendisi kapandı");
        Self::kapat(c, Duration::ZERO);
        for id in b {
            self.hata(
                &id,
                "sunucu beklenmedik biçimde kapandı; sonraki çağrıda yeniden açılır",
            );
        }
    }

    fn kapat(c: Option<Cocuk>, sure: Duration) {
        let Some(c) = c else { return };
        let Cocuk {
            yaz,
            mut surec,
            #[cfg(windows)]
            is,
        } = c;
        drop(yaz);
        let t = Instant::now();
        while t.elapsed() < sure && matches!(surec.try_wait(), Ok(None)) {
            thread::sleep(Duration::from_millis(50));
        }
        let _ = surec.kill();
        #[cfg(windows)]
        drop(is);
        let _ = surec.wait();
    }

    fn istemciden(self: &Arc<Self>, s: Vec<u8>) {
        if s.iter().all(u8::is_ascii_whitespace) {
            return;
        }
        let Ok(z) = serde_json::from_slice::<Zarf>(&s) else {
            return self.ilet(s, None);
        };
        let y = z.method.as_deref().unwrap_or_default();
        let Some(id) = z.id.map(RawValue::get) else {
            let mut d = self.kilit();
            if y == "notifications/cancelled"
                && let Some(p) = z
                    .params
                    .and_then(|p| serde_json::from_str::<Value>(p.get()).ok())
            {
                d.bekleyen.remove(&p["requestId"].to_string());
            }
            match &mut d.hal {
                Hal::Acik => Self::cocuga(&d, s),
                Hal::Aciliyor(k) if y != "notifications/initialized" => k.push(s),
                _ => {}
            }
            return;
        };
        if z.method.is_none() {
            let d = self.kilit();
            return Self::cocuga(&d, s);
        }
        if y == "ping" {
            return self.yanit(id, "result", "{}");
        }
        let mut hatali = false;
        let kayitli = {
            let mut d = self.kilit();
            if y == "initialize" {
                d.init = z.params.map(ToOwned::to_owned);
                let p: Value = z
                    .params
                    .and_then(|p| serde_json::from_str(p.get()).ok())
                    .unwrap_or_default();
                d.istemci = ozet(&format!("{}{}", p["protocolVersion"], p["capabilities"]));
                d.kayit = self
                    .onbellek_oku()
                    .istemci
                    .remove(&d.istemci)
                    .unwrap_or_default();
            }
            let sayfa = z.params.is_some_and(|p| p.get().contains("\"cursor\""));
            match (&d.hal, y) {
                (Hal::Acik, _) => None,
                _ if d.kayit.yok.contains_key(y) => {
                    hatali = true;
                    d.kayit.yok.get(y).cloned()
                }
                (_, "initialize") => d.kayit.init.clone(),
                (_, "logging/setLevel") => {
                    d.seviye = z.params.map(ToOwned::to_owned);
                    RawValue::from_string("{}".into()).ok()
                }
                _ if !sayfa => d.kayit.liste.get(y).cloned(),
                _ => None,
            }
        };
        if let Some(k) = kayitli {
            return self.yanit(id, if hatali { "error" } else { "result" }, k.get());
        }
        let b = (
            id.to_owned(),
            y.to_owned(),
            z.params.is_some_and(|p| p.get().contains("\"cursor\"")),
        );
        self.ilet(s, Some(b));
    }

    fn ilet(self: &Arc<Self>, s: Vec<u8>, b: Option<(String, String, bool)>) {
        let mut d = self.kilit();
        d.son = Instant::now();
        let sebep = b.as_ref().map(|b| b.1.clone()).unwrap_or_default();
        let ilk = sebep == "initialize" || d.init.is_none();
        let kimlik = b.as_ref().map(|b| b.0.clone());
        if let Some((id, y, c)) = b {
            d.bekleyen.insert(id, (y, c));
        }
        match &mut d.hal {
            Hal::Acik => Self::cocuga(&d, s),
            Hal::Aciliyor(k) => k.push(s),
            Hal::Kapali if ilk => match self.baslat(&mut d, &sebep) {
                Ok(()) => {
                    d.hal = Hal::Acik;
                    Self::cocuga(&d, s);
                }
                Err(e) => {
                    d.bekleyen.clear();
                    drop(d);
                    if let Some(id) = kimlik {
                        self.hata(&id, &e);
                    }
                }
            },
            Hal::Kapali => {
                d.hal = Hal::Aciliyor(vec![s]);
                let k = Arc::clone(self);
                thread::spawn(move || k.uyandir(&sebep));
            }
        }
    }

    fn bos_bekcisi(&self) {
        let aralik = (self.a.bos / 10).clamp(Duration::from_millis(500), Duration::from_secs(20));
        loop {
            thread::sleep(aralik);
            let mut d = self.kilit();
            if matches!(d.hal, Hal::Acik)
                && d.bekleyen.is_empty()
                && d.ic.is_empty()
                && d.son.elapsed() > self.a.bos
                && d.kayit.init.is_some()
            {
                d.hal = Hal::Kapali;
                d.nesil += 1;
                let c = d.cocuk.take();
                drop(d);
                self.gunluk("boşta kaldı, kapandı");
                Self::kapat(c, Duration::from_secs(3));
            }
        }
    }
}

fn bilinmiyor(e: &RawValue) -> bool {
    serde_json::from_str::<Value>(e.get()).is_ok_and(|v| v["code"] == -32601)
}

fn sayfali(r: &RawValue) -> bool {
    r.get().contains("\"nextCursor\"")
        && serde_json::from_str::<Value>(r.get())
            .is_ok_and(|v| v.get("nextCursor").is_some_and(|n| !n.is_null()))
}

fn ayar() -> Option<Ayar> {
    let mut a = Ayar {
        ad: String::new(),
        bos: Duration::from_secs(900),
        acilis: Duration::from_secs(180),
        agac: true,
        komut: Vec::new(),
    };
    let mut g = std::env::args().skip(1);
    while let Some(x) = g.next() {
        match x.as_str() {
            "--ad" => a.ad = g.next()?,
            "--bos" => a.bos = Duration::from_secs(g.next()?.parse().ok()?),
            "--acilis" => a.acilis = Duration::from_secs(g.next()?.parse().ok()?),
            "--agacsiz" => a.agac = false,
            "--" => a.komut = g.by_ref().collect(),
            _ => return None,
        }
    }
    let temiz = !a.ad.is_empty()
        && a.ad
            .chars()
            .all(|c| c.is_ascii_alphanumeric() || "-_.".contains(c));
    (temiz && !a.komut.is_empty()).then_some(a)
}

fn main() {
    let Some(a) = ayar() else {
        eprintln!(
            "mcp-tembel --ad <ad> [--bos <sn, 0: kapatma>] [--acilis <sn>] [--agacsiz] -- <komut> [argümanlar]"
        );
        std::process::exit(2);
    };
    let _ = std::fs::create_dir_all(kok());
    let bos = a.bos;
    let b = Arc::new(Bekci {
        a,
        d: Mutex::new(Durum {
            hal: Hal::Kapali,
            cocuk: None,
            nesil: 0,
            sayac: 0,
            ic: HashMap::new(),
            bekleyen: HashMap::new(),
            son: Instant::now(),
            init: None,
            istemci: String::new(),
            seviye: None,
            kayit: Kayit::default(),
        }),
        cikis: Mutex::new(std::io::stdout()),
    });
    b.kilit().kayit = b.onbellek_oku().istemci.remove("").unwrap_or_default();
    if !bos.is_zero() {
        let k = Arc::clone(&b);
        thread::spawn(move || k.bos_bekcisi());
    }
    let mut g = std::io::stdin().lock();
    loop {
        let mut s = Vec::new();
        if !matches!(g.read_until(b'\n', &mut s), Ok(n) if n > 0) {
            break;
        }
        b.istemciden(s);
    }
    let c = b.kilit().cocuk.take();
    Bekci::kapat(c, Duration::from_secs(3));
}
