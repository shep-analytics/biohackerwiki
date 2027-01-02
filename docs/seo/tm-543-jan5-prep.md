# TM-543 Prep: Page-One SEO Improvements Ahead of the Jan 5 Run (TM-195)

**Status:** Draft only on branch `tm-543-jan5-seo-prep`. Nothing deployed, edited in Wiki.js, or pitched.
**Prepared:** January 2, 2027
**Target run:** TM-195 (Tuesday, January 5, 2027 weekly SEO run)
**Guardrails observed:** $0 spend, no live edits, no deploys, no outreach sent, no invented numbers, zero em dashes.

---

## 1. Search Console Data Status (Action Needed Before Finalizing Target List)

Per-page Search Console position data (positions 8 to 20) could not be pulled from `thebeast`:

- `tm mkt ingest-status` reports `gsc biohacker-wiki [needs_config]` (no local `gsc_sa.json` or `gsc.env`).
- `tm mkt metrics --business biohacker-wiki` stores only sitewide daily aggregates (`content_id=''`), not per-URL impressions or positions:
  - Dec 22 to 28, 2026: 1,661 impressions, 0 clicks, avg position 17.5
  - Dec 29, 2026: 228 impressions, 0 clicks, avg position 26.4
  - Dec 30, 2026: 209 impressions, 1 click, avg position 19.9
- The linked Search Console connector (`0193fd9c-3d9f-4769-9bd9-61c4b0205fc3`, `user-Google-search-console` on `@biohacker-wiki`) and the Dec 29 baseline log (`/workspace/bw-seo-weekly/change-log.md`) are only available to the `@biohacker-wiki` Grok Bot.

### Next Step for the Search Console-Enabled Run

1. Query `user-Google-search-console` for `https://biohackerwiki.com/` over the last 28 days (and Dec 22 to Jan 1) grouped by `page` (and top queries per page).
2. Filter to pages with `8.0 <= position <= 20.0`, sorted by impressions descending, excluding the 6 Dec 29 held pages in Section 2.
3. Fill in the `Current GSC Position` and `Top Query` columns in the table below (and add any additional high-impression position 8 to 20 pages not already drafted in Section 3, matching them against `docs/seo/tm-543-site-baseline.json`).
4. Cross-check against `/workspace/bw-seo-weekly/change-log.md` so no Jan 26 held page has its title or description overwritten.

---

## 2. Hold List: Do NOT Edit Titles or Descriptions Before January 26, 2027

Verified live on January 2, 2027 from `biohackerwiki.com` and TM-141/TM-151 logs. All 6 pages already have rewritten titles/descriptions (Dec 29) and live `## Bottom line` + `## FAQ` blocks (Dec 30). Leave titles and meta descriptions untouched until the Jan 26 CTR/clicks check.

| Path | Current Title (chars) | Current Meta Description (chars) | Live `Bottom line` / `FAQ` | Inbound Links |
| --- | --- | --- | --- | --- |
| `/nootropics/caffeine-and-l-theanine` | Caffeine and L-theanine for focus: is a 1:2 ratio best? (55) | Most attention trials used about twice as much L-theanine as caffeine. No trial compared ratios directly. One dose improved focus for about two hours. (150) | Yes / Yes | 16 |
| `/sleep-circadian/melatonin` | Melatonin and the sleep cycle: sleep timing and jet lag (55) | Melatonin is a hormone released in darkness. In trials of primary sleep disorders, it shortened time to sleep by about 7 minutes. It may also ease jet lag. (155) | Yes / Yes | 11 |
| `/supplements/creatine` | Creatine monohydrate research: strength and hair loss trials (60) | In 23 trials, creatine improved strength gains with resistance training in adults under 50. One small trial in trained men found no change in hair density. (155) | Yes / Yes | 21 |
| `/supplements/glutamine/studies` | Glutamine research: what clinical trials tested and found (57) | Across 10 trials, glutamine showed no overall change in gut permeability. It probably reduced severe mouth sores during chemotherapy or radiotherapy. (149) | Yes / Yes | 5 |
| `/supplements/probiotics/studies` | Which probiotics have clinical studies? Trials and reviews (58) | Clinical studies include Lactobacillus added to H. pylori treatment. A review found higher eradication rates but could not isolate individual strain effects. (157) | Yes / Yes | 9 |
| `/supplements/vitamin-d/studies` | Vitamin D research review: 2026 index of trials and reviews (59) | Compare 150 vitamin D reviews and 25 trials scored for study design. Vitamin D alone made little or no difference to fractures or falls in adults. (146) | Yes / Yes | 6 |

