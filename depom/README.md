# Depom - Masaüstü Depo Uygulaması

Basit bir PySide6 (Qt) + SQLite tabanlı depo/stok yönetimi masaüstü uygulaması.

## Kurulum

Sanal ortam oluşturma izniniz yoksa sistem Python ile kullanıcı dizinine kurulumu yapabilirsiniz:

```bash
python3 -m pip install --user -r requirements.txt
```

> Not: PySide6 indirmesi büyük olabilir. İlk kurulum birkaç dakika sürebilir.

## Çalıştırma

```bash
python3 run.py
```

İlk çalıştırmada `depom.db` SQLite veritabanı proje kök dizininde oluşturulur.

## Özellikler (MVP)

- Ürün/Malzeme kartları: listele, ekle, düzenle, sil
- Stok hareketleri: giriş/çıkış ve anlık stok güncellemesi

## Yapı

- `src/depom/models.py`: SQLAlchemy modelleri
- `src/depom/database.py`: veritabanı bağlantısı ve tabloların oluşturulması
- `src/depom/repositories.py`: basit CRUD ve stok hareketleri
- `src/depom/ui/`: PySide6 arayüz bileşenleri
- `run.py`: uygulama başlatıcısı

## Ortam Değişkenleri

- `DEPOM_DB_PATH`: SQLite dosya yolu (varsayılan: proje kökünde `depom.db`)