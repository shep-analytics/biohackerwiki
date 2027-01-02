# TM-543: Near-Page-One SEO Drafts for the Jan 5 Run (TM-195)

**Branch:** `seo/tm543-near-page-one` on `shep-analytics/biohackerwiki` (draft only; nothing merged, deployed, or edited live)
**Prepared:** January 2, 2027
**Target run:** TM-195 (Tuesday, January 5, 2027 weekly SEO run)
**Inputs verified:**
- Google Search Console page+query export (`Dec 3 to 31, 2026`, `440` rows across `51` pages, `1,079` total impressions, `0` clicks). Full table in [tm-543-near-page-one.md](tm-543-near-page-one.md) and [tm-543-near-page-one.csv](tm-543-near-page-one.csv).
- Live HTML fetched from `https://biohackerwiki.com/` on January 2, 2027 (read-only GET).
- Dataset counts and PMIDs verified against `proxy/studies/studies.json` (`26,684` scored PubMed studies across `46` topics) and live page references.
- TM-524 ready pack (`tm524-ready-pack/MANIFEST.json`) for the 4 exact quadrant chart questions.

## Guardrails and Apply Rules for TM-195

1. **Dec 29 hold list (do NOT edit title or meta description before January 26, 2027):** `/supplements/vitamin-d/studies` (rank #1 in the pos 8 to 20 list) and `/supplements/probiotics/studies` (borderline) are on the Dec 29 4-week hold list alongside `/nootropics/caffeine-and-l-theanine`, `/sleep-circadian/melatonin`, `/supplements/creatine`, and `/supplements/glutamine/studies`. Leave their titles and meta descriptions untouched until January 26, 2027.
2. **Proxy lockstep rule (`proxy/study_pages.json`):** `/lifestyle-protocols/mediterranean-diet/studies` and `/lifestyle-protocols/high-intensity-interval-training/studies` are managed by `proxy/study_pages.json`. When TM-195 updates their Wiki.js title or description, update `proxy/study_pages.json` in lockstep, rerun `python3 proxy/build_study_pages.py`, and commit both `proxy/study_pages.json` and `proxy/study_pages.caddy` so JSON-LD and `scripts/check_live.py` stay matched.
3. **Homepage title rewrite (`proxy/Caddyfile`):** The homepage `<title>` and `og:title` are rewritten in `proxy/Caddyfile` (lines 176 to 184) rather than Wiki.js page title. Validate `proxy/Caddyfile` with the `replace-response` Caddy build described in `AGENTS.md` before merging any homepage title update.
4. **Style and accuracy:** Every study count, effect size, trial name, and PMID below comes directly from the live Biohacker Wiki page or `proxy/studies/studies.json`. Zero em dashes, zero en dashes, and zero double hyphens.

## Summary of Pages Drafted (15 Pages Total)

| Section | Pages | Scope |
| - | - | - |
| Part A: Strict near-page-one (pos 8.0 to 20.0) | 9 pages | 100% of pages in weighted avg pos 8.0 to 20.0 (Dec 3 to 31 GSC) |
| Part B: Borderline high-impression quick wins | 2 pages | Non-held pages with strong pos 8 to 20 queries (`gluten-free-diet`, `semaglutide/studies`) |
| Part C: TM-524 chart question gaps | 4 pages | All 4 live pages missing exact TM-524 chart questions as H2/FAQ |

## Part A: Strict Near-Page-One Pages (Weighted Avg Position 8.0 to 20.0)

### A1. `/supplements/vitamin-d/studies` (13 impressions, avg pos 8.31) [DEC 29 HOLD]

**GSC queries (Dec 3 to 31):** `review vitamin d 2026` (8 imp, pos 8.88), `review vitamin d` (4 imp, pos 7.50), `vs vitamin d 2026` (1 imp, pos 7.00).

**Live status (Jan 2, 2027):**
- Title (59 chars): `Vitamin D research review: 2026 index of trials and reviews`
- Meta description (146 chars): `Compare 150 vitamin D reviews and 25 trials scored for study design. Vitamin D alone made little or no difference to fractures or falls in adults.`
- Live structure: Already has `## Bottom line` and `## FAQ` (2 questions). Dataset: `1,777` scored studies (`915` reviews, `862` trials, avg score `3.81/5`) from `4,123` PubMed records searched October 15, 2026.

**Title & Meta Description Action:**
- **HOLD UNTIL JAN 26, 2027.** Do not edit title or meta description in TM-195. Both already match `review vitamin d 2026` cleanly and sit within length limits. Re-evaluate CTR on January 26, 2027.

**Optional Hold-Safe Content Addition (append 1 FAQ item under existing `## FAQ`):**
```markdown
### What do 2026 vitamin D reviews compare, and how many studies are indexed?

This index covers 1,777 human randomized trials, systematic reviews and meta-analyses from an October 15, 2026 PubMed search (4,123 records returned; 915 reviews and 862 trials scored 1 to 5 for study design). Across the graded outcomes, daily or weekly vitamin D probably reduces acute respiratory infections slightly (moderate evidence), while vitamin D alone makes little or no difference to fractures, falls, new cancer cases, heart attacks or strokes in adults (strong evidence), including in a trial of 25,871 adults taking 2,000 IU daily for a median of 5.3 years.
```

### A2. `/supplements/curcumin` (11 impressions, avg pos 12.55)

**GSC queries (Dec 3 to 31):** `curcumin research` (3 imp, pos 2.00), `i keep hearing about curcumin - what is it?` (1 imp, pos 1.00; normalized from raw em dash), `curcumin half life` (1 imp, pos 7.00), `curcumin reference` (1 imp, pos 7.00), `curcumin inflammation` (1 imp, pos 9.00), `half life of curcumin` (1 imp, pos 9.00), `curcumin studies in humans` (1 imp, pos 10.00), `curcumin and inflammation` (1 imp, pos 11.00), `curcumin evidence` (1 imp, pos 78.00).

**Live status (Jan 2, 2027):**
- Title (60 chars): `Curcumin (turmeric): evidence on joint pain and inflammation`
- Meta description (155 chars): `Curcumin, from turmeric, probably lowers the inflammation marker CRP a little (moderate evidence). Less knee pain in osteoarthritis rests on weak evidence.`
- Live structure: Missing `## Bottom line` and `## FAQ`. Dataset: `653` scored studies (`256` reviews, `397` trials, avg score `3.55/5`).

**Draft Title & Meta Description:**
- **Draft title (58 chars):** `Curcumin research: inflammation, absorption & human trials`
- **Draft meta description (153 chars):** `In 66 human trials, curcumin lowered the inflammation marker CRP by 0.58 mg/L (moderate evidence). Plain curcumin absorbs poorly; knee pain data is weak.`

**Draft Content Changes (add `## Bottom line` above `## What it helps`, and `## FAQ` above `## References`):**
```markdown
## Bottom line

Curcumin, the main yellow compound in turmeric, probably lowers the blood inflammation marker C-reactive protein (CRP) by about 0.58 mg/L (66 trials), fasting blood sugar by about 4.6 mg/dL (59 trials) and body weight by about 0.59 kg (50 trials), each with moderate evidence. Knee pain in osteoarthritis (16 trials, 1,810 adults) and most other claims rest on weak evidence. Plain curcumin is poorly absorbed and rapidly cleared, and case series report turmeric-linked liver injury.
```

```markdown
## FAQ

### What is curcumin?

Curcumin is the main yellow compound in turmeric, the dried root of Curcuma longa. Tested turmeric spice powders averaged about 3.14% curcumin by weight, whereas human clinical trials typically tested purified curcumin or concentrated extracts at 180 mg to 3 g per day, often in forms designed to raise absorption.

### What do human studies show about curcumin and inflammation?

In a 2023 meta-analysis of 66 randomized trials in adults, curcumin or turmeric lowered CRP by 0.58 mg/L, TNF-alpha by 3.48 pg/mL and IL-6 by 1.31 pg/mL compared with control, with no change in IL-1beta. A 2024 review of 103 placebo-controlled trials (7,216 people) also reported lower CRP while noting methodological limits across trials. Because the drop is small and trial quality is limited, curcumin for lower CRP is graded Probably helps a little (moderate evidence). All 653 scored PubMed studies (256 reviews and 397 trials) are listed in the [curcumin study index](/supplements/curcumin/studies).

### What is the half-life and absorption of curcumin in humans?

Plain curcumin is poorly absorbed, quickly broken down and quickly cleared from the body. In human pharmacokinetic testing, blood levels after 2 g of curcumin alone were undetectable or very low (Shoba 1998), and a phase I trial giving 3.6 g per day reached blood levels of only about 10 nmol/L (Sharma 2004). Adding 20 mg of piperine (black pepper extract) raised blood levels from 15 minutes to 1 hour after a single 2 g dose. Because absorption and clearance vary sharply across plain curcumin, piperine combinations and phospholipid or nanoparticle formulations, no single half-life applies to all products. Note that 3 of 7 tested products in US turmeric-linked liver injury cases contained piperine (DILIN case series, 10 cases, 7 carrying HLA-B*35:01).
```

### A3. `/prescription-drugs/semaglutide` (10 impressions, avg pos 19.10)

**GSC queries (Dec 3 to 31):** `how is semaglutide pharmacokinetics affected in patients with renal impairment?` (2 imp, pos 6.50), `semaglutide` (2 imp, pos 7.00), `semaglutide wiki` (2 imp, pos 51.00), `semaglutide renal dosing` (1 imp, pos 3.00), `ozempic wiki` (1 imp, pos 10.00), `wiki ozempic` (1 imp, pos 11.00), `semaglutide labrapport` (1 imp, pos 38.00).

**Live status (Jan 2, 2027):**
- Title (57 chars): `Semaglutide: weight loss, heart and kidney trial evidence`
- Meta description (160 chars): `Semaglutide (often misspelled semiglutide; sold as Ozempic, Wegovy and Rybelsus): 14.9% average weight loss in a 68-week trial, fewer heart attacks and strokes.`
- Live structure: Has `## FAQ` with 1 question (`Which GLP-1 claims hold up?`), no `## Bottom line` heading (uses `Short answer:`). Dataset: `366` scored studies (`117` reviews, `249` trials, avg score `3.99/5`).

**Draft Title & Meta Description:**
- **Draft title (58 chars):** `Semaglutide (Ozempic, Wegovy): weight, heart & kidney data`
- **Draft meta description (156 chars):** `Evidence-graded guide to semaglutide (Ozempic, Wegovy, Rybelsus): 14.9% weight loss in STEP 1, fewer heart events in SELECT, and FLOW kidney trial outcomes.`

**Draft Content Changes (expand existing `## FAQ` with 2 exact query-matched questions while keeping `### Which GLP-1 claims hold up?`):**
```markdown
### How is semaglutide studied in patients with renal impairment?

In the FLOW randomized trial (3,533 adults with type 2 diabetes and chronic kidney disease; Perkovic 2024, PMID 38785209), once-weekly 1.0 mg injectable semaglutide reduced major kidney disease events by 24% compared with placebo and slowed the yearly decline in kidney filtration rate by 1.16 units, graded Probably helps (moderate evidence). Separately, postmarketing case reports on the US prescribing label note acute kidney injury mainly in patients dehydrated from nausea, vomiting or diarrhea. Detailed pharmacokinetic exposure curves in renal impairment and product-specific renal dosing guidance are not graded on this page; check the current official Ozempic, Wegovy or Rybelsus prescribing information with a clinician or pharmacist.

### How do Ozempic, Wegovy and Rybelsus differ in clinical trials?

All three are FDA-approved brand names for semaglutide with different forms and studied doses. Weekly 2.4 mg injection (Wegovy) produced -14.9% average weight change versus -2.4% on placebo over 68 weeks in STEP 1 (1,961 adults without diabetes) and cut cardiovascular death, heart attack or stroke from 8.0% to 6.5% in SELECT (17,604 adults). Weekly 0.5 mg or 1.0 mg injection (Ozempic) cut cardiovascular events in SUSTAIN-6 (3,297 adults with type 2 diabetes) and major kidney events in FLOW (3,533 adults). Daily oral tablets (Rybelsus and oral Ozempic for type 2 diabetes; 25 mg and 50 mg oral doses in OASIS 4 and OASIS 1 for obesity) produced -13.6% and -15.1% average weight change in obesity trials, while 14 mg daily oral semaglutide made little or no difference in early Alzheimer's disease across evoke and evoke+ (3,808 adults).
```

### A4. `/nootropics/rhodiola-rosea/studies` (5 impressions, avg pos 8.00)

**GSC queries (Dec 3 to 31):** `rhodiola extract clinical studies` (3 imp, pos 7.67), `rhodiola studies` (2 imp, pos 8.50).

**Live status (Jan 2, 2027):**
- Title (58 chars): `Rhodiola studies: 13 reviews and top trials, scored 1 to 5`
- Meta description (152 chars): `Rhodiola rosea reviews and trials from PubMed, each scored 1 to 5 for study design. Mental fatigue trials were small and pointed in opposite directions.`
- Live structure: Missing `## Bottom line` and `## FAQ`. Not yet in `proxy/study_pages.json`. Dataset: `56` scored studies (`13` reviews, `43` trials, avg score `3.09/5`) from `92` PubMed records searched October 15, 2026.

**Draft Title & Meta Description:**
- **Draft title (59 chars):** `Rhodiola rosea extract clinical studies: 56 trials, reviews`
- **Draft meta description (154 chars):** `All 56 scored PubMed trials and 13 reviews on Rhodiola rosea extract. No effect exceeds weak evidence; small mental fatigue and endurance trials disagree.`

**Draft Content Changes (add `## Bottom line` above `What the studies found:` and `## FAQ` above `## Reviews and meta-analyses`):**
```markdown
## Bottom line

Across 56 scored human trials and reviews on Rhodiola rosea extract, no claimed effect reaches moderate or strong evidence. Mental fatigue under stress is graded Unclear: trials disagree (weak evidence), and endurance performance and depression trials also conflict.
```

```markdown
## FAQ

### What do clinical studies on Rhodiola rosea extract show for mental fatigue and performance?

Results across small human trials disagree. A 2012 systematic review of 206 papers (Ishaque 2012) called Rhodiola rosea efficacy contradictory because of methodological flaws, and a 42-day randomized trial in 48 shift-working nursing students (PMID 25268730) found Rhodiola rosea worsened fatigue compared with placebo. For exercise, a 2025 meta-analysis of 26 studies (n=668, Wang 2025) reported VO2max and creatine kinase signals in subgroups, while systematic reviews note that larger, well-controlled trials are still needed.

### How many Rhodiola studies are scored on this page?

A PubMed search on October 15, 2026 returned 92 records, leaving 56 human trials and reviews after exclusions (13 systematic reviews or meta-analyses and 43 trials, average design score 3.09 out of 5). This page lists all 13 reviews and the 25 highest-scored individual studies; the Study Browser holds all 56.
```

**Proxy backlog note (for a follow-up PR, not this draft):** Adding `/nootropics/rhodiola-rosea/studies` to `proxy/study_pages.json` (with `"nootropics": "Nootropics"` in `sections`) would add server-side `<h1>`, canonical link, JSON-LD, byline, and dates.

### A5. `/` Homepage (4 impressions, avg pos 19.50)

**GSC queries (Dec 3 to 31):** `biohackers wiki` (3 imp, pos 25.33), `biohacking wiki` (1 imp, pos 2.00).

**Live status (Jan 2, 2027):**
- Title via `proxy/Caddyfile` (71 chars, slightly over typical 60-char display width): `Biohacker Wiki: Evidence-graded supplements, sleep, fitness & longevity`
- Meta description (146 chars): `Browse research on supplements, prescriptions, sleep and exercise. Compare evidence grades for each outcome and explore PubMed trials and reviews.`
- **Live data discrepancy found:** The live homepage Study Browser callout still says `8,865 PubMed trials and reviews on 16 of these topics`, whereas `proxy/studies/studies.json` currently contains `26,684` scored PubMed trials and reviews across `46` topics.

**Draft Title & Meta Description (requires `proxy/Caddyfile` update for `<title>` / `og:title` and Wiki.js `home` edit for meta description and body):**
- **Draft `<title>` / `og:title` in `proxy/Caddyfile` (59 chars):** `Biohacker Wiki: Evidence-graded biohacking & study database`
- **Draft meta description in Wiki.js (154 chars):** `Biohacker Wiki grades human trials on 51 supplements, drugs, sleep and exercise protocols, backed by 26,684 PubMed studies scored 1 to 5 for study design.`

**Draft Content Updates for Wiki.js `home`:**
1. Update the Study Browser line from `8,865 PubMed trials and reviews on 16 of these topics` to `26,684 PubMed trials and reviews across 46 topics`.
2. Add a concise `## FAQ` block at the bottom of the homepage above `### About the wiki`:
```markdown
## FAQ

### What is Biohacker Wiki?

Biohacker Wiki is an open, non-commercial biohacking and health research wiki with no affiliate links or sponsored content. It summarizes human clinical trials across 51 supplements, prescription drugs, nootropics, sleep interventions and lifestyle protocols, grading each outcome from Strong evidence down to Unknown.

### How are studies scored in the Study Browser?

The Study Browser indexes 26,684 PubMed human trials, systematic reviews and meta-analyses across 46 topics. Each paper is scored from 1 to 5 for study design only (for example, large meta-analyses and blinded randomized controlled trials score higher than small or unblinded studies), and every finding restates the PubMed abstract's own conclusion.
```

### A6. `/lifestyle-protocols/mediterranean-diet` (1 impression, avg pos 8.00)

**GSC queries (Dec 3 to 31):** `mediterranean diet hypertension` (1 imp, pos 8.00).

**Live status (Jan 2, 2027):**
- Title (61 chars): `Mediterranean diet: heart, blood pressure and diabetes trials`
- Meta description (156 chars): `Mediterranean diet probably cuts heart attacks and strokes (moderate evidence), and lowers blood pressure a little. Overall survival rests on weak evidence.`
- Live structure: Missing `## Bottom line` and `## FAQ`. Dataset: `795` scored studies (`288` reviews, `507` trials, avg score `3.16/5`).

**Draft Title & Meta Description:**
- **Draft title (59 chars):** `Mediterranean diet: hypertension, heart & diabetes evidence`
- **Draft meta description (152 chars):** `Mediterranean diet probably cuts heart attacks and strokes (40 trials, moderate evidence) and lowers blood pressure by about 3/2 mmHg vs minimal advice.`

**Draft Content Changes (add `## Bottom line` above `## What it helps` and `## FAQ` above `## References`):**
```markdown
## Bottom line

In adults at increased cardiovascular risk, the Mediterranean diet probably cuts heart attacks, strokes and cardiovascular deaths compared with minimal advice (40-trial network meta-analysis, 35,548 people; moderate evidence). It probably lowers blood pressure slightly (about 3/2 mmHg vs minimal advice) and lowers HbA1c by about 0.3% in type 2 diabetes (both moderate evidence), while overall survival and weight loss vs other diets rest on weak evidence.
```

```markdown
## FAQ

### Does the Mediterranean diet lower blood pressure in hypertension?

It probably helps a little (moderate evidence) compared with no or minimal dietary advice. A 2019 Cochrane review of 30 trials (12,461 people) found systolic blood pressure about 3.0 mmHg lower and diastolic pressure about 2.0 mmHg lower against minimal intervention, while trials comparing the Mediterranean diet against another active diet found little or no difference. A 2021 meta-analysis of 35 trials (13,943 adults with and without hypertension; PMID 33581952) similarly found a small blood pressure reduction.

### How much does the Mediterranean diet reduce heart attacks and strokes?

In a 2023 network meta-analysis of 40 trials (35,548 people), Mediterranean diet programmes reduced cardiovascular death (odds ratio 0.55), stroke (0.65) and non-fatal heart attack (0.48) compared with minimal intervention (moderate certainty). In PREDIMED (7,447 Spanish adults over a median 4.8 years), major cardiovascular events occurred in 3.8% (olive oil arm) and 3.4% (nuts arm) versus 4.4% with low-fat advice; the trial was later reanalysed for randomisation errors.
```

### A7. `/lifestyle-protocols/mediterranean-diet/studies` (1 impression, avg pos 8.00)

**GSC queries (Dec 3 to 31):** `me review diet` (1 imp, pos 8.00).

**Live status (Jan 2, 2027):**
- Title (54 chars): `Mediterranean diet studies: 150 reviews, scored 1 to 5`
- Meta description (159 chars): `Mediterranean diet reviews and trials from PubMed, scored 1 to 5 for study design. Across 40 pooled trials, it cut heart attacks and strokes vs minimal advice.`
- Live structure: Managed in `proxy/study_pages.json` (already has server-side `<h1>`, canonical, JSON-LD, byline, dates). Missing `## Bottom line` and `## FAQ`. Dataset: `795` scored studies (`288` reviews, `507` trials) from `1,674` PubMed records searched November 3, 2026.

**Draft Title & Meta Description (LOCKSTEP with `proxy/study_pages.json`):**
- **Draft title (56 chars):** `Mediterranean diet studies: heart & blood pressure (795)`
- **Draft meta description (158 chars):** `795 PubMed trials and reviews on the Mediterranean diet scored 1 to 5. Across 40 pooled trials, it cut heart attacks and strokes compared with minimal advice.`

**Draft Content Changes (add `## Bottom line` above `What the studies found:` and `## FAQ` above `## Reviews and meta-analyses`):**
```markdown
## Bottom line

Across 795 scored human trials and reviews, the Mediterranean diet probably cuts heart attacks, strokes and cardiovascular deaths compared with minimal advice (40 pooled trials, 35,548 adults; moderate evidence). Blood pressure (-3/2 mmHg) and HbA1c (-0.3%) drops are small with moderate evidence, while weight loss versus other diets rests on weak evidence.
```

```markdown
## FAQ

### What do Mediterranean diet reviews find for heart disease and blood pressure?

A 2023 network meta-analysis of 40 trials (35,548 people) found fewer cardiovascular deaths, strokes and non-fatal heart attacks than with minimal intervention (graded Probably helps, moderate evidence). For blood pressure, a 2019 Cochrane review of 30 trials (12,461 people) found a drop of about 3.0/2.0 mmHg against minimal advice (graded Probably helps a little, moderate evidence), with little or no difference compared with other active diets.

### How many Mediterranean diet studies are scored on this page?

A PubMed search on November 3, 2026 returned 1,674 records, leaving 795 human randomized trials, systematic reviews and meta-analyses (288 reviews and 507 trials). This page displays the 150 highest-scored reviews and 25 highest-scored individual trials; all 795 are searchable in the Study Browser.
```

**Lockstep `proxy/study_pages.json` snippet (apply ONLY at the same time Wiki.js is updated, then run `python3 proxy/build_study_pages.py`):**
```json
{
  "path": "/lifestyle-protocols/mediterranean-diet/studies",
  "topic": "mediterranean-diet",
  "name": "Mediterranean diet",
  "title": "Mediterranean diet studies: heart & blood pressure (795)",
  "description": "795 PubMed trials and reviews on the Mediterranean diet scored 1 to 5. Across 40 pooled trials, it cut heart attacks and strokes compared with minimal advice.",
  "published": "2026-11-03",
  "searched": "2026-11-03"
}
```

### A8. `/supplements/prebiotics/studies` (1 impression, avg pos 10.00)

**GSC queries (Dec 3 to 31):** `how do i evaluate platforms for testing prebiotic and probiotic combinations?` (1 imp, pos 10.00). *(Also note `/supplements/probiotics/studies` gets this same query at pos 7.50 with 6 impressions, and is held until Jan 26.)*

**Live status (Jan 2, 2027):**
- Title (19 chars, unoptimized default!): `Studies: Prebiotics`
- Meta description (97 chars, generic default!): `Scored list of indexed studies on prebiotics, with each trial and review rated 1 to 5 for design.`
- Live structure: Missing `What the studies found:` summary, `## Bottom line`, and `## FAQ`. Not yet in `proxy/study_pages.json`. Dataset: `1,065` scored studies (`313` reviews, `752` trials, avg score `3.54/5`; `542` records also mention probiotics or synbiotics) from `1,448` PubMed records searched November 3, 2026.

**Draft Title & Meta Description (HIGH-PRIORITY QUICK WIN):**
- **Draft title (59 chars):** `Prebiotics studies: 1,065 trials and reviews, scored 1 to 5`
- **Draft meta description (157 chars):** `1,065 PubMed prebiotic and synbiotic trials and reviews scored 1 to 5. Prebiotics raise Bifidobacterium (moderate evidence), but IBS trials found no benefit.`

**Draft Content Changes (add `## Bottom line` above `Included:` and `## FAQ` above `## Reviews and meta-analyses`):**
```markdown
## Bottom line

Across 1,065 scored human trials and reviews on prebiotics (including 542 studies that also evaluate probiotic or synbiotic combinations), prebiotics probably raise stool Bifidobacterium counts in healthy adults (64 trials, 2,099 people; moderate evidence). Symptom outcomes are weaker: 17 FOS trials suggest more frequent bowel movements in constipation (weak evidence), while 11 IBS trials (729 adults) found little or no overall benefit and inulin-type fructans worsened flatulence.
```

```markdown
## FAQ

### How should you evaluate studies testing prebiotic and probiotic combinations?

Biohacker Wiki does not review commercial laboratory testing platforms, but it scores published human clinical trials on prebiotics and synbiotics (prebiotic plus probiotic combinations; 542 of the 1,065 indexed papers here) from 1 to 5 for study design. Look for randomized, blinded, placebo-controlled human trials and large meta-analyses rather than unblinded or stool-marker-only studies, and check whether the study measured symptoms people feel (such as bowel frequency, bloating or IBS response) rather than bacterial counts alone.

### Do prebiotics actually fix gut symptoms?

Higher Bifidobacterium counts in stool do not guarantee symptom relief. Across 11 randomized trials in 729 adults with IBS or functional bowel disorders, prebiotics made little or no difference to response rates (54% vs 63% on placebo), pain, bloating or quality of life, and inulin-type fructans worsened flatulence. In functional constipation, 17 FOS trials (713 people) found more frequent bowel movements (graded May help, weak evidence), with short-chain fructans helping more than long-chain fructans and higher bloating rates (odds ratio 10.36).

### How many prebiotic studies are scored on this page?

A PubMed search on November 3, 2026 returned 1,448 records, leaving 1,065 human trials, systematic reviews and meta-analyses (313 reviews and 752 trials, average design score 3.54 out of 5). This page lists the 150 highest-scored reviews and 25 highest-scored individual trials.
```

### A9. `/lifestyle-protocols/high-intensity-interval-training/studies` (1 impression, avg pos 11.00)

**GSC queries (Dec 3 to 31):** `efficient hit review` (1 imp, pos 11.00).

**Live status (Jan 2, 2027):**
- Title (55 chars): `HIIT studies: 150 reviews and top trials, scored 1 to 5`
- Meta description (157 chars): `HIIT reviews and trials from PubMed, each scored 1 to 5 for study design. A 2026 Cochrane review found higher aerobic fitness (VO2max) than with no exercise.`
- Live structure: Managed in `proxy/study_pages.json` (already has server-side `<h1>`, canonical, JSON-LD, byline, dates). Missing `## Bottom line` and `## FAQ`. Dataset: `1,112` scored studies (`255` reviews, `857` trials, avg score `2.78/5`) from `2,165` PubMed records searched November 3, 2026.

**Draft Title & Meta Description (LOCKSTEP with `proxy/study_pages.json`):**
- **Draft title (58 chars):** `HIIT studies: VO2max & fat loss across 1,112 scored papers`
- **Draft meta description (151 chars):** `1,112 PubMed HIIT trials and reviews scored 1 to 5. A 2026 Cochrane review found about +6 mL/kg/min VO2max vs no exercise; extra fat loss data is weak.`

**Draft Content Changes (add `## Bottom line` above `What the studies found:` and `## FAQ` above `## Reviews and meta-analyses`):**
```markdown
## Bottom line

In healthy sedentary adults, high-intensity interval training (HIIT) probably raises aerobic fitness (VO2max) by about 6 mL/kg/min compared with no exercise (2026 Cochrane review, 58 studies, 2,075 adults; moderate evidence). Compared with steady moderate-intensity cardio, the extra gain in VO2max is slight and extra fat loss rests on weak evidence.
```

```markdown
## FAQ

### How effective and time-efficient is HIIT compared with steady moderate cardio?

In a 2026 Cochrane review of healthy sedentary adults (Strauss 2026, 58 studies, n=2,075), HIIT increased VO2max by about 6 mL/kg/min compared with no exercise (graded Probably helps a lot, moderate evidence). Against steady moderate-intensity continuous training (MICT), HIIT delivers a similar or slightly larger aerobic fitness gain, while extra fat loss over steady cardio is graded May help a little (weak evidence).

### How many HIIT studies are scored on this page?

A PubMed search on November 3, 2026 returned 2,165 records, leaving 1,112 human trials and reviews (255 reviews and 857 individual trials). This page lists the 150 highest-scored reviews and 25 highest-scored individual trials; all 1,112 are in the Study Browser.
```

**Lockstep `proxy/study_pages.json` snippet (apply ONLY at the same time Wiki.js is updated, then run `python3 proxy/build_study_pages.py`):**
```json
{
  "path": "/lifestyle-protocols/high-intensity-interval-training/studies",
  "topic": "high-intensity-interval-training",
  "name": "High-intensity interval training (HIIT)",
  "title": "HIIT studies: VO2max & fat loss across 1,112 scored papers",
  "description": "1,112 PubMed HIIT trials and reviews scored 1 to 5. A 2026 Cochrane review found about +6 mL/kg/min VO2max vs no exercise; extra fat loss data is weak.",
  "published": "2026-11-03",
  "searched": "2026-11-03"
}
```

## Part B: High-Impression Borderline Near-Page-One Quick Wins

### B1. `/lifestyle-protocols/gluten-free-diet` (92 impressions, avg pos 7.74; top query pos 8.12)

**Why included:** Second-highest-impression page on the entire site in Dec 3 to 31 GSC (`92` impressions), sitting at weighted avg position `7.74` with its primary query `aip vs gluten free diet` (`59` impressions) at position `8.12` (and `atkins vs gluten free diet` at pos `11.00`), while still carrying an unoptimized 16-char title and a truncated 204-char meta description.

**GSC queries (Dec 3 to 31):** `aip vs gluten free diet` (59 imp, pos 8.12), `gluten free vs aip diet` (23 imp, pos 6.91), `macrobiotic vs gluten free diet` (6 imp, pos 7.67), `gluten free vs macrobiotic diet` (2 imp, pos 7.50), `dash vs gluten free diet` (1 imp, pos 2.00), `atkins vs gluten free diet` (1 imp, pos 11.00).

**Live status (Jan 2, 2027):**
- Title (16 chars, default!): `Gluten-free diet`
- Meta description (204 chars, truncated in SERPs!): `Research summary of human studies on the gluten-free diet. Covers celiac disease, self-reported gluten sensitivity, irritable bowel syndrome, weight, athletic performance, Hashimoto's thyroiditis, autism.`
- Live structure: Missing `## Bottom line` and `## FAQ`. Dataset: `357` scored studies (`157` reviews, `200` trials, avg score `3.19/5`).

**Draft Title & Meta Description (HIGH-PRIORITY QUICK WIN):**
- **Draft title (60 chars):** `Gluten-free diet: celiac, sensitivity and IBS trial evidence`
- **Draft meta description (153 chars):** `Gluten-free diet probably heals the gut lining in celiac disease (moderate evidence). Blinded trials find little specific benefit for gluten sensitivity.`

**Draft Content Changes (add `## Bottom line` above `## What it helps` and `## FAQ` above `## References`):**
```markdown
## Bottom line

A gluten-free diet removes wheat, barley and rye and probably heals the small-intestine lining in people with celiac disease or positive celiac antibodies (2 randomized trials, 89 adults; moderate evidence). In adults without celiac disease who report gluten sensitivity, 3 of 4 blinded trials found gluten itself caused no more symptoms than placebo (weak evidence), and evidence for IBS, Hashimoto's thyroiditis, autism and heart health is very weak.
```

```markdown
## FAQ

### How does a gluten-free diet compare with AIP, macrobiotic, DASH or Atkins diets?

A gluten-free diet specifically eliminates the gluten proteins in wheat, barley and rye, whereas diets such as the Autoimmune Protocol (AIP), macrobiotic, DASH and Atkins change a much wider set of foods or macronutrients. No head-to-head human trials comparing a gluten-free diet directly against AIP, macrobiotic, DASH or Atkins are graded on this page. Where another diet has been compared directly, a 2023 meta-analysis of 9 IBS trials found a low-FODMAP diet performed better than a gluten-free diet, and in non-celiac Hashimoto's thyroiditis 3 small randomized trials (110 people) gave conflicting antibody results with very low certainty.

### Does a gluten-free diet help non-celiac gluten sensitivity or IBS?

In 3 of 4 blinded challenge trials (about 160 adults total), gluten itself caused no more gut symptoms than placebo (graded May make little or no difference, weak evidence). In a 2018 crossover trial of 59 adults (Skodje 2018), fructans in wheat raised symptoms and bloating more than gluten or placebo, and a 2025 sham-controlled IBS trial (Seiler 2025, n=28) found similar worsening after gluten (36%), wheat (39%) and a gluten-free sham (29%). For IBS overall, a 2023 meta-analysis of 9 trials found no clear drop in overall symptoms (very low certainty).
```

### B2. `/prescription-drugs/semaglutide/studies` (227 impressions, weighted pos 30.86, unweighted query avg 11.34)

**Why included:** Highest-impression page on the entire site (`227` impressions, `64` queries) with an unweighted query average of `11.34` and high-intent queries sitting at positions 8 to 20 (`semaglutide clinical trials` 6 imp pos 17.33, `ozempic weight loss clinical trials` 4 imp pos 8.00, `step 5 trial semaglutide` 1 imp pos 9.00) alongside page-one questions (`what are the real-world weight loss outcomes vs clinical trial results for semaglutide?` 14 imp pos 4.79; `what head-to-head trials compare oral weight loss medications?` 14 imp pos 5.43).

**Live status (Jan 2, 2027):**
- Title (54 chars): `Semaglutide studies: weight loss trials, scored 1 to 5`
- Meta description (160 chars): `117 reviews and 25 top studies on semaglutide (Ozempic, Wegovy). One 68-week clinical trial of 1,961 adults with obesity: -14.9% weight change vs -2.4% placebo.`
- Live structure: Missing `## Bottom line` and `## FAQ`. Not yet in `proxy/study_pages.json`. Dataset: `366` scored studies (`117` reviews, `249` trials, avg score `3.99/5`) from `703` PubMed records searched October 15, 2026.

**Draft Title & Meta Description:**
- **Draft title (57 chars):** `Semaglutide clinical trials: 366 Ozempic & Wegovy studies`
- **Draft meta description (155 chars):** `366 PubMed semaglutide (Ozempic, Wegovy, oral) trials and 117 reviews scored 1 to 5. STEP 1: -14.9% weight vs -2.4% placebo; SELECT cut major heart events.`

**Draft Content Changes (add `## Bottom line` above `What the studies found:` and `## FAQ` above `## Reviews and meta-analyses`):**
```markdown
## Bottom line

Across 366 scored PubMed trials and reviews on semaglutide (Ozempic, Wegovy and oral tablets), strong evidence supports large weight loss in obesity (STEP 1: -14.9% vs -2.4% placebo over 68 weeks, 1,961 adults) and fewer heart attacks, strokes and cardiovascular deaths (SELECT: 6.5% vs 8.0%, 17,604 adults). Switching to placebo leads to weight regain (STEP 4), and oral semaglutide did not slow early Alzheimer's disease (evoke and evoke+).
```

```markdown
## FAQ

### What did the main semaglutide (Ozempic and Wegovy) weight loss clinical trials show?

In STEP 1 (1,961 adults with obesity or overweight without diabetes), weekly 2.4 mg semaglutide with lifestyle support produced -14.9% average weight change versus -2.4% on placebo over 68 weeks (Wilding 2021, PMID 33567185). In STEP 4 (803 adults), participants switched to placebo after 20 weeks regained 6.9% of body weight over the next 48 weeks while those who stayed on semaglutide lost a further 7.9%. Higher-dose weekly 7.2 mg achieved -18.7% versus -15.6% on 2.4 mg in STEP UP (1,407 adults), and oral semaglutide produced -15.1% (50 mg daily, OASIS 1, n=667) and -13.6% (25 mg daily, OASIS 4, n=307).

### How do real-world semaglutide weight loss outcomes compare with clinical trials?

This page scores controlled human randomized trials, systematic reviews and meta-analyses from PubMed rather than uncontrolled real-world cohort averages. Clinical trials such as STEP 1 paired weekly semaglutide with structured lifestyle support and fixed dose escalation, whereas real-world dosing, adherence and background care vary. See the [Semaglutide article](/prescription-drugs/semaglutide) for graded clinical trial outcomes and label safety data.

### How do oral and injectable semaglutide compare in indexed reviews?

A 2025 meta-analysis of 12 studies (n=6,253, Drygalski 2025) found oral semaglutide noninferior to subcutaneous semaglutide for lowering HbA1c in type 2 diabetes, while subcutaneous semaglutide produced greater reductions in body weight and BMI. A 2026 meta-analysis of 7 studies (n=5,411, Zhang 2026) reported meaningful weight loss with both oral and injectable semaglutide in adults without diabetes alongside higher gastrointestinal adverse events.
```

## Part C: TM-524 Chart Question Pages (Live Gap Verified Jan 2, 2027)

None of the four live pages linked from the TM-524 TikTok quadrant charts currently have the exact chart question as an H2 or FAQ heading. Adding these exact question headings and concise, cited answers before the Jan 8 to 11 TikTok posts go live aligns search intent directly with video viewers searching the exact hook.

### C1. `/sleep-circadian/melatonin-compared-with-other-sleep-aids`

**Exact TM-524 chart question:** `How does melatonin compare to other sleep aids?` (video hook: `154 insomnia trials: how does melatonin compare to other sleep aids?`, scheduled Jan 8 PT)

**Live status (Jan 2, 2027):**
- Title (60 chars): `Melatonin vs other sleep aids: what comparison studies found`
- Meta description (160 chars): `Few trials compare melatonin with other sleep aids. Common sleeping pills rated better for sleep quality (weak evidence) but had more side effects than placebo.`
- Live structure: Missing `## Bottom line`, missing `## FAQ`, and missing an H2/H3 matching the exact TM-524 chart question.

**Draft Title & Meta Description (optional slight tighten, or keep current 60/160):**
- **Draft title (58 chars):** `How does melatonin compare to other sleep aids? 154 trials`
- **Draft meta description (148 chars):** `Across 154 insomnia trials (44,089 adults), common sleeping pills beat melatonin on short-term sleep quality (weak evidence) with more side effects.`

**Draft Content Changes (add `## Bottom line` above `## Direct comparisons` and `## FAQ` above `## References`):**
```markdown
## Bottom line

Across a 154-trial network analysis of 44,089 adults with insomnia disorder, benzodiazepines, eszopiclone, zolpidem and zopiclone beat melatonin on short-term self-rated sleep quality (weak evidence), while causing more side effects than placebo. Against placebo, melatonin shortened time to fall asleep by about 7 minutes (19 trials, 1,683 people; moderate evidence) and made little or no difference to chronic insomnia overall (weak evidence). No head-to-head trial was found comparing melatonin with magnesium, valerian, ashwagandha, L-theanine, chamomile, diphenhydramine or doxylamine.
```

```markdown
## FAQ

### How does melatonin compare to other sleep aids?

In a network analysis of 154 double-blind trials (44,089 adults with insomnia disorder), benzodiazepines, eszopiclone, zolpidem and zopiclone outperformed melatonin on short-term self-rated sleep quality (standardised mean difference 0.27 to 0.71, graded May help, weak evidence), and those same four drugs had more side effects than placebo (odds ratio 1.27 to 2.78). A 69-study network analysis (17,319 patients) also found orexin receptor blockers beat melatonin receptor drugs as a class on sleep onset, wake after sleep onset and sleep efficiency (weak evidence). Against placebo alone, orexin blockers added about 32 minutes of measured sleep (strong evidence), whereas melatonin shortened sleep onset by about 7 minutes across 19 trials (1,683 people; moderate evidence) and showed no overall material benefit in chronic insomnia.

### Are there head-to-head trials comparing melatonin with magnesium, valerian or L-theanine?

Our PubMed searches found no head-to-head clinical trial comparing melatonin directly against magnesium, valerian, chamomile, ashwagandha, L-theanine, diphenhydramine or doxylamine. Against placebo in separate studies, evidence is weak or very weak for those supplements (magnesium: 3 small trials in 151 older adults, very weak evidence; valerian: trials disagree, weak evidence; ashwagandha: 5 trials in 400 people, weak evidence; L-theanine: few standalone trials, weak evidence). In a crossover trial of 16 healthy older adults, prolonged-release melatonin (2 mg) did not impair driving or psychomotor tests, zolpidem (10 mg) did, and combining both was worse than zolpidem alone.
```

### C2. `/supplements/zinc`

**Exact TM-524 chart question:** `Does zinc actually prevent or shorten colds?` (video hook: `34 Cochrane trials: does zinc actually prevent or shorten colds?`, scheduled Jan 9 PT)

**Live status (Jan 2, 2027):**
- Title (61 chars): `Zinc supplements: evidence on colds, diarrhoea and deficiency`
- Meta description (155 chars): `Zinc probably shortens acute diarrhoea in children a little (moderate evidence). Shorter colds rest on weak evidence. Vomiting and nausea were more common.`
- Live structure: Missing `## Bottom line`, missing `## FAQ`, and missing an H2/H3 matching the exact TM-524 chart question. Dataset: `720` scored studies (`212` reviews, `508` trials, avg score `3.70/5`).

**Draft Title & Meta Description:**
- **Draft title (58 chars):** `Zinc supplements: do they prevent or shorten colds? Trials`
- **Draft meta description (151 chars):** `In a 34-trial Cochrane review, zinc may not prevent colds and shorter colds (~2.4 days) rest on weak evidence. Stronger data backs childhood diarrhoea.`

**Draft Content Changes (add `## Bottom line` above `## What it helps` and `## FAQ` above `## References`):**
```markdown
## Bottom line

Across 720 scored PubMed studies, zinc's best-supported uses are shortening acute diarrhoea in children in zinc-deficient settings (38 trials, about 13 hours shorter; moderate evidence) and slowing late age-related macular degeneration (AREDS, 3 studies, 3,790 adults; moderate evidence). For common colds, a 2024 Cochrane review of 34 trials found zinc may make little or no difference to catching a cold and only weak evidence for shortening colds by about 2.4 days.
```

```markdown
## FAQ

### Does zinc actually prevent or shorten colds?

According to a 2024 Cochrane review of 34 randomized trials (Nault 2024, n=8,526), zinc may make little or no difference to preventing colds (risk ratio 0.93 across 9 trials, 1,449 people, low certainty; graded May make little or no difference, weak evidence). When started after a cold begins, zinc may shorten colds by about 2.4 days (8 trials, 972 people, low certainty; graded May help, weak evidence), but trial results varied widely (I2 = 97%), symptom severity did not clearly improve, and cold lozenge trials raised mild side effects such as nausea and bad taste (risk ratio 1.34 across 16 trials, 2,084 people).

### What are the main side effects and upper intake limits for zinc?

In cold trials, nausea, bad taste and other mild side effects were more common than on placebo (moderate evidence), and zinc raised vomiting in children (strong evidence). The US tolerable upper intake level for adults is 40 mg per day (EFSA sets 25 mg per day) because excess zinc impairs copper absorption; a 2026 review documented 37 case reports of copper deficiency with anaemia or nerve damage after prolonged intakes of roughly 50 mg to over 1,500 mg daily. Case series also link intranasal zinc gel to lasting loss of smell (17 patients in one clinic series).
```

### C3. `/supplements/prebiotics` (12 impressions in GSC, avg pos 89.50; paired with A8 `/supplements/prebiotics/studies`)

**Exact TM-524 chart question:** `Do prebiotics actually fix gut symptoms?` (video hook: `64 trials, 2,099 adults: do prebiotics actually fix gut symptoms?`, scheduled Jan 10 PT)

**Live status (Jan 2, 2027):**
- Title (39 chars, room for verdict & query!): `Prebiotics (inulin, FOS, GOS): evidence`
- Meta description (153 chars): `Prebiotics probably raise stool Bifidobacterium (moderate evidence), while constipation and weight rest on weak data and IBS trials found little benefit.`
- Live structure: Missing `## Bottom line`, missing `## FAQ`, and missing an H2/H3 matching the exact TM-524 chart question. Dataset: `1,065` scored studies (`313` reviews, `752` trials, avg score `3.54/5`).

**Draft Title & Meta Description:**
- **Draft title (56 chars):** `Prebiotics (inulin, FOS, GOS): do they fix gut symptoms?`
- **Draft meta description (155 chars):** `In 64 trials (2,099 adults), prebiotics raised stool Bifidobacterium (moderate evidence), but 11 IBS trials found no benefit and constipation data is weak.`

**Draft Content Changes (add `## Bottom line` above `## What it helps` and `## FAQ` above `## References`):**
```markdown
## Bottom line

Prebiotics such as inulin, FOS and GOS probably raise stool Bifidobacterium counts in healthy adults (64 trials, 2,099 people; moderate evidence), without changing overall bacterial diversity. Actual gut symptom benefits are much weaker: 17 FOS trials suggest more frequent bowel movements in constipation (weak evidence), while 11 IBS trials (729 adults) found little or no overall benefit and inulin-type fructans worsened flatulence.
```

```markdown
## FAQ

### Do prebiotics actually fix gut symptoms?

Raising stool Bifidobacterium does not reliably relieve gut symptoms. In a 2019 meta-analysis of 11 randomized trials in 729 adults with IBS or functional bowel disorders, prebiotics made little or no difference to symptom response (54% vs 63% on placebo), abdominal pain, bloating, flatulence or quality of life (graded May make little or no difference, weak evidence), and inulin-type fructans worsened flatulence. For functional constipation, a 2024 meta-analysis of 17 FOS trials (713 people) found higher bowel movement frequency and softer stools (graded May help, weak evidence), with short-chain fructans adding about 0.36 bowel movements per day while long-chain fructans had no effect.

### Which prebiotic types and doses caused bloating or flatulence in trials?

Flatulence and bloating are the main side effects (graded Probably happens, moderate evidence), especially at higher doses and with rapidly fermented fructans. In FOS constipation trials, bloating was much more frequent than on placebo (odds ratio 10.36). In single-dose testing in 26 healthy adults, 10 g of native inulin and 5 g of oligofructose were well tolerated, whereas 10 g of oligofructose clearly increased gut symptoms. In IBS trials, doses of 6 g per day or less improved flatulence while inulin-type fructans worsened it. No trial cited on this page tested prebiotics beyond 1 year, or in pregnancy or breastfeeding.
```

### C4. `/prescription-drugs/metformin` (7 impressions in GSC, avg pos 78.00)

**Exact TM-524 chart question:** `Does metformin actually slow aging in healthy adults?` (video hook: `1,369 studies: does metformin actually slow aging in healthy adults?`, scheduled Jan 11 PT)

**Live status (Jan 2, 2027):**
- Title (62 chars, slightly over 60): `Metformin: diabetes prevention, weight and anti-aging evidence`
- Meta description (155 chars): `Metformin delays type 2 diabetes in adults at high risk (strong evidence). Whether it slows aging in people without diabetes is unknown: no finished trial.`
- Live structure: Missing `## Bottom line`, missing `## FAQ`, and missing an H2/H3 matching the exact TM-524 chart question. Dataset: `1,369` scored studies (`670` reviews, `699` trials, avg score `3.58/5`).

**Draft Title & Meta Description:**
- **Draft title (60 chars):** `Metformin: diabetes prevention and anti-aging trial evidence`
- **Draft meta description (158 chars):** `Metformin cuts new type 2 diabetes by 31% in high-risk adults (strong evidence). Whether it slows aging in healthy adults is unknown: no finished human trial.`

**Draft Content Changes (add `## Bottom line` above `## What it helps` and `## FAQ` above `## References`):**
```markdown
## Bottom line

Metformin delays type 2 diabetes in high-risk adults (strong evidence): in the Diabetes Prevention Program (3,234 adults), it cut new diabetes by 31% over 2.8 years compared with placebo (lifestyle intervention cut it by 58%), with lower incidence persisting over 21 years (hazard ratio 0.83). Whether metformin slows aging or extends lifespan in healthy adults without diabetes is Unknown (very weak evidence), because no human aging trial has finished.
```

```markdown
## FAQ

### Does metformin actually slow aging in healthy adults?

Unknown (very weak evidence). No completed randomized human trial has tested whether metformin slows aging or extends lifespan in people without diabetes; the proposed TAME trial (2016) has no completed results reported in the indexed sources here. Claims rest on mouse lifespan studies and observational diabetes records (such as a 2014 UK cohort and a 2024 review of 166 mostly diabetes cancer studies), which a 2025 review notes suffer from baseline differences, publication bias and failed replication attempts. By contrast, strong trial evidence supports delaying type 2 diabetes in high-risk adults (Diabetes Prevention Program, n=3,234).

### How does metformin affect exercise gains, vitamin B12 and safety?

In the MASTERS randomized trial of 94 healthy adults over 65 doing 14 weeks of resistance training, 1,700 mg per day of metformin blunted lean mass and thigh muscle gains compared with placebo (graded May make it worse, weak evidence). In diabetes trials, diarrhea occurred in 53% versus 12% on placebo, and in 13-year Diabetes Prevention Program follow-up low or borderline vitamin B12 occurred in 20.3% versus 15.6% on placebo (moderate evidence). The US prescribing label contraindicates metformin in severe kidney impairment (eGFR below 30) and warns of lactic acidosis risk with kidney impairment, age 65 or over and heavy alcohol use.
```

## Execution Order Recommended for Tuesday Jan 5 (TM-195)

1. **Tier 1 quick wins (unoptimized titles/descriptions + highest near-page-one leverage):**
   - `/lifestyle-protocols/gluten-free-diet` (92 imp, pos 7.74, top query pos 8.12; currently 16-char title and 204-char desc)
   - `/supplements/prebiotics/studies` (pos 10.00; currently 19-char generic title and 97-char generic desc)
   - `/supplements/curcumin` (11 imp, pos 12.55; add Bottom line + FAQ covering inflammation and absorption/half-life)
   - `/prescription-drugs/semaglutide` (10 imp, pos 19.10; expand FAQ for renal impairment and Ozempic/Wegovy/Rybelsus)
   - `/prescription-drugs/semaglutide/studies` (227 imp, unweighted avg pos 11.34; add Bottom line + FAQ covering STEP/SELECT/OASIS and oral vs injectable)
2. **Tier 2 TM-524 video-to-search alignment (before Jan 8 to 11 TikTok posts publish):**
   - `/sleep-circadian/melatonin-compared-with-other-sleep-aids` (Jan 8 post)
   - `/supplements/zinc` (Jan 9 post)
   - `/supplements/prebiotics` (Jan 10 post)
   - `/prescription-drugs/metformin` (Jan 11 post)
3. **Tier 3 remaining strict pos 8 to 20 pages + proxy lockstep:**
   - `/nootropics/rhodiola-rosea/studies` (5 imp, pos 8.00)
   - `/lifestyle-protocols/mediterranean-diet` (1 imp, pos 8.00)
   - `/lifestyle-protocols/mediterranean-diet/studies` (1 imp, pos 8.00; update `proxy/study_pages.json` + rebuild `study_pages.caddy` in lockstep)
   - `/lifestyle-protocols/high-intensity-interval-training/studies` (1 imp, pos 11.00; update `proxy/study_pages.json` + rebuild `study_pages.caddy` in lockstep)
   - `/` Homepage (4 imp, pos 19.50; update `proxy/Caddyfile` title + fix stale Study Browser count `8,865` / `16` to `26,684` / `46` in Wiki.js)
4. **Hold untouched until Jan 26, 2027:**
   - `/supplements/vitamin-d/studies` (13 imp, pos 8.31; title/meta held from Dec 29; optional FAQ item only)
   - `/supplements/probiotics/studies` (42 imp, pos 21.57; title/meta held from Dec 29)
