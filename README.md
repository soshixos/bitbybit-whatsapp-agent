🌐 Live demo: https://soshixos.github.io/bitbybit-whatsapp-agent/

# NusaShop — WhatsApp Shopping Agent + Checkout Recovery

> **English summary:** A working prototype of a WhatsApp AI shopping agent for an
> Indonesian merchant — product finder with transparent scoring, order tracking
> via a Shopify-style adapter, abandoned-checkout recovery with reason-aware
> WhatsApp nudges, guardrails + human handoff, and a 12-case messy-conversation
> evaluation harness. Built December 2026 by Yuni Agung Saputra to demonstrate
> skills for **AI Strategy & Solutions Engineer — bitbybit** (Glints, Jakarta,
> full-time on-site, published 23 Dec 2026).
> It is a prototype — not employment, not production, and not real merchant data.

## Penjelasan jujur (baca dulu)

Prototipe ini dibuat **Desember 2026** sebagai bukti skill untuk melamar
**AI Strategy & Solutions Engineer — bitbybit**.
Prototipe ini **BUKAN**:
- pengalaman kerja di bitbybit atau perusahaan manapun,
- sistem produksi yang sedang berjalan,
- data merchant nyata (semua produk, pesanan, dan checkout di `data/` adalah
  sample fiktif yang saya tulis untuk keperluan demo).

Yang **BENAR** dari prototipe ini:
- Kode Python (stdlib saja) yang benar-benar dijalankan — output di `outputs/`
  dihasilkan dari run nyata, bukan ditulis tangan.
- 10 test otomatis lolos, eval 12/12 lolos.
- 3 tugas inti lowongan dipetakan langsung ke kode, bukan sekadar demo chat.

## Lowongan → bukti di prototipe

| Tugas / syarat lowongan | Bukti di prototipe |
|---|---|
| Build AI agents customers actually use — bantu shopper menemukan produk di WhatsApp | `src/agent.py` — `recommend()` dengan scoring transparan (budget, concern kulit, kategori, rating, stok). Harga/stok selalu dari katalog, tidak pernah dikarang |
| Connect agent to merchant's order system | `src/shopify.py` — adapter gaya Shopify (produk, pesanan, abandoned checkout, discount code, webhook). Ganti `ShopifyMock` dengan client Shopify asli tanpa ubah `agent.py` |
| Recover checkouts that would otherwise be lost | `src/agent.py:recovery_plan()` + `src/whatsapp.py` — nudge WhatsApp sesuai alasan abandon (ongkir / ragu ukuran / pembayaran / harga), diskon 10% jika ≥Rp200rb, 5% jika di bawah itu |
| Find the right problem — talk to customers, map workflow, agree success | `docs/process-audit.md` — problem discovery, workflow map, definisi sukses (conversion, resolution, time saved), tradeoff |
| Make it reliable — test messy conversations, debug failed actions, protect data, handoff to person | `src/eval.py` + 12 kasus berantakan (typo, code-switch ID/EN, stok habis, order ID salah, komplain). Komplain/refund dan gagal bayar 2x → handoff, tidak pernah menyetujui refund. PII diredaksi di log |
| Own the result — conversion, resolution, time saved | `src/metrics.py` + `outputs/metrics.json` — semua angka dilabeli DEMO SIMULATION, bukan hasil bisnis nyata |
| Technical depth — JS/TS or Python, APIs, databases, Git | Python (stdlib), adapter API + webhook, data JSON sebagai store demo, repo Git. Demo live di `docs/index.html` memakai logika yang sama dalam JS |
| Judgment — explain why solution matters to business | README ini + process-audit: kenapa recovery dulu, kenapa handoff, kenapa tidak diskon sembarangan |
| Bahasa Indonesia + English, full-time Jakarta office | Komunikasi demo bilingual (ID/EN). **Catatan jujur: saya tinggal di Baturaden, Purwokerto — peran ini on-site Jakarta, jadi butuh relokasi / bersedia pindah ke Jakarta.** |
| Strong fresh grads welcome | S1 Agroteknologi, Jan 2026. Tidak ada syarat pengalaman 1–3 tahun di lowongan ini — yang diminta adalah bukti membangun |
| Proof you build — show one thing you're proud of | Prototipe ini. Yang sulit: jangan sampai agent mengarang stok/harga, dan jangan sampai agent sok menyelesaikan komplain. Yang terjadi: eval 12/12, recovery simulasi 2/4 |

## Hasil run nyata (23 Des 2026)

```bash
python3 src/main.py --demo
# Demo done: eval 12/12 (100%), recovery 2/4 simulated
python3 -m pytest tests/ -v
# 10 passed
```

- Eval: **12/12 (100%)** — 10 selesai tanpa manusia, 2 handoff yang benar (komplain/refund, gagal bayar 2x)
- Recovery (simulasi): **2/4 checkout pulih, nilai Rp437.400** — CHK-201 (ongkir, 10%) dan CHK-204 (harga, 10%). CHK-202 (ragu ukuran, diskon 5%) dan CHK-205 (sudah 320 menit) tidak pulih di simulasi — jujur dicatat, bukan disembunyikan
- Waktu: balasan pertama 8 detik di demo (baseline manual ~4 jam, klaim merchant — bukan pengukuran saya)
- Hemat waktu simulasi: **7,8 jam/minggu** untuk 120 chat/minggu

Semua angka pemulihan adalah **simulasi**. Butuh uji A/B nyata sebelum diklaim sebagai hasil bisnis.

## Arsitektur

```
WhatsApp (demo) → agent.py (intent, rekomendasi, order, handoff)
                 → shopify.py (ShopifyMock: produk/pesanan/checkout/diskon/webhook)
                 → whatsapp.py (template Meta WhatsApp Business API)
                 → eval.py (12 kasus berantakan) + metrics.py (conversion/resolution/time)
                 → outputs/*.json + demo_transcript.md
```

## Cara menjalankan

```bash
cd bitbybit-whatsapp-agent
python3 src/main.py --demo                 # semua workflow, tulis outputs/
python3 src/main.py --eval                 # eval saja
python3 src/main.py --chat "cari serum buat kulit berminyak, budget 150rb"
python3 -m pytest tests/ -v                # 10 test (pakai venv bila pytest tidak ada di python3 sistem)
```

Live demo (tanpa install): buka `docs/index.html` — chat WhatsApp interaktif,
pencari produk, pelacak pesanan (coba `NUSA-1042` dan `NUSA-9999`),
simulator recovery checkout, dan dashboard metrik.

## Batasan yang saya ketahui

- Rekomendasi berbasis aturan + scoring, bukan LLM — sengaja, supaya harga/stok
  tidak bisa dikarang dan perilakunya bisa diuji deterministik. LLM bisa
  ditambahkan sebagai layer percakapan di atasnya, dengan katalog sebagai
  satu-satunya sumber kebenaran.
- Tidak ada integrasi WhatsApp / Shopify asli — butuh akses API merchant
  (token, template Meta yang disetujui, opt-in pelanggan).
- Data fiktif. Evaluasi 12 kasus adalah uji internal, bukan uji pengguna nyata.

## Tentang saya

Yuni Agung Saputra — S1 Agroteknologi, Universitas Muhammadiyah Purwokerto,
lulus Jan 2026. Proyek AI Nov–Des 2026: LuxShell, GlanceMail, TriagePilot,
PanenAI, EvalKit Indonesia. Pengguna AI reguler sejak 2024 (tugas, analisis
data, cari informasi lebih cepat). LinkedIn: https://www.linkedin.com/in/yuni-agung-saputra
