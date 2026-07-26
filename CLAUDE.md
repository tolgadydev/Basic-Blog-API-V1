# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Komutlar

```powershell
.\venv\Scripts\Activate.ps1          # yerel venv'i aktifleştir
uvicorn main:app --reload            # geliştirme sunucusu: http://127.0.0.1:8000
```

İnteraktif dokümantasyon `/docs` (Swagger) ve `/redoc` adreslerinde. Projede test paketi, linter veya build adımı tanımlı değil.

## Mimari

Üç modül; paket yapısı ya da framework iskeleti yok:

- `models.py` — Pydantic şemaları. `PostBase` (title/content/published) sınıfından `PostCreate` (tüm alanlar zorunlu) ve `PostResponse` (id/created_at/updated_at ekler) türetilir. `PostUpdate` ise *ayrı* bir modeldir; tüm alanları `Optional`.
- `storage.py` — `PostStorage`, otomatik artan `next_id` ile anahtarlanan bellek içi bir sözlük. Import anında `storage` adlı modül seviyesi singleton olarak bir kez örneklenir.
- `main.py` — tüm route'lar burada; `storage`'ı doğrudan import eder.

Bir şeyi değiştirmeden önce bilinmesi gereken iki sonuç:

**Veri process'e bağlı ve uçucudur.** Sunucu yeniden başlayınca tüm post'lar kaybolur; `--reload` da her dosya kaydında yeniden başlatır. Dependency injection yok — route'lar global `storage`'a doğrudan erişir, dolayısıyla gerçek bir veritabanına geçmek sadece `storage.py`'yi değil, bu import noktasını da değiştirmeyi gerektirir.

**PUT ve PATCH aynı storage metodunu paylaşır.** `storage.update()` içinde `exclude_unset=True` kullanıldığı için metot doğası gereği kısmi güncelleme yapar. PATCH, `PostUpdate`'i doğrudan geçirir. PUT'un tam değiştirme (full replacement) semantiği kazanmasının tek sebebi, gövdesini `PostCreate` (tüm alanlar zorunlu) olarak tanımlayıp sonra dönüştürmesidir: `PostUpdate(**post_update.dict())`. PUT handler'ına dokunursan bu dönüşümü koru — kaldırmak PUT'u sessizce PATCH'e çevirir.

`GET /stats`, `PostStorage` metot API'sini atlayıp `storage.posts` üzerinde doğrudan gezinen tek yerdir.

## v2 runtime üzerinde Pydantic v1 alışkanlıkları

Kurulu Pydantic sürümü 2.13.4, ancak kod v1 dönemi API'lerini kullanıyor. Bunların ikisi yalnızca deprecated değil, sessizce işlevsiz:

- `PostBase` içindeki `class Config: schema_extra` — v2 bunu yok sayar; örnek (example) OpenAPI şemasına hiç ulaşmaz. `model_config = ConfigDict(json_schema_extra={...})` olmalı.
- `PostResponse` içindeki `class Config: orm_mode` — v2'de adı `from_attributes` olarak değişti.
- `storage.py` ve `main.py` içindeki `.dict()` — çalışıyor ama deprecated; yerine `.model_dump()` gelmeli. `main.py` sonundaki bir yorum satırı bunu zaten not düşmüş.

Yeni kodda v2 yazımını tercih et ve yeni `Config` iç sınıfları ekleme.

## Kurallar ve alışkanlıklar

`requirements.txt` yalnızca üç doğrudan bağımlılığı sabitler (fastapi 0.140.0, uvicorn[standard] 0.51.0, pydantic 2.13.4) ve kurulu venv ile eşleşir. `uvicorn` extra'sının getirdiği paketleri (`httptools`, `watchfiles`, `websockets`, `python-dotenv`, `PyYAML`) buraya tek tek ekleme — `[standard]` işaretini koru. Sürüm yükseltirsen pinleri de güncelle.

Yorumlar ve docstring'ler Türkçe, bölüm başlıkları BÜYÜK HARF Türkçe (`# ANA UYGULAMA`). Bu düzene uy. Route docstring'leri `- **alan**: açıklama` madde biçimini kullanıyor; FastAPI bunu `/docs` içinde render ediyor.

Her route'ta açık `tags=[...]` var (`Root`, `Posts`, `Stats`) ve 200 dışı handler'lar `status_code=` değerini açıkça belirtiyor. 404'ler `HTTPException` ile ve `f"Post with id {post_id} not found"` mesajıyla fırlatılıyor.
