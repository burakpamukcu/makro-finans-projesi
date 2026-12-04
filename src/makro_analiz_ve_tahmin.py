#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Proje: Türkiye Ekonomisinde Enflasyon, Döviz Kuru ve Mevduat Faizi Dinamikleri (2016–2026)
       ve 2027–2028 Senaryo Analizi
Dosya: src/makro_analiz_ve_tahmin.py
Açıklama:
    1. data_raw/makro_ham_veri_2016_2026.csv dosyasını okur ve standartlaştırır.
    2. Yıllık yüzde değişimler, yıl içi kur makası, ex-post Fisher reel mevduat
       getirisi ve makroekonomik rejim dönemlerini hesaplar.
    3. İşlenmiş veri setini data_processed/makro_ozet_2016_2026.csv olarak kaydeder.
    4. Korelasyon, R-kare, kümülatif artış ve bileşik yıllık büyüme (CAGR)
       metriklerini raporlar.
    5. 2027–2028 dönemi için Baz (Dezenflasyon), Atalet ve Stres senaryolarını
       modelleyerek özet tablo üretir.
    6. outputs/ klasörüne yüksek çözünürlüklü analiz grafiklerini kaydeder.
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


def proje_kok_dizini() -> Path:
    """Betik hangi dizinden çalıştırılırsa çalıştırılsın proje kök dizinini bulur."""
    mevcut = Path(__file__).resolve()
    if mevcut.parent.name == "src":
        return mevcut.parent.parent
    return Path.cwd()


def rejim_ata(yil: int) -> str:
    """Yıla göre makroekonomik politika rejimini sınıflandırır."""
    if yil <= 2020:
        return "Faz I: Goreli Fiyat Istikrari (2016-2020)"
    elif yil <= 2023:
        return "Faz II: Kur Geciskenligi ve Negatif Reel Faiz (2021-2023)"
    return "Faz III: Parasal Sikilasma ve Dezenflasyon (2024-2026)"


def veri_yukle_ve_isle(ham_veri_yolu: Path) -> pd.DataFrame:
    """Ham CSV verisini temizler ve türetilmiş makroekonomik göstergeleri hesaplar."""
    df = pd.read_csv(ham_veri_yolu, encoding="utf-8-sig")

    sayisal_sutunlar = [
        "ort_tufe",
        "min_usd_try",
        "max_usd_try",
        "ort_usd_try",
        "ort_tl_faiz",
    ]
    for col in sayisal_sutunlar:
        df[col] = (
            df[col]
            .astype(str)
            .str.replace(",", ".", regex=False)
            .astype(float)
            .round(2)
        )

    df = df.sort_values("yil").reset_index(drop=True)

    df["tufe_yillik_degisim_yuzde"] = (df["ort_tufe"].pct_change() * 100.0).round(2)
    df["usd_try_yillik_degisim_yuzde"] = (df["ort_usd_try"].pct_change() * 100.0).round(2)
    df["yil_ici_kur_makasi_tl"] = (df["max_usd_try"] - df["min_usd_try"]).round(2)
    df["fisher_reel_faiz_yuzde"] = (
        (
            (1.0 + df["ort_tl_faiz"] / 100.0)
            / (1.0 + df["tufe_yillik_degisim_yuzde"] / 100.0)
            - 1.0
        )
        * 100.0
    ).round(2)
    df["makro_rejim_donemi"] = df["yil"].apply(rejim_ata)

    return df


