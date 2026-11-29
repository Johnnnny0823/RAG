"""Check real product sources with four public demonstration ideas."""

import argparse
import json
from pathlib import Path
from urllib.request import Request, urlopen

CASES = (
    ("focus", "我想讓學生用專注計時和目標回顧改善自律。", "專注計時", "focus timer"),
    (
        "fridge",
        "我想讓家庭記錄冰箱食材和保存期限，快到期時提醒。",
        "冰箱食材庫存",
        "fridge inventory",
    ),
    (
        "resume",
        "我想協助求職者比對履歷與職缺，再提醒使用者回頭驗證技能。",
        "履歷分析",
        "resume analyzer",
    ),
    (
        "security",
        "我想替小型 IT 團隊盤點公司資產和合規狀況，提醒負責人追蹤。",
        "資產盤點",
        "it asset management",
    ),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api", default="http://127.0.0.1:18305")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--allow-external", action="store_true", required=True)
    args = parser.parse_args()

    results = {}
    for case, idea, feature, term in CASES:
        data = {
            "idea": idea,
            "needs": [
                {"dimension": "feature", "description": feature, "terms": [term]}
            ],
            "queries": [{"term": term, "lane": "competitor"}],
            "sources": ["github", "app_store"],
            "consent": True,
        }
        request = Request(
            args.api.rstrip("/") + "/api/v1/product-research/runs",
            data=json.dumps(data).encode(),
            headers={"Content-Type": "application/json"},
        )
        with urlopen(request, timeout=75) as response:
            report = json.load(response)
        results[case] = report
        print(
            case,
            [(c["source"], c["status"], c["count"]) for c in report["source_checks"]],
        )
        print("Candidates:", [p["name"] for p in report["candidates"]])
        print(
            "Public issues:",
            sum(len(check["items"]) for check in report["issue_checks"]),
        )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    if any(not report["candidates"] for report in results.values()):
        raise SystemExit("At least one concept returned no real product candidate")


if __name__ == "__main__":
    main()
