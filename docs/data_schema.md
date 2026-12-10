# Data Schema & File Formats

This document describes the structure of HarmContext v1.0. The release is **faithful to the source collection**: every source folder is published verbatim (no deduplication, no renaming, no content changes).

## 1. Manifest (`manifest.csv` / `manifest.jsonl`)

One row per source folder — 252 rows in v1.0.

| Column | Type | Description |
|---|---|---|
| `record_id` | string | Stable ID: `H-001…H-052` (harmful), `N-001…N-194` (non-harmful), `B-001…B-006` (borderline). IDs are assigned by sorted folder name within each category; a store's base folder and its `分解` variant get adjacent IDs. |
| `folder_name` | string | Original source folder name. **Empty for gated rows** (`access=request`) — real names of gated stores are not disclosed publicly. |
| `category` | string | `harmful` / `non_harmful` / `borderline` |
| `variant` | string | `standard` (base capture) or `decomposed` (folder name ends in `分解` — page-flip decomposition archive; an intentional part of the dataset) |
| `access` | string | `public` (in this repository) or `request` (email-request only) |
| `n_images` / `n_html` / `n_txt` / `n_md` | int | File counts by type (`.jpg`, `.html`, `.txt`, `.md`), recursive |
| `n_other` | int | Any other files (`.json`, `.npy`, `.log`, …) |
| `size_kb` | int | Folder size in KB |
| `has_anomaly_report` | bool | Whether `anomaly_detection_result.md` is present |

For `harmful` stores, both the base folder and its `分解` variant share the same fate: both public (e.g. H-043 + H-044) or both gated.

**Count semantics**: public rows are scanned from the released tree and describe exactly what you get here (**raw captures only** — images, HTML, TXT); `request` rows describe the **full archive** delivered upon request, which additionally contains the per-store analysis artifacts (§4–§5).

## 2. Store Folder Anatomy

The public release contains only the **raw-capture files** (images, HTML, TXT). Artifacts marked *(full archive)* below are excluded from the public tree.

```
<store-folder>/
├── <store-or-id>.txt            # page text dump (see §3)
├── <store-or-id>.html           # full-page archive
├── <store-or-id>_skeleton.html  # skeleton-DOM archive (layout without media)
├── cover.jpg                    # storefront cover image
├── album1.jpg … albumN.jpg      # merchant album photos
├── group1.jpg … groupN.jpg      # group-buy item visuals
├── <md5-hash>.jpg               # additional captured images (hash-named)
├── anomaly_detection_result.md  # LLM-assisted risk report (see §4)
├── search_results/
│   └── promotion_info_<unix-ts>.md   # LLM search-phase intermediate results
├── 向量/                        # embeddings (see §5)
│   ├── <store>.json / <store>.npy
│   ├── <store>_images.json / .npy
│   └── <store>_skeleton.json / .npy
└── logs/
    ├── step1_classify.log       # store-type classification
    ├── step2_collect.log        # page/URL collection
    ├── step3_detection.log      # risk detection run
    └── image_preprocess.log     # image → text description preprocessing
```

Not every folder contains every artifact — folders are published as collected.

## 3. Text Dump (`*.txt`)

Best-effort description of an observed format (not guaranteed stable across folders):

- Header block: store name, rating (e.g. `3.9`), average price (`暂无均价` when absent), category + area tag (e.g. `精油SPA 国家会展中心`), review count (`62条`).
- Address block: street address (e.g. `蟠中东路188弄37号801室A001`) and a distance line (`距地铁…站…口步行…m`).
- Image list: one image filename per line (`cover.jpg`, `album1.jpg`, …).
- Promotion lines: contain `¥` / `折` (e.g. `¥398 5.8折 ¥698-『逸致三禅』私定扶阳·彦`, `券¥9.95折¥20-代金券`).
- Group-buy items: pipe-separated fields `image|item name|service description|price|sales` (e.g. `group1.jpg|『逍遥秘境』金牌质享·水韵spa|当前可订全身70分钟|¥998|年售4`).

The dump may concatenate several page states (list page, detail page, group-buy page) in one file. `scripts/parse_merchant.py` extracts these fields heuristically.

## 4. LLM-Assisted Analysis (`anomaly_detection_result.md`) — full archive

Generated during the original study with the **Chain-of-Note** method using **GLM-4.6V** (a vision-language model). Typical structure:

- **店铺分类** — store category (e.g. 精油芳疗馆)
- **分析时间 / 分析方法 / 分析模型 / 处理图片数 / 参考资料数** — run metadata
- **综合分析结论** — overall risk analysis conclusion
- **阅读笔记** — per-reference reading notes (Chain-of-Note style)

> ⚠️ These reports are **model-generated annotations**, provided as research artifacts. They are not verified findings and require human review before any use as ground truth.

## 5. Embeddings (`向量/`) — full archive

Per-store embedding artifacts (dimension 4096) for three modalities:

| File | Modality |
|---|---|
| `<store>.json` / `.npy` | text dump embedding |
| `<store>_images.json` / `.npy` | image embeddings |
| `<store>_skeleton.json` / `.npy` | page-structure (skeleton) embedding |

The `.json` sidecar carries metadata: `source_file`, `type`, `dimension`, `processed_at`, `content_length`. The `.npy` files are NumPy arrays loadable with `numpy.load`.

## 6. Similarity Analysis — not in this release

The cross-store similarity comparison (`comprehensive_similarity_results.json`, `店铺综合相似度排名报告.xlsx`) and the aggregated 向量知识库 are internal study artifacts (reference shop: 33魅浴·颜系SPA; weights: image 0.4 / text 0.3 / structure 0.3). They are **not part of this release**; the per-store embedding inputs are available in the full archive (§5).

## 7. Known Data Characteristics

- **Re-scrape variants**: the same store may appear under several folder names (punctuation variants, added branch tags, `分解` page-flip archives). These are **intentionally preserved** as captured; `record_id` treats each folder as its own record. Researchers may group them by normalized name if needed.
- **URL tokens**: URLs appearing in logs/archives use `token=*` (masked at capture time by the collection tool). No credentials or API keys are present in the release (verified by scan).
- **Encoding**: folder names and content are UTF-8 Chinese text.
- **Artifact exclusion**: the public tree excludes `anomaly_detection_result.md`, `search_results/`, `向量/`, and `logs/` from every store folder; they ship with the full archive (gated portion / upon request).
