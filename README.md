# ⛽ Yakıt ve Şarj Atlası

**Dil / Language:** [Türkçe](#tr) | [English](#en)

---

<a id="tr"></a>

## Türkçe

Türkiye'deki **16.997 akaryakıt ve elektrikli araç şarj istasyonunu** (**8.461 akaryakıt**, **8.536 şarj noktası**) canlı konumuna, gidiş yönüne ve güzergâhına göre listeleyen tek sayfalık web uygulaması. Yolda giderken "bana en yakın istasyon hangisi, hangisi önümde, yolumda hızlı şarj veya LPG var mı?" sorularının cevabını verir.

🌐 **Canlı site:** [https://cisey.github.io/akaryakit-sarj/](https://cisey.github.io/akaryakit-sarj/)

### 29 Aralık 2026 · Seçili filtreler

Ana haritada ve istasyon kartları sayfasında seçili filtreler kaldırılabilir etiket olarak görünür; mevcut temizleme, veri yükleme, konum/rota ve kalıcılık davranışları aynıdır. PWA kabuk önbelleği yenilenir, istasyon verisi değişmez.

### Ne yapar?

- **Canlı konum takibi:** Konumun sürekli izlenir, liste ilerledikçe kendini günceller.
- **📍 Yakın:** İstasyonları mesafeye göre, en yakından başlayarak sıralar.
- **🧭 Önümde:** Gittiğin yönü algılar, sadece önünde kalan istasyonları gösterir. Yön, yaklaşık 30 metre ilerleyince bulunur.
- **🛣️ Güzergâh (yol üstü radar):** Nereye gideceğini yaz, yolun ±1/2/3 km'sindeki istasyonları sırayla ve "kaç km ileride" bilgisiyle listeler. Yolun sağında mı solunda mı olduğunu da yazar. Marka veya özellik seçersen (örneğin sadece LPG veya DC hızlı şarj), o özelliğin 60 km'den uzun süre bulunmadığı yerleri ⚠️ ile uyarır. Konum açıksa çizgi parçaları üzerindeki yaklaşık ilerlemene göre geçtiğin istasyonlar listeden düşer. Kesişim ve geri dönüşlerde ilerlemeyi teyit et.
- **🔍 Keşfet:** Konumdan bağımsız arama. İl ve ilçe seç, istasyon adı/il/ilçe/marka yaz; marka ve özellik filtreleriyle birlikte çalışır. Seçime uyan LPG / şarj / market / yıkama sayısını gösterir. Harita görünümü istasyonları kümeleyerek (yakınlaştırdıkça açılır) tüm Türkiye'yi gösterir.
- **📚 81 İl & 900 İlçe Sayfaları (`rehberler/`):** Üst soldaki **☰** açılır menüsünden tüm illere ve ilçelere özel sabit sayfalara doğrudan ulaşabilir, il/ilçe bazında yakıt & şarj istasyonlarını filtreleyip haritada görebilirsin.
- **Yön oku:** Her istasyonun yanındaki ok, istasyonun sana göre nerede kaldığını gösterir (önünde, sağında, solunda, arkanda).
- **Tahmini varış:** Hızın 10 km/s'in üzerindeyse istasyona kaç dakikada varacağını yazar.
- **Yol tarifi:** Konumu incelemede olmayan kayıt için Google Haritalar’da navigasyon açar; saha/işletme doğruluğu garanti değildir.
- **⚡ Şarj istasyonları:** Akaryakıt istasyonlarının yanında 170 şarj ağının (ZES, Eşarj, Trugo, WAT, Voltrun…) **8.536 şarj noktası** da yer alır. Filtrelerdeki "⛽ Akaryakıt / ⚡ Şarj istasyonları / Hepsi" seçimiyle hangisini görmek istediğini seçersin (varsayılan akaryakıt; şarj verisi yalnızca ihtiyaç duyulduğunda lazy-load ile indirilir). Şarj noktalarının **6.864'ünde (%80+)** **DC hızlı (3.875)** / **AC (3.804)** soket tipi, **5.392'sinde** kW güç bilgisi ve varsa ağın ücret sayfasına bağlantı görünür. Seçtiğin şarj ağı bir sonraki açılışta hatırlanır. **Not:** AC/DC ve kW bilgileri operatör ve konum eşleştirmesiyle derlendiği için tahmini olabilir; yola çıkmadan operatörün uygulamasından teyit et.
- **Filtreler:** Marka, LPG, ⚡ şarj, 🛒 market, 🚿 yıkama, DC hızlı, AC ve mesafe (2 km'den "Tümü"ne). Hepsi modunda yakıt markası yakıtı, şarj ağı şarjı süzer; ortak özelliklerin tamamı her sonuçta aranır. Başarıyla yüklenen seçim sonraki açılışta hatırlanır.
- **Harita görünümü:** İstasyonları marka renkleriyle haritada gösterir. Haritadan bir nokta seçerek o bölgenin çevresine de bakabilirsin.
- **Çevrimdışı çalışır ve ana ekrana eklenir (PWA):** Açılışta yalnızca aktif türün verisi indirilir ve önbelleğe alınır; şarj listesini başarıyla açtığında ve tarayıcı depolamaya izin verdiğinde o da telefonda saklanır. Yeni sürüm aynı doğrulanmış veri baytlarını uyumlu eski önbellekten devralır. İnternet çekmeyen yerde de konumuna en yakın istasyonlar listelenir. Sayfanın üstündeki "📲 Ana ekrana ekle" düğmesiyle uygulama gibi kurulur.
- **Açık / koyu tema.**

### Kapsanan markalar

Akaryakıt: Opet, Petrol Ofisi, Shell, TotalEnergies, Aytemiz, Alpet, Sunpet, M Oil, TPPD, Kadoil — **8.461 istasyon**.

Şarj: 170 şarj ağı (ZES, Eşarj, Trugo, WAT, Voltrun, Sharz.net, Astor ve diğerleri) — **8.536 şarj noktası** (**Toplam 16.997 istasyon**).

### Nasıl kullanılır?

1. Siteyi aç, **"📍 Canlı Konumumu Kullan"** düğmesine dokun.
2. Tarayıcı konum izni isterse **izin ver**.
3. Liste otomatik gelir. Yol tarifi için istasyonun yanındaki **"Yol tarifi"** düğmesine dokun.
4. Marka veya özellik seçmek için **"⚙️ Filtreler"** düğmesini kullan.

Konum izni vermek istemezsen **"🗺️ Haritadan Nokta Seç"** ile haritada bir yere dokunarak da bakabilirsin.

> 💡 En doğru sonuç telefondadır. Bilgisayar tarayıcıları konumu Wi-Fi üzerinden tahmin eder, bu yüzden yaklaşık bir nokta verir ve "Önümde" modu çalışmaz (hareket algılanamaz).

### Dosyalar

| Dosya | Açıklama |
|---|---|
| `index.html` | Uygulamanın kendisi. Açılışta varsayılan olarak yalnızca `istasyonlar_yakit.json` dosyasını okur; şarj seçildiğinde `istasyonlar_sarj.json` dosyasını isteğe bağlı (lazy-load) yükler. |
| `istasyonlar_yakit.json` | 8.461 akaryakıt istasyonunun listesi (~1,1 MB ham / ~211 KB gzip). |
| `istasyonlar_sarj.json` | 170 ağdaki 8.536 elektrikli şarj noktasının listesi; DC/AC, kW ve tarife bağlantısı içerir (~1,6 MB ham / ~249 KB gzip). |
| `sw.js`, `manifest.webmanifest`, `icon-*.png` | Çevrimdışı çalışma ve ana ekrana ekleme için gerekli PWA dosyaları. |
| `hakkinda.html` | Uygulama içi açıklama sayfası. |
| `rehberler/` | 81 il ve 900 ilçe için bağımsız akaryakıt & şarj sayfası, il/ilçe dizini (`index.html`), `dizin.json`, ortak `rehber.css` ve `rehber.js`. |
| `rehber_uret.py` | `istasyonlar_yakit.json` ve `istasyonlar_sarj.json` verisinden `rehberler/`, `sitemap.xml` ve `robots.txt` dosyalarını üreten betik. |
| `temizle_ilce.py` | İl/ilçe adlarını resmi listeye göre normalize eden, yalnız aynı ilin doğrulanabilir adlarını normalize eden, belirsiz kayıtları ayrı inceleme çıktısında koruyan veri hazırlama betiği. |
| `LICENSE` | MIT açık kaynak lisansı. |

### Gizlilik

Yakın, Önümde ve mesafe sıralaması seçilen konumu tarayıcıda işler; uygulama konumu kalıcı olarak saklamaz. Güzergâhı Bul'a bilerek bastığında elle yazdığın yer adları OpenStreetMap Nominatim'e, başlangıç ve varış koordinatları OSRM'ye gider. Başlangıç için konum kutusunu seçersen GPS/haritada seçilmiş nokta OSRM'ye gider; elle başlangıç yazdığında uygulama bu aramada GPS istemez ve GPS'i rota başlangıcı olarak göndermez. Harita karoları OpenStreetMap'e görüntülenen bölgeyi dolaylı olarak gösterebilir. Google Haritalar veya tarife bağlantısına dokunursan ilgili hizmet açılır. Tema ve filtre tercihleri tarayıcıda, doğrulanmış istasyon JSON'ları çevrimdışı önbellekte saklanır.

### Bilinen sınırlar

- **Şarj verisi kısmen eksik olabilir.** Şarj noktalarının ~%80'inde DC/AC soket tipi ve ~%63'ünde güç (kW) bilgisi mevcuttur; kalan kayıtlarda bu alanlar kaynak veride yer almamaktadır.
- **Fiyat bilgisi yok.** Veride anlık akaryakıt/şarj birim fiyatı bulunmadığı için sıralama konuma göre yapılır (şarj istasyonlarında operatör tarife sayfasına bağlantı verilir).
- **Veri sabittir.** Yeni açılan veya kapanan istasyonlar otomatik yansımaz. Veri güncellemesinde iki JSON ile inceleme haritası, bütünlük özeti ve rehberler beraber üretilir; yalnız JSON değiştirmek yeterli değildir.
- **Konum incelemesi:** 58 aynı-koordinatlı farklı il/ilçe grubu (186 kayıt; 9 çok illi grup) mevcut veride işaretli. Kayıtlar Keşfet ve rehberlerde korunur; yol tarifi, harita noktası ve yakın/güzergâh önerileri kapalıdır. Bu, diğer kayıtların fiziksel giriş veya faal işletme teyidi olduğu anlamına gelmez.
- **Çalışma saatleri yok.** İstasyonun açık olup olmadığı bilinmez.
- **Çevrimdışıyken harita karoları gelmez.** Liste çalışır, harita görünümünde zemin görüntüsü olmaz (nokta ve istasyonlar yine de görünür).
- **Güzergâh için internet gerekir.** Yol çizgisi OSRM, yer arama OpenStreetMap Nominatim servisinden alınır.
- **İlk açılış internet ister.** Liste telefona ilk açılışta indirilir.
- Konum özelliği sadece güvenli bağlantıda (`https`) çalışır; GitHub Pages bunu sağlar.

### Veri ve rehber bakımı

- Yeni veri geldiğinde `python konum_inceleme.py --write` ile inceleme işaretleri ve dosya SHA-256 özetini birlikte üret; `--check` CI'da doğrular. Çelişkili konumu yalnız bağımsız kaynakla doğrulanınca değiştir; mevcut veri satırları sırf ortak koordinat yüzünden silinmez.
- `python temizle_ilce.py giris.json ilce.json il.json yeni_yakit.json yeni_sarj.json --review inceleme.json` çıktıları ayrı yeni dosyalarda üretir. Belirsiz il veya ilçe başka ilden doldurulmaz. İnceleme dosyasını değerlendir; eş konumda farklı şarj özellikleri korunur.
- `python rehber_uret.py --output-dir gecici-rehber --source-date 2026-12-09 --generated-date 2026-12-26` yalnız boş geçici dizine üretim yapar. Tarihler örnektir: kaynak tarihi son depo veri güncellemesi (saha teyidi değil), üretim tarihi ayrı belirtilir. Çıktının dosya listesi ve kaynak veri içerikleri testlerle karşılaştırılmadan canlı rehberleri değiştirme; site haritasına doğrulanmamış toplu lastmod yazılmaz.
- İstasyon JSON güncellemesinde aynı veri özetine ait uyumlu eski önbellek korunabilir; özet farklıysa yeni çevrimiçi veri gerekir, uyumsuz/eski listeyle yanlış öneri verilmez.

[26 Aralık bağımsız denetim düzeltmeleri ve kalan veri incelemesi](docs/DENETIM_DUZELTMELERI_2026-12-26.md)

### Teknik not ve Lisans

Tek dosyalık, bağımlılıksız bir HTML/JavaScript uygulamasıdır. Harita için [Leaflet](https://leafletjs.com/) ve [OpenStreetMap](https://www.openstreetmap.org/) kullanılır. Mesafeler kuş uçuşu (haversine) hesaplanır. Proje [MIT Lisansı](LICENSE) ile lisanslanmıştır.

---

<a id="en"></a>

## English

A single-page web application that lists Türkiye's **16,997 fuel and electric vehicle charging stations** (**8,461 fuel stations**, **8,536 charging points**) based on your live location, direction of travel and route. On the road, it answers questions such as "Which station is closest to me, which one is ahead of me, is there fast charging or LPG along my route?"

🌐 **Live site:** [https://cisey.github.io/akaryakit-sarj/](https://cisey.github.io/akaryakit-sarj/)

### 29 December 2026 · Selected filters

On the main map and the station cards page, selected filters appear as removable tags; existing clearing, data loading, location/route and persistence behavior remains the same. The PWA shell cache is refreshed; station data does not change.

### What does it do?

- **Live location tracking:** Your location is tracked continuously, and the list updates as you move.
- **📍 Nearby:** Sorts stations by distance, nearest first.
- **🧭 Ahead of me:** Detects the direction of travel and shows only stations ahead. Direction is determined after moving approximately 30 metres.
- **🛣️ Route (on-route radar):** Enter your destination; stations within ±1/2/3 km of the road are listed in order, with how many kilometres ahead they are. The list also indicates whether the station is on the right or left side of the road. Selecting a brand or feature (e.g., only LPG or DC fast charging) triggers a ⚠️ warning wherever that feature is unavailable for more than 60 km. When location is enabled, stations you have passed are removed from the list based on your approximate progress along the line segments. Confirm your progress at junctions and U-turns.
- **🔍 Discover:** Search independently of your location. Choose a province/district, enter a station name/province/district/brand; works together with brand and feature filters. Shows the number of matching LPG / charging / convenience store / car wash entries. The map shows all of Türkiye using clustered stations (clusters expand as you zoom in).
- **📚 81 province and 900 district pages (`rehberler/`):** From the **☰** dropdown menu at the top left, directly access dedicated static pages for all provinces and districts, and filter and view fuel and charging stations by province/district on the map.
- **Direction arrow:** The arrow beside each station shows where the station is relative to you (ahead, to the right, to the left or behind).
- **Estimated arrival:** If your speed exceeds 10 km/h, shows an estimated number of minutes to reach the station.
- **Directions:** Opens navigation in Google Maps for records not under location review; field verification/business accuracy is not guaranteed.
- **⚡ Charging stations:** Alongside fuel stations there are **8,536 charging points** from 170 charging networks (ZES, Eşarj, Trugo, WAT, Voltrun…). Choose what you want to see using the "⛽ Fuel / ⚡ Charging stations / All" filter (fuel by default; charging data is downloaded only when needed by lazy loading). **6,864 charging points (80%+)** have **DC fast (3,875)** / **AC (3,804)** connector type information, **5,392** have power in kW and, where available, a link to the network's pricing page. Your selected charging network is remembered on the next launch. **Note:** AC/DC and kW information may be estimates because they were compiled by matching operator and location data; verify in the operator's app before travelling.
- **Filters:** Brand, LPG, ⚡ charging, 🛒 convenience store, 🚿 car wash, DC fast, AC and distance (2 km to "All"). In All mode, the fuel brand filters fuel and the charging network filters charging; all common features are required in each result. The successfully loaded selection is remembered on the next launch.
- **Map view:** Shows stations on the map in brand colors. You can also choose a point on the map to explore its surroundings.
- **Works offline and can be added to the home screen (PWA):** On launch, only data for the active type is downloaded and cached; when you successfully open the charging list and the browser permits storage, it is also saved on your phone. New versions inherit the same verified data bytes from a compatible old cache. Even when there is no internet connection, stations closest to your location are listed. Install it like an app with the "📲 Add to home screen" button at the top of the page.
- **Light / dark theme.**

### Covered brands

Fuel: Opet, Petrol Ofisi, Shell, TotalEnergies, Aytemiz, Alpet, Sunpet, M Oil, TPPD, Kadoil — **8,461 stations**.

Charging: 170 charging networks (ZES, Eşarj, Trugo, WAT, Voltrun, Sharz.net, Astor and others) — **8,536 charging points** (**16,997 stations in total**).

### How to use it?

1. Open the site and tap the **"📍 Use my live location"** button.
2. If the browser requests location permission, **allow it**.
3. The list appears automatically. For directions, tap the **"Directions"** button beside a station.
4. Use the **"⚙️ Filters"** button to select a brand or feature.

If you do not want to grant location permission, you can explore by tapping a location on the map using **"🗺️ Choose a point on the map"**.

> 💡 Results are most accurate on phones. Desktop browsers estimate location using Wi-Fi, so they return an approximate point and the "Ahead of me" mode does not work (movement cannot be detected).

### Files

| File | Description |
|---|---|
| `index.html` | The application itself. By default, on startup it reads only `istasyonlar_yakit.json`; when charging is selected, it loads `istasyonlar_sarj.json` on demand (lazy loading). |
| `istasyonlar_yakit.json` | List of 8,461 fuel stations (~1.1 MB raw / ~211 KB gzip). |
| `istasyonlar_sarj.json` | List of 8,536 electric charging points across 170 networks; includes DC/AC, kW and tariff links (~1.6 MB raw / ~249 KB gzip). |
| `sw.js`, `manifest.webmanifest`, `icon-*.png` | PWA files required for offline operation and adding to the home screen. |
| `hakkinda.html` | In-app explanation page. |
| `rehberler/` | Independent fuel and charging pages for 81 provinces and 900 districts, province/district directory (`index.html`), `dizin.json`, shared `rehber.css` and `rehber.js`. |
| `rehber_uret.py` | Script generating `rehberler/`, `sitemap.xml` and `robots.txt` files from the data in `istasyonlar_yakit.json` and `istasyonlar_sarj.json`. |
| `temizle_ilce.py` | Data preparation script that normalizes province/district names against the official list, only normalizes verifiable names within the same province, and preserves ambiguous records in a separate review output. |
| `LICENSE` | MIT open-source license. |

### Privacy

Nearby, Ahead of me and distance sorting process the selected location in the browser; the application does not store the location permanently. When you deliberately press Find route, manually entered place names are sent to OpenStreetMap Nominatim and start/destination coordinates are sent to OSRM. If you choose the location checkbox for the start, the GPS/map-selected point goes to OSRM; when you enter the start manually, the application does not request GPS for that search and does not send GPS as the route start. Map tiles may indirectly reveal the displayed area to OpenStreetMap. Tapping a Google Maps or tariff link opens the respective service. Theme and filter preferences are stored in the browser, and verified station JSONs are stored in the offline cache.

### Known limitations

- **Charging data may be partially incomplete.** DC/AC connector type is available for ~80% of charging points, and power (kW) information for ~63%; these fields are absent from the source data for the remaining records.
- **No pricing information.** Since the data does not include real-time fuel/charging unit prices, sorting is based on location (a link to the operator's tariff page is provided for charging stations).
- **Data is static.** Newly opened or closed stations are not reflected automatically. When updating data, the review map, integrity summary and guides are generated alongside both JSONs; changing the JSON alone is not enough.
- **Location review:** 58 groups with identical coordinates in different province/district combinations (186 records; 9 multi-province groups) are flagged in the current data. Records are retained in Discover and the guides; navigation, map point and nearby/on-route recommendations are disabled. This does not mean that other records' physical entrances or operating businesses have been verified.
- **No opening hours.** Whether a station is open is unknown.
- **Map tiles are unavailable offline.** The list works; the map view has no base layer image (the point and stations remain visible).
- **Routing requires internet access.** The road geometry is obtained from OSRM, and place search from OpenStreetMap Nominatim.
- **First launch requires internet.** The list is downloaded to the phone on the first launch.
- The location feature works only over a secure connection (`https`); GitHub Pages provides this.

### Data and guide maintenance

- When new data arrives, generate the review flags and file SHA-256 summary together using `python konum_inceleme.py --write`; `--check` verifies them in CI. Change conflicting locations only when verified against an independent source; existing data rows are not deleted simply because they share coordinates.
- `python temizle_ilce.py giris.json ilce.json il.json yeni_yakit.json yeni_sarj.json --review inceleme.json` generates the outputs in separate new files. An ambiguous province or district is not filled in from another province. Review the review file; differing charging features at an identical location are retained.
- `python rehber_uret.py --output-dir gecici-rehber --source-date 2026-12-09 --generated-date 2026-12-26` generates outputs only in an empty temporary directory. Dates are examples: the source date is the last repository data update (not field verification), and the generation date is specified separately. Do not replace live guides until tests have compared the output file list and source data contents; do not add unverified bulk lastmod values to the sitemap.
- When station JSON is updated, a compatible old cache with the same data digest may be retained; if the digest differs, new online data is required and incorrect recommendations are not made using an incompatible/old list.

[26 December independent audit fixes and remaining data review](docs/DENETIM_DUZELTMELERI_2026-12-26.md)

### Technical note and license

A single-file HTML/JavaScript application with no dependencies. Uses [Leaflet](https://leafletjs.com/) and [OpenStreetMap](https://www.openstreetmap.org/) for the map. Distances are calculated as the crow flies (haversine). The project is licensed under the [MIT License](LICENSE).