---

## 3. Drafted Page-One Improvements (5 Verified High-Impression `/studies` Pages)

These 5 pages are the highest-impression `/lifestyle-protocols/<slug>/studies` pages from existing Dec 3 to 31, 2026 Search Console data recorded in TM-425 (`/storage/work/bw-tm425/seo-fix-proposal.md`). All 5 received server-side `<h1>`, canonical tags, JSON-LD, bylines, and dated lines in PR #8 (`a7aa53a`), and **none** of the 5 currently have `## Bottom line` or `## FAQ` blocks live.

> **Important Lockstep Rule for TM-195:** All 5 pages are configured in `proxy/study_pages.json`. `proxy/build_study_pages.py` injects JSON-LD by matching the exact `<title>` and `<meta name="description">` returned by Wiki.js. Whenever you apply a new title or description in Wiki.js for any of these 5 pages, update `proxy/study_pages.json`, rerun `python3 proxy/build_study_pages.py`, verify with `scripts/check_all.sh`, and open a PR (Section 3.6 has the exact replacement JSON).

### Target Summary Table

| # | Path | Dec 3 to 31 Impressions (TM-425) | Current GSC Position | Top GSC Query | Live `Bottom line` / `FAQ` | Current Inbound Links |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `/lifestyle-protocols/cold-water-immersion/studies` | 111 | PENDING (GSC connector) | PENDING | No / No | 6 |
| 2 | `/lifestyle-protocols/mediterranean-diet/studies` | 102 | PENDING (GSC connector) | PENDING | No / No | 14 |
| 3 | `/lifestyle-protocols/high-intensity-interval-training/studies` | 37 | PENDING (GSC connector) | PENDING | No / No | 14 |
| 4 | `/lifestyle-protocols/pilates/studies` | 37 | PENDING (GSC connector) | PENDING | No / No | 4 |
| 5 | `/lifestyle-protocols/tai-chi/studies` | 20 | PENDING (GSC connector) | PENDING | No / No | 8 |

---

### 3.1 `/lifestyle-protocols/cold-water-immersion/studies` (111 impressions, Dec 3 to 31)

**Title & Meta Description Draft**
- **Current title (60 chars):** `Cold water immersion studies: ice bath trials, scored 1 to 5`
- **Draft title (59 chars):** `Cold water immersion studies: what 187 ice bath trials show`
- **Current description (159 chars):** `In physically active adults, ice baths helped muscular power recover faster 24 hours after hard exercise than passive rest. Evidence for less soreness is weak.`
- **Draft description (147 chars):** `Across 187 scored PubMed studies, ice baths probably speed 24-hour power recovery slightly after hard exercise. Soreness and mood evidence is weak.`

**Draft Content Additions (Wiki.js Markdown, placed above `What the studies found:`)**

```markdown
## Bottom line

Cold water immersion probably helps muscular power recover slightly faster 24 hours after hard exercise compared with passive rest. Evidence for less soreness is weak, trials disagree on mood and stress, and regular ice baths after lifting may make little or no difference to strength gains.
```

**Draft FAQ Addition (placed directly above `## Reviews and meta-analyses`)**

