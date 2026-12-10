#!/usr/bin/env python3
"""Best-effort parser: HarmContext store text dump -> structured JSON.

The text dump format is described in docs/data_schema.md (§3) and is NOT
guaranteed stable across folders — this parser is a heuristic convenience,
not a guaranteed contract. Fields it may fail to find are returned as null.

Usage:
  python3 parse_merchant.py <store-folder> [--json]
"""

import argparse
import json
import re
import sys
from pathlib import Path

IMG_RE = re.compile(r"^[\w\-]+\.(jpg|jpeg|png|webp)$", re.I)
RATING_RE = re.compile(r"^\d(\.\d)?$")
REVIEWS_RE = re.compile(r"^\d+条$")
ADDR_RE = re.compile(r"^[\u4e00-\u9fff].*\d.*(?:弄|号|室|栋|幢|楼|层|院|座|街|路)")
GROUP_RE = re.compile(r"\S+\.(?:jpg|png)\|\S+", re.I)
SECTION_RE = re.compile(r"^===\s*(.+?)\s*===$")
KV_SPLIT_RE = re.compile(r"[:：]")


def _split_kv(line: str):
    if ":" not in line and "：" not in line:
        return None
    k, v = KV_SPLIT_RE.split(line, 1)
    return k.strip(), v.strip()


def parse_txt_structured(lines: list) -> dict:
    """Second capture format: '=== section ===' headers with key: value lines."""
    out = {"format": "structured", "sections": {}, "group_items": []}
    current = None
    group = None
    for l in lines:
        m = SECTION_RE.match(l)
        if m:
            current = m.group(1)
            out["sections"].setdefault(current, {})
            continue
        if l == "---":
            if group:
                out["group_items"].append(group)
                group = None
            continue
        if current == "团购项目":
            kv = _split_kv(l)
            if not kv:
                continue
            k, v = kv
            if k == "图片":
                if group:
                    out["group_items"].append(group)
                group = {"image": v}
            elif group is not None:
                group[k] = v
            continue
        if current:
            kv = _split_kv(l)
            if kv:
                out["sections"][current][kv[0]] = kv[1]
            else:
                out.setdefault("promotions", []).append(l)

    if group:
        out["group_items"].append(group)

    imgs = []
    for v in out["sections"].get("店铺图片", {}).values():
        imgs.extend(t for t in (s.strip() for s in re.split(r"[,，\s]+", v)) if IMG_RE.match(t))
    out["images"] = imgs
    out["promotions"] = out.get("promotions", [])

    flat = {**out["sections"].get("店铺基本信息", {}),
            **out["sections"].get("店铺详情", {})}
    out["store_name"] = flat.get("店名")
    out["ratings"] = [v for k, v in flat.items() if "评分" in k and RATING_RE.match(v)]
    out["review_count"] = flat.get("评价数")
    out["avg_price"] = flat.get("人均消费")
    out["address"] = flat.get("地址")
    out["metro"] = flat.get("交通")
    return out


def parse_txt(path: Path) -> dict:
    lines = [l.strip() for l in path.read_text(encoding="utf-8", errors="replace").splitlines()]
    lines = [l for l in lines if l]

    if lines and SECTION_RE.match(lines[0]):
        return parse_txt_structured(lines)

    out = {
        "format": "legacy",
        "sections": None,
        "store_name": lines[0] if lines else None,
        "ratings": [l for l in lines if RATING_RE.match(l)],
        "review_count": next((l for l in lines if REVIEWS_RE.match(l)), None),
        "avg_price": next((l for l in lines if "均价" in l), None),
        "address": next((l for l in lines if ADDR_RE.match(l) and not l.startswith("距")), None),
        "metro": next((l for l in lines if l.startswith("距")), None),
        "images": [l for l in lines if IMG_RE.match(l)],
        "group_items": [],
        "promotions": [],
    }

    for l in lines:
        if GROUP_RE.match(l):
            parts = l.split("|")
            out["group_items"].append({
                "image": parts[0],
                "item_name": parts[1] if len(parts) > 1 else None,
                "description": parts[2] if len(parts) > 2 else None,
                "price": parts[3] if len(parts) > 3 else None,
                "sales": parts[4] if len(parts) > 4 else None,
            })
        elif ("¥" in l or "折" in l) and "|" not in l and not IMG_RE.match(l):
            out["promotions"].append(l)

    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder", type=Path, help="store folder containing a *.txt dump")
    ap.add_argument("--json", action="store_true", help="output raw JSON only")
    args = ap.parse_args()

    txts = sorted(args.folder.glob("*.txt"))
    if not txts:
        sys.exit(f"no .txt dump found in {args.folder}")

    result = {"folder": args.folder.name, "dumps": [parse_txt(t) for t in txts]}

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        d = result["dumps"][0]
        print(f"store   : {d['store_name']}")
        print(f"rating  : {d['ratings'][:3]}")
        print(f"reviews : {d['review_count']}  avg_price: {d['avg_price']}")
        print(f"address : {d['address']}")
        print(f"metro   : {d['metro']}")
        print(f"images  : {len(d['images'])}")
        print(f"groups  : {len(d['group_items'])} items")
        for g in d["group_items"][:3]:
            name = g.get("item_name") or g.get("名称")
            price = g.get("price") or g.get("价格")
            sales = g.get("sales") or g.get("销量")
            print(f"   - {name} | {price} | {sales}")
        print(f"promos  : {len(d['promotions'])}")
        if len(result["dumps"]) > 1:
            print(f"(+{len(result['dumps']) - 1} more txt dump(s) in folder)")


if __name__ == "__main__":
    main()
