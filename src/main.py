"""CLI demo runner. Usage:
  python3 src/main.py --demo      # full end-to-end run, writes outputs/
  python3 src/main.py --eval      # eval only
  python3 src/main.py --chat "teks..."  # single message
"""
import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from agent import handle_message, recovery_plan, load_json, rupiah
from shopify import ShopifyMock
from whatsapp import recovery_message
from eval import run_eval
from metrics import compute

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "outputs"

def demo():
    OUT.mkdir(exist_ok=True)
    shop = ShopifyMock()
    # 1. Product finder demo
    demo_chats = [
        "kak cari serum buat kulit berminyak dan jerawatan, budget 150rb",
        "halo min, pesanan ku NUSA-1042 udah sampai mana ya?",
        "kemeja linen putih size L masih ada?",
        "aku mau komplain, barangku rusak pas sampai, mau refund",
    ]
    transcript = []
    for msg in demo_chats:
        out = handle_message(msg)
        transcript.append({"user": msg, "intent": out["intent"], "handoff": out["handoff"], "reply": out["reply"]})
    # 2. Checkout recovery simulation
    abandoned = shop.list_abandoned_checkouts(min_minutes=30)
    recovery = []
    for c in abandoned:
        plan = recovery_plan(c)
        # Simulate: recover if discount >=10% or reason is size/payment help (not price-only, not >300 min old)
        recovered = plan["discount_pct"] >= 10 and c["abandoned_minutes_ago"] <= 200
        recovery.append({**c, **plan, "whatsapp_message": recovery_message(c, plan), "recovered": recovered})
    # 3. Eval + metrics
    ev = run_eval()
    met = compute(ev, recovery)
    (OUT/"eval_report.json").write_text(json.dumps(ev, indent=2, ensure_ascii=False), encoding="utf-8")
    (OUT/"recovery_report.json").write_text(json.dumps(recovery, indent=2, ensure_ascii=False), encoding="utf-8")
    (OUT/"metrics.json").write_text(json.dumps(met, indent=2, ensure_ascii=False), encoding="utf-8")
    (OUT/"run_log.json").write_text(json.dumps({"demo_chats": transcript, "abandoned_checked": len(abandoned)}, indent=2, ensure_ascii=False), encoding="utf-8")
    lines = ["# Demo transcript — NusaShop WhatsApp Agent\n"]
    for t in transcript:
        lines.append(f"**User:** {t['user']}\n\n**Agent ({t['intent']}, handoff={t['handoff']}):** {t['reply']}\n")
    lines.append(f"\n## Recovery\nRecovered (simulated): {sum(1 for r in recovery if r['recovered'])}/{len(recovery)} — value {rupiah(sum(r['total_after_idr'] for r in recovery if r['recovered']))}\n")
    lines.append(f"\n## Eval\n{ev['passed']}/{ev['total']} passed ({ev['pass_rate']*100:.0f}%)\n")
    (OUT/"demo_transcript.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"Demo done: eval {ev['passed']}/{ev['total']} ({ev['pass_rate']*100:.0f}%), recovery {sum(1 for r in recovery if r['recovered'])}/{len(recovery)} simulated, outputs in outputs/")
    return ev, recovery, met

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--eval", action="store_true")
    ap.add_argument("--chat", default=None)
    a = ap.parse_args()
    if a.chat:
        print(json.dumps(handle_message(a.chat), indent=2, ensure_ascii=False))
    elif a.eval:
        print(json.dumps(run_eval(), indent=2, ensure_ascii=False))
    else:
        demo()
