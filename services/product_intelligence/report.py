"""Markdown report for the owner of a saved product review."""

import re

from services.product_intelligence.schemas import DIMENSIONS, ResearchResult


def plain(value):
    return re.sub(r"([\\`*_{}\[\]<>#!|])", r"\\\1", " ".join(value.split()))


def render_report(result: ResearchResult) -> str:
    lines = [
        "# 產品構想研究報告",
        "",
        f"建立時間 {result.created_at.isoformat()}",
        "",
        "搜尋僅涵蓋所選來源的限量樣本。文字重疊需實測，未知不代表市場缺口。",
        "",
        "## 構想",
        plain(result.idea),
        "",
        "## 搜尋覆蓋",
    ]
    for check in result.source_checks:
        lines.append(
            f"- {check.source}／{plain(check.term)} · {check.status} · {check.count} 筆 · {check.checked_at.isoformat()}"
        )
    lines.extend(("", "## 候選與來源"))
    for candidate in result.candidates:
        listing = candidate.listing
        lines.extend(
            (
                f"- {plain(candidate.name)} · {listing.retrieved_at.isoformat()}",
                f"  - 來源 <{listing.url}>",
                f"  - 公開描述 {plain(listing.quote) or '未知'}",
                f"  - 上架價格 {plain(candidate.listed_price or '未知')} · 授權 {plain(candidate.license or '未知')} · 推送 {candidate.pushed_at or '未知'}",
            )
        )
    if result.positioning:
        decision = {
            "gather_evidence": "先補齊市場證據",
            "trial_existing_first": "先試用現成方案",
            "prototype_gap": "先驗證可能的差異",
        }[result.positioning.decision]
        lines.extend(("", "## 定位與市場缺口假設", decision))
        for label, indexes in (
            ("目標客群", result.positioning.audience),
            ("優先驗證的差異", result.positioning.target_needs),
            ("限制", result.positioning.constraints),
        ):
            lines.append(
                f"- {label} · "
                + (
                    "、".join(
                        plain(result.needs[index].description) for index in indexes
                    )
                    or "待確認"
                )
            )
    lines.extend(("", "## 需求、比較與下一步"))
    by_id = {candidate.id: candidate for candidate in result.candidates}
    for recommendation in result.recommendations:
        index = recommendation.need_index
        need = result.needs[index]
        lines.extend(
            (
                f"### {DIMENSIONS[need.dimension]} · {plain(need.description)}",
                "",
                f"- {plain(recommendation.rationale)}",
                f"- 驗證方式 {plain(recommendation.experiment)}",
                f"- 量測 {plain(recommendation.metric)}",
            )
        )
        for match in result.matrix:
            if match.need_index != index:
                continue
            name = plain(by_id[match.candidate_id].name)
            if match.evidence:
                lines.append(
                    f"- {name} · 文字重疊 {plain(match.term or '')} · <{match.evidence.url}>"
                )
            else:
                lines.append(f"- {name} · 未知")
        lines.append("")
    lines.extend(
        ("## 公開議題線索", "議題標題為個別回報，尚待核實，無法代表市場分布。")
    )
    for check in result.issue_checks:
        lines.append(
            f"- {plain(by_id[check.candidate_id].name)} · {check.status} · {check.checked_at.isoformat()}"
        )
        for evidence in check.items:
            lines.append(f"  - {plain(evidence.quote)} · <{evidence.url}>")
    for signal in result.discussion_signals:
        if signal.need_indexes:
            linked = "、".join(
                plain(result.needs[i].description) for i in signal.need_indexes
            )
            lines.append(f"- 對應需求 {linked} · <{signal.evidence.url}>")
    return "\n".join(lines) + "\n"
