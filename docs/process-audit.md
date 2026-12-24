# Process audit — NusaShop WhatsApp Agent (untuk bitbybit)

## 1. Masalah yang tepat (find the right problem)

Merchant fiktif NusaShop (skincare + fashion, jualan utama via WhatsApp):
- Pembeli tanya produk, dibalas ~4 jam kemudian — keburu beli di tempat lain.
- Pembeli bingung pilih produk (kulit berminyak vs kering, ukuran, budget) — CS jawab manual, tidak konsisten.
- 22 checkout/minggu ditinggalkan, tidak ada follow-up sama sekali — 0% pulih.
- CS kewalahan: pertanyaan yang sama berulang (stok, harga, lacak pesanan).

Yang **bukan** masalahnya: merchant tidak butuh chatbot yang bisa ngobrol panjang.
Mereka butuh: jawaban cepat yang benar, dan checkout yang kembali.

## 2. Workflow yang dipetakan

```
Pembeli chat WhatsApp
  → Intent: cari produk / cek pesanan / lanjut checkout / komplain
  → Cari produk: scoring dari katalog (budget + concern + rating + stok)
  → Cek pesanan: lookup order ID di sistem merchant (Shopify-style)
  → Checkout ditinggalkan ≥30 menit: nudge WhatsApp sesuai alasan
  → Komplain / refund / gagal bayar 2x: handoff ke manusia, agent diam
  → Semua langkah: log tanpa PII, metrik conversion / resolution / time saved
```

Definisi sukses yang disepakati (untuk uji nyata, bukan klaim demo):
- First reply < 1 menit (dari ~4 jam)
- Resolution tanpa manusia ≥ 70% untuk pertanyaan produk + lacak pesanan
- Recovery checkout ≥ 15% dalam 30 hari pertama
- Zero hallucination: 0 kasus agent mengarang harga/stok di eval

## 3. Tradeoff yang dijelaskan plain

- **Aturan + scoring, bukan LLM penuh.** Keuntungan: deterministik, bisa diuji,
  tidak mengarang harga. Kerugian: kurang luwes untuk percakapan bebas.
  Keputusan: LLM boleh jadi layer percakapan, tapi katalog tetap satu-satunya
  sumber kebenaran harga/stok.
- **Diskon tidak sembarangan.** Hanya 10% untuk keranjang ≥Rp200rb, 5% di bawah itu,
  sekali pakai, 24 jam. Kalau semua abandon dikasih diskon besar, margin habis
  dan pelanggan belajar menunggu diskon.
- **Handoff cepat, bukan sok menyelesaikan.** Komplain, refund, gagal bayar 2x
  langsung ke manusia. Agent yang sok menyelesaikan komplain merusak kepercayaan
  lebih parah daripada agent yang mengaku tidak bisa.
- **Nudge sekali, bukan spam.** Satu pesan recovery per checkout, dalam 24 jam.
  WhatsApp Business API butuh template disetujui Meta + opt-in pelanggan.

## 4. Yang sulit, dan yang terjadi

- Sulit: jangan sampai agent bilang produk habis itu "tersedia", dan jangan sampai
  agent mengarang status pesanan yang nomornya salah (NUSA-9999).
  Solusi: stok/harga/status hanya dibaca dari data; order ID tidak dikenal → jawab
  tidak ditemukan + minta cek ulang.
- Sulit: percakapan berantakan — typo ("kkk serumnya abis gk?"), code-switch ID/EN,
  pertanyaan samar ("yang bagus buat kusam").
  Hasil: eval 12/12 lolos, termasuk 2 handoff yang benar.
- Yang belum terbukti: angka recovery 2/4 adalah simulasi dengan aturan sederhana
  (diskon ≥10% + abandon ≤200 menit → pulih). Di dunia nyata, pemulihan tergantung
  alasan sebenarnya, harga, dan timing — butuh uji A/B.

## 5. Kalau dilanjutkan ke merchant nyata

1. Sambungkan Shopify Admin API (read products/orders/checkouts) + WhatsApp Cloud API.
2. Minta template recovery disetujui Meta; kumpulkan opt-in di checkout.
3. Uji A/B 2 minggu: grup recovery vs tanpa recovery, ukur conversion + komplain.
4. Tambah evaluasi mingguan dari chat nyata (yang gagal → perbaiki aturan / tambah kasus eval).
5. Audit keamanan: token di secret manager, log tanpa PII, akses CS dibatasi per peran.
