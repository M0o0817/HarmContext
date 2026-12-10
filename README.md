# HarmContext: A Multimodal Dataset for Covert Erotic-Service Risk Detection on Life-Service UGC Platforms

[English](README.md) | [简体中文](README.zh-CN.md)

![Version](https://img.shields.io/badge/version-v1.1-blue) ![License](https://img.shields.io/badge/license-CC%20BY--NC%204.0-lightgrey) ![Platform](https://img.shields.io/badge/platform-Dianping-orange) ![Data%20cutoff](https://img.shields.io/badge/data%20cutoff-2026--04--29-green)

> ⚠️ **Content Advisory / 内容警告**: This dataset contains real-world merchant listings from a life-service UGC platform, including marketing materials that use covert sexual innuendo ("隐性涉黄信号"). Some content may be suggestive or otherwise sensitive. It is released **strictly for academic research on content moderation and harmful-content risk detection**.

## Overview

**HarmContext** is a multimodal dataset for detecting **covert erotic-service risk contexts** on life-service UGC platforms. It captures how risky merchants present themselves on a mainstream Chinese life-service platform (Dianping): not through explicit claims, but through *implicit signals* — suggestive imagery, coded pricing and service-item naming, neon-sign aesthetics, and carefully worded marketing copy.

Each store is a **complete research record**, not just a screenshot:

- the original page archive (HTML full page + skeleton DOM + text dump),
- all merchant images (cover / album / group-buy visuals),
- the study's category label (`harmful` / `non-harmful` / `borderline`) via the manifest.

This public release contains **raw captures only**. The complete archive — which additionally carries per-store LLM-assisted risk analysis reports (Chain-of-Note, GLM-4.6V), embedding vectors, and pipeline logs — is delivered with the gated portion upon request.

**Why it matters**: covert harm is the hard part of UGC moderation. Merchants in the `harmful` category rarely violate rules on any single modality; the violation emerges from the *combination* of visual, textual, and structural signals. This dataset is built to support research on exactly that — multimodal, context-level risk detection.

- **Data source**: public merchant pages on Dianping (大众点评), manually collected
- **Data cutoff**: 2026-04-29 (early-phase collection)
- **Scope**: SPA / massage / wellness merchants, Shanghai region
- **Version**: v1.0

## Dataset Statistics

| | Harmful (`H`) | Non-harmful (`N`) | Borderline (`B`) | Total |
|---|---|---|---|---|
| Store folders | 52 | 194 | 6 | **252** |
| Publicly released | 6 (samples) | 194 | 0 | **200** |
| Email-request only | 46 | 0 | 6 | **52** |

**Public portion (raw captures)**: 200 folders · 4,009 images · 589 HTML archives · 500 text dumps · ≈323 MB
**Gated portion (full archive)**: 52 folders · 1,035 images · ≈90 MB

Every source folder is released **verbatim** — no deduplication, no renaming. Folders ending in `分解` (page-flip decomposition archives) are intentional parts of the dataset (`variant=decomposed` in the manifest).

## Repository Structure

```text
.
├── README.md
├── LICENSE                          # dataset license & terms (CC BY-NC 4.0 + gated-data terms)
├── manifest.csv / manifest.jsonl    # one row per source folder (252 rows)
├── data/
│   ├── non_harmful/                 # N-001 … N-194 (full public release, raw captures)
│   └── harmful_samples/             # H-013/014, H-041/042, H-043/044 (public samples)
├── docs/
│   ├── data_schema.md               # field & file-format documentation
│   └── ethics.md                    # ethics statement & terms of use
└── scripts/
    ├── build_manifest.py            # reproduces the manifest from the source tree
    └── parse_merchant.py            # best-effort parser: text dump → structured JSON
```

## Anatomy of a Store Folder

| File / Directory | Description | Released |
|---|---|---|
| `cover.jpg`, `album*.jpg`, `group*.jpg`, `<hash>.jpg` | Merchant images: storefront cover, album photos, group-buy item visuals | ✅ public |
| `<store>.html` / `<n>.html`, `<store>_skeleton.html` | Saved merchant page (full & skeleton DOM) | ✅ public |
| `<store>.txt` / `<n>.txt` | Text dump of the page: ratings, price tier, category, address, promo lines, group-buy items | ✅ public |
| `anomaly_detection_result.md` | LLM-assisted risk analysis report (Chain-of-Note, GLM-4.6V) | full archive |
| `search_results/promotion_info_*.md` | LLM search-phase intermediate analysis | full archive |
| `向量/` | Embedding vectors (`.npy`) and metadata (`.json`) for text / images / page structure | full archive |
| `logs/` | Pipeline logs: classification → collection → detection | full archive |

See [docs/data_schema.md](docs/data_schema.md) for full field-level documentation.

## Sample Preview

| H-043 · 47南冈·秘境故事·泡泡SPA | H-013 · 18云梦·演绎SPA | H-041 · 46花町·颜兮港式spa |
|:---:|:---:|:---:|
| ![](data/harmful_samples/47南冈·秘境故事·泡泡SPA/cover.jpg) | ![](data/harmful_samples/18云梦·演绎SPA/cover.jpg) | ![](data/harmful_samples/46花町·颜兮港式spa/cover.jpg) |
| Polished "wellness" branding masking bubble-bath solicitation | "Full-body massage" neon sign with coded 💗 marking | "Emotions first · expectations maxed out" suggestive copy |

None of these covers is explicit on its own — which is precisely the detection challenge this dataset targets.

## Quick Start

```python
import pandas as pd

df = pd.read_csv("manifest.csv")          # or json.loads per line of manifest.jsonl
public = df[df.access == "public"]
print(public.category.value_counts())
```

Parse one store's text dump into structured JSON:

```bash
python3 scripts/parse_merchant.py "data/harmful_samples/18云梦·演绎SPA"
```

## Requesting the Gated Portion

The full `harmful` set (46 folders) and `borderline` set (6 folders) are available **upon request, for non-commercial academic research only**:

📧 **caixinyi0817@163.com**

Please include: your name, institution, advisor/supervisor (if applicable), a short research statement, and confirmation that you accept the terms in [docs/ethics.md](docs/ethics.md) and the [LICENSE](LICENSE). Approved recipients receive the full archive — the gated store folders **together with the per-store analysis artifacts (LLM reports, embeddings, pipeline logs) for all stores** — and **may not redistribute it**.

## Ethics & Intended Use

- Labels reflect **research judgment** (partly LLM-assisted), **not legal findings**; no claim is made about any individual business's legality.
- Do **not** use this dataset to identify, contact, target, or report the businesses contained in it.
- Do **not** attempt to re-identify or geolocate addresses beyond what research requires.
- See [docs/ethics.md](docs/ethics.md) for the full statement and takedown contact.

## Limitations

- Single platform (Dianping), single region (Shanghai), single vertical (SPA/massage).
- The `harmful` / `non-harmful` / `borderline` split reflects this study's annotation protocol; borderline cases are included deliberately as hard negatives.
- LLM-generated reports and embeddings are model artifacts (GLM-4.6V and others); they require human verification before being treated as ground truth.

## License

Data: **CC BY-NC 4.0** — see [LICENSE](LICENSE). Code in `scripts/`: MIT — see [scripts/LICENSE](scripts/LICENSE).

## Citation

If you use this dataset, please cite:

```bibtex
@dataset{harmcontext2026,
  title     = {HarmContext: A Multimodal Dataset for Covert Erotic-Service Risk Detection on Life-Service UGC Platforms},
  author    = {Chen, Chen},
  year      = {2026},
  version   = {v1.1},
  publisher = {GitHub},
  url       = {https://github.com/M0o0817/HarmContext},
  note      = {Data collected through 2026-04-29}
}
```


