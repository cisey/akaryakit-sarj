# ⛽ Yakıt ve Şarj Atlası

Türkiye'deki **16.997 akaryakıt ve elektrikli araç şarj istasyonunu** (**8.461 akaryakıt**, **8.536 şarj noktası**) canlı konumuna, gidiş yönüne ve güzergâhına göre listeleyen tek sayfalık web uygulaması. Yolda giderken "bana en yakın istasyon hangisi, hangisi önümde, yolumda hızlı şarj veya LPG var mı?" sorularının cevabını verir.

🌐 **Canlı site:** [https://cisey.github.io/akaryakit-sarj/](https://cisey.github.io/akaryakit-sarj/)

## 29 Aralık 2026 · Seçili filtreler

Ana haritada ve istasyon kartları sayfasında seçili filtreler kaldırılabilir etiket olarak görünür; mevcut temizleme, veri yükleme, konum/rota ve kalıcılık davranışları aynıdır. PWA kabuk önbelleği yenilenir, istasyon verisi değişmez.

## Ne yapar?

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

## Kapsanan markalar

Akaryakıt: Opet, Petrol Ofisi, Shell, TotalEnergies, Aytemiz, Alpet, Sunpet, M Oil, TPPD, Kadoil — **8.461 istasyon**.

Şarj: 170 şarj ağı (ZES, Eşarj, Trugo, WAT, Voltrun, Sharz.net, Astor ve diğerleri) — **8.536 şarj noktası** (**Toplam 16.997 istasyon**).

## Nasıl kullanılır?

1. Siteyi aç, **"📍 Canlı Konumumu Kullan"** düğmesine dokun.
2. Tarayıcı konum izni isterse **izin ver**.
3. Liste otomatik gelir. Yol tarifi için istasyonun yanındaki **"Yol tarifi"** düğmesine dokun.
4. Marka veya özellik seçmek için **"⚙️ Filtreler"** düğmesini kullan.

Konum izni vermek istemezsen **"🗺️ Haritadan Nokta Seç"** ile haritada bir yere dokunarak da bakabilirsin.

> 💡 En doğru sonuç telefondadır. Bilgisayar tarayıcıları konumu Wi-Fi üzerinden tahmin eder, bu yüzden yaklaşık bir nokta verir ve "Önümde" modu çalışmaz (hareket algılanamaz).

## Dosyalar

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

## Gizlilik

Yakın, Önümde ve mesafe sıralaması seçilen konumu tarayıcıda işler; uygulama konumu kalıcı olarak saklamaz. Güzergâhı Bul'a bilerek bastığında elle yazdığın yer adları OpenStreetMap Nominatim'e, başlangıç ve varış koordinatları OSRM'ye gider. Başlangıç için konum kutusunu seçersen GPS/haritada seçilmiş nokta OSRM'ye gider; elle başlangıç yazdığında uygulama bu aramada GPS istemez ve GPS'i rota başlangıcı olarak göndermez. Harita karoları OpenStreetMap'e görüntülenen bölgeyi dolaylı olarak gösterebilir. Google Haritalar veya tarife bağlantısına dokunursan ilgili hizmet açılır. Tema ve filtre tercihleri tarayıcıda, doğrulanmış istasyon JSON'ları çevrimdışı önbellekte saklanır.

## Bilinen sınırlar

- **Şarj verisi kısmen eksik olabilir.** Şarj noktalarının ~%80'inde DC/AC soket tipi ve ~%63'ünde güç (kW) bilgisi mevcuttur; kalan kayıtlarda bu alanlar kaynak veride yer almamaktadır.
- **Fiyat bilgisi yok.** Veride anlık akaryakıt/şarj birim fiyatı bulunmadığı için sıralama konuma göre yapılır (şarj istasyonlarında operatör tarife sayfasına bağlantı verilir).
- **Veri sabittir.** Yeni açılan veya kapanan istasyonlar otomatik yansımaz. Veri güncellemesinde iki JSON ile inceleme haritası, bütünlük özeti ve rehberler beraber üretilir; yalnız JSON değiştirmek yeterli değildir.
- **Konum incelemesi:** 58 aynı-koordinatlı farklı il/ilçe grubu (186 kayıt; 9 çok illi grup) mevcut veride işaretli. Kayıtlar Keşfet ve rehberlerde korunur; yol tarifi, harita noktası ve yakın/güzergâh önerileri kapalıdır. Bu, diğer kayıtların fiziksel giriş veya faal işletme teyidi olduğu anlamına gelmez.
- **Çalışma saatleri yok.** İstasyonun açık olup olmadığı bilinmez.
- **Çevrimdışıyken harita karoları gelmez.** Liste çalışır, harita görünümünde zemin görüntüsü olmaz (nokta ve istasyonlar yine de görünür).
- **Güzergâh için internet gerekir.** Yol çizgisi OSRM, yer arama OpenStreetMap Nominatim servisinden alınır.
- **İlk açılış internet ister.** Liste telefona ilk açılışta indirilir.
- Konum özelliği sadece güvenli bağlantıda (`https`) çalışır; GitHub Pages bunu sağlar.

## Veri ve rehber bakımı

- Yeni veri geldiğinde `python konum_inceleme.py --write` ile inceleme işaretleri ve dosya SHA-256 özetini birlikte üret; `--check` CI'da doğrular. Çelişkili konumu yalnız bağımsız kaynakla doğrulanınca değiştir; mevcut veri satırları sırf ortak koordinat yüzünden silinmez.
- `python temizle_ilce.py giris.json ilce.json il.json yeni_yakit.json yeni_sarj.json --review inceleme.json` çıktıları ayrı yeni dosyalarda üretir. Belirsiz il veya ilçe başka ilden doldurulmaz. İnceleme dosyasını değerlendir; eş konumda farklı şarj özellikleri korunur.
- `python rehber_uret.py --output-dir gecici-rehber --source-date 2026-12-09 --generated-date 2026-12-26` yalnız boş geçici dizine üretim yapar. Tarihler örnektir: kaynak tarihi son depo veri güncellemesi (saha teyidi değil), üretim tarihi ayrı belirtilir. Çıktının dosya listesi ve kaynak veri içerikleri testlerle karşılaştırılmadan canlı rehberleri değiştirme; site haritasına doğrulanmamış toplu lastmod yazılmaz.
- İstasyon JSON güncellemesinde aynı veri özetine ait uyumlu eski önbellek korunabilir; özet farklıysa yeni çevrimiçi veri gerekir, uyumsuz/eski listeyle yanlış öneri verilmez.

[26 Aralık bağımsız denetim düzeltmeleri ve kalan veri incelemesi](docs/DENETIM_DUZELTMELERI_2026-12-26.md)

## Teknik not ve Lisans

Tek dosyalık, bağımlılıksız bir HTML/JavaScript uygulamasıdır. Harita için [Leaflet](https://leafletjs.com/) ve [OpenStreetMap](https://www.openstreetmap.org/) kullanılır. Mesafeler kuş uçuşu (haversine) hesaplanır. Proje [MIT Lisansı](LICENSE) ile lisanslanmıştır.
