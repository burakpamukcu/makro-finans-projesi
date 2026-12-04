# Türkiye Ekonomisinde Enflasyon, Döviz Kuru ve Mevduat Faizi Dinamikleri (2016–2026) ve 2027–2028 Senaryo Analizi
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24832689.svg)](https://doi.org/10.5281/zenodo.24832689)

## Proje Özeti ve İş Sorusu
Bu çalışma, Türkiye ekonomisinde 2016–2026 dönemindeki **Tüketici Fiyat Endeksi (TÜFE, 2025 = 100,00)**, **nominal USD/TRY döviz kuru** ve **ortalama TL mevduat faiz oranları** arasındaki yapısal ilişkileri incelemektedir.

**Temel Araştırma Soruları:**
1. 2016–2026 döneminde enflasyon ve döviz kuru hangi hızda hareket etmiş ve aralarındaki geçişkenlik hangi düzeyde gerçekleşmiştir?
2. Para politikası değişikliklerine bağlı olarak hangi makroekonomik rejim kırılmaları yaşanmış ve ex-post Fisher reel mevduat getirisi nasıl seyretmiştir?
3. 2027–2028 dönemi için **Baz (Dezenflasyon)**, **Atalet** ve **Stres** senaryoları altında olası enflasyon, kur ve reel faiz patikaları nelerdir?

## Temel Bulgular
* **On Yıllık Kümülatif Büyüme:** 2016–2026 döneminde TÜFE endeksi **%1.358,84** (14,59 kat; bileşik yıllık büyüme oranı **%30,74**), ortalama USD/TRY kuru ise **%1.434,11** (15,34 kat; bileşik yıllık büyüme oranı **%31,40**) artış kaydetmiştir.
* **Kur-Enflasyon Korelasyonu:** Seviye verilerinde TÜFE ile ortalama USD/TRY kuru arasında $r = 0,9869$ ($R^2 = 0,9739$), yıllık yüzde değişimlerde ise $r = 0,8081$ düzeyinde güçlü ve pozitif korelasyon tespit edilmiştir.
* **Üç Makroekonomik Rejim:**
  1. **Faz I — Göreli Fiyat İstikrarı (2016–2020):** Tek haneli ve düşük çift haneli enflasyon ile sınırlı kur oynaklığı dönemi.
  2. **Faz II — Kur Geçişkenliği ve Negatif Reel Faiz (2021–2023):** 2022 yılında ex-post Fisher reel mevduat getirisinin **-%32,46** seviyesine gerilediği ve kur-enflasyon sarmalının hızlandığı dönem.
  3. **Faz III — Parasal Sıkılaşma ve Dezenflasyon (2024–2026):** Ortalama mevduat faizinin 2024'te **%54,59** ile zirve yapmasının ardından dezenflasyon sürecinin başladığı ve reel getirinin yeniden **+%12** bandına yerleştiği dönem.

## Depo Yapısı
- `README.md`: Proje özeti, veri sözlüğü ve kurulum rehberi
- `data_raw/makro_ham_veri_2016_2026.csv`: Değiştirilmemiş ham veri seti
- `data_processed/makro_ozet_2016_2026.csv`: Standartlaştırılmış analiz veri seti
- `sql/01_veri_temizleme_ve_ozet.sql`: Veri temizleme, CTE, JOIN ve Window Functions sorguları
- `src/makro_analiz_ve_tahmin.py`: Yeniden çalıştırılabilir Python analiz ve tahmin kodu
- `src/requirements.txt`: Gerekli Python paket listesi
- `notebooks/makro_ekonomik_analiz_2016_2028.ipynb`: GitHub ve Kaggle uyumlu Jupyter analiz defteri
- `outputs/makro_ekonomik_analiz_2016_2028.pdf`: Nihai 6 sayfalık araştırma raporu
- `outputs/makro_yonetici_ozeti_2_sayfa.pdf`: 2 sayfalık yönetici özeti
- `outputs/grafik_1_tufe_usd.png`: 2016–2026 TÜFE ve USD/TRY sütun grafiği
- `outputs/grafik_2_tl_faiz.png`: 2016–2026 Ortalama TL Mevduat Faizi grafiği

## Veri Sözlüğü (Data Dictionary)

| Sütun Adı | Veri Tipi | Birim / Ölçek | Açıklama |
| :--- | :---: | :---: | :--- |
| `yil` | Integer | Yıl | Gözlem yılı (2016–2026). |
| `ay_sayisi` | Integer | Ay | İlgili yıldaki gözlem sayısı (2016–2025: 12 ay; 2026: ilk 11 ay). |
| `ort_tufe` | Float | Endeks (2025=100) | Yıllık ortalama Tüketici Fiyat Endeksi değeri. |
| `min_usd_try` | Float | TL / USD | Yıl içi en düşük aylık ortalama USD/TRY kuru. |
| `max_usd_try` | Float | TL / USD | Yıl içi en yüksek aylık ortalama USD/TRY kuru. |
| `ort_usd_try` | Float | TL / USD | Yıllık ortalama nominal USD/TRY döviz kuru. |
| `ort_tl_faiz` | Float | Yüzde (%) | Bankalarca açılan TL mevduatlara uygulanan yıllık ortalama nominal faiz. |
| `tufe_yillik_degisim_yuzde` | Float | Yüzde (%) | Bir önceki yıla göre ortalama TÜFE artış oranı. |
| `usd_try_yillik_degisim_yuzde` | Float | Yüzde (%) | Bir önceki yıla göre ortalama USD/TRY artış oranı. |
| `yil_ici_kur_makasi_tl` | Float | TL / USD | Yıl içi maksimum ve minimum kur arasındaki fark (`max - min`). |
| `fisher_reel_faiz_yuzde` | Float | Yüzde (%) | Ex-post Fisher reel getirisi: `((1 + i) / (1 + pi) - 1) * 100`. |

## Kurulum ve Çalıştırma Adımları

Projeyi yerel bilgisayarınızda çalıştırmak için terminal üzerinden aşağıdaki adımları izleyebilirsiniz:

**macOS / Linux Terminal:**
```bash
git clone https://github.com/burakpamukcu/makro-finans-projesi.git
cd makro-finans-projesi
python3 -m venv venv
source venv/bin/activate
pip install -r src/requirements.txt
python3 src/makro_analiz_ve_tahmin.py
```

**Windows PowerShell:**
```powershell
git clone https://github.com/burakpamukcu/makro-finans-projesi.git
cd makro-finans-projesi
python -m venv venv
venv\Scripts\activate
pip install -r src\requirements.txt
python src\makro_analiz_ve_tahmin.py
```

## Veri Kaynakları ve Metodolojik Kısıtlar
- **Veri Kaynakları:** Türkiye Cumhuriyet Merkez Bankası (TCMB) Elektronik Veri Dağıtım Sistemi (EVDS) ve Türkiye İstatistik Kurumu (TÜİK).
- **Kısıtlar:** Veri seti yıllık frekansta ($N = 11$) toplulaştırılmış serilere dayandığından yıl içi mevsimsellik testleri kapsam dışı bırakılmıştır; 2026 yılı gözlemleri ilk 11 aylık gerçekleşmeleri yansıtmaktadır.
