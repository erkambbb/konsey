# Konsey

Tek bir soruyu Codex, Claude, Gemini ve EVREN modellerine sor. Her katılımcının hangi öneriye itiraz ettiğini, görüşünü neden değiştirdiğini ve son oylamada neyi desteklediğini terminalde izle.

```bash
konsey --derin --tur 5 --egitim 1000 --rapor pilot.json \
  "Sivil uçak fotoğrafları için eğitim karışımı seç. İki algılama modelini nasıl karşılaştırırız?"
```

## Karar nasıl çıkıyor?

1. Her model ilk turda bağımsız bir öneri, gerekçe, risk ve deney tasarımı verir. Program bu önerileri A, B, C… olarak sabitler.
2. Sonraki turlarda tüm modeller seçenekleri ve son iki turun yanıtlarını görür. Her biri bir başka katılımcının savını eleştirir, itirazlara cevap verir ve oyunu gerekçelendirir. Çekimser kalabilir.
3. Aynı seçenek art arda iki oylamada tüm katılımcıların en az %75’inden destek alırsa tartışma biter. Dört modelde üç, beş modelde dört oy gerekir. Her modelin bir oyu vardır. Tur sınırı dolarsa uzlaşı sağlanmadığı bildirilir.
4. Python oyları sayar. Codex kalan itirazları ve önerilen deneyi özetler. JSON raporunda `karar` alanı seçenek harfini içerir. Uzlaşı yoksa değeri `null` olur.

**Örnek hesap** — 1.000 eğitim görüntüsü için %65 gerçek pozitif, %15 sentetik pozitif ve %20 negatif önerisi 650, 150 ve 200 görüntüye karşılık gelir. Bölünemeyen adetler en büyük kalan yöntemiyle paylaştırılır. Önerilerdeki aralıklar ayrı ayrı gösterilir. Oy oranı bir başarı ölçümü veya istatistiksel güven düzeyi değildir. Eğitim, test ve metrik ölçümü ayrıca yapılır.

## Kurulum

Linux ve Python 3.10+ için hazırlanmıştır. `codex`, `claude` ve Google Antigravity `agy` komutları PATH üzerinde ve oturumları açık olmalı. Gemini için `agy models` çıktısında `gemini-4-neon-medium` ve derin mod için `gemini-4-neon-high` bulunmalı.

[EVREN](https://evren.ssyz.org.tr/api-keys) üzerinden kişisel LLM anahtarı oluştur. Kullanım şartlarını [Test Alanı](https://evren.ssyz.org.tr/playground) üzerinden incele. Komut koşulları otomatik kabul etmez.

```bash
git clone https://github.com/erkambbb/konsey.git
cd konsey
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
read -rs -p 'EVREN API anahtarı > ' EVREN_API_KEY
export EVREN_API_KEY
echo
konsey --durum
konsey --modeller
```

Alternatif olarak doğrudan `python3 konsey.py --help` çalışır. Ortam değişkeni yoksa PyGObject ve libsecret ile Linux anahtarlığında `tr.evren.Konsey` şeması ve `id=konsey` kaydı aranır.

## Kullanım

```bash
konsey "Yerel bir not uygulamasında SQLite mı JSON mu?"
konsey --tur 4 --model deepseek-v4.1-flash --model qwen3.8-flash-next "İki deney tasarımı öner ve karşılaştır."
konsey --sadece-evren "Makro F1 ne zaman tercih edilir?"
python3 -m unittest discover -s tests
```

- `--tur` ilk tur dahil 3–10 arasında üst sınır belirler. Varsayılan 5. Dört katılımcılı beş tam tur ve özet 21 model çağrısı yapar. Geçersiz biçim için yanıt başına bir ek deneme yapılabilir. Eksik katılımcıyla karar verilmez.
- `--derin` Codex ve Claude için yüksek çaba, Gemini için High seçer. EVREN’de çıktı bütçesi 4.096’dan 12.288 tokene çıkar. Gerçek akıl yürütme davranışı modele bağlıdır.
- `--egitim N` yalnızca eğitim bölümünü dağıtır. Doğrulama ve test bu sayıya dahil edilmez. Genel sorularda bu seçeneği atla.
- `--rapor dosya.json` başarılı çalışmanın tüm turlarını ve özeti yeni bir dosyaya yazar. Varsayılan olarak terminale basar. Mevcut dosyayı ezmez.
- `--sadece-evren` seçilen her EVREN modeline tek soru gönderir. Diğer sağlayıcılar ve oylama devreye girmez.

## Gizlilik ve maliyet

Tartışma konusunu, yanıtları ve önerileri katılımcı servisler işler. Kişisel, gizli veya hassas veri kullanma. API anahtarını depoya yazma. Gemini istemi yerel komut satırında görünebilir. CLI araçlarının kendi kayıt ve saklama ayarları geçerlidir. Yerel raporları yayımlamadan önce incele. Her tur kota veya kredi tüketebilir. Testler çevrimdışı çalışır.

Uzlaşı çıkmazsa eğitim modunda son oylamanın ilk iki sırasındaki deney kolları adetleriyle listelenir. İkinci sırada eşitlik varsa tüm eşit seçenekler korunur. Bu liste JSON raporundaki `deney_kollari` alanında da bulunur.
