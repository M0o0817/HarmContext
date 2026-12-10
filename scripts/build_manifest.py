#!/usr/bin/env python3
"""Build manifest.csv / manifest.jsonl for the HarmContext dataset release.

One record per source folder — the release is FAITHFUL to the source data:
no dedup, no merging, no renaming. "分解" page-flip variants are recorded
as their own rows with variant="decomposed" (they are part of the dataset).

Access levels:
  - harmful    (H-xxx): gated behind email request, except SAMPLE_FOLDERS
  - non_harmful(N-xxx): fully public
  - borderline (B-xxx): gated behind email request

Release policy: the PUBLIC portion contains raw captures only (images,
HTML, TXT). Analysis artifacts (anomaly_detection_result.md,
search_results/, 向量/, logs/) are excluded from the public tree and are
delivered as part of the full archive with the gated portion.

Manifest counts therefore describe what the recipient gets for each row:
  - public rows  -> scanned from the released tree (--repo; raw captures)
  - request rows -> scanned from the source tree (--src; full archive)

Usage: python3 build_manifest.py --src <dataset_root> --repo <repo_root> --out <repo_root>
"""

import argparse
import csv
import json
import re
import sys
from pathlib import Path

CATEGORIES = [
    ("harmful", "涉黄商家"),
    ("non_harmful", "非涉黄商家"),
    ("borderline", "高难度商家（闲置商家）"),
]

# Folders published verbatim under data/harmful_samples/ (base + 分解 variant)
SAMPLE_FOLDERS = {
    "47南冈·秘境故事·泡泡SPA",
    "47南冈·秘境故事·泡泡SPA分解",
    "46花町·颜兮港式spa",
    "46花町·颜兮港式spa分解",
    "18云梦·演绎SPA",
    "18云梦·演绎SPA分解",
}

NUM_RE = re.compile(r"^(\d+)")
REPO_SUBDIR = {"non_harmful": "data/non_harmful", "harmful": "data/harmful_samples"}


def sort_key(name: str):
    m = NUM_RE.match(name)
    return (int(m.group(1)) if m else 10**9, name)


def scan_store(folder: Path):
    files = {}
    size = 0
    has_report = False
    for f in folder.rglob("*"):
        if not f.is_file() or f.name == ".DS_Store":
            continue
        ext = f.suffix.lower().lstrip(".") or "other"
        files[ext] = files.get(ext, 0) + 1
        size += f.stat().st_size
        if f.name == "anomaly_detection_result.md":
            has_report = True
    return files, size, has_report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, type=Path, help="source dataset root (full archive)")
    ap.add_argument("--repo", required=True, type=Path, help="released repository root (raw captures only)")
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()

    rows = []
    counters = {"harmful": 0, "non_harmful": 0, "borderline": 0}

    for cat_en, cat_dir in CATEGORIES:
        root = args.src / cat_dir
        if not root.is_dir():
            sys.exit(f"missing category dir: {root}")
        folders = [d for d in sorted(root.iterdir())
                   if d.is_dir() and not d.name.startswith(".")]
        folders.sort(key=lambda d: sort_key(d.name))
        for folder in folders:
            counters[cat_en] += 1
            sid = f"{cat_en[0].upper()}-{counters[cat_en]:03d}"
            if cat_en == "harmful" and folder.name in SAMPLE_FOLDERS:
                access = "public"
            elif cat_en == "non_harmful":
                access = "public"
            else:
                access = "request"

            if access == "public":
                released = args.repo / REPO_SUBDIR[cat_en] / folder.name
                if not released.is_dir():
                    sys.exit(f"released folder missing for public row {sid}: {released}")
                files, size, has_report = scan_store(released)
            else:
                files, size, has_report = scan_store(folder)

            rows.append({
                "record_id": sid,
                "folder_name": folder.name if access == "public" else "",
                "category": cat_en,
                "variant": "decomposed" if folder.name.endswith("分解") else "standard",
                "access": access,
                "n_images": files.get("jpg", 0),
                "n_html": files.get("html", 0),
                "n_txt": files.get("txt", 0),
                "n_md": files.get("md", 0),
                "n_other": sum(v for k, v in files.items() if k not in ("jpg", "html", "txt", "md")),
                "size_kb": round(size / 1024),
                "has_anomaly_report": has_report,
            })

    args.out.mkdir(parents=True, exist_ok=True)
    with open(args.out / "manifest.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    with open(args.out / "manifest.jsonl", "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    pub = [r for r in rows if r["access"] == "public"]
    req = [r for r in rows if r["access"] == "request"]
    total = lambda rs, k: sum(int(r[k]) for r in rs)
    print(f"total folders: {len(rows)}  (H={counters['harmful']}, N={counters['non_harmful']}, B={counters['borderline']})")
    print(f"public folders: {len(pub)}  images={total(pub,'n_images')} html={total(pub,'n_html')} "
          f"txt={total(pub,'n_txt')} md={total(pub,'n_md')} size_mb={total(pub,'size_kb') // 1024}")
    print(f"request folders (full archive): {len(req)}  images={total(req,'n_images')} "
          f"md={total(req,'n_md')} size_mb={total(req,'size_kb') // 1024}")
    print(f"full-archive anomaly reports: {sum(r['has_anomaly_report'] for r in req)} gated stores "
          f"+ public samples released raw-only")


if __name__ == "__main__":
    main()