def istatistikleri_hesapla(df: pd.DataFrame) -> dict:
    """On yıllık kümülatif büyüme, CAGR ve korelasyon istatistiklerini hesaplar."""
    n_donem = len(df) - 1  # 2016 -> 2026 (10 yıllık dönem)

    tufe_bas, tufe_son = df["ort_tufe"].iloc[0], df["ort_tufe"].iloc[-1]
    kur_bas, kur_son = df["ort_usd_try"].iloc[0], df["ort_usd_try"].iloc[-1]

    tufe_kumulatif = ((tufe_son / tufe_bas) - 1.0) * 100.0
    tufe_cagr = ((tufe_son / tufe_bas) ** (1.0 / n_donem) - 1.0) * 100.0

    kur_kumulatif = ((kur_son / kur_bas) - 1.0) * 100.0
    kur_cagr = ((kur_son / kur_bas) ** (1.0 / n_donem) - 1.0) * 100.0

    seviye_r = df["ort_tufe"].corr(df["ort_usd_try"])
    seviye_r2 = seviye_r ** 2

    degisim_df = df.dropna(subset=["tufe_yillik_degisim_yuzde", "usd_try_yillik_degisim_yuzde"])
    degisim_r = degisim_df["tufe_yillik_degisim_yuzde"].corr(
        degisim_df["usd_try_yillik_degisim_yuzde"]
    )

    return {
        "tufe_kumulatif_yuzde": round(tufe_kumulatif, 2),
        "tufe_cagr_yuzde": round(tufe_cagr, 2),
        "kur_kumulatif_yuzde": round(kur_kumulatif, 2),
        "kur_cagr_yuzde": round(kur_cagr, 2),
        "seviye_r": round(seviye_r, 4),
        "seviye_r2": round(seviye_r2, 4),
        "degisim_r": round(degisim_r, 4),
    }


def senaryo_projeksiyonlari_olustur(df: pd.DataFrame) -> pd.DataFrame:
    """2027–2028 dönemi için Baz, Atalet ve Stres senaryo patikalarını hesaplar."""
    son_tufe = float(df["ort_tufe"].iloc[-1])       # 2026: 128.67
    son_kur = float(df["ort_usd_try"].iloc[-1])     # 2026: 46.33

    senaryo_varsayimlari = [
        # (Senaryo, Yıl, Enflasyon %, Kur Artışı %, Nominal Mevduat Faizi %)
        ("Baz (Dezenflasyon)", 2027, 19.50, 15.00, 32.00),
        ("Baz (Dezenflasyon)", 2028, 13.00, 11.00, 22.00),
        ("Atalet",             2027, 26.50, 23.00, 34.00),
        ("Atalet",             2028, 24.00, 21.50, 30.00),
        ("Stres",              2027, 38.00, 36.00, 33.00),
        ("Stres",              2028, 42.00, 40.00, 35.00),
    ]

    satirlar = []
    durum = {}
    for senaryo, yil, enf, kur_artis, faiz in senaryo_varsayimlari:
        onceki_tufe, onceki_kur = durum.get(senaryo, (son_tufe, son_kur))
        yeni_tufe = round(onceki_tufe * (1.0 + enf / 100.0), 2)
        yeni_kur = round(onceki_kur * (1.0 + kur_artis / 100.0), 2)
        reel_faiz = round(((1.0 + faiz / 100.0) / (1.0 + enf / 100.0) - 1.0) * 100.0, 2)

        durum[senaryo] = (yeni_tufe, yeni_kur)
        satirlar.append(
            {
                "senaryo": senaryo,
                "yil": yil,
                "tahmini_ort_tufe": yeni_tufe,
                "tahmini_enflasyon_yuzde": enf,
                "tahmini_ort_usd_try": yeni_kur,
                "tahmini_kur_artisi_yuzde": kur_artis,
                "tahmini_ort_tl_faiz_yuzde": faiz,
                "tahmini_fisher_reel_faiz_yuzde": reel_faiz,
            }
        )

    return pd.DataFrame(satirlar)


