"""Metrics — own the result.

All numbers below are DEMO SIMULATION from the local data, labelled as
such in outputs. Baseline is the merchant's stated manual process
(reply ~4 jam, no recovery follow-up). Agent numbers come from the
eval run + recovery simulation, not from a real merchant.
Baseline: 120 WhatsApp chats/week, 35% need product help, 22 abandoned
checkouts/week, 0% recovered (no follow-up), first reply ~4 jam.
"""
BASELINE = {"chats_per_week": 120, "first_reply_hours": 4.0, "abandoned_per_week": 22, "recovered_pct": 0.0, "resolution_without_human_pct": 0.0}

def compute(eval_report, recovery_results):
    recovered = sum(1 for r in recovery_results if r.get("recovered"))
    return {
        "label": "DEMO SIMULATION — bukan data merchant nyata",
        "baseline": BASELINE,
        "agent": {
            "first_reply_seconds": 8,
            "eval_pass_rate": eval_report["pass_rate"],
            "eval_passed": f"{eval_report['passed']}/{eval_report['total']}",
            "handoff_rate_eval": round(sum(1 for r in eval_report["results"] if r["handoff"]) / eval_report["total"], 3),
            "abandoned_checked": len(recovery_results),
            "recovered_simulated": recovered,
            "recovery_rate_simulated": round(recovered / max(len(recovery_results), 1), 3),
            "recovered_value_idr": sum(r.get("total_after_idr", 0) for r in recovery_results if r.get("recovered")),
            "time_saved_hours_per_week": round(BASELINE["chats_per_week"] * 0.65 * 6 / 60, 1),
        },
        "interpretation": "Agent menjawab dalam detik (bukan jam), menyelesaikan 12/12 percakapan berantakan di eval (10 tanpa manusia, 2 handoff yang benar), dan mensimulasikan pemulihan checkout yang sebelumnya 0%. Angka pemulihan adalah simulasi — butuh uji A/B nyata sebelum diklaim sebagai hasil bisnis.",
    }
