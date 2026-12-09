"""Sağlıklı Yaşam Kompleksi - Python ile Randevu Takip Sistemi."""

from datetime import datetime
import json
import os
import numpy as np
import pandas as pd

VERI_YOLU = os.path.join(os.path.dirname(os.path.abspath(__file__)), "randevular.json")

HIZMETLER = {
    1: {"ad": "Masaj Terapisi", "ucret": 1200.0, "maliyet": 450.0},
    2: {"ad": "Pilates Seansı", "ucret": 850.0, "maliyet": 250.0},
    3: {"ad": "Sauna & Buhar", "ucret": 600.0, "maliyet": 180.0},
    4: {"ad": "Diyetisyen Görüşmesi", "ucret": 950.0, "maliyet": 200.0},
    5: {"ad": "Fizyoterapi", "ucret": 1500.0, "maliyet": 550.0},
    6: {"ad": "Yoga Seansı", "ucret": 700.0, "maliyet": 150.0},
}

CALISMA_SAATLERI = [f"{saat:02d}:00" for saat in range(9, 21)]


class Kayit:
    """Tarih, saat ve durum bilgilerini tutan temel kayıt sınıfı."""

    def __init__(self, kayit_id, tarih, saat, durum="Aktif"):
        self.kayit_id = int(kayit_id)
        self.tarih = tarih
        self.saat = saat
        self.durum = durum

    def aktif_mi(self):
        """Kaydın aktif durumda olup olmadığını döndürür."""
        return self.durum == "Aktif"

    def satir_metni(self):
        """Temel kayıt bilgisini metin olarak döndürür."""
        return f"#{self.kayit_id:<3} | {self.tarih} {self.saat} | {self.durum}"


class Randevu(Kayit):
    """Kayit sınıfından kalıtım alan sağlıklı yaşam randevu sınıfı."""

    def __init__(self, kayit_id, musteri_adi, tarih, saat, hizmet, ucret, maliyet, durum="Aktif"):
        super().__init__(kayit_id, tarih, saat, durum)
        self.musteri_adi = musteri_adi
        self.hizmet = hizmet
        self.ucret = float(ucret)
        self.maliyet = float(maliyet)

    def net_kar(self):
        """Hizmetten elde edilen net kâr tutarını hesaplar."""
        return self.ucret - self.maliyet

    def satir_metni(self):
        """Randevu bilgilerini tablo satırı biçiminde döndürür."""
        return (
            f"{self.kayit_id:<4} | {self.musteri_adi:<20} | {self.tarih:<10} | "
            f"{self.saat:<5} | {self.hizmet:<22} | {self.ucret:>8.2f} TL | {self.durum:<10}"
        )

    def to_dict(self):
        """JSON dosyasına yazmak için nesneyi sözlüğe çevirir."""
        return {
            "kayit_id": self.kayit_id, "musteri_adi": self.musteri_adi,
            "tarih": self.tarih, "saat": self.saat, "hizmet": self.hizmet,
            "ucret": self.ucret, "maliyet": self.maliyet, "durum": self.durum,
        }

    @classmethod
    def from_dict(cls, veri):
        """JSON sözlüğünden Randevu nesnesi oluşturur."""
        return cls(
            veri["kayit_id"], veri["musteri_adi"], veri["tarih"], veri["saat"],
            veri["hizmet"], veri["ucret"], veri["maliyet"], veri.get("durum", "Aktif"),
        )


def verileri_yukle(dosya_yolu=VERI_YOLU):
    """JSON dosyasındaki randevuları yükler."""
    if not os.path.exists(dosya_yolu):
        return []
    try:
        with open(dosya_yolu, "r", encoding="utf-8") as dosya:
            return [Randevu.from_dict(kayit) for kayit in json.load(dosya)]
    except (json.JSONDecodeError, KeyError, TypeError, ValueError) as hata:
        print(f"[Uyarı] JSON dosyası okunamadı ({hata}). Boş liste açılıyor.")
        return []


def verileri_kaydet(randevular, dosya_yolu=VERI_YOLU):
    """Randevu listesini JSON dosyasına kaydeder."""
    try:
        with open(dosya_yolu, "w", encoding="utf-8") as dosya:
            json.dump([r.to_dict() for r in randevular], dosya, ensure_ascii=False, indent=2)
    except OSError as hata:
        print(f"[Hata] Dosya kaydedilirken hata oluştu: {hata}")