def grafikleri_ciz(df: pd.DataFrame, cikti_klasoru: Path) -> None:
    """TÜFE, USD/TRY ve TL Mevduat Faizi grafiklerini yüksek çözünürlüklü PNG olarak kaydeder."""
    cikti_klasoru.mkdir(parents=True, exist_ok=True)
    yillar = df["yil"].astype(str)

    # Grafik 1: TÜFE ve USD/TRY Karşılaştırmalı Sütun Grafiği
    fig, ax1 = plt.subplots(figsize=(11, 5.8), dpi=300)
    x = np.arange(len(yillar))
    genislik = 0.38

    bars1 = ax1.bar(
        x - genislik / 2,
        df["ort_tufe"],
        width=genislik,
        color="#1B365D",
        label="Ortalama TÜFE Endeksi (2025=100)",
    )
    ax1.set_ylabel("TÜFE Endeksi (2025 = 100)", color="#1B365D", fontsize=11, fontweight="bold")
    ax1.tick_params(axis="y", labelcolor="#1B365D")
    ax1.set_xticks(x)
    ax1.set_xticklabels(yillar, fontsize=10)
    ax1.grid(axis="y", linestyle="--", alpha=0.35)

    ax2 = ax1.twinx()
    bars2 = ax2.bar(
        x + genislik / 2,
        df["ort_usd_try"],
        width=genislik,
        color="#D97706",
        label="Ortalama USD/TRY Kuru (TL)",
    )
    ax2.set_ylabel("Ortalama USD/TRY Kuru (TL)", color="#B45309", fontsize=11, fontweight="bold")
    ax2.tick_params(axis="y", labelcolor="#B45309")

    plt.title(
        "Türkiye Ekonomisinde Ortalama TÜFE ve USD/TRY Seyri (2016–2026)",
        fontsize=13,
        fontweight="bold",
        pad=14,
    )
    handles = [bars1, bars2]
    labels = [h.get_label() for h in handles]
    ax1.legend(handles, labels, loc="upper left", frameon=True)
    fig.tight_layout()
    fig.savefig(cikti_klasoru / "grafik_1_tufe_usd.png", dpi=300)
    plt.close(fig)

    # Grafik 2: Nominal TL Mevduat Faizi ve Ex-Post Fisher Reel Faiz
    fig, ax = plt.subplots(figsize=(11, 5.5), dpi=300)
    ax.plot(
        yillar,
        df["ort_tl_faiz"],
        marker="o",
        linewidth=2.4,
        color="#1E40AF",
        label="Ortalama Nominal TL Mevduat Faizi (%)",
    )
    ax.plot(
        yillar,
        df["fisher_reel_faiz_yuzde"],
        marker="s",
        linewidth=2.2,
        linestyle="--",
        color="#DC2626",
        label="Ex-Post Fisher Reel Mevduat Faizi (%)",
    )
    ax.axhline(0, color="#374151", linewidth=1.0, linestyle=":")
    ax.set_ylabel("Yüzde (%)", fontsize=11, fontweight="bold")
    ax.set_title(
        "Nominal TL Mevduat Faizi ve Ex-Post Fisher Reel Getiri (2016–2026)",
        fontsize=13,
        fontweight="bold",
        pad=14,
    )
    ax.grid(True, linestyle="--", alpha=0.35)
    ax.legend(loc="upper left", frameon=True)
    fig.tight_layout()
    fig.savefig(cikti_klasoru / "grafik_2_tl_faiz.png", dpi=300)
    plt.close(fig)


def main() -> None:
    kok = proje_kok_dizini()
    ham_veri_yolu = kok / "data_raw" / "makro_ham_veri_2016_2026.csv"
    islenmis_veri_yolu = kok / "data_processed" / "makro_ozet_2016_2026.csv"
    cikti_klasoru = kok / "outputs"

    df = veri_yukle_ve_isle(ham_veri_yolu)
    islenmis_veri_yolu.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(islenmis_veri_yolu, index=False, encoding="utf-8-sig")

    ozet_istatistikler = istatistikleri_hesapla(df)
    senaryolar_df = senaryo_projeksiyonlari_olustur(df)
    grafikleri_ciz(df, cikti_klasoru)

    print("=" * 72)
    print("TÜRKİYE MAKROEKONOMİK ANALİZ VE 2027–2028 SENARYO ÖZETİ")
    print("=" * 72)
    for k, v in ozet_istatistikler.items():
        print(f"  - {k}: {v}")
    print("\n[Rejim Dönemleri Özeti]")
    rejim_ozet = (
        df.groupby("makro_rejim_donemi", sort=False)[
            ["tufe_yillik_degisim_yuzde", "usd_try_yillik_degisim_yuzde", "ort_tl_faiz", "fisher_reel_faiz_yuzde"]
        ]
        .mean()
        .round(2)
    )
    print(rejim_ozet.to_string())
    print("\n[2027–2028 Senaryo Projeksiyonları]")
    print(senaryolar_df.to_string(index=False))
    print("\nÇıktılar başarıyla güncellendi:", islenmis_veri_yolu, "ve", cikti_klasoru)


if __name__ == "__main__":
    main()
