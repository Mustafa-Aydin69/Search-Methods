# Arama Algoritmaları Simülatörü

Yapay Zekâya Giriş — 3. Proje. UCS, IDS, BDS, A*, SMA* ve RBFS algoritmalarını aynı Romanya yol haritası
üzerinde (Arad → Bucharest) adım adım gösteren masaüstü uygulaması. Python 3.13 + PySide6.

## Çalıştırma

**Hazır exe ile:** `AramaAlgoritmalari.exe` dosyasına çift tıkla. Python kurulu olması gerekmez (Windows 10/11).

**Kaynak koddan:**

```powershell
py -3.13 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python main.py
```

**Testler:** `.venv\Scripts\python -m pytest`

**exe üretmek:** `powershell -ExecutionPolicy Bypass -File build_exe.ps1` → `dist\AramaAlgoritmalari.exe`

## Kullanım

1. Karşılama ekranında **Simülatörü aç**'a bas. **Nasıl çalışır?** kısa bir kılavuz açar.
2. Sağ üstteki menüden algoritmayı seç.
3. `‹` / `›` ile adım adım ilerle ya da **Otomatik oynat**'a bas; adım arası süreyi kaydırıcıyla ayarla.
4. Son adımda sağ alttaki **Algoritma çıktısı** kartında yol, toplam maliyet ve çalışma süresi görünür.
5. **Tümünü çalıştır ve karşılaştır** BDS hariç beş algoritmanın sonucunu tek tabloda açar.

## Kılavuz maddelerinin karşılığı

| Madde | Uygulamada |
|---|---|
| Aynı source, destination, bağlantılar ve maliyetler | Tüm algoritmalar `data/romania.json` dosyasından okunan tek `SearchProblem` üzerinde çalışır. |
| Grafik arayüz | PySide6 masaüstü uygulaması. |
| **A)** Adım adım görselleştirme | Her seçim ve genişletme ayrı adım olarak kaydedilir. Haritada seçilen düğüm sarı, incelenen ardıllar yeşil, fringe'teki düğümler mavi halkalı, genişletilmiş düğümler lacivert; hedefte kesik kırmızı halka var. |
| **B)** Fringe listesi | Her adımda sıralı fringe ve seçimde kullanılan değerler (g, h, f, derinlik) gösterilir. IDS: yığın + derinlik sınırı. BDS: ileri ve geri fringe ayrı ayrı. RBFS: arama yığını (`f_limit` ile) ve bekleyen alternatifler. SMA*: bellek doluluğu ve unutulan düğümler. |
| **C)** Yol ve maliyet | Son adımda bulunan yol ve toplam maliyet yazılır; yol yoksa "Çözüm yok" yazar. |
| **D)** Çalışma süresi | Algoritma animasyonsuz, kayıt yapılmadan çalıştırılarak ölçülür; ekrandaki animasyon kaydın tekrarıdır, bekleme süreleri ölçüme girmez. Tek arama ~0,1 ms sürdüğü için arama 0,2 s boyunca tekrarlanır ve en kararlı ortalama saniye cinsinden gösterilir. |
| Toplu karşılaştırma | BDS hariç beş algoritma; Algoritma / Bulunan yol / Toplam yol maliyeti / Çalışma süresi (s) sütunları. |
| Aynı sezgisel fonksiyon | A*, SMA* ve RBFS'ye aynı `Heuristic` nesnesi (Bucharest'e kuş uçuşu mesafe) verilir; bir test bunu doğrular. |

## Beklenen sonuçlar

| Algoritma | Bulunan yol | Maliyet |
|---|---|---|
| UCS, A*, SMA*, RBFS (ve BDS) | Arad → Sibiu → Rimnicu Vilcea → Pitesti → Bucharest | 418 |
| IDS | Arad → Sibiu → Fagaras → Bucharest | 450 (en az adımlı yol) |

SMA*'ın bellek sınırı 10 düğümdür. Bellek 4'e düşürülürse belleğe sığan en iyi yol olan 450'yi, 3'e düşürülürse çözüm bulamaz; bu davranış testlerle doğrulanır.

## Proje yapısı

```
core/        Graf, problem, sezgisel fonksiyon, adım kaydı, zaman ölçümü (arayüzden bağımsız)
algorithms/  UCS, IDS, BDS, A*, SMA*, RBFS
ui/          Karşılama ekranı, simülatör, harita, fringe paneli, oynatıcı, pencereler
data/        romania.json (şehirler, yollar, kuş uçuşu mesafeler)
tests/       pytest testleri
index.html   Arayüzün ilk tasarım taslağı (HTML)
```

Algoritmalar arayüzü tanımaz; her adımı veri olarak kaydeder, arayüz bu kaydı oynatır.
