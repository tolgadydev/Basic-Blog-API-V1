# Blog API

FastAPI ile geliştirilmiş, blog yazıları için tam CRUD desteği sunan basit bir REST API. Sayfalama, kısmi güncelleme (PATCH), Pydantic ile veri doğrulama ve otomatik OpenAPI dokümantasyonu içerir.

> **Not:** Veriler bellekte (RAM) tutulur. Sunucu her yeniden başladığında tüm kayıtlar silinir. Bu proje öğrenme/prototip amaçlıdır, üretim için bir veritabanı katmanı gerekir.

## Özellikler

- **Tam CRUD** — oluşturma, listeleme, tekil getirme, güncelleme ve silme
- **PUT ve PATCH ayrımı** — tam değiştirme ve kısmi güncelleme ayrı ayrı desteklenir
- **Sayfalama** — `skip` / `limit` parametreleri ve `X-Total-Count` yanıt başlığı
- **Veri doğrulama** — Pydantic modelleriyle alan bazlı kurallar (başlık 1–200 karakter, içerik en az 1 karakter)
- **Doğru HTTP semantiği** — 201 Created, 204 No Content, 404 Not Found
- **Otomatik dokümantasyon** — Swagger UI ve ReDoc, kod içindeki docstring'lerden üretilir
- **İstatistik uç noktası** — toplam, yayınlanmış ve taslak yazı sayıları

## Teknoloji

| Bileşen | Sürüm |
|---|---|
| Python | 3.13 |
| FastAPI | 0.140.0 |
| Pydantic | 2.13.4 |
| Uvicorn | 0.51.0 |

## Kurulum

```powershell
# Sanal ortamı oluştur (henüz yoksa)
python -m venv venv

# Aktifleştir
.\venv\Scripts\Activate.ps1

# Bağımlılıkları kur
pip install -r requirements.txt
```

Linux/macOS için aktivasyon: `source venv/bin/activate`

## Çalıştırma

```powershell
uvicorn main:app --reload
```

Sunucu `http://127.0.0.1:8000` adresinde başlar. `--reload` bayrağı, dosya değişikliklerinde sunucuyu otomatik yeniden başlatır (ve bellekteki verileri sıfırlar).

Dokümantasyon:

- Swagger UI → http://127.0.0.1:8000/docs
- ReDoc → http://127.0.0.1:8000/redoc

## API Uç Noktaları

| Metot | Yol | Açıklama | Başarı Kodu |
|---|---|---|---|
| `GET` | `/` | Karşılama mesajı ve uç nokta listesi | 200 |
| `POST` | `/posts` | Yeni yazı oluşturur | 201 |
| `GET` | `/posts` | Yazıları listeler (`skip`, `limit`) | 200 |
| `GET` | `/posts/{post_id}` | Tek bir yazıyı getirir | 200 |
| `PUT` | `/posts/{post_id}` | Yazıyı tamamen günceller | 200 |
| `PATCH` | `/posts/{post_id}` | Yazıyı kısmen günceller | 200 |
| `DELETE` | `/posts/{post_id}` | Yazıyı siler | 204 |
| `GET` | `/stats` | Yazı istatistiklerini döner | 200 |

Var olmayan bir `post_id` ile yapılan tüm işlemler `404 Not Found` döner.

### Post modeli

İstek gövdesi (`POST` ve `PUT`):

```json
{
  "title": "FastAPI ile Blog API Geliştirme",
  "content": "Bu yazıda FastAPI kullanarak nasıl blog API geliştirebileceğinizi öğreneceksiniz...",
  "published": true
}
```

| Alan | Tip | Kural |
|---|---|---|
| `title` | string | Zorunlu, 1–200 karakter |
| `content` | string | Zorunlu, en az 1 karakter |
| `published` | boolean | Opsiyonel, varsayılan `true` |

Yanıt, bu alanlara ek olarak sunucu tarafından üretilen `id`, `created_at` ve `updated_at` alanlarını içerir:

```json
{
  "title": "FastAPI ile Blog API Geliştirme",
  "content": "Bu yazıda FastAPI kullanarak...",
  "published": true,
  "id": 1,
  "created_at": "2026-07-26T13:41:02.184000",
  "updated_at": "2026-07-26T13:41:02.184000"
}
```

## Kullanım Örnekleri

> PowerShell'de `curl`, `Invoke-WebRequest` için bir takma addır; aşağıdaki örnekler gerçek cURL'ü çağırmak için `curl.exe` kullanır.

**Yazı oluştur**

```powershell
curl.exe -X POST http://127.0.0.1:8000/posts `
  -H "Content-Type: application/json" `
  -d "{\"title\":\"İlk Yazım\",\"content\":\"Merhaba dünya\",\"published\":true}"
```

**Sayfalı listeleme**

```powershell
curl.exe -i "http://127.0.0.1:8000/posts?skip=0&limit=5"
```

`-i` bayrağı yanıt başlıklarını gösterir; toplam kayıt sayısı `X-Total-Count` başlığında döner.

**Kısmi güncelleme (PATCH)**

Yalnızca değiştirmek istediğin alanları gönder — diğerleri olduğu gibi kalır:

```powershell
curl.exe -X PATCH http://127.0.0.1:8000/posts/1 `
  -H "Content-Type: application/json" `
  -d "{\"published\":false}"
```

**Tam güncelleme (PUT)**

Tüm alanlar zorunludur; eksik alan gönderirsen `422 Unprocessable Entity` alırsın:

```powershell
curl.exe -X PUT http://127.0.0.1:8000/posts/1 `
  -H "Content-Type: application/json" `
  -d "{\"title\":\"Güncellenmiş Başlık\",\"content\":\"Yeni içerik\",\"published\":true}"
```

**Silme**

```powershell
curl.exe -X DELETE http://127.0.0.1:8000/posts/1
```

## Proje Yapısı

```
Blog-API-V1/
├── main.py            # FastAPI uygulaması ve tüm route tanımları
├── models.py          # Pydantic modelleri (PostBase, PostCreate, PostUpdate, PostResponse)
├── storage.py         # Bellek içi depolama katmanı (PostStorage)
├── requirements.txt   # Bağımlılıklar
├── .gitignore
└── venv/              # Sanal ortam (versiyon kontrolüne dahil değil)
```

Katmanlar arasındaki akış: `main.py` gelen isteği `models.py` şemalarıyla doğrular, ardından `storage.py` içindeki global `storage` nesnesi üzerinden veriye erişir.

## Bilinen Sınırlamalar

- **Kalıcılık yok** — veriler yalnızca bellekte tutulur, süreç sonlandığında kaybolur
- **Kimlik doğrulama yok** — tüm uç noktalar herkese açıktır
- **Test yok** — projede tanımlı bir test paketi bulunmuyor
