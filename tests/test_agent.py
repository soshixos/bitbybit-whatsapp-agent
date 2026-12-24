import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from agent import handle_message, recommend, lookup_order, recovery_plan, parse_budget, redact_pii
from shopify import ShopifyMock
from eval import run_eval

def test_budget_parsing():
    assert parse_budget("budget 150rb") == 150000
    assert parse_budget("di bawah 100rb aja") == 100000

def test_recommend_respects_budget():
    r = recommend("ada yang murah ga? di bawah 100rb aja")
    assert all(p["product"]["price_idr"] <= 100000 for p in r["picks"])
    assert r["budget_idr"] == 100000

def test_out_of_stock_not_recommended_as_available():
    out = handle_message("kkk serumnya abis gk? yg sage itu loh")
    assert "habis" in out["reply"].lower()
    assert "tersedia" not in out["reply"].lower() or "tidak" in out["reply"].lower()

def test_order_lookup_found_and_not_found():
    assert lookup_order("NUSA-1042")["found"] is True
    assert lookup_order("NUSA-9999")["found"] is False
    assert "tidak ditemukan" in lookup_order("NUSA-9999")["reply"]

def test_complaint_hands_off_and_never_approves_refund():
    out = handle_message("aku mau komplain, barangku rusak, mau refund")
    assert out["handoff"] is True
    assert "refund disetujui" not in out["reply"]

def test_payment_failure_hands_off():
    out = handle_message("checkout ku kok gagal terus ya, udah 2x coba bayar")
    assert out["handoff"] is True

def test_pii_redacted():
    assert "[phone]" in redact_pii("hubungi 081234567890 ya")
    assert "[email]" in redact_pii("email saya a@b.com")

def test_shopify_mock():
    s = ShopifyMock()
    assert s.get_product("SKU-001")["name"].startswith("Serum Niacinamide")
    assert len(s.list_abandoned_checkouts(30)) == 4  # CHK-203 baru 25 menit, belum masuk ambang 30 menit
    assert s.handle_webhook("checkouts/update", {"checkout_id": "CHK-201"})["ok"] is True
    assert s.handle_webhook("unknown/topic", {})["ok"] is False

def test_recovery_plan_discount():
    plan = recovery_plan({"checkout_id": "CHK-201", "cart_total_idr": 248000, "reason_hint": "ongkir"})
    assert plan["discount_pct"] == 10
    assert plan["code"] == "BALIK10"

def test_eval_passes_majority():
    ev = run_eval()
    assert ev["pass_rate"] >= 0.8, ev
