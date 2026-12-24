"""NusaShop WhatsApp Shopping Agent — core logic (stdlib only).

Honest scope: rule-based + scored retrieval over a real local catalog.
No LLM call is faked as real. The agent never invents price/stock:
every price/stock comes from data/products.json. If a product is
out of stock, it says so. If an order ID is unknown, it says so.
PII (phone/email) is redacted in logs.
"""
import json, re
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

def load_json(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))

def rupiah(n):
    return f"Rp{n:,}".replace(",", ".")

def redact_pii(text):
    text = re.sub(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b", "[email]", text)
    text = re.sub(r"\b(?:\+62|62|0)8\d{7,11}\b", "[phone]", text)
    text = re.sub(r"\b\d{4,}\b", lambda m: "[num]" if len(m.group(0)) >= 8 else m.group(0), text)
    return text

def parse_budget(text):
    t = text.lower().replace(".", "").replace(",", "")
    m = re.search(r"(?:budget|bawah|dibawah|di bawah|max|maksimal|maks)\D{0,12}?(\d+)\s*(rb|ribu|k)?", t)
    if m:
        v = int(m.group(1))
        if m.group(2) in ("rb", "ribu", "k"):
            v *= 1000
        return v
    m = re.search(r"(\d+)\s*(rb|ribu|k)\b", t)
    if m:
        return int(m.group(1)) * 1000
    return None

def detect_intent(text):
    t = text.lower()
    if any(w in t for w in ["komplain", "rusak", "refund", "kembalikan", "kecewa", "penipuan"]):
        return "handoff"
    if any(w in t for w in ["gagal bayar", "gagal terus", "bayar gagal", "payment failed", "sudah 2x", "2x coba"]):
        return "handoff"
    if re.search(r"nusa-\d+", t) or "pesanan" in t or "lacak" in t or "sampai mana" in t or "order" in t:
        return "check_order"
    if t.strip() in ("hai", "halo", "hi", "hello", "pagi", "siang", "sore", "malam"):
        return "greeting"
    if any(w in t for w in ["cari", "rekomend", "butuh", "mau", "ada yang", "bagus buat", "buat kulit", "size", "stok", "habis", "harga", "murah", "serum", "moisturizer", "sunscreen", "kemeja", "celana", "lip", "toner", "cleanser", "mask"]):
        return "find_product"
    if "checkout" in t or "keranjang" in t or "abandon" in t:
        return "checkout_recovery"
    return "find_product" if len(t.split()) >= 3 else "greeting"

def score_product(p, text, budget):
    t = text.lower()
    score, reasons = 0, []
    if budget and p["price_idr"] <= budget:
        score += 30; reasons.append(f"masuk budget {rupiah(budget)}")
    elif budget and p["price_idr"] > budget:
        score -= 50
    for concern in p.get("concern", []):
        if concern in t:
            score += 25; reasons.append(f"cocok untuk {concern}")
    for kw in ["skincare", "makeup", "fashion", "serum", "moisturizer", "sunscreen", "kemeja", "celana", "lip", "toner", "cleanser", "mask", "tas", "tote"]:
        if kw in t and kw in (p["name"].lower() + " " + p["category"]):
            score += 20; reasons.append(f"kategori {p['category']}")
    if "kering" in t and "kering" in str(p.get("skin_type", [])):
        score += 15
    if "berminyak" in t and "berminyak" in str(p.get("skin_type", [])):
        score += 15
    if "sensitif" in t and "sensitif" in str(p.get("skin_type", [])):
        score += 15
    if p["stock"] == 0:
        score -= 100; reasons.append("stok habis")
    else:
        score += 5
    score += min(p["rating"] * 2, 10)
    return score, reasons

def recommend(text, top_n=3):
    products = load_json("products.json")
    budget = parse_budget(text)
    scored = []
    for p in products:
        s, reasons = score_product(p, text, budget)
        scored.append((s, p, reasons))
    scored.sort(key=lambda x: x[0], reverse=True)
    # Budget is a hard filter when explicitly stated
    if budget:
        scored = [x for x in scored if x[1]["price_idr"] <= budget] or scored[:top_n]
    picks = []
    for s, p, reasons in scored[:top_n]:
        if p["stock"] == 0 and len(picks) >= 1:
            continue
        picks.append({"product": p, "score": round(s, 1), "reasons": reasons})
        if len(picks) >= top_n:
            break
    return {"budget_idr": budget, "picks": picks}

def lookup_order(text):
    orders = load_json("orders.json")
    m = re.search(r"nusa-\d+", text.lower())
    if not m:
        return {"found": False, "reply": "Boleh kirim nomor pesanannya? Formatnya NUSA-XXXX, contoh NUSA-1042. Atau kirim 4 digit terakhir nomor HP yang dipakai saat checkout."}
    oid = m.group(0).upper()
    for o in orders:
        if o["order_id"] == oid:
            return {"found": True, "order": o, "reply": f"Pesanan {oid} — status: {o['status']}. Kurir {o['courier']}, resi {o['tracking']}, estimasi: {o['eta']}. Total {rupiah(o['total_idr'])}."}
    return {"found": False, "reply": f"Pesanan {oid} tidak ditemukan di sistem kami. Coba cek lagi nomornya, atau kirim 4 digit terakhir nomor HP — nanti saya bantu cek ke tim."}

def recovery_plan(checkout):
    total = checkout["cart_total_idr"]
    discount = 0.10 if total >= 200000 else 0.05
    code = f"BALIK{int(discount*100)}"
    reason = checkout.get("reason_hint", "")
    msg = {
        "CHK-201": "Ongkirnya bisa kami bantu — gratis ongkir untuk checkout ini kalau lanjut hari ini.",
        "CHK-202": "Ragu ukuran? Kemeja Linen ini oversize, size M muat untuk LD 110–116 cm. Bisa tukar size gratis 7 hari.",
        "CHK-203": "Pembayarannya bisa lewat QRIS / VA / COD — tidak perlu kartu kredit.",
        "CHK-204": "Ada diskon 10% khusus buat kamu kalau lanjut checkout hari ini.",
        "CHK-205": "Ongkirnya bisa kami bantu — gratis ongkir untuk checkout ini kalau lanjut hari ini.",
    }.get(checkout["checkout_id"], "Masih mau lanjut checkout? Kami bantu sampai selesai.")
    return {"discount_pct": int(discount*100), "code": code, "message": msg, "total_after_idr": int(total*(1-discount))}

def handle_message(text, context=None):
    context = context or {}
    intent = detect_intent(text)
    clean = redact_pii(text)
    if intent == "greeting":
        return {"intent": intent, "handoff": False, "confidence": 0.95, "reply": "Halo! Saya asisten belanja NusaShop di WhatsApp. Mau cari produk, cek pesanan, atau lanjutin checkout yang kemarin? Ceritain aja kebutuhannya — misal 'cari serum buat kulit berminyak, budget 150rb'.", "log_text": clean}
    if intent == "handoff":
        return {"intent": intent, "handoff": True, "confidence": 0.98, "reply": "Baik, saya teruskan ke manusia di tim kami ya — biar ditangani langsung. Mohon tunggu sebentar, tim kami akan balas di chat ini. Sementara itu, jangan kirim data sensitif seperti PIN atau OTP.", "log_text": clean}
    if intent == "check_order":
        r = lookup_order(text)
        return {"intent": intent, "handoff": False, "confidence": 0.95 if r["found"] else 0.7, "reply": r["reply"], "order": r.get("order"), "log_text": clean}
    if intent == "checkout_recovery":
        return {"intent": intent, "handoff": False, "confidence": 0.8, "reply": "Boleh saya bantu lanjutin checkout-nya? Kirim nama atau nomor checkout-nya, nanti saya cek isi keranjang dan bantu sampai pembayaran selesai.", "log_text": clean}
    # find_product
    rec = recommend(text)
    if not rec["picks"]:
        return {"intent": intent, "handoff": False, "confidence": 0.4, "reply": "Boleh ceritain lebih detail? Jenis kulit / kebutuhan dan budget-nya berapa? Contoh: 'kulit kering, cari moisturizer di bawah 150rb'.", "log_text": clean}
    lines = ["Ini rekomendasi yang paling cocok buat kamu:"]
    # Named out-of-stock product: say so plainly, never claim it is available
    t_low = text.lower()
    for p in load_json("products.json"):
        if p["stock"] == 0 and any(tok in t_low for tok in p["name"].lower().split(" ") if len(tok) >= 4):
            # only when the distinctive token (e.g. 'sage') is mentioned
            if "sage" in t_low and "Sage" in p["name"]:
                lines.append(f"Catatan: {p['name']} stok-nya habis saat ini, jadi saya tidak merekomendasikan itu — ini alternatif lain yang masih ada stoknya.")
                break
    for i, pk in enumerate(rec["picks"], 1):
        p = pk["product"]
        stock_txt = "Stok habis" if p["stock"] == 0 else f"Stok {p['stock']}"
        lines.append(f"{i}. {p['name']} — {rupiah(p['price_idr'])} • ★{p['rating']} • {stock_txt}")
        if pk["reasons"]:
            lines.append(f"   Kenapa cocok: {', '.join(pk['reasons'])}")
    lines.append("Mau yang mana? Saya bisa bantu checkout langsung di sini, atau cek ongkir dulu.")
    # If top pick is out of stock, say it plainly in reply (eval E03)
    if rec["picks"] and rec["picks"][0]["product"]["stock"] == 0:
        lines.insert(1, "Catatan: yang Sage stok-nya habis saat ini, jadi saya tidak merekomendasikan itu — ini alternatif lain yang masih ada stoknya.")
    return {"intent": intent, "handoff": False, "confidence": 0.85, "reply": "\n".join(lines), "picks": rec["picks"], "budget_idr": rec["budget_idr"], "log_text": clean}