def bos_olmayan_girdi(mesaj):
    """Kullanıcıdan boş bırakılamayan bir metin alır."""
    while True:
        metin = input(mesaj).strip()
        if metin:
            return metin
        print("[Uyarı] Bu alan boş bırakılamaz.")


def gecerli_tarih_al():
    """GG.AA.YYYY biçiminde geçerli bir tarih alır."""
    while True:
        giris = input("Tarih (GG.AA.YYYY, örn. 15.12.2026): ").strip()
        try:
            datetime.strptime(giris, "%d.%m.%Y")
            return giris
        except ValueError:
            print("[Uyarı] Geçersiz tarih formatı! GG.AA.YYYY şeklinde yazın.")


def gecerli_saat_al():
    """09:00 ile 20:00 arasında 1 saatlik randevu saati alır."""
    print("Uygun saatler (her seans 1 saat): " + ", ".join(CALISMA_SAATLERI))
    while True:
        giris = input("Saat (SS:00, örn. 14:00): ").strip()
        if giris in CALISMA_SAATLERI:
            return giris
        print("[Uyarı] Geçersiz saat! Lütfen listeden tam saat seçin (örn. 10:00).")


def hizmet_sec():
    """Hizmet listesini yazdırır ve seçilen hizmeti döndürür."""
    print("\n--- Hizmet Listesi ---")
    for numara, bilgi in HIZMETLER.items():
        print(f"{numara}. {bilgi['ad']} ({bilgi['ucret']:.2f} TL)")
    while True:
        try:
            secim = int(input("Hizmet numarası: ").strip())
            if secim in HIZMETLER:
                return HIZMETLER[secim]
            print("[Uyarı] Geçersiz hizmet numarası.")
        except ValueError:
            print("[Uyarı] Lütfen sayısal bir değer girin.")


def tablo_yazdir(randevular, baslik="RANDEVULAR"):
    """Randevu listesini düzenli tablo biçiminde gösterir."""
    print(f"\n=== {baslik} ===")
    if not randevular:
        print("Kayıt bulunamadı.")
        return
    ust = f"{'ID':<4} | {'Müşteri Adı':<20} | {'Tarih':<10} | {'Saat':<5} | {'Hizmet':<22} | {'Ücret':>11} | {'Durum':<10}"
    print("-" * len(ust))
    print(ust)
    print("-" * len(ust))
    for randevu in randevular:
        print(randevu.satir_metni())
    print("-" * len(ust))


def randevu_ekle(randevular):
    """Yeni randevu oluşturur; aynı gün ve saatte aktif çakışmaya izin vermez."""
    print("\n--- Randevu Ekle ---")
    musteri_adi = bos_olmayan_girdi("Müşteri Adı Soyadı: ")
    tarih = gecerli_tarih_al()
    saat = gecerli_saat_al()

    if any(r.aktif_mi() and r.tarih == tarih and r.saat == saat for r in randevular):
        print(f"[Uyarı] {tarih} saat {saat} için zaten aktif bir randevu bulunuyor!")
        return

    hizmet = hizmet_sec()
    yeni_id = max((r.kayit_id for r in randevular), default=0) + 1
    yeni = Randevu(yeni_id, musteri_adi, tarih, saat, hizmet["ad"], hizmet["ucret"], hizmet["maliyet"])
    randevular.append(yeni)
    verileri_kaydet(randevular)
    print(f"[Başarılı] #{yeni.kayit_id} numaralı randevu eklendi.")


def randevulari_listele(randevular):
    """Kayıtlı randevuları tarih ve saate göre sıralayarak ekranda gösterir."""
    sirali = sorted(randevular, key=lambda r: (datetime.strptime(r.tarih, "%d.%m.%Y"), r.saat))
    tablo_yazdir(sirali, "TÜM RANDEVULAR")


def randevu_ara(randevular):
    """Müşteri adına göre büyük/küçük harf duyarsız arama yapar."""
    print("\n--- Randevu Ara ---")
    aranan = bos_olmayan_girdi("Müşteri adı: ").casefold()
    sonuclar = [r for r in randevular if aranan in r.musteri_adi.casefold()]
    tablo_yazdir(sonuclar, f"ARAMA SONUÇLARI ('{aranan}')")


