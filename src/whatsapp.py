"""Mock WhatsApp adapter — template + inbound parsing.

Production: Meta WhatsApp Business API (Cloud API). Templates must be
approved by Meta; marketing templates need opt-in. This module only
formats the exact text that would be sent, and parses inbound text.
No real message is sent from this demo.
"""
TEMPLATES = {
    "recovery_nudge": "Halo {name}! Keranjang kamu di NusaShop masih tersimpan ({total}). {reason} Mau lanjut checkout? Pakai kode {code} untuk diskon {pct}% hari ini.",
    "order_update": "Halo {name}! Pesanan {order_id} kamu sudah {status}. Resi: {tracking}.",
    "handoff_notice": "Halo {name}, chat kamu sudah diteruskan ke tim manusia kami. Mereka akan balas di sini.",
}

def format_template(template_name, **kw):
    return TEMPLATES[template_name].format(**kw)

def rupiah(n):
    return f"Rp{n:,}".replace(",", ".")

def recovery_message(checkout, plan):
    return format_template("recovery_nudge", name=checkout["customer"], total=rupiah(checkout["cart_total_idr"]), reason=plan["message"], code=plan["code"], pct=plan["discount_pct"])
