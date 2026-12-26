# 26 Aralık 2026 · bağımsız denetim düzeltme paketi

Referans: bağımsız Yakıt ve Şarj Atlası denetimi, 14 tekil bulgu (başlangıç fc1f8ed, güncel 34401124). Bu paket 3440112 tabanından hazırlanmıştır. Ana dal ve canlı site bu çalışma sırasında değiştirilmez.

| Bulgu | Durum / kanıt |
|---|---|
| 01 P1 | **Düzeltildi.** Başlangıç elle yazılabilir, konumu kullanmak ayrı ve varsayılan kapalı seçim. Gönderilecek alan ve Nominatim/OSRM hizmeti istekten önce görünür; README/Hakkında/ana uygulama tutarlı. Sentetik gerçek tarayıcıda elle başlangıçta GPS çağrısı yok. |
| 02 P1 | **Risk sınırlandı; veri teyidi açık.** 58 farklı il/ilçe aynı-koordinat grubu, 186 kayıt, 9 farklı illi grup. Ana Keşfet, kart ve rehber listesinde etiket; yakın/önümde/güzergâh ve harita noktasından/yol tarifi/işletme profilinden çıkarıldı. 133 noscript + 86 JSON-LD yanlış hedef riski kaldırıldı. 16.997 kaynak kayıt aynı. 5 aynı marka/koordinat yakıt çiftinin biri tüm alanlarda birebir; kimlik/giriş ve güncel kaynağı teyit edilmeden kayıt birleştirilmez. Kalıcı istasyon kimliği ve kaynak tarihi ancak güvenilir kaynakla eklenebilir; yeni veri/koordinat üretilmedi. |
| 03 P1 | **Düzeltildi.** Rota işlemi çizim öncesi veri, tür, marka, özellik, ağ veya koridor imzasına göre yenilenir; menü/sekmeden dönüş aynı filtreye bağlanır. Geometri ve istek değişince eski rota temizlenir. |
| 04 P1 | **Düzeltildi.** Eksik tür yüklenirken/başarısızken etkin eski kartlar yok, yeni seçim başarı sonrası saklanır, yeniden dene; hızlı seçim nesil kontrolü. |
| 05 P2 | **Düzeltildi, uyumluluk sınırı açık.** Kabuktan ayrı veri önbelleği; eski v11/v13 kopyası tam veri SHA-256 + şema eşleşirse taşınır. Aynı baytlar doğrulandıktan sonra eski kabuklar silinir; farklı veri sürümünde çevrimiçi indirme gerekir. v11 gerçek SW yükseltmesi, offline reload, geçersiz ağ yanıtı, ilk kayıtlı şarj tercihi sınandı. |
| 06 P2 | **Düzeltildi.** Bilinen kök gezinmesi ?mod=konum için sorgu korunur ve kabuk offline açılır; JSON sorguları genel olarak eşlenmez. Yerel profil yardımcı betiği kabukta. |
| 07 P2 | **Düzeltildi (gelecekteki üretici).** Başka ilden veya yakından tahmin yok; kaynak sözlüğünde geçerli çiftler, belirsiz satırlar inceleme çıktısında; farklı AC/DC/güç dahil ortak noktadaki kayıtlar korunur. Üretici mevcut veri üzerinde çalıştırılmadı. |
| 08 P2 | **Düzeltildi.** Hepsi modunda yakıt markası ve şarj ağı birbirinin türünü elemez; özellikler tüm sonuçlar için AND. Yenileme sonrası seçim tutarlı. |
| 09 P2 | **Düzeltildi.** GPS ve istasyon çizgi parçası izdüşümü; seyrek rotada ara mesafe, çizgiden 2 km eşik; kesişimde ilk eşdeğer parça (ileriyi tahmin etmeme). Gerçek hareket/giriş doğrulaması değil. |
| 10 P2 | **Düzeltildi.** Leaflet yoksa rehber listesi korunur, bağlantı geldiğinde yenileme uyarısı var. |
| 11 P2 | **Düzeltildi.** 150/300/400 sessiz tavanları kaldırıldı; harita verilen/toplam sayıyı bildirir, çelişkili konumları listeyle ayırır. Cluster varsa gerçek L.marker, yoksa Canvas işaretçileri; sınır testleri yerel. |
| 12 P3 | **Düzeltildi.** Rehber üretici yalnız boş yeni hedefe yazar; kaynak değişikliği (9 Aralık, son depo JSON commit tarihi) ve üretim (26 Aralık) ayrı, saha teyidi değil. 982 mevcut HTML gömülü JSON/dizin aynı; ortak altbilgi ve güvenli statik bağlantılar güncel. Doğrulanmamış toplu sitemap lastmod kaldırıldı. |
| 13 P3 | **Düzeltildi.** Kart listesinde olmayan puan filtresi/sıralaması eski URL'den okunmaz veya yazılmaz. |
| 14 P3 | **Düzeltildi.** Pull request için ağsız tarayıcı, veri ve üretim testleri eklendi. Mevcut Pages yayın ayarları değişmedi; CI başarılı olmadan birleştirme önerilmez. |

## Koruma ve kapsam

- İki kaynak JSON birebir aynı (8.461 + 8.536); 981 il/ilçe HTML'deki gömülü veri dizileri, rehber dizin HTML verisi ve dizin.json birebir aynı. 984 sitemap URL'si korundu. Çelişkili konum silinmedi, doğrulanmadı. Veri sağlayıcısı yeniden kullanım izinlerini bu çalışma doğrulamaz.
- Testlerde yerel HTTP ve sentetik konum/Nominatim/OSRM yanıtları; dış sorgular gerçek servislere gönderilmedi. Map kütüphaneleri sabit sürüm yerel fixture, gerçek karolar engelli. Fiziksel telefon/PWA kurulum, gerçek GPS hareketi/rota ve Google işletme/giriş doğruluğu ayrı kabul gerektirir.
- Yeni veriyle `konum_inceleme.py --write` ve kontrollü boş-dizin rehber üretimi birlikte yapılır. CI özeti ve rehberleri tekrar üretip karşılaştırır. Veri tarihleri/numaraları değiştiğinde üretim komutundaki güncel tarihleri ve test beklentilerini bilinçli güncelle.

- Eşleme regresyonu: ham koordinatlar tam çiftle, rehber koordinatları üreticinin 5 basamaklı çıktısıyla ayrı eşleştirilir. 16.997 satırda Python ve Node risk kayıt indeksleri birebir; her iki görünümde 186 riskli kayıt. Önceki 5 basamaklı Math.round farkı bu testle yakalandı.