```markdown
## FAQ

### Do ice baths reduce muscle soreness after hard exercise?

Evidence for less muscle soreness is weak overall. Trials show mixed results, and a 2026 review of 10 studies noted that prediction intervals across outcomes included no effect.

### Do regular ice baths after lifting hurt strength gains?

Based on the graded evidence on Biohacker Wiki, regular cold water immersion after strength sessions may make little or no difference to strength gains (weak evidence).

### How many cold water immersion studies are scored here?

A PubMed search on October 15, 2026 returned 438 records, leaving 187 human trials, reviews and cohort studies. This page lists all 30 reviews and the 25 highest-scored individual studies, each rated 1 to 5 for study design.
```

**Verified Missing Internal Links to Add (all non-held donor pages)**
- From `/lifestyle-protocols/whole-body-cryotherapy`: add contextual link `[cold water immersion studies](/lifestyle-protocols/cold-water-immersion/studies)` when contrasting cryotherapy with ice baths.
- From `/lifestyle-protocols/whole-body-cryotherapy/studies`: add `Cold water immersion` to `Related study lists:` pointing to `/lifestyle-protocols/cold-water-immersion/studies` (CWI already links to WBC #1).
- From `/lifestyle-protocols/grip-strength-training`: add recovery cross-link to `[cold water immersion studies](/lifestyle-protocols/cold-water-immersion/studies)`.
- From `/lifestyle-protocols`: add a direct `(studies)` link beside Cold water immersion.

**TM-195 Backlink Pitch Angle (draft note only, nothing sent):** Sports medicine, exercise physiology, and athletic training resource lists (187 scored PubMed cold-immersion papers, open CC BY 4.0 dataset).

---

### 3.2 `/lifestyle-protocols/mediterranean-diet/studies` (102 impressions, Dec 3 to 31)

**Title & Meta Description Draft**
- **Current title (54 chars):** `Mediterranean diet studies: 150 reviews, scored 1 to 5`
- **Draft title (57 chars):** `Mediterranean diet studies: heart, BP and diabetes trials`
- **Current description (159 chars):** `Mediterranean diet reviews and trials from PubMed, scored 1 to 5 for study design. Across 40 pooled trials, it cut heart attacks and strokes vs minimal advice.`
- **Draft description (150 chars):** `Across 40 trials, the Mediterranean diet probably cut heart attacks and strokes vs minimal advice. Browse 795 PubMed reviews and trials scored 1 to 5.`

**Draft Content Additions (Wiki.js Markdown, placed above `What the studies found:`)**

```markdown
## Bottom line

In adults at increased cardiovascular risk, Mediterranean diet programmes probably reduce heart attacks, strokes and cardiovascular deaths compared with minimal advice. Lower blood pressure and HbA1c rest on moderate evidence for a small effect, while weight loss compared with other diets may make little or no difference.
```

**Draft FAQ Addition (placed directly above `## Reviews and meta-analyses`)**

```markdown
## FAQ

### Does the Mediterranean diet cut heart attacks and strokes?

A 2023 network meta-analysis of 40 trials found fewer heart attacks, strokes and cardiovascular deaths compared with minimal advice in adults at higher cardiovascular risk (moderate evidence).

### Does the Mediterranean diet cause more weight loss than other diets?

Compared with other diets, weight loss is graded May make little or no difference (weak evidence). The stronger trial evidence is for cardiovascular events, blood pressure and HbA1c in type 2 diabetes.

### How many Mediterranean diet studies are in this index?

A PubMed search on November 3, 2026 returned 1,674 records, leaving 795 human trials and reviews. This page shows the 150 highest-scored of 288 reviews and the 25 highest-scored individual trials.
```

**Verified Missing Internal Links to Add (all non-held donor pages)**
- From `/lifestyle-protocols/fasting-for-autophagy`: link `[Mediterranean diet studies](/lifestyle-protocols/mediterranean-diet/studies)` in dietary pattern comparisons.
- From `/lifestyle-protocols/gluten-free-diet`: link `[Mediterranean diet studies](/lifestyle-protocols/mediterranean-diet/studies)` under related dietary patterns.
- From `/prescription-drugs/semaglutide` and `/prescription-drugs/tirzepatide`: link `[Mediterranean diet studies](/lifestyle-protocols/mediterranean-diet/studies)` in lifestyle/cardiometabolic context.
- From `/supplements/berberine`: link `[Mediterranean diet studies](/lifestyle-protocols/mediterranean-diet/studies)` when discussing HbA1c and cardiometabolic evidence.
- From `/lifestyle-protocols`: add a direct `(studies)` link beside Mediterranean diet.

**TM-195 Backlink Pitch Angle (draft note only, nothing sent):** Nutrition, dietetics, and preventive cardiology library guides (795 scored PubMed Mediterranean diet papers, transparent 1 to 5 scoring).

---

### 3.3 `/lifestyle-protocols/high-intensity-interval-training/studies` (37 impressions, Dec 3 to 31)

**Title & Meta Description Draft**
- **Current title (55 chars):** `HIIT studies: 150 reviews and top trials, scored 1 to 5`
- **Draft title (60 chars):** `HIIT studies: VO2max and fat loss across 1,112 PubMed papers`
- **Current description (157 chars):** `HIIT reviews and trials from PubMed, each scored 1 to 5 for study design. A 2026 Cochrane review found higher aerobic fitness (VO2max) than with no exercise.`
- **Draft description (149 chars):** `In a 2026 Cochrane review, HIIT raised VO2max by about 6 mL/kg/min vs no exercise; its edge over steady cardio is small. 1,112 studies scored 1 to 5.`

**Draft Content Additions (Wiki.js Markdown, placed above `What the studies found:`)**

```markdown
## Bottom line

In healthy sedentary adults, HIIT probably improves aerobic fitness (VO2max) a lot compared with no exercise, adding about 6 mL/kg/min in a 2026 Cochrane review. Its advantage over steady moderate cardio for fitness is slight, and extra fat loss rests on weak evidence.
```

**Draft FAQ Addition (placed directly above `## Reviews and meta-analyses`)**

```markdown
## FAQ

### How much does HIIT improve VO2max compared with no exercise?

In a 2026 Cochrane review of healthy sedentary adults, HIIT raised VO2max by about 6 mL/kg/min compared with no exercise, graded Probably helps a lot (moderate evidence).

### Does HIIT burn more fat than steady moderate cardio?

Compared with steady moderate exercise, extra fat loss from HIIT is graded May help a little (weak evidence), and the extra gain in aerobic fitness is slight.

### How many HIIT studies are scored on this page?

A PubMed search on November 3, 2026 returned 2,165 records, leaving 1,112 human trials and reviews. This page lists the 150 highest-scored of 255 reviews and the 25 highest-scored individual trials.
```

**Verified Missing Internal Links to Add (all non-held donor pages)**
- From `/lifestyle-protocols/grip-strength-training` and `/lifestyle-protocols/grip-strength-training/studies`: add reciprocal link to `[HIIT studies](/lifestyle-protocols/high-intensity-interval-training/studies)` (HIIT lists Grip strength training #1).
- From `/lifestyle-protocols/whole-body-cryotherapy`: link `[HIIT studies](/lifestyle-protocols/high-intensity-interval-training/studies)` in exercise recovery context.
- From `/lifestyle-protocols/fasting-for-autophagy`: link `[HIIT studies](/lifestyle-protocols/high-intensity-interval-training/studies)` in exercise and metabolic context.
- From `/lifestyle-protocols`: add a direct `(studies)` link beside High-intensity interval training.

**TM-195 Backlink Pitch Angle (draft note only, nothing sent):** Kinesiology and exercise science LibGuides (1,112 scored PubMed HIIT papers including the 2026 Cochrane VO2max review).

---

### 3.4 `/lifestyle-protocols/pilates/studies` (37 impressions, Dec 3 to 31)

**Title & Meta Description Draft**
- **Current title (50 chars):** `Pilates studies: trials and reviews, scored 1 to 5`
- **Draft title (56 chars):** `Pilates studies: back pain and balance across 356 trials`
- **Current description (141 chars):** `Scored list of 80 reviews and 25 trials on Pilates from a PubMed search on December 1, 2026. Each study is scored from 1 to 5 for its design.`
- **Draft description (144 chars):** `Pilates probably eases chronic low back pain vs minimal care, though trials disagree vs other exercise. Browse 356 PubMed studies scored 1 to 5.`

**Draft Content Additions (Wiki.js Markdown, placed above `What the studies found:`)**

```markdown
## Bottom line

In adults with chronic nonspecific low back pain, Pilates probably reduces pain and slightly reduces disability compared with minimal intervention, though trials disagree on whether it outperforms other exercise. Evidence for balance in older adults, flexibility, mood and sleep is weak, and bone density did not change.
```

**Draft FAQ Addition (placed directly above `## Reviews and meta-analyses`)**

```markdown
## FAQ

### Does Pilates help chronic low back pain more than other exercise?

Pilates probably lowers chronic nonspecific low back pain compared with minimal intervention (moderate evidence), but trials disagree on whether it works better than other forms of exercise.

### Does Pilates improve bone density or balance in older adults?

In the trials summarized here, bone density did not change. Balance in older adults improved compared with non-exercising controls, but that evidence is graded weak.

### How many Pilates studies are included in this list?

A PubMed search on December 1, 2026 returned 520 records, leaving 356 human trials and reviews. This page lists all 80 reviews and the 25 highest-scored individual trials, rated 1 to 5 for study design.
```

**Verified Missing Internal Links to Add (all non-held donor pages; highest link-equity lift since `pilates/studies` currently has only 4 inbound links)**
- From `/lifestyle-protocols/high-intensity-interval-training` and `/lifestyle-protocols/high-intensity-interval-training/studies`: add reciprocal link to `[Pilates studies](/lifestyle-protocols/pilates/studies)`.
- From `/lifestyle-protocols/grip-strength-training` and `/lifestyle-protocols/grip-strength-training/studies`: add reciprocal link to `[Pilates studies](/lifestyle-protocols/pilates/studies)`.
- From `/lifestyle-protocols/heart-rate-variability-biofeedback` and `/lifestyle-protocols/heart-rate-variability-biofeedback/studies`: add reciprocal link to `[Pilates studies](/lifestyle-protocols/pilates/studies)`.
- From `/lifestyle-protocols`: add a direct `(studies)` link beside Pilates.

**TM-195 Backlink Pitch Angle (draft note only, nothing sent):** Physical therapy and rehabilitation resource guides (356 scored PubMed Pilates papers covering chronic low back pain and older-adult balance).

---

### 3.5 `/lifestyle-protocols/tai-chi/studies` (20 impressions, Dec 3 to 31)

**Title & Meta Description Draft**
- **Current title (61 chars):** `Tai chi studies: 150 reviews and 25 top trials, scored 1 to 5`
- **Draft title (56 chars):** `Tai chi studies: falls, balance and BP across 612 papers`
- **Current description (150 chars):** `The 150 highest-scored reviews and 25 top trials on tai chi, each scored 1 to 5 for design. Fewer falls in older adults is the best-supported finding.`
- **Draft description (149 chars):** `Tai chi cut older adults who fell by about 20% across 8 trials (strong evidence) and probably helps balance and knee OA pain. 612 studies scored 1-5.`

**Draft Content Additions (Wiki.js Markdown, placed above `What the studies found:`)**

```markdown
## Bottom line

Strong evidence shows tai chi reduces falls in community-dwelling older adults, with a Cochrane review of 8 trials (2,677 adults) finding about 20% fewer people fell. Balance in older adults, knee osteoarthritis pain and Parkinson's balance rest on moderate evidence, while lower blood pressure rests on weak evidence.
```

**Draft FAQ Addition (placed directly above `## Reviews and meta-analyses`)**

```markdown
## FAQ

### How much does tai chi reduce falls in older adults?

A Cochrane review of 8 trials with 2,677 older adults living in the community found about 20% fewer people fell with tai chi, graded Helps (strong evidence).

### What else does tai chi have moderate evidence for?

Balance tests in older adults, knee osteoarthritis pain and balance in Parkinson's disease are each graded Probably helps (moderate evidence). Evidence for lowering blood pressure is graded weak.

### How many tai chi studies are scored in this index?

A PubMed search on November 3, 2026 returned 1,197 records, leaving 612 human trials and reviews. This page lists the 150 highest-scored of 232 reviews and the 25 highest-scored individual trials.
```

**Verified Missing Internal Links to Add (all non-held donor pages)**
- From `/lifestyle-protocols/heart-rate-variability-biofeedback` and `/lifestyle-protocols/heart-rate-variability-biofeedback/studies`: add reciprocal link to `[Tai chi studies](/lifestyle-protocols/tai-chi/studies)` (Tai chi already links to HRV biofeedback).
- From `/supplements/vitamin-d`: link `[tai chi studies](/lifestyle-protocols/tai-chi/studies)` in the falls prevention discussion (note: `/supplements/vitamin-d` is NOT on the Dec 29 hold list; `/supplements/vitamin-d/studies` is).
- From `/lifestyle-protocols/sauna-bathing`: link `[tai chi studies](/lifestyle-protocols/tai-chi/studies)` under cardiovascular/blood pressure lifestyle protocols.
- From `/lifestyle-protocols`: add a direct `(studies)` link beside Tai chi.

**TM-195 Backlink Pitch Angle (draft note only, nothing sent):** Geriatrics, fall-prevention, and integrative medicine library guides (612 scored PubMed tai chi papers highlighting the Cochrane fall-prevention evidence).

---

### 3.6 Lockstep `proxy/study_pages.json` Replacement Block (Apply ONLY When Wiki.js Titles/Descriptions Change in TM-195)

Do **not** commit this into `proxy/study_pages.json` before the matching Wiki.js edits are published, or `scripts/check_live.py` will fail and JSON-LD injection will pause on any mismatched page. When TM-195 publishes the 5 Wiki.js title/description updates above, replace `proxy/study_pages.json` with the following, run `python3 proxy/build_study_pages.py`, run `scripts/check_all.sh`, and ship in the same release window:

```json
{
  "sections": {
    "lifestyle-protocols": "Lifestyle & Protocols"
  },
  "pages": [
    {
      "path": "/lifestyle-protocols/cold-water-immersion/studies",
      "topic": "cold-water-immersion",
      "name": "Cold water immersion",
      "title": "Cold water immersion studies: what 187 ice bath trials show",
      "description": "Across 187 scored PubMed studies, ice baths probably speed 24-hour power recovery slightly after hard exercise. Soreness and mood evidence is weak.",
      "published": "2026-10-15",
      "searched": "2026-10-15"
    },
    {
      "path": "/lifestyle-protocols/mediterranean-diet/studies",
      "topic": "mediterranean-diet",
      "name": "Mediterranean diet",
      "title": "Mediterranean diet studies: heart, BP and diabetes trials",
      "description": "Across 40 trials, the Mediterranean diet probably cut heart attacks and strokes vs minimal advice. Browse 795 PubMed reviews and trials scored 1 to 5.",
      "published": "2026-11-03",
      "searched": "2026-11-03"
    },
    {
      "path": "/lifestyle-protocols/high-intensity-interval-training/studies",
      "topic": "high-intensity-interval-training",
      "name": "High-intensity interval training (HIIT)",
      "title": "HIIT studies: VO2max and fat loss across 1,112 PubMed papers",
      "description": "In a 2026 Cochrane review, HIIT raised VO2max by about 6 mL/kg/min vs no exercise; its edge over steady cardio is small. 1,112 studies scored 1 to 5.",
      "published": "2026-11-03",
      "searched": "2026-11-03"
    },
    {
      "path": "/lifestyle-protocols/pilates/studies",
      "topic": "pilates",
      "name": "Pilates",
      "title": "Pilates studies: back pain and balance across 356 trials",
      "description": "Pilates probably eases chronic low back pain vs minimal care, though trials disagree vs other exercise. Browse 356 PubMed studies scored 1 to 5.",
      "published": "2026-12-01",
      "searched": "2026-12-01"
    },
    {
      "path": "/lifestyle-protocols/tai-chi/studies",
      "topic": "tai-chi",
      "name": "Tai chi",
      "title": "Tai chi studies: falls, balance and BP across 612 papers",
      "description": "Tai chi cut older adults who fell by about 20% across 8 trials (strong evidence) and probably helps balance and knee OA pain. 612 studies scored 1-5.",
      "published": "2026-11-03",
      "searched": "2026-11-03"
    }
  ]
}
```

---

## 4. Sitewide Baseline Inventory (114 Sitemap URLs)

The full crawl of all 114 URLs in `proxy/sitemap.xml` (captured January 2, 2027, 0 errors) is committed in `docs/seo/tm-543-site-baseline.json`. Once the Search Console position 8 to 20 export is pulled, join on `path` to prioritize any additional near-page-one URLs.

### Notable Metadata & Internal-Link Weaknesses Found Across Non-Held Content Pages

If any of these pages appear at positions 8 to 20 in Search Console, they offer the largest title/description and internal-link lift:

| Path | Current Title (chars) | Current Desc Len | Inbound Links | Primary Gap |
| --- | --- | --- | --- | --- |
| `/research-peptides-compounds/bpc-157` | `BPC-157` (7) | 253 | 7 | Bare title, truncated meta, no Bottom line/FAQ |
| `/research-peptides-compounds/bpc-157/studies` | `Studies: BPC-157` (16) | 236 | 2 | Bare title, truncated meta, 2 inbound links |
| `/lifestyle-protocols/gluten-free-diet` | `Gluten-free diet` (16) | 204 | 7 | Bare title, truncated meta, no Bottom line/FAQ |
| `/lifestyle-protocols/gluten-free-diet/studies` | `Studies: Gluten-free diet` (25) | 103 | 6 | Non-verdict title/meta, no Bottom line/FAQ |
| `/lifestyle-protocols/whole-body-cryotherapy` | `Whole-body cryotherapy` (22) | 211 | 5 | Bare title, truncated meta, no Bottom line/FAQ |
| `/lifestyle-protocols/whole-body-cryotherapy/studies` | `Studies: Whole-body cryotherapy` (31) | 109 | 6 | Non-verdict title/meta, no Bottom line/FAQ |
| `/sleep-circadian/morning-light-exposure` | `Morning light exposure` (22) | 243 | 7 | Bare title, truncated meta, no Bottom line/FAQ |
| `/prescription-drugs/rapamycin` | `Rapamycin (sirolimus)` (21) | 161 | 9 | Bare title, no Bottom line/FAQ |
| `/supplements/prebiotics/studies` | `Studies: Prebiotics` (19) | 97 | 6 | Non-verdict title/meta, no Bottom line/FAQ |
| `/supplements/cbd/studies` | `Studies: CBD (cannabidiol)` (26) | 104 | 2 | Non-verdict title/meta, 2 inbound links |
| `/prescription-drugs/menopausal-hormone-therapy/studies` | `Studies: Menopausal hormone therapy` (35) | 113 | 2 | Non-verdict title/meta, 2 inbound links |
| `/studies` | `Biohacker Wiki [em dash] Study Browser` (30) | 0 | 8 | Empty meta description, em dash in live title |

### New Page Cap for TM-195

Per TM-195 scope, publish **at most 1 new page** on January 5. If TM-195 adds 1 comparison page, reuse one of the 3 PubMed-verified drafts already prepared in `/storage/work/bw-tm425/comparison-drafts.md` (`Time-restricted eating vs calorie restriction`, `Vitamin D3 vs vitamin D2`, or `Caffeine and L-theanine vs Rhodiola rosea`).