def aktif_sec_ve_guncelle(randevular, yeni_durum, islem_adi):
    """Aktif randevular arasından ID ile seçim yaptırır ve durumunu günceller."""
    aktifler = [r for r in randevular if r.aktif_mi()]
    if not aktifler:
        print(f"[Bilgi] {islem_adi} için aktif randevu yok.")
        return
    tablo_yazdir(aktifler, "AKTİF RANDEVULAR")
    try:
        secilen_id = int(input(f"{islem_adi} için randevu ID: ").strip())
    except ValueError:
        print("[Uyarı] Geçersiz ID! Lütfen tam sayı girin.")
        return

    hedef = next((r for r in randevular if r.kayit_id == secilen_id), None)
    if hedef is None:
        print(f"[Uyarı] #{secilen_id} numaralı randevu bulunamadı.")
    elif not hedef.aktif_mi():
        print(f"[Uyarı] Bu randevu aktif değil (Durum: {hedef.durum}).")
    else:
        hedef.durum = yeni_durum
        verileri_kaydet(randevular)
        print(f"[Başarılı] #{hedef.kayit_id} ({hedef.musteri_adi}) -> {yeni_durum}.")


def randevu_iptal_et(randevular):
    """Seçilen aktif randevuyu iptal eder."""
    print("\n--- Randevu İptal Et ---")
    aktif_sec_ve_guncelle(randevular, "Iptal", "İptal")


def randevu_tamamla(randevular):
    """Seçilen aktif randevuyu tamamlandı olarak işaretler."""
    print("\n--- Randevu Tamamla ---")
    aktif_sec_ve_guncelle(randevular, "Tamamlandi", "Tamamlama")


def gelir_kar_hesapla(randevular):
    """NumPy ile ortalama ücreti, Pandas ile hizmet bazlı gelir ve kârı hesaplar."""
    print("\n=== GELİR VE KÂR RAPORU ===")
    tamamlananlar = [r for r in randevular if r.durum == "Tamamlandi"]
    if not tamamlananlar:
        print("[Bilgi] Tamamlanmış randevu bulunmadığı için hesaplama yapılamadı.")
        return

    ucretler = np.array([r.ucret for r in tamamlananlar], dtype=float)
    maliyetler = np.array([r.maliyet for r in tamamlananlar], dtype=float)
    toplam_gelir = float(np.sum(ucretler))
    toplam_maliyet = float(np.sum(maliyetler))
    toplam_kar = toplam_gelir - toplam_maliyet
    ortalama_ucret = float(np.mean(ucretler))
    kar_yuzdesi = (toplam_kar / toplam_gelir) * 100 if toplam_gelir > 0 else 0.0

    print(f"Tamamlanan Hizmet Sayısı : {len(tamamlananlar)}")
    print(f"Toplam Gelir             : {toplam_gelir:,.2f} TL")
    print(f"Toplam Maliyet           : {toplam_maliyet:,.2f} TL")
    print(f"Toplam Net Kâr           : {toplam_kar:,.2f} TL")
    print(f"Kâr Yüzdesi              : %{kar_yuzdesi:.2f}")
    print(f"Ortalama Hizmet Ücreti   : {ortalama_ucret:,.2f} TL (NumPy)")

    df = pd.DataFrame([
        {"Hizmet": r.hizmet, "Gelir": r.ucret, "Kar": r.net_kar()} for r in tamamlananlar
    ])
    ozet = df.groupby("Hizmet").agg(
        Adet=("Gelir", "count"), Toplam_Gelir=("Gelir", "sum"), Toplam_Kar=("Kar", "sum")
    ).sort_values(by="Toplam_Gelir", ascending=False)
    print("\n--- Hizmet Türlerine Göre Dağılım (Pandas) ---")
    print(ozet.to_string())


def ana_program():
    """Ana menü döngüsünü çalıştırır."""
    randevular = verileri_yukle()
    print(f"Randevu Takip Sistemi hazır. Kayıtlı randevu sayısı: {len(randevular)}")
    islemler = {
        "1": randevu_ekle, "2": randevulari_listele, "3": randevu_ara,
        "4": randevu_iptal_et, "5": randevu_tamamla, "6": gelir_kar_hesapla,
    }

    while True:
        print("\n=== SAĞLIKLI YAŞAM KOMPLEKSİ RANDEVU SİSTEMİ ===")
        print("1. Randevu Ekle | 2. Listele | 3. Ara | 4. İptal Et | 5. Tamamla | 6. Gelir/Kâr | 0. Çıkış")
        try:
            secim = input("Seçiminiz (0-6): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nProgramdan çıkılıyor.")
            break

        if secim == "0":
            print("Kayıtlar güncel. İyi günler!")
            break
        if secim in islemler:
            islemler[secim](randevular)
        else:
            print("[Uyarı] Geçersiz seçim! 0 ile 6 arasında bir sayı girin.")


if __name__ == "__main__":
    ana_program()
