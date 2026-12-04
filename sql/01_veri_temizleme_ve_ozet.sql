-- ============================================================================
-- Proje: Türkiye Ekonomisinde Enflasyon, Döviz Kuru ve Mevduat Faizi Dinamikleri
-- Dönem: 2016–2026 (2026 yılı ilk 11 aylık gerçekleşmeleri kapsamaktadır)
-- Dosya: sql/01_veri_temizleme_ve_ozet.sql
-- Açıklama: Ham verilerin temizlenmesi, virgül-nokta dönüşümü, Window Functions
--           (LAG, hareketli ortalama), ex-post Fisher reel faiz hesabı ve
--           makroekonomik rejim bazlı özet sorguları (PostgreSQL / DuckDB uyumlu).
-- ============================================================================

-- 1. HAM VERİ TABLOSU TANIMI (data_raw/makro_ham_veri_2016_2026.csv)
DROP TABLE IF EXISTS ham_makro_veriler;
CREATE TABLE ham_makro_veriler (
    yil           INTEGER PRIMARY KEY,
    ay_sayisi     INTEGER NOT NULL,
    ort_tufe      VARCHAR(20) NOT NULL,
    min_usd_try   VARCHAR(20) NOT NULL,
    max_usd_try   VARCHAR(20) NOT NULL,
    ort_usd_try   VARCHAR(20) NOT NULL,
    ort_tl_faiz   VARCHAR(20) NOT NULL
);

-- 2. MAKROEKONOMİK REJİM REFERANS TABLOSU (JOIN İÇİN)
DROP TABLE IF EXISTS makro_rejim_tanimlari;
CREATE TABLE makro_rejim_tanimlari (
    rejim_kodu        VARCHAR(10) PRIMARY KEY,
    baslangic_yili    INTEGER NOT NULL,
    bitis_yili        INTEGER NOT NULL,
    makro_rejim_donemi VARCHAR(100) NOT NULL,
    politika_ozeti    TEXT
);

INSERT INTO makro_rejim_tanimlari VALUES
('FAZ_1', 2016, 2020, 'Faz I: Goreli Fiyat Istikrari (2016-2020)', 'Tek haneli ve dusuk cift haneli enflasyon, sinirli kur oynakligi'),
('FAZ_2', 2021, 2023, 'Faz II: Kur Geciskenligi ve Negatif Reel Faiz (2021-2023)', 'Yuksek kur geciskenligi ve derin negatif ex-post reel mevduat getirisi'),
('FAZ_3', 2024, 2026, 'Faz III: Parasal Sikilasma ve Dezenflasyon (2024-2026)', 'Parasal sikilasma, pozitif reel faiz ve dezenflasyon sureci');

-- 3. VERİ TEMİZLEME, DÖNÜŞTÜRME VE GÖSTERGE HESAPLAMA (CTE + WINDOW FUNCTIONS + JOIN)
DROP TABLE IF EXISTS islenmis_makro_ozet;
CREATE TABLE islenmis_makro_ozet AS
WITH temizlenen_veri AS (
    SELECT
        yil,
        ay_sayisi,
        CAST(REPLACE(ort_tufe, ',', '.') AS NUMERIC(10, 2))    AS ort_tufe,
        CAST(REPLACE(min_usd_try, ',', '.') AS NUMERIC(10, 2)) AS min_usd_try,
        CAST(REPLACE(max_usd_try, ',', '.') AS NUMERIC(10, 2)) AS max_usd_try,
        CAST(REPLACE(ort_usd_try, ',', '.') AS NUMERIC(10, 2)) AS ort_usd_try,
        CAST(REPLACE(ort_tl_faiz, ',', '.') AS NUMERIC(10, 2)) AS ort_tl_faiz
    FROM ham_makro_veriler
),
yillik_degisimler AS (
    SELECT
        t.*,
        LAG(t.ort_tufe) OVER (ORDER BY t.yil)    AS onceki_yil_tufe,
        LAG(t.ort_usd_try) OVER (ORDER BY t.yil) AS onceki_yil_usd_try
    FROM temizlenen_veri t
),
hesaplanan_gostergeler AS (
    SELECT
        yil,
        ay_sayisi,
        ort_tufe,
        min_usd_try,
        max_usd_try,
        ort_usd_try,
        ort_tl_faiz,
        ROUND(((ort_tufe - onceki_yil_tufe) / NULLIF(onceki_yil_tufe, 0)) * 100.0, 2)
            AS tufe_yillik_degisim_yuzde,
        ROUND(((ort_usd_try - onceki_yil_usd_try) / NULLIF(onceki_yil_usd_try, 0)) * 100.0, 2)
            AS usd_try_yillik_degisim_yuzde,
        ROUND(max_usd_try - min_usd_try, 2)
            AS yil_ici_kur_makasi_tl
    FROM yillik_degisimler
)
SELECT
    h.yil,
    h.ay_sayisi,
    h.ort_tufe,
    h.min_usd_try,
    h.max_usd_try,
    h.ort_usd_try,
    h.ort_tl_faiz,
    h.tufe_yillik_degisim_yuzde,
    h.usd_try_yillik_degisim_yuzde,
    h.yil_ici_kur_makasi_tl,
    ROUND(
        (((1.0 + h.ort_tl_faiz / 100.0) /
          NULLIF(1.0 + h.tufe_yillik_degisim_yuzde / 100.0, 0)) - 1.0) * 100.0,
        2
    ) AS fisher_reel_faiz_yuzde,
    r.makro_rejim_donemi
FROM hesaplanan_gostergeler h
LEFT JOIN makro_rejim_tanimlari r
    ON h.yil BETWEEN r.baslangic_yili AND r.bitis_yili
ORDER BY h.yil;

-- 4. ANALİTİK SORGULAR: REJİM BAZLI ÖZET VE 3 YILLIK HAREKETLİ ORTALAMA
SELECT
    makro_rejim_donemi,
    COUNT(*)                                    AS gozlem_yili_sayisi,
    ROUND(AVG(tufe_yillik_degisim_yuzde), 2)    AS ort_yillik_enflasyon_yuzde,
    ROUND(AVG(usd_try_yillik_degisim_yuzde), 2) AS ort_yillik_kur_artisi_yuzde,
    ROUND(AVG(ort_tl_faiz), 2)                  AS ort_nominal_mevduat_faizi,
    ROUND(AVG(fisher_reel_faiz_yuzde), 2)       AS ort_fisher_reel_faiz_yuzde,
    ROUND(MAX(yil_ici_kur_makasi_tl), 2)        AS maks_yil_ici_kur_makasi_tl
FROM islenmis_makro_ozet
GROUP BY makro_rejim_donemi
ORDER BY MIN(yil);

SELECT
    yil,
    tufe_yillik_degisim_yuzde,
    ROUND(
        AVG(tufe_yillik_degisim_yuzde) OVER (
            ORDER BY yil ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ),
        2
    ) AS tufe_3_yillik_hareketli_ort,
    fisher_reel_faiz_yuzde,
    makro_rejim_donemi
FROM islenmis_makro_ozet
ORDER BY yil;
