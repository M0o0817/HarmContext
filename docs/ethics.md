# Ethics Statement & Terms of Use — HarmContext v1.0

## 1. Purpose

HarmContext is released to support academic research on **content moderation, harmful-content risk detection, and multimodal safety analysis** on user-generated-content platforms — in particular the detection of *covert* risk signals that do not violate platform rules on any single modality.

## 2. Sensitive Content

The dataset contains real-world merchant listings, including marketing materials that use covert sexual innuendo. Some images and texts may be suggestive or otherwise sensitive. Researchers should handle the data accordingly and follow their institution's research-ethics requirements.

## 3. Real Businesses & Research Labels

- The data was collected from **publicly accessible merchant pages** on a life-service UGC platform (Dianping) for research purposes, with collection ending **2026-04-29**.
- The `harmful` / `non_harmful` / `borderline` labels reflect the **research judgment of the study's annotation protocol** (partially assisted by large language models, e.g. GLM-4.6V). They are **not legal determinations** and imply no claim about the legality of any business.
- Publication of these labels is intended solely for benchmarking and method development. No use of this dataset should cause harm, harassment, or reputational damage to any business or individual.

## 4. Prohibited Uses

You must **not** use this dataset to:

1. identify, contact, target, harass, or report the businesses or individuals contained in it;
2. develop or operate any commercial moderation, scraping, or targeting product;
3. attempt large-scale re-identification or geolocation of listed addresses beyond what the approved research requires;
4. redistribute the **gated portion** (all rows with `access=request` in `manifest.csv`) or any derivative of it.

## 5. Gated Access Rationale

The most sensitive portions — the full `harmful` set and the `borderline` set — are **not** published in this repository. They are available upon email request to verified academic researchers (see README §"Requesting the Gated Portion"). Requesters agree in writing to this ethics statement before receiving data.

## 6. Model-Generated Artifacts

LLM-generated analysis reports, search-phase notes, and embedding vectors are included in the **full archive** (delivered with the gated portion) as **research artifacts of the original study**. They may contain model errors or hallucinations and must not be treated as verified ground truth without human review.

## 7. Takedown & Contact

If you believe any content in this dataset infringes your rights or should be removed, contact us and we will promptly review and, where appropriate, remove the content in the next release:

📧 **caixinyi0817@163.com**
