# Changelog

## claude/project-thread-r417pd

Proposes the `tests` biomarker review: a shared ARIB concept for every clinical biomarker entry.
Report 13 added 32 clinical biomarkers that no concept named, so each one raised a
`biomarker-unmapped` warning, as did the 18 older test entries. The OWL shows every row applied;
nothing is final until `review/tests.tsv` is decided and `apply_review.py` rewrites the files.

- `notebook/biomarker-concepts/review/tests.tsv`: 139 rows. There are 43 concepts covering all 50
  test entries. Four of those concepts are judgements that split a bundle ("Blood urea nitrogen and
  creatinine", "Blood ketones and pH"). There are 18 LOINC `closeMatch` rows and 25 `no_term` rows.
  The notes give a corrected LOINC code for two wrong matches (pH, urine osmolality) and a suggested
  code for 14 `no_term` rows that LOINC does cover (panels such as the CBC, and tests such as
  triglycerides). Those need a reject and the code added after merge.
- LOINC matching was tested on the real release for the first time, using LOINC 2.83. Many codes
  share a related name, so picking the lowest code number chose "pH" as a SARS-CoV-2 test. The
  matcher now picks the code with the best `COMMON_TEST_RANK`. It also matches a label that opens with
  a specimen ("Serum albumin") to a LOINC component measured in that specimen. That took the matched
  concepts from 7 to 18.
- `ari_loinc.owl` is rebuilt with the 18 linked codes. With the preview applied, the validator goes
  from 739 to 689 warnings.

## claude/project-thread-a0w16i

Applies the curator's decisions on report 13's second pass (2026-12-02) to the ontology. The 183
rows listed symptoms that are not one symptom; while they stayed, a query for the diseases with
fatigue or seizures missed every disease that listed them only inside a compound, and test results
and whole diseases sat in symptom lists.

- `decision` in `13_Non_Symptom_Review.tsv` now holds the curator's call on all 183 rows, copied from
  the reviewed workbook: 159 `accept`, 21 `re-search for symptom`, 2 `category system`, 1 `symptom too
  broad`.
- `apply_non_symptom_review.py` now reads a second-pass proposal from `proposed`. The 159 accepted
  entries are unlisted and made obsolete; in their place the diseases list 256 symptoms (74 on new
  ARIS classes `ARIS:0000767`-`ARIS:0000839`, each with a parent, its HPO match where HPO has one
  (checked against hp.obo 2026-09-01) and a SYMP match, its parent's where SYMP has none closer),
  32 clinical biomarkers and 24 associated diseases. Qualifiers in the
  notes ("exertional", "in women") become the new symptoms' `symptomDescription`. A part a disease
  already lists is not added twice. Every change is logged in `ARI_ChangeLog`.
- The 22 `re-search for symptom` / `symptom too broad` entries stay listed: the curator's rule is to
  keep them unless SYMP or HPO has a more specific symptom, and each already links to a SYMP or HPO
  term. The two `category system` entries ("Skin disorders", "Problems with metabolism") name a body
  system, so they are unlisted like the body-system headings.
- The compound ARIS classes are left for #164; only obsolete entries link them now. Report 4's
  Symptom Mapping sheet is rebuilt with the new classes (979 rows).

## claude/report-13-symptom-review-c87523

Adds a second pass to report 13 (`13_Non_Symptom_Review.tsv`): every symptom a disease lists, not
only the entries already judged "not a symptom", was reviewed for whether it is one symptom. Entries
such as "Fluctuating neurological symptoms (confusion, transient focal deficits, seizure, coma)" hold
four, and "Microangiopathic hemolytic anemia with schistocytes on blood smear" is a blood test result,
so neither can be linked, grouped or searched as a symptom.

- All 817 distinct strings (2,227 listings over 218 diseases) were read. 178 of them, listed 183 times
  over 83 diseases, get a row: 116 compounds to split, 35 findings, 26 related conditions, 3 too
  general to place and 3 others. `decision` is blank on every new row.
- A split names its parts with the matching `ARIS:` class, or `(new)` when there is none (85 parts).
  A test or examination result inside a compound is named with its field (`hasBiomarker:`,
  `no field:`), and a disease with `ARI_AssociatedDisease:` and its ARI ID where ARI has it.
- The line drawn: a symptom is what the patient feels or can see; what the examiner elicits or hears
  (reflexes, crackles, murmurs) or reads off a test, scan or biopsy is a finding.
- `notebook/symptom-mapping/review_listed_symptoms.py` holds the judgments and adds the rows;
  `build_non_symptom_review.py` already keeps reviewed rows on a rebuild, so they survive it. Nothing
  is applied to the ontology yet: `apply_non_symptom_review.py` covers only the first pass.

## non-symptom-review

Lists every entry ARI judged "not a symptom" in a new report, `data/4-reports/13_Non_Symptom_Review.tsv`,
so a curator can decide what becomes of each one (#162). Organizing the symptoms ontology turned them
up. 46 Symptom individuals in `ari_disease.owl` carry `ARI_NoConcept "not a symptom"`; all are obsolete
and no disease lists them, so the editor shows none, yet several hold content the disease record has
nowhere else, such as a creatine kinase level or a trigger. Report 4's Symptoms sheet holds 32 more
rows the ontology never imported, mostly headings ("Early stages:", "Women:") that qualify the entries
under them. The table has 78 rows over 45 diseases.

- `notebook/symptom-mapping/build_non_symptom_review.py` builds the table from the OWL and report 4:
  one row per disease and entry, with the entry's neighbours in the Symptoms sheet (for a heading,
  every entry it heads). A rebuild keeps the review columns, and stops rather than drop a row that has
  them.
- `kind` and `proposed` are a first pass: what each entry is, and where its content could go in the
  disease record. `decision` is left for the reviewer. Two entries read as symptoms after all, one
  looks copied in error from another disease, and eight findings have no field to hold them.
- Rebuilt on report 4 as it now stands (`report-4-site-symptoms`), which lists each disease's entries
  as the registry site does. That changes the neighbours of 15 rows and adds the EBA note "Eba symptoms
  may mimic bullous pemphigoid and bullous systemic lupus erythematosus" (first pass: drop, as the
  disease description already says so).
- Subtype headings are left out (`SUBTYPE_HEADINGS`): the three EBA forms, Pemphigus vulgaris and
  foliaceus, Lofgren's syndrome and the *Borrelia mayonii* heading under Chronic Lyme disease. A subtype
  is not a symptom, nor an entry to rehome; it stays in report 4, heading its subtype's entries.
- **Proposals accepted.** The curator accepted every first-pass proposal: `decision` is `accept` on all
  78 rows. Temporal arteritis' "Sudden" and "Temporary" are `check the source`. The site, checked on
  2026-11-04, lists them as standalone entries too, so their notes say a curator must confirm what
  they qualify.
- **Proposals applied** by `notebook/symptom-mapping/apply_non_symptom_review.py`, which handles every
  accepted row or stops, and changes nothing on a rerun. 94 changes over 18 diseases, each logged in
  the disease's `ARI_ChangeLog`:
  - **2 symptoms restored**, the only rows that list a symptom on a disease again. Chronic Fatigue
    Syndrome: "Symptoms worsen after physical or mental activity" now links a new class,
    **Post-exertional malaise** (ARIS:0000766). It sits under Malaise, matches HPO *Postexertional
    symptom exacerbation* exactly and SYMP *malaise* broadly. Cutaneous lupus erythematosus:
    "Symptoms worsen in sunlight" is an altLabel of ARIS:0000478.
  - **81 entries qualified by their heading.** The stage or population becomes the
    `symptomDescription` ("Early stages", "In children", "In women", "Before breakout"; 72 entries).
    IgA vasculitis' "Common:" and "Rare:" become the `likelihood` of the 9 entries under them.
  - **5 descriptions from fragments and notes:** "Heals with minimal scarring", "Temporary" on
    Epilepsy's Confusion, "Near sites of irritation" on Rheumatoid arthritis' firm bumps, and "Does
    not cause mouth blisters" on Pemphigus foliaceus' two entries.
  - **Added:** an Exercise trigger for Autoimmune urticaria (heat and stress were held already). A
    treatment for Eosinophilic esophagitis (GERD medication, which symptoms do not respond to). Two for
    Autoimmune nodopathies (rituximab, high response rate; IVIg, 80–90% refractory). Internal
    malignancy as an associated disease of TIF1-gamma dermatomyositis. "Symptoms recur frequently
    and unexpectedly" in Autoimmune urticaria's description.
  - **Already held:** 24 rows. The checks confirm each one is in the record: 12 in the disease
    description (ari_disease.owl has no `IAO_0000115`, so the "disease definition" proposals refer to
    `rdfs:comment`), 5 as biomarkers, 1 as an antibody, 2 as triggers, 2 as associated diseases, and
    2 cross-references whose diseases already name ARI:0001050 as their parent. EBA's `ageRange`
    stays 25-75 years; "usually under 70" is in its description, as a comparison with bullous
    pemphigoid.
  - **Nothing to do:** the drops (each entry is obsolete and listed by no disease, or only report 4
    has it), the "no field" findings (7 of the 8 are biomarkers already), and the two open source checks.
- `build_non_symptom_review.py` keeps a reviewed row whose entry is no longer "not a symptom", so the
  two restored rows stay in report 13. Reports 4 and 12 are rebuilt on main after ARI#169, which
  changed both too.
- `build_non_symptom_review.py` now takes `SUBTYPE_HEADINGS` from `park_subtype_symptoms.py`
  (ARI#169), so the subtype headings are listed once.

## subtype-symptoms

A disease now lists only its own symptoms. The registry site lists some subtypes' symptoms under a
heading naming the subtype, and `ari_disease.owl` had listed all of them on the disease, so
Acquired epidermolysis bullosa claimed the symptoms of three subtypes as its own. The curator ruled
that a disease lists only the symptoms of the disease, and that subtype symptoms be kept for the
subtype in case it is added as a disease.
- **New property.** `symptomOfSubtype` (in `ari_core.owl`): on a Symptom individual, the subtype it
  is a symptom of, by name.
- **18 symptoms moved** by `notebook/symptom-mapping/park_subtype_symptoms.py`, from the 7 subtype
  headings in report 4: Acquired epidermolysis bullosa 7 (Non-inflammatory EBA 3, Inflammatory EBA 2,
  Mucous membrane EBA 2), Pemphigus 6 (vulgaris 4, foliaceus 2), Chronic Lyme disease 3 (named
  "Borrelia mayonii infection", from the heading "Symptoms caused by the bacterium borrelia
  mayonii:") and Sarcoidosis 2 (Lofgren's syndrome). Their diseases no longer list them with `hasSymptom`.
  Each keeps its individual, likelihood and `sharedConcept`.
- The two "not a symptom" entries under subtype headings ("Healing with minimal scarring", "Does
  not cause mouth blisters") are unchanged: report 13 (ARI#163) reviews them.
- Report 4 still lists the subtype symptoms under their headings, as the site does. Its rebuild
  changes only the Symptom Mapping sheet's "Diseases (ontology)" counts (18 rows).
- Report 12 rebuilt: the four diseases' item counts fall. It also catches up one count left over
  from earlier work: Autoimmune aortitis now has 14 items, not 13.

## report-4-site-symptoms

Report 4's Symptoms sheet now lists, for each disease, exactly what its profile on the registry site
(<https://diseases.autoimmuneregistry.org/Autoimmune-diseases>) shows, in the site's order. The sheet
had been copied from the master list, which holds rows the site never showed and orders some
diseases differently. Order matters because a heading heads the entries after it: for Acquired
epidermolysis bullosa, the sheet put "Blisters" under "Non-inflammatory EBA:", while the site lists
it above every subtype heading. Report 13 (ARI#163) reads headings and their entries from this sheet.
- **Snapshot.** `notebook/symptom-mapping/fetch_site_symptoms.py` writes
  `data/1-master/Site Symptoms - 2026-11-04.tsv`: 2,038 entries over 159 profiles, numbered as the
  site numbers them, with headings marked.
- **Alignment.** `align_symptoms_to_site.py` rewrites the sheet from the snapshot. It dropped 46 rows:
  7 search terms marked `find` ("Double vision", "Butterfly-shaped rash") and 39 the master list
  appended, including every symptom of Takayasu's arteritis (the site lists it as a synonym of
  Temporal arteritis) and of anti-NMDA receptor encephalitis (its profile lists none). It added the two
  site entries the sheet lacked: "Yellow eyes" for immune thrombocytopenia, and the note "Eba symptoms
  may mimic bullous pemphigoid and bullous systemic lupus erythematosus", marked `not a symptom` in
  Symptom Mapping like the other notes. It reordered 80 diseases, renumbered `seq` and recounted the
  Index sheet. That recount also corrects three counts that were wrong before (ARI:0001127,
  ARI:0001147 and ARI:0001193).
- `build_symptom_report.py` was rerun to refill the mapping columns and the Symptom Mapping counts.

No ontology change: `ari_disease.owl` still lists the dropped symptoms for anti-NMDA receptor
encephalitis (14) and Takayasu's arteritis (15).

## biomarker-concepts

Builds the tooling for biomarker concepts (Project 2 of the ontology modules work, designed under
`biomarker-concepts-design`), without adding a concept. Curators need each autoantibody, antigen and
clinical biomarker tied to one shared concept and a published term, and the 702 per-disease entries
that have none need proposing in reviewable batches rather than hand-typed. This branch adds:
- **Relations.** `targetsAntigen`, `expressedIn` and `associatedSymptom` are declared once in
  `ari_core.owl`, and `ARI_NoConcept` accepts `not a biomarker`.
- **Source readers** (`notebook/biomarker-concepts/sources.py`) for HPO, Protein Ontology, ChEBI, HGNC,
  LOINC and the IEDB B-cell export. The LOINC reader and the IEDB column names are tested only on
  inline samples; those two files are not downloaded yet.
- **Slices.** `build_biomarker_slices.py` writes `ari_pr.owl`, `ari_chebi.owl`, `ari_hgnc.owl` and
  `ari_loinc.owl` from the matches in `ari_biomarkers.owl`, so every external match has a label locally.
  All four are empty until a concept links a term.
- **Validator.** `validate_mappings.py` checks that each ARIB class has one kind and a deciding match,
  that relation targets are of the right kind, that external terms are in their slice, and that each
  entry links a concept of its kind by label lookup. It now reports 702 `biomarker-unmapped` warnings
  (357 antibodies, 327 antigens, 18 tests): entries no concept holds yet. They are expected until the
  review PRs land.
- **Proposal and review.** `names.py` parses biomarker labels (antibody targets, isotypes, bundles,
  families); `propose.py --kind {antibodies,antigens,tests}` writes a review table and the OWL with
  every row applied, so the PR shows the result; `apply_review.py` later restores the two module files
  from `main` and writes only the rows reviewers accepted or corrected.
- **Review table for spreadsheets.** `depends` separates row ids with `;` (a spreadsheet read
  `132,134` as a number), and the table survives a spreadsheet's tab-delimited UTF-8 save. A
  corrected `link` is refused, as its entry's label would still name the old concept: reject it and
  fix the entry in Protégé after the merge.
- **Docs.** `notebook/biomarker-concepts/README.md` covers the sources, the review flow and table, and
  adding relations in Protégé; the root README and `CLAUDE.md` name the four new slices.

No concepts are added: the only change to `ari_biomarkers.owl` is its `owl:imports` of the four slices
(with their `catalog-v001.xml` entries), so it stays empty of classes. The review PRs follow (`antibodies`, `antigens`,
`tests`), the first after the app's linking change merges, so no curator save drops a new link.

## biomarker-concepts-design

Adds the design for Project 2 of the ontology modules work, biomarker concepts
(`docs/superpowers/specs/2026-10-26-biomarker-concepts-design.md`). Curators want each
autoantibody, antigen and clinical biomarker tied to a published ontology, its relatives across
diseases visible in the editor, and links to body parts and symptoms. The design covers:
- shared ARIB concepts in `ari_biomarkers.owl`, with nested isotypes and families;
- HPO / Protein Ontology + HGNC / ChEBI / LOINC links through generated slices;
- three relations authored in Protégé: `targetsAntigen`, `expressedIn` and `associatedSymptom`;
- `sharedConcept` on every per-disease entry;
- proposals reviewed in three PRs, each with a line-by-line accept/reject table;
- rows in the editor that expand in place to show a marker's relatives.

No ontology content changes yet.

## ontology-modules-split

Splits `ontologies/ari_t1d.owl` into modules, one per domain, so a curator can import a published
ontology (UBERON, SYMP/HPO, later CL, PR, LOINC) where it belongs without wading through 65,000
lines of disease records. Project 1 of the ontology modules design
(`docs/superpowers/specs/2026-10-18-ontology-modules-design.md`). Every entity IRI is unchanged, so
`mappings/*.tsv`, reports and links keep resolving. Paired with the editor app's branch,
KrishnaTO/ARI-metadata-manager `ontology-modules-split`; the two merge together at a confirmed
cutover, since the app reads the new files and the old app cannot read these.

- **Seven files.** `ari_core.owl` (the key classes under three new umbrella classes `Disease`,
  `Anatomical entity`, `Biomarker`, and all 103 property declarations), `ari_disease.owl` (the
  renamed `ari_t1d.owl`: diseases and per-disease entries; imports the other modules),
  `ari_symptoms.owl` (moved from `notebook/symptom-mapping/`: 765 `ARIS_…` classes, roots under
  `Symptom`), `ari_anatomy.owl` (25 tissue and system classes and the 23 `Tissue_*` individuals),
  `ari_biomarkers.owl` (empty for now), and the generated slices `ari_symp.owl` (309 SYMP terms,
  split out of `ari_symptoms.owl`) and `ari_uberon.owl`. `catalog-v001.xml` resolves every import
  for ROBOT and Protégé. Open `ari_disease.owl`.
- **The OWL is the record.** `symptom_mapping.tsv` and `uberon_mapping.tsv` are deleted; what they
  held now lives in the OWL. UBERON notes became `rdfs:comment` on the tissue class, and `no term`
  / `not linked` rows became `ARI_NoConcept` on it. `symptomConcept` is renamed `sharedConcept`
  on 2,248 Symptom individuals, and the 46 obsolete `not a symptom` ones got
  `ARI_NoConcept "not a symptom"`. A symptom links its class by label lookup: its `rdfs:label`
  equals a class's `rdfs:label` or `skos:altLabel`. The lookup reproduces all 2,248 links exactly.
  To map a new symptom, add the string as a label or `altLabel` in `ari_symptoms.owl`, or set
  `ARI_NoConcept` on the individual.
- **One set of properties.** `ari_core.owl` declares all of them, plus `ARI_NoConcept`,
  `ARI_EnrichmentSource` (the app wrote it without a declaration), `oboInOwl:id` and `dc:source`.
  `sharedConcept`, `ARI_NoConcept` and `ARI_EnrichmentSource` keep the `ari-disease#` namespace of
  every other property.
- **Validator** (`.github/scripts/validate_mappings.py`) reads all the modules. A symptom link is
  checked by label lookup in `ari_symptoms.owl`. New checks: `property-outside-core`,
  `subject-in-two-modules`, `shared-concept-target-missing`, `concept-label-ambiguous`,
  `concept-id-repeated`, `symptom-decided-and-linked` and `tissue-unlinked`. With `--since`, a
  change to `ari_symptoms.owl` re-checks every symptom link, since one new label can change what
  many individuals link.
- **A duplicate concept label or id is reported on every class that carries it**, and a change to
  `ari_symptoms.owl` keeps those findings under `--since`. Reported only on the later class, a PR
  that added the duplicate to an earlier class passed the gate, and the app cannot load an
  ontology with an ambiguous label. New check `no-concept-value`: `ARI_NoConcept` in any ARI-owned
  module must be exactly `not a symptom`, `no term` or `not linked`, since everything that reads
  it compares the string.
- **Builders are slice extractors.** `build_uberon_import.py` writes only `ari_uberon.owl`, from the
  UBERON links in `ari_anatomy.owl`. `build_symp_import.py` (renamed from
  `build_symptom_mapping.py`) writes only `ari_symp.owl`, from the SYMP links in `ari_symptoms.owl`,
  and checks the SYMP and HPO terms are active. Both are followed by `tools/format-owl.sh`.
  `build_symptom_report.py` rebuilds report 4's Symptoms and Symptom Mapping sheets from the OWL
  (plus `hp.obo` for HPO labels and `symp.owl` for parent order), with the same cells as before.
- `notebook/ontology-modules/split_ontology.py` made the split and is kept for the record;
  `notebook/ontology-modules/README.md` covers opening in Protégé, loading in owlready2
  (`onto_path.append("ontologies")`) and which tool writes which file. Every script path now names
  `ari_disease.owl`, except the two historical import scripts (#158); `compare.py` also reads
  `ari_anatomy.owl`.
- `.gitattributes` keeps `tools/robot.version` LF: a CRLF copy broke `format-owl.sh` on Windows.
- Still to rebuild: `notebook/disease-hierarchy/disease_hierarchy.csv` and the proposed-hierarchy OWL
  still mention `ari_t1d.owl` in their generated text until the hierarchy is next rebuilt.

## fix/research-gaps-absolute-iris

Report 12 reads the published record again. Since the canonical layout (#154) every
`rdf:about` / `rdf:resource` in `ari_t1d.owl` is absolute, but `build_research_gaps.py` keyed
nodes by `about.lstrip("#")` and matched types like `#AutoimmuneDisease`, so it found 0 diseases.

- `build_research_gaps.py` resolves every IRI against the file's `xml:base` (as
  `build_uberon_import.py` does) and compares full IRIs. It finds 228 diseases again.
- `12_Research_Gaps.xlsx` regenerated. Against the 2026-10-16 report, every difference is
  curation since then: one new disease (ARI:0001168 Primary immune deficiency), Evans syndrome's
  synonyms now published (#156), and Secondary Raynaud's phenomenon has one cited-type item fewer.
- `import_columns.py` and `import_gaps.py` are marked historical and refuse to run, as
  `import_prevalence.py` already does. They edit `ari_t1d.owl` line by line around relative `#`
  IRIs, so fixing their lookups alone would still leave a writer that breaks the canonical layout.
  Their imports landed in #141.

## claude/ontology-file-structure-23209b

Design for splitting the ontology into modules (core, disease, symptoms, anatomy, biomarkers), in
`docs/superpowers/specs/2026-10-18-ontology-modules-design.md`. Nothing is built by this branch.
It records the user's decisions (shared concept classes, one `sharedConcept` link, the OWL files as
the record) and the delivery order: Project 0 puts every `ontologies/*.owl` in one canonical layout
so the app, Protégé and scripts can all write any file without reformatting churn; Projects 1-3 are
the split, biomarker concepts, and cell/tissue concepts.

## ontology-formatter

Puts every `ontologies/*.owl` in one canonical layout, so the app (owlready2), Protégé and
scripts can all write the ontology without each save re-laying-out the file. Before this, a
one-synonym publish could move about 1,100 lines (ARI#105), the app's line splice only worked on
its own layout, and a Protégé save would have re-laid-out all 65,000 lines. Now the same content
always has the same bytes, and a diff shows only what changed. Project 0 of the ontology modules
design (`docs/superpowers/specs/2026-10-18-ontology-modules-design.md`).

- `tools/format-owl.sh` runs ROBOT `convert` at the release pinned in `tools/robot.version`
  (1.9.11, jar sha256 checked). `--check` exits 1 when a file would change. It downloads the jar
  to `.cache/robot/` on first use and needs Java 11+.
- `ontologies/catalog-v001.xml` resolves the `ari_uberon` import locally, for ROBOT and Protégé.
- `.githooks/pre-commit` formats staged `ontologies/*.owl` (install with
  `git config core.hooksPath .githooks`). It refuses when a staged file also has unstaged
  changes, since it rewrites the whole file.
- New `OWL format` workflow: a pull request touching `ontologies/` or `tools/` fails when any
  file is not in the canonical layout.
- `.gitattributes` keeps `*.owl`, `*.sh` and the hooks LF on every platform. The formatter writes
  LF, and bash cannot run a CRLF script.
- `validate_mappings.py` reads the ontology as XML (expat) instead of matching lines, so any
  layout reads the same. With `--since`, an ontology finding is new only when the statement on
  its line (subject, property, value) is new, so the reformat commit reports nothing. Its
  findings are unchanged: 228 diseases, the same annotations and line numbers on today's file,
  the same values on the formatted file.
- `build_symptom_mapping.py` and `build_uberon_import.py` edit `ari_t1d.owl` as XML and leave the
  layout to the formatter. Run on either layout and then formatted, both reproduce today's file
  byte for byte.
- One commit re-lays-out `ari_t1d.owl` and `ari_uberon.owl` and changes nothing else: ROBOT
  `diff` reports the ontologies identical.

## claude/symptom-concept-links

Links each per-disease Symptom individual to its shared symptom. "Fatigue" in 76 diseases can now
be queried as one thing, and the 76 individuals stay separate. PR #148 kept same-label individuals
apart on purpose, because each one holds its own disease's likelihood, description and source. The
editor also destroys an individual when it is removed from a disease, so merging them would remove
or edit the symptom for every disease at once.

- New annotation property `symptomConcept` in `ontologies/ari_t1d.owl`. Its value is the IRI of
  the `ARIS_…` class in `notebook/symptom-mapping/ari_symptoms.owl`. It is an annotation property
  rather than an object property because the target is a class in another file.
- `symptom_mapping.tsv` owns the link, keyed by the symptom string, and
  `build_symptom_mapping.py` writes it. A merged string links the class it merges into. A `not a
  symptom` string links nothing. The script edits only these lines and gives the same result on a
  second run.
- 2,248 of the 2,294 Symptom individuals are linked: all 2,242 live ones and 6
  obsolete ones whose labels map. The other 46 are obsolete `not a symptom` entries.
- `ari_symptoms.owl` no longer carries the reverse links (`ariSymptomIndividual`), so the link is
  stored in one direction only.
- `validate_mappings.py` checks each link against the TSV, and the PR gate now also runs when the
  TSV changes. A link that disagrees with the TSV is an error. A symptom with no row, or a mapped
  symptom with no link yet, is a warning, so adding a symptom in the editor doesn't block the publish.
- Report 4's *Diseases (ontology)* counts are corrected for 50 symptoms. The old counts still
  included individuals retired or merged in #143, #144, #148 and #149, whose PRs didn't rebuild the report.
- Still to do in the editor (KrishnaTO/ARI-metadata-manager): set `symptomConcept` from the TSV
  when a curator adds or renames a symptom. Until then, those symptoms show the warnings above
  until the next build.
## claude/uberon-tissue-systems-linking-1f66a5

Links ARI's tissue and system classes to UBERON and imports the UBERON terms they link to.
`notebook/uberon-mapping/uberon_mapping.tsv` is the curated mapping. 21 of the 26 classes under
*Multicellular anatomical structure* match a UBERON term (release 2026-10-01). Systemic, Metabolic
System and All have no UBERON term and stay ARI classes. The root and Pancreatic beta cell (a cell
type, CL:0000169) are left unlinked. `build_uberon_import.py` writes `ontologies/ari_uberon.owl`, a
61-term slice holding those terms and their is_a ancestors. It also adds an `owl:imports` of the
slice to `ari_t1d.owl`, and gives each matched class an `rdfs:subClassOf` to its UBERON term and
its UBERON CURIE as `ARI_ID`. Only 3 of these classes had a UBERON ID before.

**Why.** Diseases point at tissue regions that were free-standing ARI classes, so nothing tied
"Nervous System" or "Skin" to a standard anatomy vocabulary. The editor's tissue tree is unchanged
apart from the IDs it now shows.

- **subClassOf, not equivalentClass.** ARI's tree uses subClassOf for "part of" (Pancreas under
  Endocrine system, Islet under Pancreas). It also puts Blood and the systems under multicellular
  anatomical structure. UBERON disagrees in nine places, so an equivalence would push those
  placements onto UBERON's own terms. Those ARI placements are unchanged here.
- **The editor must load the slice before this merges.** The import IRI does not resolve on the
  web. owlready2 fails with "Cannot download" unless the `ontologies/` folder is on `onto_path`.
  The deployed editor syncs only `ari_t1d.owl` (`deploy/update-ontology.sh`). Both need a change in
  KrishnaTO/ARI-metadata-manager first.
- `notebook/category-uberon.csv`, the older automated match list, is superseded. Skin moves from
  *zone of skin* to *skin of body*.

## claude/ontology-individual-merging-262d74

Reviews every set of individuals in `ari_t1d.owl` that share a label (case-insensitive): 428
groups covering 4,192 of the 6,674 individuals. One is a true duplicate and is merged; the rest
stay apart.

- **Merged.** Raynaud's (`ARI:0001176`) listed "Bluish coloring of hands/feet" twice, as
  `Sym_0001176_1700` and `Sym_0001176_1701`, with no other data on either. `_1701` and its
  `hasSymptom` link are removed, and the disease gets an `ARI_ChangeLog` line. It is the only
  group where the same disease holds two individuals that say the same thing.

**Why the rest are not merged.** In this ontology an individual such as `Sym_0001006_74` is not
"fatigue" in general. It is "fatigue in this disease", and it is where that disease's data sits.

- **Shared label, different content (63 groups).** The label is a heading and the facts are in
  the other properties: 1,085 pathway steps labelled "Step 1" to "Step 5", 371 epidemiology
  figures labelled "Prevalence · US · All" and the like, and 515 etiologies labelled "Molecular
  mimicry" that each name a different trigger (Coxsackievirus B4, Rubella, CMV ...). Others carry
  values that differ by disease: anti-GAD65 is 70–80% in T1D, 90–100% in LADA and under 5% in
  fulminant T1D, and 40 of 47 affected-cell groups have a different relevance per disease.
  Merging would keep one value and lose the rest.
- **Different classes (8 groups).** The same name on different kinds of thing: Epilepsy the
  disease (`ARI:0001087`) and the symptom; the TSHR antigen and the antibody against it; MPO as a
  NETosis component and as an antigen; dendritic cells as an APC and as an affected cell.
- **Identical today (357 groups, 1,971 individuals, mostly symptoms and T cells).** These would
  merge without loss now, but the editor assumes each one belongs to a single disease. Deleting
  an item calls `destroy_entity`, so removing "Pain" from one disease would remove it from all 94
  that list it. Editing writes on the individual, so a likelihood or an obsolete flag set for one
  disease would show on every disease. Six of these groups also disagree on `ARI_Obsolete`.
- **Symptom identity already has a home.** `notebook/symptom-mapping/ari_symptoms.owl` gives each
  distinct symptom string one `ARIS:` concept and also merges 63 differently-worded synonyms that
  label matching cannot find. Sharing across diseases should link each per-disease individual to
  that concept rather than collapse them.
## claude/research-gaps-epidemiology

Points report 12's Prevalence check at the epidemiology figures and regenerates the report.

**Why.** `claude/migrate-epidemiology-229` moved every rate into `EpidemiologyProfile` figures
and removed the flat fields, but `build_research_gaps.py` still looked for them. A rebuild would
have shown the 211 diseases with rates as text-only Partial, which is why the clinical-biomarkers
change held off regenerating the report.

- **Prevalence check.** A disease is Published when at least one figure linked by
  `hasEpidemiologyProfile` has an `epiRatePer100k`; the note lists the figures' labels
  (e.g. "Prevalence · US · All"). Text only in `ARI_PrevalenceDesc` is still Partial.
- **Report 12 regenerated.** Prevalence: 211 Published, 9 Partial, 7 Research. Clinical
  Biomarkers: 11 Published (the 10 diseases from the clinical-biomarkers change, plus T1D).
- **`import_prevalence.py` is superseded**, not rewritten. Its 2026-10-08 import already landed
  and was migrated into figures; re-running it would write properties the ontology no longer
  declares. It is kept as the record of that import and exits immediately. New figures are
  added in the editor.
- **`data/4-reports/README.md`** describes that import in the past tense and points at the
  figure shape instead of the flat field names.

## claude/clinical-biomarkers-model-1e02a3

Adds **clinical biomarkers** to the data model: the tests a physician can order to diagnose each
disease. The existing biomarker slot was widened rather than adding a new one. The class
`BiochemicalMarker` is renamed `ClinicalBiomarker` and stays linked by `hasBiomarker`. Twelve
test findings that the ARI#132 symptom review retired are rebuilt as biomarkers on their 10
diseases.

**Why.** Until now only Type 1 diabetes used `hasBiomarker`, for six blood analytes. The data
model filed biomarkers under *Disposition*, with serum-only "Serological Markers", so biopsy,
imaging and physiological tests had nowhere to go. They ended up as symptoms, and
`issue-132/retire-non-symptoms` could only fold them into disease descriptions.

- **Data model.** `data_model/Immuno-data-model-v4.xlsx` moves the field to *Scientific Data →
  Clinical Profile* as **Clinical Biomarkers**, beside Cardinal Symptoms, Objective Signs and Case
  Reports. Objective Signs now means findings on physical examination; test results are
  biomarkers. `immunological_data_model.owl` makes `ClinicalBiomarker` a `ClinicalFeature` and
  drops `Biomarker`, `SerologicalMarker` and `hasSerologicalMarker`, since serology is now one value
  of `markerType`. v3 is kept, as v1 and v2 were. `immunological_data_model_snapshot.png` still
  shows the old class.
- **New fields** in `ontologies/ari_t1d.owl`, all strings:
  - `markerType`: Serological, Biochemical, Cytological, Histopathological, Imaging or
    Physiological.
  - `markerSensitivity` and `markerSpecificity`: a percentage or a range such as "70–85%". In the
    data-model OWL they change from decimal to string, because the curated values are ranges.
  - `loincCode`: the test's LOINC code.
  
  The six T1D markers get `markerType` Biochemical.
- **Autoantibodies stay in `hasAntibody`.** Its 358 links already carry `antibodyDiagnosticValue`,
  so a physician-facing list of diagnostic tests reads both properties. That is why the retired
  "Donath-Landsteiner biphasic hemolysin antibody positivity" is not rebuilt: paroxysmal cold
  hemoglobinuria already lists the antibody.
- **Twelve biomarkers from retired symptoms.** The label names the test, and the comment keeps the
  symptom's wording word for word, as the T1D markers keep their threshold there. The symptom's
  `likelihood` becomes `markerSensitivity`, because it is the share of patients with the finding.
  `markerDiagnosticUse` is Diagnosis. The retired symptoms stay retired. Each disease gets an
  `ARI_ChangeLog` line naming the symptom it came from.

| Disease | Biomarker | Type | Sensitivity |
|---|---|---|---|
| Autoimmune aortitis `ARI:0001219` | Aortic imaging | Imaging | 70–85% |
| Autoimmune necrotizing myopathy `ARI:0001039` | Serum creatine kinase | Biochemical | 95–100% |
| Infertility associated with antisperm antibodies `ARI:0001227` | Postcoital test | Cytological | 70–85% |
| | Semen analysis: sperm agglutination | Cytological | 70–80% |
| | Semen analysis: sperm motility | Cytological | 65–75% |
| Autoimmune pulmonary alveolar proteinosis `ARI:0001045` | Bronchoalveolar lavage fluid | Cytological | 95–100% |
| Bullous SLE `ARI:0001058` | Skin biopsy | Histopathological | 95–100% |
| POTS `ARI:0001164` | Active stand or tilt-table test | Physiological | 100% |
| Small fiber neuropathy `ARI:0001191` | Skin punch biopsy: intraepidermal nerve fiber density | Histopathological | 85–95% |
| Autoimmune retinal vasculitis `ARI:0001046` | Retinal angiography | Imaging | 90–100% |
| Female infertility due to antisperm antibodies `ARI:0001094` | Postcoital test | Cytological | 75–85% |
| Autoimmune enteropathy `ARI:0001220` | Small intestinal biopsy | Histopathological | 90–100% |

- **Not moved.** Exam findings (normal motor examination, absence of orthostatic hypotension) are
  Objective Signs, which have no property yet. Treatment response (IVIG refractoriness) and the IVF
  fertilization failure are not tests a physician orders to diagnose.
- **Disease descriptions are unchanged.** The sentences that `issue-132/retire-non-symptoms` added
  for these findings still repeat what the biomarkers now hold.
- **Report 12.** `build_research_gaps.py` now reads the field as *Clinical Profile → Clinical
  Biomarkers* and follows v4. The report itself is not regenerated: its prevalence check still reads
  the flat rates that `claude/migrate-epidemiology-229` removed, so a rebuild now would wrongly mark
  most diseases' prevalence as missing.
- **The editor needs a matching change.** It reads markers through `hasBiomarker`, so existing
  ones still show. But it creates new ones as `BiochemicalMarker` and doesn't show the new fields
  until the matching `ARI-metadata-manager` change lands.

## claude/migrate-epidemiology-229

Moves every disease's prevalence and incidence rates into figures, the shape the editor reads
since KrishnaTO/ARI-metadata-manager#236 (#229). Until this lands the editor shows "No
prevalence or incidence figures yet." for every disease, because it no longer reads the flat
fields.

- Run with the app's `scripts/migrate_epidemiology.py`. Each flat rate becomes one
  `EpidemiologyProfile` linked by `hasEpidemiologyProfile`, carrying `epiMeasure`, `epiRegion`,
  `epiSex` "All", `epiRatePer100k`, and the `epiYear` and `sourcePMID` that sat beside the rate.
- 371 figures on 211 of the 228 diseases: 136 US prevalence, 165 worldwide prevalence, 26 US
  incidence, 44 worldwide incidence. That matches the flat rates one for one.
- The twelve flat properties (`prevalencePer100k` ... `incidenceWorldSource`) and their
  declarations are removed. `prevalenceValue` (estimated US cases) stays on the disease.
- Each migrated disease gets an `ARI_ChangeLog` line listing the rates it moved.
- Still on the old names: `notebook/master-list-comparison/import_prevalence.py`,
  `notebook/research-gaps/build_research_gaps.py` and `data/4-reports/README.md`. They are left
  for a follow-up; re-running `import_prevalence.py` as is would write flat fields the editor ignores.

## claude/numeric-placeholder-descriptions

Four diseases had a bare number as their `rdfs:comment` description. Each is replaced with the
Rose & McKay definition from Leon Islas's 2026-10-08 master list (ALPHABETICAL sheet), word for
word, chapter and page included. The curator chose that column over the Autoimmune Registry one.

| ARI | Disease | Replaced value |
|---|---|---|
| `ARI:0001015` | Anti-MAG neuropathy | 0.5 |
| `ARI:0001022` | Atypical hemolytic uremic syndrome with anti-factor H autoantibodies | 0.2 |
| `ARI:0001024` | Autoimmune cerebellar ataxia | 1 |
| `ARI:0001133` | Motor neuropathy with multiple conduction block | 1.94 |

- **Where the numbers came from.** They are the Incidence/Prevalence column of the V 2.1 master
  list (2026-06-04, "Leon Main"), read as the description by the 2026-06-15 core-reports import
  that predates this repository; they were already in the ontology's first commit. That import's
  code is not here, so there is nothing to fix in this repo. `import_gaps.py` is not the cause:
  it only fills `rdfs:comment` when a disease has none, so it skipped these.
- **POTS and small fiber neuropathy**, the other two with a "1", are replaced by #143 with a
  findings sentence; the curator chose to leave them that way.
- Each disease gets an `ARI_ChangeLog` line recording the replaced value.

## claude/symptoms-ontology-mapping-6bdc2c

Maps ARI's symptoms to the Symptom Ontology (SYMP) and groups similar-sounding symptoms under a
root symptom, for ARI#132. `notebook/symptom-mapping/symptom_mapping.tsv` is the hand-curated
mapping for all 903 symptom strings. They come from report 4's Symptoms sheet and from the Symptom
individuals in `ontologies/ari_t1d.owl`, including the clinical features `claude/import-repo-gaps`
imported from the master list. 196 strings match a SYMP term exactly and 569 map to the nearest
broader one. 63 merge into a string with the same meaning, and 75 are not symptoms. 452 symptoms
get an ARI parent; "Blisters on eyes", "Genital blisters" and 21 more now sit under
**Blisters**. `build_symptom_mapping.py` writes the mapping and parent columns into report 4's
Symptoms sheet, adds a Symptom Mapping sheet, and writes `ari_symptoms.owl`: a class hierarchy with
`skos:exactMatch` / `skos:broadMatch` references to SYMP and links back to the ARI Symptom
individuals.

**Why.** ARI stores symptoms as free-text strings per disease, so the same symptom appears under
many wordings and nothing ties them to a standard vocabulary. The mapping is a proposal for
review; the ontology itself is unchanged. Three things to know:

- **SYMP is small.** It has 895 active terms and lacks many patient-worded symptoms (no eye pain,
  dysmenorrhea or stiffness), so many broader mappings land on a body-system term. Each mapped
  symptom is therefore also mapped to HPO (local `hp.obo`, 2026-02-16): 310 exact and 452 broader.
  Dizziness, Stiffness and Swelling have no HPO term, because HPO only has narrower ones. These
  references sit in their own columns of the TSV and report and as extra skos matches in the OWL
  file; the parent hierarchy still comes from ARI and SYMP.
- **44 published "symptoms" are not symptoms.** They sit on 46 disease links in `ari_t1d.owl`.
  They are headings, notes ("Symptoms worsen in sunlight", "Temporary"), statements of absence
  ("Absence of orthostatic hypotension"), lab, biopsy or imaging results, or a cross-reference. They are marked `not a symptom` and get no class, but they are still on the
  diseases.
- **147 Symptom individuals are written as `<Symptom rdf:about>`** rather than
  `owl:NamedIndividual`, so a reader that only looks at NamedIndividuals misses them. The build
  script reads both forms.
## issue-132/long-covid-symptoms

Retires six symptoms of Chronic post-COVID-19 syndrome (`ARI:0001067`) that were copied from
Autoimmune pancreatitis (`ARI:0001043`): Vomiting, Weight loss, Loose fatty stools that do not
flush easily, Nausea, Diarrhea and Increased thirst (`Sym_0001067_584`–`587`, `_589`, `_591`). Each
loses its `hasSymptom` link and gets `ARI_Obsolete` set to `true`, and the disease gets an
`ARI_ChangeLog` line. The curator confirmed the list before the edit.

**Why.** All nine of the disease's symptoms were a subset of autoimmune pancreatitis's fourteen,
including "Symptoms can be similar to pancreatic cancer", which `issue-132/retire-non-symptoms`
retires. The copy is already in the source data: the Additional Info Index's Symptoms sheet (seq
582–591) and Master List V2.1 carry the same rows. The ARI Master List 2026-10-08 lists fatigue
with post-exertional malaise, brain fog, exertional dyspnea, myalgias and arthralgias, and
postural tachycardia with palpitations. The disease's own description also names fatigue,
flare and remission, and brain fog.

- **Kept.** Fatigue and Shortness of breath, which the 2026-10-08 list and the Cardiopulmonary
  subtype support.
- **Not added.** The 2026-10-08 list's other symptoms are not imported as new Symptom individuals.
  No disease has its 2026-10-08 symptoms imported yet, so that is a separate decision.
- **Stacked** on `issue-132/retire-non-symptoms`, which edits the same lines of this disease.

## issue-132/retire-non-symptoms

Retires the 46 Symptom individuals (44 distinct strings, 33 diseases) that the symptom mapping for
ARI#132 marked `not a symptom` and that a disease still listed. They came in two batches: 27 from
the original mapping, and 19 from the 200 master-list clinical features that `claude/import-repo-gaps`
added, once those were mapped too. Each one loses its `hasSymptom` link
and gets `ARI_Obsolete` set to `true`, and each affected disease gets an `ARI_ChangeLog` line naming
what went and what was added. The curator confirmed each decision before the edit.

**Why.** These are headings, course or onset notes, lab, biopsy and imaging findings, and one
"See: …" cross-reference that the symptom import treated as symptoms. They were published on the
disease pages as symptoms.

- **Retired, not deleted.** This follows the repo's convention: `validate_mappings.py` says a
  disease is retired by `ARI_Obsolete` and never by deleting the individual, and `#Ab_ICA` was
  retired the same way. Every one of the 46 was used by exactly one disease.
- **Dropped with nothing moved (19).** Each was a heading or orphaned qualifier ("Temporary",
  "Sudden", "Near sites of irritation"), or the disease already said it: in its description
  (pancreatic-cancer mimicry, the 6-week chronic threshold, worsening with activity in CFS), its
  triggers (sunlight for cutaneous lupus, heat and stress for urticaria) or its subtypes (no mucosal
  involvement in pemphigus foliaceus). In the second batch, four were already recorded elsewhere:
  adjuvant exposure (ASIA) and a gastroenteritis prodrome (aHUS) in the triggers, the
  Donath-Landsteiner antibody in `hasAntibody`, and concomitant SLE in `ARI_AssociatedDisease`
  (type B insulin resistance). "Healing with minimal scarring" was dropped because it
  contradicts EBA's own scarring symptoms. Autoimmune urticaria and/or angioedema
  (`ARI:0001050`) and IgG4-related disease (`ARI:0001109`) now list no symptoms.
- **Added to the description (27).** Course notes, diagnostic criteria and lab, biopsy and imaging
  findings, with their frequencies, are appended to `rdfs:comment` for 18 diseases: EBA, bullous
  pemphigoid, eosinophilic esophagitis, autoimmune aortitis, autoimmune enteropathy, autoimmune
  nodopathies, both antisperm-antibody infertility entries, Kleine-Levin syndrome, anti-MDA5 and
  TIF1-γ dermatomyositis, POTS, autoimmune PAP, autoimmune retinal vasculitis, small fiber
  neuropathy, bullous SLE, necrotizing myopathy and insulin autoimmune syndrome. The findings did not go to `hasBiomarker`. Only
  Type 1 diabetes uses that property, and only for blood analytes, while the data model's
  Objective Signs field, where they belong, has no property yet (report 12).
- **Two placeholder descriptions replaced.** POTS (`ARI:0001164`) and small fiber neuropathy
  (`ARI:0001191`) had `rdfs:comment` = "1". The curator chose to replace it with the new sentence
  rather than append to it, and the `ARI_ChangeLog` line records the replaced value.
- **Not fixed here.** aHUS with anti-factor H (`ARI:0001022`) still has the placeholder
  description "0.2"; nothing was added to it, so it was left alone. Chronic post-COVID-19 syndrome's symptom list (fatty stools, increased
  thirst and so on) looks copied from autoimmune pancreatitis. Only its non-symptom entry is
  retired here.

## claude/import-repo-gaps

Fills the fields report 12 marked "In repo - import" from Leon Islas's 2026-10-08 master list, for
218 matched diseases. Each field is filled only where the disease had none. Script:
`notebook/master-list-comparison/import_gaps.py`.

| Master-list column | ARI field | Diseases |
|---|---|---|
| Autoimmune Registry definition | `rdfs:comment` | 29 |
| Veredict (all "Unconfirmed") | `diseaseCategory` | 38 |
| Association with other Autoimmune Diseases | new `associatedWithAutoimmune` + new `ARI_AssociatedDisease` | 218 |
| Female/Male ratio, Countries and Regions | `demographicBias` | 217 |
| PATHOPHYSIOLOGY | `hasPathwayStep` → `PathwayStep` | 217 (1,085 steps) |
| Symptoms | `hasSymptom` → `Symptom`, frequency as `likelihood` | 45 (201 symptoms) |
| Genes (autoinflammation) — HLA alleles only | `hasGeneticAssociation` → `HLAAssociation` | 2 |

- **Associations are stored twice, on purpose.** The data model calls the field a class, so names
  that match one ARI disease (by label or synonym, blocklisted synonyms excluded; "A / B" lines
  split) become `associatedWithAutoimmune` links: 697 links. Each sheet line is also kept verbatim
  in `ARI_AssociatedDisease` (778 lines), so the names with no ARI disease (thymoma, Down
  syndrome, "Rarely co-occurs with…") and the sheet's percentages are not lost. Both properties
  are new; the property name follows `data_model/immunological_data_model.owl`.
- **Pathway steps** are labelled "Step N" with the sheet's sentence as `stepDescription`; the
  sheet gives no step category, so `stepCategory` is left empty rather than guessed.
- **Not imported, by decision.** Evidence Quality: the master's grade column is labelled
  autoinflammation evidence and is not confirmed as the model's grade, so it stays a research
  gap until that is confirmed. Synonyms from MeSH terms: the cells mix synonyms with sub- and
  broader types (Alopecia areata → Alopecia Universalis), so they are left to synonym review.
  Parents: the 11 report 11 links still open were all rejected in `proposed_parents.tsv` (#139).
- **Report 12 regenerated.** It now honours those rejections, reads the new association fields,
  and lists the evidence grade and MeSH terms as research candidates. No "In repo - import"
  rows remain.
- **The editor does not show associations yet.** It reads neither of the two new properties; that
  needs an app change. Pathway steps, symptoms, HLA, definitions and demographic bias are read by
  the editor today.

## claude/disease-info-research-gaps-838ed5

Adds report `12_Research_Gaps.xlsx`: for each of the 227 published diseases, which fields of the
immunological data model (v3) ARI still lacks, and whether filling them needs new research or only
an import of data the repository already holds. Script in `notebook/research-gaps/`. No online
sources.

**Why.** The data model has 40 per-disease fields; the published record had never been checked
against it as a whole, so there was no way to hand a researcher a list. Three findings shape that
list:

- **Most of the model has no property in the ontology yet.** Genetic / Inherited, Association with
  Other Autoimmune Diseases, In Vitro Animal / Human Cell Evidence, Objective Signs, Case Reports,
  Hypersensitivity Type, Inherited Disease Susceptibility and Systemic Involvement cannot be
  published for any disease until a property is declared. The innate, signalling, genetic and
  biomarker fields have properties but only Type 1 diabetes, the pilot, uses them.
- **Much of the gap is already in the 2026-10-08 master list, unimported.** Pathophysiology
  (Molecular Mechanism, 217 diseases), Association with Other Autoimmune Diseases (218), female:male
  ratio and high-prevalence regions (Demographic Bias, 217), definitions (29), MeSH terms as
  synonym candidates (81) and symptoms (45). Report 11's direct links supply a parent for 53.
- **`evidenceQuality` holds the evidence type, not the grade.** Values are Antibody, TCELL,
  Unconfirmed and the like; the model asks for High / Moderate / Low / Expert Opinion. The master
  list's "Summary Evidence Autoinflammation" column has Strong / Moderate grades for 125 diseases,
  which may be what was meant — flagged for confirmation, not assumed.

Citations are the other systemic gap: 45 of 4,848 published symptom, trigger, antibody, cell and
antigen items carry a `sourcePMID`, while the model asks for a DOI reference on each.
## issue-138/combination-components

Groups the combination diseases for ARI#138 under a new `Category_Combination` ("Combination
disease"), an individual of a new `CombinationDisease` class under `DiseaseCategory`, built the same
way as `Category_Endocrine`. The 16 diseases with `component_of` rows in
`notebook/disease-hierarchy/proposed_parents.tsv` each get `hasParentCategory` → that category:
Evans, MCTD, polyglandular syndromes 1–4, IPEX, LRBA deficiency, antisynthetase, anti-MDA5, COPA,
Felty, Morvan, lcSSc (the CREST features), Cogan and Susac. Each also gets an `ARI_ChangeLog` entry
that lists its 32 component diseases with their confidence.

A category was chosen over a new `hasComponentDisease` property. It groups the diseases with a
property the ontology already has, but it does not store the component links as data: they stay
in the proposal file and in each ChangeLog entry. The editor does not display categories yet (it
reads `hasParentCategory` but no view shows it), so curators will not see the grouping until the
app adds that. Inserts only, 41 lines; CREST Syndrome (0001212) and PLEVA are not touched.

## claude/disease-parent-associations-343ec4

Adds `notebook/disease-hierarchy/proposed_parents.tsv`: 145 proposed parent links between listed
diseases, each with a reason and confidence, for ARI#137 (subtype hierarchy) and ARI#138
(combination diseases). Report 11 only found links that a source database already had, and
several of those were code errors or ran in the wrong direction. This file is the curator-facing
proposal: 94 `is_a`/`manifestation_of` links (49 of them new, mostly vasculitides by Chapel Hill
2012 and encephalitides by Graus 2016), 32 `component_of` links for combination diseases (Evans,
MCTD, the polyglandular syndromes, IPEX, antisynthetase, Felty, Morvan, CREST), 18 rejections of
report 11 links, and 1 duplicate to merge (the two nodopathy entries). CREST Syndrome under lcSSc
was first marked a duplicate; on review it is a rejection of the parent link, since 0001212 should
be merged into 0001199 rather than nested under it.

`proposed_hierarchy.owl` (built by `build_proposed_hierarchy_owl.py`) shows the same proposal as a
class tree for Protégé, so curators can review the hierarchy's shape rather than read 145 rows.
Each link keeps its relation, confidence and reason as axiom annotations; rejected rows are left out.

**Applied to the ontology (ARI#137):** every `is_a` and `manifestation_of` row is now a
`hasParentDisease` link in `ontologies/ari_t1d.owl`, low-confidence rows included: 90 new links on
81 diseases (4 were already there), each disease with an `ARI_ChangeLog` entry naming the parents
added. `hasParentDisease` goes from 5 links to 95, with 86 diseases under a parent and no cycles.
Eleven diseases get two parents (e.g. polyarteritis nodosa under Autoimmune vasculitis and
Necrotizing vasculitis); the editor shows a disease under each of its parents. Not applied:
`component_of` (#138 needs a property for it first), `duplicate_of` and `reject`, so existing links
such as CREST Syndrome under lcSSc are untouched.

## claude/disease-hierarchy

Adds report `11_Disease_Hierarchy.xlsx`: parent/child relations between the listed core
diseases, from four local sources (master list subtype rows, the ontology's
`hasParentDisease`, SNOMED is-a via OMOP `CONCEPT_ANCESTOR`, DOID is_a). 160 links among
124 diseases; 68 direct links form a 30-root tree. Links that rest only on a disease's
additional SNOMED code are flagged for review; several point to code assignments to check
in the master list (e.g. Multiple sclerosis carries *Systemic sclerosis, diffuse*). Script in
`notebook/disease-hierarchy/`. No online sources.

Built as report 10 on 2026-10-05; renumbered to 11 because `10_Master_List_Comparison.xlsx`
reached `main` first. Rebuilt against `main` after the merge with identical output: the
diseases come from report 1 (still the 210 core diseases), so the 13 added from the 2026-10-08
master list (ARI#121) are not in it yet.
## chore/data-layout

**`data/` held 11 GB of downloaded dumps and the curated master list under one name, with nothing
saying which was which.** `data/2-databases/` is git-ignored in full; `1-master`, `3-meta-database-sources`
and `4-reports` beside it are tracked and curated. Someone cloning this repository got a `data/`
directory missing its largest child, with no explanation of whether that was a mistake.

- **The README's directory table now has an "In git?" column** and lists the `data/` subdirectories
  individually rather than collapsing them into one row.
- **`data/2-databases/README.md` explains the directory** — and, more usefully, the collision: the
  app repository has a directory at the *same path* holding *different* files that *are* committed.
  Here it is raw release dumps at ~11 GB; there it is the distilled `*.index.tsv` / `*.details.tsv` /
  `*.subtypes.tsv` at ~32 MB, built from these same public releases by `scripts/fetch_databases.py`
  and read by the editor's prediction engine. A table sets the two side by side so nobody goes
  looking for the indexes here.
- `.gitignore` gains `!data/2-databases/README.md` so that one file can be tracked inside an
  otherwise-ignored directory.

## chore/adopt-full-mapping-set

**The curated mapping set was split across two repositories, and the half that lived in the app
repo was the half a curator edits by hand.** `deploy/update-mappings.sh` in the editor app
documented the workaround rather than fixing it: *"the ARI repo currently only hosts two mapping
files; the remaining three are managed in the app repo."* This repository now hosts every mapping
file a curator's decision can change.

- **`mappings/ari.synonym_blocklist.tsv` moves here** (43 rows). It names synonyms stored on an ARI
  disease that actually name a *different* disease, so the editor app's cross-reference predictor
  must not match on them. Seeded by a script, but curator-editable and read by the predictor at
  runtime — a decision, not a build product.
- **`mappings/ari.mis_curated_synonyms.tsv` moves with it** (70 rows). It is the generated evidence
  behind those decisions, and the blocklist's own header points at it by name; splitting the pair
  across repositories would leave the reasoning one repository away from the ruling.
- **`ari.predicted.sssom.tsv` deliberately stays in the app repo.** It was going to move too, on
  the assumption that curators diff it against confirmed mappings. They cannot: nothing reads it.
  `/api/v2/predictions` recomputes predictions live from the reference indexes on every request,
  and `build_predicted_sssom`/`load_predictions` are exercised only by the app's own tests. It is a
  stale export of a live computation, carrying its own twelve-column machine schema and stamped
  `mapping_tool: ARI-metadata-manager predict_service`. Nothing about it is a curator's decision.
- **The validator gains a blocklist check.** A blocklist row only does anything if it matches a
  synonym the predictor actually sees, so it can rot silently two ways: a duplicate `(ari_id,
  synonym)` pair, which is dead weight and the signature of a bad merge, and an `ari_id` no longer
  in the ontology, which excludes nothing while still reading as a decision someone made. Both are
  errors now. The report file is a report, so nothing validates it.
- `Validate mappings` already triggers on `mappings/**` and `Audit mappings` sweeps everything, so
  the new files are covered with no workflow change.

The real blocklist passes clean — 43 rows, no findings — and the repository totals match `main`
(0 errors, the 5 standing `dxcode-without-snomed` warnings). Each new check verified against a
synthetic case that should trip it and one that should not.

**This is the data-repo half of the move.** The app still reads and writes its own copies
(`DEFAULT_BLOCKLIST_PATH` in `app/predict_service.py`, the output paths in
`scripts/report_synonyms.py`), and `deploy/update-mappings.sh` fetches only the SSSOM and
equivalency files. Both copies are identical to the app's as of 2026-10-12 (unchanged there since
July); until the app fetches the blocklist from here and drops its own, the two can drift.
## chore/retire-app-branch

**This repository was still telling agents to send app work into it.** `.claude/CLAUDE.md` — which
is gitignored, so it steered every local session while being invisible to the `aaronabend` fork —
read: *"Main branch for updates to app is feature/metadata-manager_v2/ARI, create feature branches
from this branch and feed PRs into this branch."* That branch held a 41-file pre-split copy of the
editor app and was **230 commits behind `main`**. The instruction had already cost real work: PR #57
retired ICD-9 into that branch, reached nothing, and needed a separate `port-icd9-retirement-to-main`
commit to recover.

- **`feature/metadata-manager_v2/ARI` is retired.** Tagged `archive/metadata-manager-v2` at its
  remote tip (`38690f0`) first, matching the existing `archive/lightsail-github-editor` convention,
  so the history stays reachable at no cost. The local branch was 15 commits behind the remote and
  0 ahead, so deleting it lost nothing.
- **A committed root `CLAUDE.md` replaces the gitignored one.** Guidance that governs how the
  repository is worked on should be reviewable and shared, not a local file only one machine sees.
  It states the ownership contract in one sentence — *if a curator's decision changes it, it belongs
  here; if a code change changes it, it belongs to the app* — with the table that settles the
  contested files, and it carries the worktree, branch, PR and changelog conventions this repository
  had no written equivalent of.
- It also records the coupling behind the August `comment`-column break (fixed on `main` in
  `80e3395`): `SSSOM_COLUMNS` here and `SSSOM_COLS` in the app's `app/sssom_service.py` must agree,
  or every curator publish fails the header check.

Done by hand on 2026-10-12: both `archive/*` tags pushed to `origin` and
`feature/metadata-manager_v2/ARI` deleted there; the gitignored `.claude/CLAUDE.md` is gone.
**Still to do:** ask `aaronabend` to drop their fork's copy of the branch.

## claude/prevalence-data-display-31437d

Lands #125 (below) on `main`. #125 merged into #124's branch after #124 had already merged,
so its prevalence and incidence never reached `main`, and the editor's Prevalence panel kept
showing the old values with no worldwide or incidence rates.

## claude/master-list-prevalence

Imports the prevalence and incidence of Leon Islas's 2026-10-08 master list into ARI for all 218
matched diseases. Script: `notebook/master-list-comparison/import_prevalence.py`.

The sheet gives a worldwide and a US figure, each marked incidence or prevalence. They go to
the fields the editor's Prevalence panel reads:

| Sheet figure | ARI field | Diseases |
|---|---|---|
| Worldwide incidence | `incidenceWorldPer100k` | 44 |
| Worldwide prevalence | `prevalenceWorldPer100k` (declared in #126) | 165 |
| US incidence | `incidenceUSPer100k` | 26 |
| US prevalence | `prevalencePer100k` (the editor shows it as the US rate) | 134 |
| Every figure, verbatim, with the sheet's notes on the US figures | `ARI_PrevalenceDesc` | 218 |

- **Rates.** A rate is stored only for a plain "1.0 cases per N" or "per A to B", as cases per
  100,000. For a range that is the midpoint. Text such as "Extremely rare" or a rate per live
  birth or per child stays in the description. The sheet's sources are citations, not URLs, so
  they stay in the description too.
- **Old values replaced.** ARI's earlier `prevalencePer100k` values were the female and male
  counts added together, not rates. Examples: 3,984 per 100,000 for acquired hemophilia, and
  529,523 for macular degeneration. 170 old values in these five fields are replaced. Each
  disease's `ARI_ChangeLog` entry credits Leon Islas, names the row, and records the values it
  replaced.
- **Duplicate row.** Inclusion body myositis's two rows disagree on US prevalence (1 per
  125,000 against 1 per 100,000). Row 123 is used, and the description quotes row 124.

## claude/master-list-column-import

Imports six columns of the 2026-10-08 master list from Leon Islas into ARI, for all 218
matched diseases: Target Antigens, Target Cells, Antibodies, Self Reactive Cells, Molecular
Mimicry and Environmental Triggers. The data model in `data_model/` covers each of them.
Script: `notebook/master-list-comparison/import_columns.py`.

- **2,723 items**, one per line of a cell, linked the way the editor reads each category:
  323 antigens (`involvesAntigen`), 351 antibodies (`hasAntibody`), 280 T cells
  (`involvesTCell`), 168 B cells, plasma cells and other cells (`involvesAPC`, since the data
  model lists B cells under antigen-presenting cells), 514 molecular mimicry agents
  (`hasEtiologyFactor`, labelled "Molecular mimicry", origin External), 663 environmental
  triggers (`hasEnvironmentalTrigger`) and 424 target cells.
- **Target cells** use a new property and class taken from the data model,
  `affectsCellTissueOrOrgan` and `AffectedCellTissueOrOrgan`. `targetsTissue` stays system
  level, so the editor's tissue browse and new-disease tissue list are unchanged. The editor
  does not show the new property yet; that needs an app change.
- **Frequencies.** A frequency such as `(80%)` or `- 70%` is stored as `componentRelevance`,
  `antibodyFrequency` or `likelihood`.
- **Change log.** Each disease gets an `ARI_ChangeLog` entry crediting Leon Islas, with the
  sheet row and counts.
- **Type 1 diabetes** keeps its existing items. 13 sheet items it already had were skipped,
  and 7 were added.
- **Not imported:** Treatments, because the data model has no treatment field.
- **Comparison script.** `compare.py` and the import share `sheet_items.py`. Report 10 is
  regenerated: the six columns now match the sheet everywhere except Type 1 diabetes, whose
  earlier items remain alongside the new ones.

## claude/ontology-prevalence-properties-45a13b

Declares five data properties for US and worldwide prevalence, used by ARI-metadata-manager's
Prevalence panel (app PR #211): `prevalenceUSYear` and `prevalenceWorldYear` (integer, the year
the rate describes), `prevalenceUSSource` and `prevalenceWorldSource` (string, one value per
source URL), and `prevalenceWorldPer100k` (decimal, per 100,000). The app reads the existing
`prevalencePer100k` as the US rate, so no `prevalenceUSPer100k` is added. No values are added.

## claude/ari-master-list-comparison-4a1989

Adds the 2026-10-08 master list (`data/1-master/ARI Master List - 2026-10-08.xlsx`) and
report 10 (`data/4-reports/10_Master_List_Comparison.xlsx`), which compares its
`ALPHABETICAL` sheet with ARI for ten columns: Veredict, System, Target Antigens, Target
Cells, Antibodies, Self Reactive Cells, Symptoms, Molecular Mimicry, Environmental Triggers
and Treatments. The script is `notebook/master-list-comparison/compare.py`.

The list comes from Leon Islas. A team member's name was removed from the committed copy: from
144 cell comments, two column headers and one definition cell.

- **Diseases.** 205 of the sheet's 218 diseases matched an active ARI disease. The other 13
  are now in ARI as `ARI:0001217`-`ARI:0001229`, with the list as the source of truth:
  Anti-AMPAR encephalitis, Anti-GABA B encephalitis, Autoimmune aortitis (isolated,
  non-vasculitic), Autoimmune enteropathy, Autoimmune gastrointestinal dysmotility syndrome,
  Autoimmune GFAP astrocytopathy, Autoimmune hemophilia B, Autoimmune nodopathies, Autoimmune
  peripheral neuropathy associated with nodal/paranodal antibodies, iTTP, Infertility
  associated with antisperm antibodies, Klein Levin Syndrome and STAT3 gain-of-function
  disease. Each takes its name, MeSH terms (as synonyms), definition, verdict, system and
  symptoms (frequency in `likelihood`) from its row. An `ARI_ChangeLog` entry credits Leon
  Islas and names the list and row. Klein Levin Syndrome also gets the synonym Kleine-Levin
  syndrome from its definition. Five synonyms appear on both nodopathy rows and are kept on
  `ARI:0001224` only. 9 ARI diseases are missing from the sheet; 5 of them are children of a
  sheet disease, such as Hashimoto's thyroiditis and LADA. Inclusion body myositis and
  Rheumatic chorea are each listed twice.
- **Veredict.** 164 agree. 3 differ: the sheet says Unconfirmed where ARI says Autoimmune
  (Bickerstaff brainstem encephalitis) or Immune Deficiency (IPEX, LRBA deficiency). ARI has
  no category for 38.
- **System.** 187 agree, 3 overlap, 13 differ (for example Neuromyelitis optica: Eye in the
  sheet, Nervous System in ARI). The cells for IPEX and Multiple sclerosis hold free text.
- **The other eight columns** are almost all new. ARI holds antigens, antibodies, T cells,
  molecular mimicry, triggers and treatments only for Type 1 diabetes and has no
  target-cell field. Symptoms differ for all 160 diseases that have them on both sides; the
  sheet lists a few clinical symptoms with frequencies, and ARI lists more patient-reported
  ones.

## fix/readme-disease-count

The `data/README.md` headline said 211 core diseases. Report 1 and the rest of the
reports table hold 210, so the headline now says 210.

## claude/synonym-reviewer-report-3ca9bb

Third pass of the synonym review. Report 9 (`data/4-reports/9_Synonym_Review.tsv`) is
rebuilt to cover every name, not only `ARI_Synonym`. It now draws on two sources.

- **ARI's own strings.** Every `ARI_Synonym`, `ARI_SynonymWithdrawn` and
  `ARI_ClinicalSubtype` string (1,136 rows).
- **The confirmed target terms.** Each confirmed term in MONDO, DOID, SNOMED CT, ICD-10-CM,
  MeSH, NCIt, Orphanet and OMIM contributes its label, its synonyms and their scopes, its
  parents and its descendants (5,849 database-only rows).

Each of the 6,985 names gets a verdict: `synonym`, `subtype`, `variant`, `broader`,
`distinct` or `non-disease`. If any source treats a name as narrower than the disease, the
verdict is `subtype`. Some scopes are relative to a mapped term that is itself broader or
narrower than the entry, and those are corrected. Conflicts and related-only names were
researched and decided by hand (548 decisions). The pipeline is in `notebook/synonym-review/`.

The ontology is not changed. The report proposes 70 changes for curators:

- **Withdraw 50 `ARI_Synonym` values** (34 subtype, 15 broader, 1 non-disease). Examples:
  - subtype: Goodpasture's syndrome, Gelineau syndrome, Reiter's syndrome, CREST syndrome,
    Crohn's colitis forms
  - broader: Scleroderma, JIA, Primary adrenal insufficiency
- **Remove 18 `ARI_ClinicalSubtype` values.** On Cold agglutinin disease and COP, sibling
  diseases (warm AIHA, Evans syndrome, IPF, NSIP and others) were imported as subtypes from
  a broader mapped term.
- **Move 2 clinical subtypes into the synonyms.** They name the disease itself.

`Curator check:` notes flag the mapping problems found along the way, for example:

- SNOMED GPA confirmed on ANCA-associated vasculitis
- DOID:2797 (IIP) confirmed alongside COP
- MeSH Schilder disease on Balo concentric sclerosis
- Narcolepsy type 1 terms on the narcolepsy entry
## feat/incidence-us-worldwide

Declares six data properties for US and worldwide incidence, used by ARI-metadata-manager's
Prevalence panel: `incidenceUSPer100k` and `incidenceWorldPer100k` (decimal, per 100,000 per
year), `incidenceUSYear` and `incidenceWorldYear` (integer, the year the rate describes), and
`incidenceUSSource` and `incidenceWorldSource` (string, one value per source URL). No values
are added. The existing `incidenceRate` declaration and Type 1 diabetes's value
(`12-15/100k/yr in US`) are left in place; the app no longer reads them.

## claude/fulminant-t1d-e10-equivalencies

Credits the `E10` confirmation on `ARI:0001215` Fulminant type 1 diabetes to Jennyzeng25's
original 2026-08-04 row instead of a separate KrishnaTO row. In both `ari.equivalencies.tsv`
and `ari.sssom.tsv`, Jennyzeng25's row becomes a confirmed match (`manual`, no `Not`, no
"Superseded" note) and the KrishnaTO row from #115 is removed. The validator requires the two
exports to match row for row. Report 8 is regenerated. The record's `ARI_ChangeLog` line from
#115 is kept as history.

## claude/fulminant-t1d-e10

Confirms ICD-10 `E10` (Type 1 diabetes mellitus) as an exact match for `ARI:0001215` Fulminant
type 1 diabetes, reversing the 2026-08-04 rejection from the #51 review. ICD-10-CM has no code
for fulminant type 1 diabetes, so it is coded under `E10`. The rejection row is marked
superseded, `E10` is stored on the record again (#60 had removed it), and the record gains an
`ARI_ChangeLog` line. `E10` is now confirmed for both this disease and its parent
`ARI:0001080`. Report 8 is regenerated. Predictions do not change, because `E10` reaches 22 hub
terms and is never expanded (#111).

## claude/restore-curator-mappings-1092-1116 (PR #114)

An audit of the history of `ARI:0001092` to `ARI:0001116` across every branch and PR head
found curator mappings that were lost or never written to the mapping set. This adds 25 rows
to both mapping exports.

- **Restored MONDO `0017287` on `ARI:0001109`** (IgG4-related disease). AnjaliRH entered it on
  2026-08-03 at 18:07 UTC. Her stale editor save at 18:43 (`e9919b5`) removed it, along with
  MONDO on eight other diseases and six IPEX ids. The others came back (re-entered on 08-07,
  or restored in `1ccffdf`), but this one did not. The id is stored again and has its mapping
  row, credited to AnjaliRH.
- **Recorded 23 ids that AnjaliRH entered through the field editor between 2026-08-07 and
  2026-08-10.** They were stored on the diseases (`ARI_*`), but no review ever wrote a mapping
  row for them. They cover MONDO, Orphanet, OMIM, MeSH, ICD-10 and UMLS on `ARI:0001102` and
  `ARI:0001107` to `ARI:0001116`. Each row is credited to AnjaliRH and dated by the
  `Edited: <field>` changelog entry that stored it.
- **Reversed the rejection of DOID `0080356` on `ARI:0001109`.** DOID labels it
  "IgG4-related disease", and MONDO `0017287` cross-references it. The curator's `Not` row is
  marked superseded, and a confirmation credited to `github:KrishnaTO` is added.
- **Rejected MeSH `D003320` and NCIt `C50515` on `ARI:0001131`** (Mooren's ulcer). Both are
  "Corneal Ulcer", which is broader than the disease. They were entered in the field editor on
  2026-09-07 but never confirmed. Both are removed from the record. Neither vocabulary has a
  Mooren's ulcer term, so each gets a `sssom:NoTermFound` row.
- **Confirmed ICD-10 `G35`, MeSH `D009103` and UMLS `C0026769` on `ARI:0001135`** (Multiple
  sclerosis). They were stored at import and the ARI#76 review did not cover them.
- **Confirmed five stored ids that no review had recorded.** MeSH `C538275` on `ARI:0001157`
  and DOID `0050168`, NCIt `C129728` and UMLS `C0085860` on `ARI:0001158` were entered in the
  field editor on 2026-09-07. UMLS `C0027873` on `ARI:0001143` (Neuromyelitis optica) was
  stored at import. MONDO cross-references every one of them from the disease's confirmed
  MONDO term.
- **Rejected ICD-10 `E31.0` on `ARI:0001158`** (Polyglandular autoimmune syndrome type 2).
  "Autoimmune polyglandular failure" is not specific to type 2, and types 1, 3 and 4 record no
  ICD-10 term. It is removed from the record and replaced by a `sssom:NoTermFound` row.
- **Confirmed stored ids that no review had recorded:**
  - ICD-10 `M31.6` on `ARI:0001201` Temporal arteritis
  - ICD-10 `M35.9` on `ARI:0001206` Undifferentiated connective tissue disease
  - UMLS `C1304408` on `ARI:0001207` Urticarial vasculitis
  - SNOMED `426875007`, DOID `0080846`, MONDO `0850306` and UMLS `C1739108` on `ARI:0001214`
    LADA

  The first three were entered in the field editor on 2026-09-07; LADA's four on 09-09 and
  09-20.
- **Confirmed OMOP `4145827` on LADA.** It is the standard concept for SNOMED `426875007`, so
  #112's "no term in OMOP" row for LADA is marked superseded.
- **Rejected ICD-10 `I33.0` on `ARI:0001194`** (Subacute bacterial endocarditis). "Acute and
  subacute infective endocarditis" is broader, and the 2026-09-07 review recorded no ICD-10
  term. The code is removed from the record.
- **Reversed the rejection of SNOMED `1217068008` on `ARI:0001215`** (Fulminant type 1
  diabetes). SNOMED labels it "Fulminant type 1 diabetes mellitus", and OMOP `37163452`, which
  the same review confirmed, is this concept. The id is stored again.
- **Judged the ids entered in the field editor on 2026-08-16 that no review recorded.**
  - Confirmed UMLS `C0010346` on `ARI:0001073` Crohn's disease.
  - Confirmed ICD-10 `J84.116`, MeSH `D018549`, NCIt `C62586` and UMLS `C0242770` on
    `ARI:0001074` Cryptogenic organizing pneumonia. MONDO cross-references each of them.
  - Rejected OMIM `266600` on Crohn's disease. It is a susceptibility-locus entry that also
    names ulcerative colitis.
  - Rejected ICD-10 `L93.0` (Discoid lupus erythematosus, a subtype) on `ARI:0001076`
    Cutaneous lupus erythematosus, and confirmed the `L93` category in its place.
  - Rejected Orphanet `535` ("Rare cutaneous lupus erythematosus", a grouping) on the same
    disease. Orphanet has no general term, so it gets a `sssom:NoTermFound` row.

  The rejected ids are removed from the records.
- **Confirmed two OMIM ids that no review had recorded.**
  - OMIM `109650` on `ARI:0001053` Behçet's syndrome (entered 2026-07-11). MONDO
    cross-references it.
  - OMIM `212750` on `ARI:0001061` Celiac disease (entered 2026-08-03). MONDO
    cross-references the 212750 phenotypic series.
- **Judged six more ids that were stored on the disease but never recorded:**
  - Confirmed OMIM `233450` on `ARI:0001014` Anti-glomerular basement membrane disease.
  - Confirmed MeSH `C562942` on `ARI:0001020` Aortic valve calcification.
  - Confirmed Orphanet `164823` ("Rare acquired aplastic anemia") on `ARI:0001021` Aplastic
    anemia.
  - Confirmed UMLS `C5395071` on `ARI:0001030` Autoimmune ganglionopathy.
  - Confirmed NCIt `C27029` on `ARI:0001033` Autoimmune hepatitis.
  - Rejected OMIM `106300` on `ARI:0001012` Ankylosing spondylitis, a susceptibility-locus
    entry that MONDO does not link. It is removed from the record.
- Further audits covered every other disease, `ARI:0001001` to `ARI:0001091` and `ARI:0001117`
  to `ARI:0001216`, and found no lost mappings. Every other removal came from the ICD-9
  cleanup, a documented PR review, the retirement of `ARI:0001168`, or the removal of the
  generic "Autoimmune disease" entry `ARI:0001026` in June. OMOP `37365579` on `ARI:0001065`
  remains unjudged, as `e97cde9` left it, until it can be looked up in Athena.
  `ARI:0001028` Autoimmune encephalitis has not been reviewed for DOID, NCIt, Orphanet, UMLS
  or MeSH.
- Still for a curator on `ARI:0001215`: the stored UMLS `C2349037` could not be verified, the
  DOID "no term" judgment was deleted in `1cad398`, and NCIt, Orphanet and MeSH were never
  reviewed. `ARI:0001216` Hashimoto's thyroiditis has not yet been reviewed for DOID, UMLS,
  MeSH or ICD-10.
- Each touched record gains an `ARI_ChangeLog` line. Predictions, target labels and report 8
  are regenerated on top of the #113 prediction fan-out cap.
- Not changed, and needing a curator: the five "no term" judgments deleted as `null` rows in
  `1cad398` (`ARI:0001094` DOID, `ARI:0001105` MeSH, `ARI:0001108` OMIM, `ARI:0001110` and
  `ARI:0001113` MeSH), and the never-reviewed `ARI:0001099` to `ARI:0001101` and `ARI:0001105`.
  The #49 suggestion of MeSH `C580192` for `ARI:0001105` is not restored. It is the IPEX
  descriptor, which belongs to `ARI:0001106`.

## claude/prediction-fanout-cap

Fixes #111. `predict_target_matches.py` no longer expands an anchor that more than four
Mondo/DOID hub terms cross-reference (`MAX_ANCHOR_HUBS = 4`). The curated ICD-10 `E10` on
`ARI:0001080` Type 1 diabetes mellitus reaches 22 hubs, including every DOID type 1 diabetes
subtype, so it predicted 20 extra DOID subtypes and their 20 OMIM susceptibility loci. Every
other anchor reaches one to four hubs, so only type 1 diabetes changes: DOID and OMIM drop to
`9744` and `222100`, and its other keys lose the support `E10` added. The top prediction still
reproduces 1,230 of 1,363 live confirmed mappings, the same as before.

Also regenerates the outputs for the ARI#108 review and the #112 "no term" backfill, both
merged without a rerun: 15 predictions change support, 6 new ids get labels, and report 8
grows from 2506 to 2603 rows (1363 confirmed, 471 rejected, 429 no term, 340 not reviewed).
#112 changes report 8 only.

## claude/disease-mapping-gaps-prs-cd484c

Records "no term in database" for the 146 diseases reviewed in the curator mappings reviews
ARI#88, #89 and #92-#96. A disease gets a no-term row wherever a vocabulary has no confirmed
mapping, no id stored on the record, and no existing no-term row. Counted after ARI#108, that
is 173 rows across 54 diseases. 74 are in vocabularies where the review rejected every
candidate (Anti-CASPR2 autoimmune encephalitis, Autoimmune cerebellar ataxia and Autoimmune
diabetes insipidus had no mapping left at all). The other 99 are in vocabularies where no
candidate was ever offered. OMIM is left out, because it is a Mendelian catalogue these
diseases mostly have no entry in.

- Each row is `sssom:NoTermFound` / `manual-absent`, credited to `github:KrishnaTO`, with the
  comment `No term confirmed in the ARI#<n> mappings review.` Rows are added to
  `mappings/ari.sssom.tsv` and `mappings/ari.equivalencies.tsv`.
- Each of the 54 records gains one `ARI_ChangeLog` line in the editor's format
  (`Cross-reference review: no term in DOID; no term in NCI; ...`).
- `ARI:0002` from ARI#88 is counted under its current id, `ARI:0001214` (LADA). Ids stored on a
  record without an SSSOM row (e.g. LADA's SNOMED, DOID, MONDO and UMLS) count as mappings.

## edit/KrishnaTO/mappings-review-1791133633 (PR #108)

Editor mappings review covering 16 diseases. It adds 51 "no term" markers, confirms UMLS
`C2609059` and `C5959873` plus MeSH `C537778` on `ARI:0001019` and NCIt `C128332` on
`ARI:0001177`, and rejects 10 predicted ids on `ARI:0001046`. Repairs before merge:

- **Blank-subject flags dropped:** the editor's parked field removals published `Not` rows
  for MONDO `0005623` and MeSH `C567049` with no subject (app defect, see ARI#88). MeSH
  `C567049` was already rejected on `ARI:0001045`.
- **Autoimmune thyroiditis (`ARI:0001048`) kept as on main:** the review session predates
  PR #107 and PR #109, so it removed MONDO `0005623` again and confirmed NCIt `C27191`, which
  #109 moved to the subtype `ARI:0001216`. Both edits are reverted.
- **Merged `main`:** the ontology is main plus this PR's per-record line changes, so the
  editor's synonym, subtype and element reordering is dropped.

## claude/hashimotos-thyroiditis-mappings-d13221

Adds `ARI:0001216` Hashimoto's thyroiditis as a subtype (`hasParentDisease`) of `ARI:0001048`
Autoimmune thyroiditis. The cross-references on the parent that name Hashimoto thyroiditis
move to it. The parent keeps its own terms: SNOMED `66944004`, OMOP `4281109`, DOID `7188`,
MONDO `0005623`, ICD-10 `E06.3`, UMLS `C0920350` and MeSH `D013967`.

- **Moved off the parent:** ORPHA `855` and NCIt `C27191` are both Hashimoto thyroiditis. The
  parent now rejects them (`manual-negative` / `Not`, with the earlier ORPHA confirmation
  marked superseded) and stores neither.
- **Confirmed on the subtype:** MONDO `0007699`, ORPHA `855`, NCIt `C27191`, SNOMED `21983002`
  (also the DXCODE) and OMOP `135215`. The first, fourth and fifth were already rejected on the
  parent as "the subtype", and those rejections stand.
- **Synonyms:** "Hashimoto thyroiditis", "Hashimoto's disease", "Hashimoto's thyroiditis" and
  "Chronic lymphocytic thyroiditis" are withdrawn from the parent (`subtype`). The subtype
  lists all of them except its own label. `9_Synonym_Review.tsv` records the new verdicts.
- **Prediction engine** (`notebook/ari-grounding/predict_target_matches.py`):
  - SSSOM rows marked `Superseded by the …` are ignored. The old ORPHA `855` confirmation on
    the parent had still been anchoring predictions, and 10 other diseases carry such rows.
  - A term confirmed for a disease's parent or subtype (`hasParentDisease`, read by the new
    `ari_diseases.parents()`) is no longer predicted for it, unless the disease confirms it
    too. A hub term the disease rejected, or one its relative claims, is no longer expanded.
    As a result, the parent no longer gets OMIM `140300`, MeSH `D050031` or UMLS `C0677607`
    (through the rejected MONDO `0007699`), and the subtype no longer gets the parent's
    DOID `7188`, ICD-10 `E06.3`, MeSH `D013967`, NCIt `C38766` or UMLS `C0920350`.
  - `build_disease_target_matrix.py` drops superseded rows too, so report 8 shows only live
    judgements.
  - Grounding, predictions, labels and reports 5-8 are regenerated. This also picks up every
    mapping change since #104.

## claude/autoimmune-thyroiditis-mondo-mapping-1b8434

Reverses the ARI#93 line-review rejection of `ARI:0001048` Autoimmune thyroiditis -> MONDO
`0005623` autoimmune thyroid disease. The review comment on that row ("Specific subtype")
described the Hashimoto row below it (MONDO `0007699`, which stays rejected). The row goes back
to `manual` with medinatinajeropablo-dot's attribution, and `0005623` is stored on the record
again with a dated `ARI_ChangeLog` line.

## validator-typed-node-elements

The validator now recognises a disease written as a typed node element
(`<AutoimmuneDisease rdf:about=...>`) as well as `<owl:NamedIndividual>`. Both are the same
individual in RDF/XML, but the line parser only matched `owl:NamedIndividual`/`owl:Class`, so
when the editor app wrote `ARI:0001013` the typed way (ARI#105) the disease looked deleted and
the build failed with `disease-deleted`. An entity is now any top-level element with an
`rdf:about`, and a disease is whichever of those carries an `ARI_ID`. Results on `main` are
unchanged (214 diseases, identical annotations).

## edit/Ari2215/mappings-review-1790388580

Applies the line review of ARI#96 (`mappings/ari.equivalencies.tsv`). Each marked row is
re-judged in both mapping exports with its original attribution kept, and the disease record
and its `ARI_ChangeLog` follow.

- **Rejected (confirmation -> `manual-negative` / `Not`), id removed from the record:**
  - `ARI:0001002` Acquired hemophilia: ORPHA `599480` (acquired hemophilia A, a subtype; the
    existing ORPHA "no term" row stands)
  - `ARI:0001029` Anti-NMDA receptor encephalitis: SNOMED `716684004`, OMOP `37399546` (SNOMED
    `452281000124106` and OMOP `764228` map the disease)
  - `ARI:0001121` Limbic encephalitis: ORPHA `163892` (obsolete)
- **Rejected and recorded as "no term":** `ARI:0001005` Acute lichenoid pityriasis MeSH
  `D017514` (pityriasis lichenoides, broader); `ARI:0001027` Autoimmune disorder of inner ear
  MeSH `D008575` (Meniere disease).
- **Replaced:** `ARI:0001027` ICD-10 `H81.0` -> `H83.8X9` and UMLS `C0025281` -> `C0395947`
  (the old ids are Meniere disease).
- **Rejections reversed (`manual-negative` -> `manual`), id restored to the record:**
  - `ARI:0001007` Adult-onset immunodeficiency due to anti-IFN-gamma autoantibodies: MONDO
    `0017617`, ORPHA `306431`, UMLS `C5191336`
  - `ARI:0001029`: SNOMED `452281000124106`, NCIt `C94853`
  - `ARI:0001042` Autoimmune optic neuropathy: MONDO `0044685`, ORPHA `499047`, UMLS `C5681239`
  - `ARI:0001055` Bickerstaff's brainstem encephalitis: MONDO `0019208`, ORPHA `79138`
- **Rejections reversed where KrishnaTO's June confirmation already exists:** the rejection rows
  are dropped and the older rows' "Superseded" notes cleared, ids restored: `ARI:0001001` NCIt
  `C84690`, MeSH `D016107`; `ARI:0001007` SNOMED `784393004`, OMOP `37205096`.
- **Rejections kept, reason recorded:** `ARI:0001013` Anti-CASPR2 autoimmune encephalitis:
  SNOMED `763803004`, OMOP `35622356`, MONDO `0017179`, ORPHA `83467`, UMLS `C3854373`,
  `C4706582` (subtypes: Morvan syndrome, CASPR2 limbic encephalitis); ORPHA `276402` (obsolete).

## edit/maffersi/mappings-review-1790310362

Applies the line review of ARI#95 (`mappings/ari.equivalencies.tsv`). Each marked row is
re-judged in both mapping exports with its original attribution kept, and the disease record
and its `ARI_ChangeLog` follow.

- **ICD-9 codes removed** (rows dropped, values taken off `ARI_ICD10`): `617` Endometriosis,
  `710.3` Dermatomyositis, `701.0` Morphea, `345.9` Epilepsy, `709.01` Vitiligo, `710.0`
  Systemic lupus erythematosus, `360.11` Sympathetic uveitis, `333.91` Stiff-person syndrome,
  `379.00` Scleritis, `390` and the rejected `390-392.99` Rheumatic fever, `710.1` Systemic
  sclerosis.
- **Rejected (confirmation -> `manual-negative` / `Not`), id removed from the record:**
  - `ARI:0001043` Autoimmune pancreatitis: SNOMED `722872000`, OMOP `36716715`, ORPHA `280302`
    (the existing codes `448542008`, `40490446` and `103919` map the disease)
  - `ARI:0001132` Morphea: SNOMED `201049004`, OMOP `4066845` (duplicates of the "Localized
    scleroderma" concept, which is kept)
  - `ARI:0001196` Systemic lupus erythematosus: OMOP `255891` (broader)
  - `ARI:0001193` Stiff-person syndrome: ORPHA `3198` (the spectrum disorder)
  - `ARI:0001120` Ligneous conjunctivitis: MONDO `0009009` (hypoplasminogenemia; MONDO
    `0100560` stays confirmed)
- **Rejection reversed, id stored:** `ARI:0001090` Essential mixed cryoglobulinemia: UMLS
  `C1852456` (target label matches a synonym).
- **"No term" rows replaced with a confirmed id:** `ARI:0001133` DOID `683`, `ARI:0001183`
  UMLS `C0265017`, `ARI:0001137` ICD-10 `G37.81`, `ARI:0001034` ICD-10 `E20.812`,
  `ARI:0001124` ICD-10 `L13.8`. The Enthesitis MeSH comment named `D001171`, which is
  "Arthritis, Juvenile"; that row stays "no term".
- **ICD-10 range replaced:** `ARI:0001182` Rheumatic fever: `I00-I02` -> `I01`, since ICD-10
  ranges are not used. `I00` stays confirmed alongside it.
- **Confirmations added:** `ARI:0001193` ORPHA `443192` (replaces `3198`); `ARI:0001198`
  ICD-10 `M34` (the rejected `M34.0` stays rejected).

## edit/JoshuaCorona-Sa/mappings-review-1790310013

Applies the line review of ARI#94 (`mappings/ari.equivalencies.tsv`). Each marked row is
re-judged in both mapping exports with its original attribution kept, and the disease record
and its `ARI_ChangeLog` follow.

- **Rejected (confirmation -> `manual-negative` / `Not`), id removed from the record:**
  `ARI:0001038` Autoimmune lymphoproliferative syndrome: MONDO `0011158` (ALPS type 1, a subtype).
- **ICD-9 code removed:** `279.41` on `ARI:0001038` (row dropped, value taken off `ARI_ICD10`).
- **Rejections reversed (`manual-negative` -> `manual`), id restored to the record:**
  - `ARI:0001039` Autoimmune necrotizing myopathy: MONDO `0016098`, ORPHA `206569` (synonym match)
  - `ARI:0001057` Bullous pemphigoid: DOID `8506`, MeSH `D010391`
  - `ARI:0001081` Eaton-Lambert syndrome: NCI `C3155`, ICD-10 `G70.80`, ORPHA `43393`
  - `ARI:0001212` CREST Syndrome: OMOP `3469412`
- **"No term" rows replaced with a confirmed id:**
  - `ARI:0001039` Autoimmune necrotizing myopathy: NCI `C206531`, ICD-10 `G72.89`
  - `ARI:0001040` Autoimmune neutropenia: NCI `C176730`, UMLS `C0340971`
  - `ARI:0001049` Autoimmune urticaria: MeSH `D000080223`
  - `ARI:0001050` Autoimmune urticaria and/or angioedema: UMLS `C1304196`
  - `ARI:0001075` CTLA4 haploinsufficiency: SNOMED `1197361002`, OMOP `37162742`
  - `ARI:0001083` Encephalopathy caused by anti-IgLON5 antibody: SNOMED `765751002`, OMOP
    `35623409`, ORPHA `420789`, UMLS `C4707562` (the NCIt row stays "no term")
  - `ARI:0001093` Felty syndrome: UMLS `C0015773`, ICD-10 `M05.00`
- **Superseded:** the older rejections of MeSH `D000080223` (`ARI:0001049`, KrishnaTO) and UMLS
  `C0015773` (`ARI:0001093`, Jennyzeng25) are marked superseded by the new confirmations.

## edit/medinatinajeropablo-dot/mappings-review-1790308984

Applies the line review of ARI#93 (`mappings/ari.equivalencies.tsv`). Each marked row is
re-judged in both mapping exports with its original attribution kept, and the disease record
and its `ARI_ChangeLog` follow.

- **Rejected (confirmation -> `manual-negative` / `Not`), id removed from the record:**
  - `ARI:0001031` Autoimmune gastritis: MeSH `D005757` (broader)
  - `ARI:0001048` Autoimmune thyroiditis: MONDO `0005623` autoimmune thyroid disease (broader)
    and MONDO `0007699` Hashimoto thyroiditis (subtype). No MONDO id remains on the record.
  - `ARI:0001119` Lichen sclerosus: DOID `13477`, MONDO `0001725`, NCI `C3523`, MeSH `D052798`,
    UMLS `C0152460` (balanitis xerotica obliterans, the male-only subtype)
- **Replaced:** Lichen sclerosus NCI `C3523` -> `C26817` and UMLS `C0152460` -> `C0023652`
  (lichen sclerosus et atrophicus), both confirmed and stored.
- **"No term" rows replaced with a confirmed id:** Autoimmune hemolytic anemia ICD-10 `D59.1`;
  Systemic sclerosis with limited cutaneous involvement NCI `C70646` (CREST syndrome).
- **Rejections reversed (`manual-negative` -> `manual`), id restored to the record:** Lichen
  sclerosus ICD-10 `L90.0`; Lipomatosis dolorosa ICD-10 `E88.2`; Vogt-Koyanagi-Harada UMLS
  `C0042170`.
- **ICD-9 codes removed** (rows dropped, values taken off `ARI_ICD10`): `571.42` autoimmune
  hepatitis, `697.0` lichen planus, `607.81` lichen sclerosus, `725` polymyalgia rheumatica.
- **Editor-save repairs surfaced by the main merge:**
  - `ari.sssom.tsv`: the save rewrote nine of KrishnaTO's confirmations (Uveitis, limited SSc,
    autoimmune thyroiditis, Balo, benign mucous membrane pemphigoid) as this curator's in the
    SSSOM export only. Restored to main's rows, matching `ari.equivalencies.tsv`.
  - Two field-edit removals were published with a blank subject (app defect, ARI#88). Filled
    in: NCI `C27778` on autoimmune hepatitis and NCI `C38766` on autoimmune thyroiditis.
  - Reversals keep both rows: KrishnaTO's 2026-07 rejection of NCI `C70646` (limited SSc) and
    confirmation of NCI `C38766` (autoimmune thyroiditis) are marked superseded.
    `validate_mappings.py` now skips superseded rows when checking them against the ontology,
    as it already did for confirmations. Before this, a superseded rejection still counted as
    live and failed with `flagged-still-stored`.
  - Rejected ICD-9 candidates dropped from both exports: `556.5` and `556` (ulcerative
    colitis), `364.24` (Vogt-Koyanagi-Harada).
  - `ARI_DXCODE`: dropped the SNOMED ids this review flagged that were still served through
    DXCODE, on ARI:0001031, 0001032, 0001033 and 0001119.

## claude/mappings-updated-synonyms-0ea6bd

- **Predicted mappings redetermined from the current synonyms.** The DOID and SNOMED
  grounders read names and synonyms from `1_Core_ARI_Diseases.xlsx`, a master-list snapshot
  that still carried 148 synonyms the synonym review withdrew (PR #84, #101) and lacked 157
  added since. They now read `ontologies/ari_t1d.owl` through a new
  `notebook/ari-grounding/ari_diseases.py`: the 213 non-retired diseases, their live
  `ARI_Synonym` values and their `ARI_SNOMED` codes. Report 8's Synonyms column uses the same
  source.
- Reran the whole pipeline (`ground_doid` → `ground_snomed` → `make_match_reports` →
  `predict_target_matches` → `resolve_target_labels` → `build_disease_target_matrix`);
  reports 5–8 and the CSV/JSON intermediates are regenerated. The top prediction changed
  for 93 (disease, database) pairs. Some changes also pick up PR #102's corrected mappings.
- Against the 713 curated confirmed mappings, the top prediction now reproduces the curated
  term for 649 (was 641). 28 name a different term (was 38) and 36 produce none (was 34).
- Regenerated again after merging #104 (Sjögren's MeSH/UMLS fix). The top predictions are
  unchanged, and Sjögren's candidates roughly double in support now that its ids agree. Of 715
  confirmed mappings, 651 are reproduced.
- Withdrawn synonyms no longer drive matches. Examples: Sjögren's disease no longer lands
  on keratoconjunctivitis sicca, Lichen sclerosus on balanitis xerotica obliterans, or
  Secondary Raynaud's on primary Raynaud disease. Polyglandular autoimmune syndrome type 2
  no longer lands on Carpenter syndrome (acrocephalopolysyndactyly).
- Disease set: ARI:0001212–0001215 (in the ontology, not in the core report) are now
  grounded. ARI:0001026 "Autoimmune disease" (report-only umbrella, not in the ontology) is
  no longer grounded.
- New false candidate (second in the DOID list, behind the curated-anchor term): ARI:0001069 Cold agglutinin disease → DOID:0111275
  speech-language disorder-1, via the abbreviation "CAS" (Gilda 0.556).
## edit/dileryfuentes/mappings-review-1790308227

Applies the line review of ARI#92 (`mappings/ari.equivalencies.tsv`). Each marked row is
re-judged in both mapping exports with its original attribution kept, and the disease record
and its `ARI_ChangeLog` follow.

- **Rejected (confirmation -> `manual-negative` / `Not`), id removed from the record:**
  - `ARI:0001117` Juvenile rheumatoid arthritis: DOID `676` (subtype); NCI `C61279` (different disease)
  - `ARI:0001138` Myocarditis due to autoimmune disease: SNOMED `37217002`, DOID `0040095`,
    MONDO `0030701` (different disease)
  - `ARI:0001189` Sjögren's disease: NCI `C70647`, UMLS `C0022575`, MeSH `D007638` (different disease)
  - `ARI:0001176` Secondary Raynaud's phenomenon: SNOMED `266261006`, DOID `10300`, MONDO
    `0008364`, ICD-10 `I73.0`, UMLS `C0034734`, MeSH `D011928` (broader)
  - `ARI:0001169` Primary sclerosing cholangitis: Orphanet `447771` (broader)
  - `ARI:0001177` Reactive arthritis: SNOMED `67224007`, OMOP `78357`, NCI `C34975`, ICD-10
    `M02.3`, UMLS `C0035012` (subtype)
- **Rejections reversed (`manual-negative` -> `manual`), id restored to the record:**
  Myasthenia gravis OMOP `76685` and UMLS `C1260409`; Reactive arthritis UMLS `C0152085`;
  Polymyositis OMOP `80800`. Polymyositis already had alexlazcano248's confirmation of
  `80800`, so its rejection row is dropped and that row's "Superseded" note is cleared.
- Removed SNOMED ids are also dropped from `ARI_DXCODE`, which mirrors `ARI_SNOMED`.
- **Merged `main`.** The editor re-serialised this PR's 21 diseases (and 312 symptoms) as
  `<AutoimmuneDisease>` / `<Symptom>` typed nodes and reordered the file. The ontology is
  rebuilt from `main`'s copy with this PR's per-disease additions and removals applied, so
  `main`'s layout and its #102 / #104 corrections are kept. Four of this PR's rejections were
  already recorded on `main` (Sjögren's DOID `12895`, UMLS `C0022575`, MeSH `D007638`;
  Secondary Raynaud's DOID `10300`); their duplicate rows are dropped here.
- **Editor-save repairs.** The save rewrote alexlazcano248's eight Polymyositis confirmations
  in `ari.sssom.tsv` as dileryfuentes's, so the two exports disagreed (16 `cross-file-drift`);
  restored to match `ari.equivalencies.tsv`. Rejected SNOMED ids that survived in
  `ARI_DXCODE` are removed: `239796000` on `ARI:0001117`, `238676008` and `72470008` on
  `ARI:0001186` (3 `flagged-still-stored`).

## claude/sjogren-mesh-umls

- **ARI:0001189 Sjögren's disease: MeSH D007638 → D012859 and UMLS C0022575 → C1527336.**
  The old ids are both keratoconjunctivitis sicca (NLM MeSH; MedGen 9620). This is the same
  mix-up that PR #102 fixed for DOID 12895. D012859 "Sjogren's Syndrome" and C1527336 "Sjogren
  syndrome" are the exact equivalents that MONDO:0010030 lists, and DOID:12894 lists D012859. The
  new predictions review in PR #103 surfaced this. Each old id is flagged
  (`Not` / `manual-negative`) and each new id is confirmed in both mapping exports, with a dated
  `ARI_ChangeLog` line per id.

## claude/fix-wrong-ontology-mappings

- **Fixed seven wrong MONDO/DOID cross-references** (six below, narcolepsy further down), found during the synonym review (PR #101).
  Each fix updates the disease record and records the judgment in both mapping exports,
  with a dated `ARI_ChangeLog` line:
  - ARI:0001018 Antiphospholipid syndrome: MONDO 0017278 (autoimmune polyendocrinopathy)
    → 8000010 (antiphospholipid syndrome).
  - ARI:0001189 Sjögren's disease: DOID 12895 (keratoconjunctivitis sicca) → 12894
    (Sjogren's syndrome).
  - ARI:0001208 Uveitis: MONDO 0000554 (endocervical adenocarcinoma) → 0020283 (uveitis).
  - ARI:0001074 Cryptogenic organizing pneumonia: DOID 2797 (idiopathic interstitial
    pneumonia, the parent) → 0050157 (cryptogenic organizing pneumonia). The earlier
    confirmation is kept and annotated as superseded.
  - ARI:0001002 Acquired hemophilia: removed DOID 12134 (factor VIII deficiency). DOID has
    no acquired-haemophilia term; this was already recorded as NoTermFound.
  - ARI:0001176 Secondary Raynaud's phenomenon: removed DOID 10300 (primary Raynaud
    disease). DOID has no term for the secondary form, so it is now recorded as NoTermFound.
- Each wrong id is flagged in the mapping exports (`Not` / `manual-negative`) and each new id
  is confirmed.
- **Not changed:**
  - ARI:0001117 JRA → DOID 676. The term's label says "systemic", but its definition and
    exact synonyms (JRA, JIA) cover the whole disease.
  - Addison's (0001006) stays on MONDO:0100480 autoimmune primary adrenal insufficiency.
    MONDO lists "Addison's disease" as an exact synonym of that term and has no separate
    all-cause Addison's term. The only wider option, MONDO:0015128 primary adrenal
    insufficiency, also covers CAH and adrenoleukodystrophy.
- **ARI:0001060 Cataplexy and narcolepsy: MONDO 0016158 → 0021107.** 0016158 is
  narcolepsy-cataplexy syndrome, which is narcolepsy type 1 only. This entry's definition
  covers narcolepsy in general, and it lists types 1 and 2 as subtypes, so 0021107
  (narcolepsy) is the right term. The earlier confirmation of 0016158 is annotated as
  superseded. The move also makes the entry's synonyms consistent: the type-1 names were
  withdrawn as subtypes on 2026-09-07, and *narcolepsy*, *paroxysmal sleep* and *narcolepsy
  with or without cataplexy* are exact synonyms of 0021107.

## claude/ari-disease-synonyms-acd0f7

- **Second pass of the synonym-vs-subtype review. 66 more synonyms withdrawn across 35
  diseases.** All 557 synonyms kept by the first pass (PR #84) were checked again against
  their disease's mapped MONDO/DOID terms via EBI OLS4: label, synonym scope
  (exact/related/narrow/broad), ancestors and descendants. Clinical judgement decided the
  259 that matched nothing and the 42 on unmapped diseases. Results: 25 `broader`,
  23 `subtype`, 12 `distinct`, 6 `non-disease`. Each uses the existing
  `ARI_SynonymWithdrawn` marker plus a dated `ARI_ChangeLog` line. `ARI_ClinicalSubtype` is
  untouched. No synonyms were added since PR #84, so the first pass had nothing new to cover.
- Withdrawn, main groups: the CRPS type 1 names (*Reflex sympathetic dystrophy*,
  *Sudeck's atrophy*, *Algodystrophy*, ...); the seven *inflammatory bowel disease 1* / NOD2
  strings on Crohn's (MONDO:0009960); cold-type AIHA terms on cold agglutinin disease; the
  acquired/adult PRCA forms; *Raynaud's disease* on **secondary** Raynaud's (distinct: it
  names primary Raynaud's); *Carpenter syndrome* on APS-2 (name collision with ACPS2);
  *Acute-onset type 1 diabetes* on fulminant T1D (a separate Japanese subtype); bare
  *Lupus*, *NMOSD*, *LCV*, *Juvenile arthritis*, *Atrophic gastritis* and
  *Interstitial pulmonary fibrosis* (broader); *MOG* and the sympathetic-ophthalmia eye
  labels (non-disease).
- **New report `data/4-reports/9_Synonym_Review.tsv`.** It has one row for each of the 708
  synonym strings ever recorded, with the verdict, reason, OLS evidence and a note. It covers
  both passes. 36 kept synonyms carry a curator note.
- **Noted for a curator, not fixed here:** wrong ontology mappings on ARI:0001002
  (DOID → factor VIII deficiency), 0001018 (MONDO → autoimmune polyendocrinopathy),
  0001189 (DOID → keratoconjunctivitis sicca), 0001208 (MONDO → endocervical
  adenocarcinoma), 0001176 (DOID → primary Raynaud disease), 0001117 (DOID → systemic JRA
  only), 0001074 (DOID → parent idiopathic interstitial pneumonia). There are also
  mapping-vs-concept conflicts on Addison's (0001006) and narcolepsy (0001060). *Sprue* on
  celiac disease is broader but can't be withdrawn: `validate_mappings.py` comma-splits
  values, so *Sprue, Celiac* keeps the token present.

## claude/remove-ari-0001168-term-6422bf

- **Retired Primary immune deficiency (`ARI:0001168`).** Set `ARI_Obsolete` to `true` and
  added an `ARI_ChangeLog` line. The individual stays in the ontology because
  `validate_mappings.py` fails on a deleted disease (`disease-deleted`); retirement is by
  `ARI_Obsolete`. It had no mapping rows, subtypes, or other ontology references.
- **Dropped it from the reports and regenerated everything downstream.** Its row is removed
  from `1_Core_ARI_Diseases.xlsx` and `4_Additional_Info_Index.xlsx`, which have no generator
  here; hyperlinks are shifted with their rows, and every other cell and link is unchanged.
  The grounding pipeline was then rerun: `doid_matches_all.csv`, `snomed_matches_all.csv` and
  reports 5-7 now cover 210 diseases. Each CSV loses only the one row.
- **Reports 6 and 8 also pick up earlier changes that were never regenerated.** Report 6's
  detail sheet now files ICD-9 xrefs under "Other xrefs", as the script has done since the
  ICD-9 retirement. Report 8 is rebuilt from the current mapping set, 845 curated mappings
  where the old snapshot had 501, and replaces the stale `ARI:0003` with `ARI:0001214` and
  `ARI:0001215`. The README counts are updated to match.
- **The four older grounding scripts now resolve paths from the repo.** They hardcoded a
  `/sessions/...` sandbox path. Repo files now resolve relative to the script, and
  `data/2-databases` follows the fixed path the newer scripts use.
- The master list (`data/1-master/ARI Master List V 2.1 - 2026-06-04.xlsx`) still lists the
  disease. It is a dated source release and is left as issued.

## t1d-registry-ids

- **Gave LADA and Fulminant type 1 diabetes registry ids.** They were the only diseases
  left with ids from the editor's seed data. The editor started with three demo records
  (`#T1D_0001`-`0003`, `ARI:0001`-`0003`). When the core reports were imported, Type 1
  diabetes matched the report's record and took `ARI:0001080`, but the other two appear in
  no report or master list, so they kept four-digit ids on an IRI outside the registry
  namespace. Renumbered with the next free ids:
  - `ARI:0002` -> `ARI:0001214`, Latent autoimmune diabetes in adults (LADA)
  - `ARI:0003` -> `ARI:0001215`, Fulminant type 1 diabetes

  Each individual moves to `https://diseases.autoimmuneregistry.org/disease/ARI_…`, carries
  the old id in a new `ARI_FormerID` annotation, and gets a changelog line. Their mapping rows are rewritten to the new ids in both files: four
  for `ARI:0003`, and the ten `ARI:0002` rows that #88 added.
- **`validate_mappings.py` now requires seven-digit ids.** The SSSOM subject pattern was
  `ARI:\d{4,7}` to let these two through; it is `ARI:\d{7}`, and a new `ari-id-shape`
  check applies the same rule to the ontology's own `ARI_ID`s. The deletion check follows
  `ARI_FormerID` to the renumbered record, so a renumbering is not reported as
  `disease-deleted`. `ARI_FormerID` is append-only, and `former-id-in-use` rejects a former
  id that another disease still uses.
- `data/4-reports/8_Disease_Target_Mappings.xlsx` still lists `ARI:0003`. It is a
  formatted snapshot from 2026-08-22 that is already behind the mapping set, and is left
  for its next regeneration.

## edit/alexlazcano248/mappings-review-1790253647

Fixes the 32 `validate` errors on ARI#88. All come from editor-app defects
(KrishnaTO/ARI-metadata-manager#171), not from the curator's judgments.

- **Four negative rows had no subject.** The editor now parks ids removed in the field
  editor and publishes them as flagged, but the parked entry carries only the disease IRI,
  so the export wrote an empty `subject_id` / `source_id`. Filled in from the ontology's own
  changelog, which recorded the removals correctly: umls `C2987933`, DOID `9744` and MONDO
  `0011027` belong to `ARI:0002` (LADA); SNOMED `195353004` to `ARI:0001017` (ANCA
  vasculitis). The LADA replacements (DOID `0080846`, MONDO `0850306`) are the correct
  terms on OLS; the removed ones name type 1 and type 2 diabetes.
- **SNOMED `195353004` on `ARI:0001017` is a reversal.** KrishnaTO had confirmed it on
  2026-07-10. The removal stands, so the earlier positive SSSOM row is annotated
  `Superseded by the negative judgment of github:alexlazcano248 …`, as the app does for a
  reversal made on the review page.
- **Flagged SNOMED codes survived in `ARI_DXCODE`.** The editor removed them from
  `ARI_SNOMED` only. Dropped from the DXCODE mirror: `82275008`, `195353004`
  (ARI:0001017); `715863001`, `722991004`, `702380008` (ARI:0001139); `3548001`
  (ARI:0001142).
## skip-superseded-confirmed-not-stored

- **`confirmed-not-stored` no longer fires for superseded rows.** A positive SSSOM row whose
  `comment` starts with "Superseded by the " has been withdrawn by a later negative judgment,
  so the id being absent from the ontology is correct. `check_against_ontology` now treats
  such rows as not live, matching the `contradiction` check (e.g. ARI:0001017 ->
  SNOMEDCT:195353004, superseded in #88).

## disease-synonyms-subtypes

- **Reviews `ARI_Synonym` strings against the disease's own concept and retires the ones
  that are not synonyms.** Each disease's synonyms were checked against the exact-synonym
  list and subclass hierarchy of the MONDO / DOID term it maps to (via EBI OLS), with
  clinical judgement where no mapping exists. A string that names a narrower form, a
  broader parent, a different disease, or a downstream finding is not a synonym.
- **New retirement mechanism.** `ARI_Synonym` stays append-only. A synonym is now retired
  by removing its line **and** adding an `ARI_SynonymWithdrawn` marker on the same disease,
  shaped `<synonym> | <reason> | <note>` with `<reason>` in
  `subtype` / `broader` / `distinct` / `non-disease`. `validate_mappings.py` accepts a
  synonym removal that carries a matching marker and still fails an unexplained one; it
  also shape-checks the markers (`withdrawn-synonym-shape`, `-reason`, `-still-present`)
  and treats `ARI_SynonymWithdrawn` as append-only itself. `ARI_ClinicalSubtype` and
  `ARI_ChangeLog` are untouched — still strictly append-only.
- **Batch 1 — 25 diseases (ARI:0001001–0001044), 69 synonym strings.** 37 kept, 13 kept
  with a note for a curator, **19 withdrawn across 9 diseases**: 9 name an existing
  `ARI_ClinicalSubtype` (`subtype`), 4 a broader parent (`broader`), 4 a different disease
  (`distinct`), 2 a downstream haematologic finding (`non-disease`). Every withdrawn
  synonym maps to a subtype already listed on the disease, so no `ARI_ClinicalSubtype`
  lines were added or rewritten. Each edited disease carries a dated `ARI_ChangeLog` line.
- Withdrawn: ADEM — *Nonvasculitic autoimmune inflammatory meningoencephalitis*,
  *Hurst's disease*, *Weston-Hurst syndrome*; Addison's disease — *Adrenal Insufficiency*,
  *Adrenal cortical hypofunction*; Ankylosing spondylitis — *Axial spondyloarthritis*,
  *Spondyloarthritis*; Anti-CASPR2 encephalitis — *Morvan syndrome*; ANCA-associated
  vasculitis — *Churg Strauss syndrome*, *Wegener's Granulomatosis*; Autoimmune inner-ear
  disease — *Ménière's disease*; Autoimmune gastritis — *Megaloblastic Anemia*,
  *Macrocytic Anemia*, *Eosinophilic gastritis*, *Autoimmune enteropathy*; Autoimmune
  neutropenia — *Autoimmune neutropenia of infancy*, *Primary autoimmune neutropenia*;
  Autoimmune pancreatitis — *Lymphoplasmocytic sclerosing pancreatitis*, *Nonalcoholic
  destructive pancreatitis*.
- **Batch 2 — 16 diseases (ARI:0001036, 0001048–0001067), 181 synonym strings.** 129 kept,
  21 kept with a note, **31 withdrawn across 8 diseases**: 12 name an existing
  `ARI_ClinicalSubtype` (`subtype`), 12 are `NON RARE IN EUROPE: …` Orphanet
  epidemiological-classification labels that leaked in as synonyms (`non-disease`), 4 name a
  different disease (`distinct`), 3 a broader parent (`broader`). No `ARI_ClinicalSubtype`
  lines added or rewritten.
- Batch 2 withdrawn: Autoimmune urticaria — *Chronic idiopathic urticaria*,
  *Chronic urticaria* (broader), *Physical urticaria* (distinct); Behçet's syndrome —
  *Hughes-Stovin syndrome* ×2 (a rare vascular variant); Benign mucous membrane pemphigoid —
  *Ocular pemphigoid*; Cataplexy and narcolepsy — 8 NT1 / NT2 / HCRT-locus / *narcolepsy 1*
  strings; Celiac disease — 9 *NON RARE IN EUROPE: …* strings; Chronic Fatigue Syndrome —
  3 *NON RARE IN EUROPE: …* strings; Chronic interstitial cystitis — *ulcerative cystitis*;
  Chronic Lyme disease — *Lyme Borreliosis*, *Lyme Arthritis*, *Erythema Migrans with
  Polyarthritis* (the active infection), *Lyme disease* (broader).
- **Batch 3 — 17 diseases (ARI:0001068–0001093), 125 synonym strings.** 60 kept, 23 kept
  with a note, **42 withdrawn across 7 diseases**: 20 name a broader parent (`broader`),
  13 name an existing `ARI_ClinicalSubtype` (`subtype`), 7 name a different disease
  (`distinct`), 2 are `NON RARE IN EUROPE: …` / complication strings (`non-disease`).
- Batch 3 withdrawn: Cold agglutinin disease — 16 strings naming autoimmune haemolytic
  anaemia in general (CAD is its cold-agglutinin subtype); Complex regional pain syndrome —
  *Amplified musculoskeletal pain syndrome* (distinct) and the CRPS type-1/type-2 names
  (*Causalgia*, *CRPS I*, …); Crohn's disease — the location forms (*Crohn's colitis*,
  *Ileocolitis*, *Gastroduodenal Crohn's disease*, *Illeitis*), *Crohn disease-associated
  growth failure*, *NON RARE IN EUROPE: Crohn disease*; Cryptogenic organizing pneumonia —
  broader interstitial-pneumonia terms and two names for IPF (*Idiopathic fibrosing
  alveolitis*, *Diffuse idiopathic pulmonary fibrosis*); Cutaneous lupus erythematosus —
  the *Discoid lupus* strings (a subtype); Endometriosis — all four synonyms, which name
  *adenomyosis* (a separate diagnosis); Erythema nodosum — *Idiopathic erythema nodosum*.
- **Pre-existing bugs noted for a curator, not fixed here:** ARI:0001031 is labelled
  *Autoimmune gastritis* but its `rdfs:comment` describes autoimmune enteropathy; ARI:0001065
  *Chronic Lyme disease* has a definition describing the acute tick-borne infection;
  ARI:0001076 *Cutaneous lupus erythematosus* has a definition describing discoid lupus;
  ARI:0001069 and ARI:0001074 carry many mis-imported sibling diseases in their
  `ARI_ClinicalSubtype` lists (whole AIHA / interstitial-pneumonia families); several large
  synonym lists (celiac, CFS, CIDP, cold agglutinin) carry dozens of MeSH permuted forms
  that are kept but add little.
- **Batch 4 — 18 diseases (ARI:0003, 0001094–0001114), 64 synonym strings.** 40 kept, 4 kept
  with a note, **20 withdrawn across 5 diseases**: 17 name a manifestation/subtype
  (`subtype`), 2 a different disease (`distinct`), 1 a broader parent (`broader`).
- Batch 4 withdrawn: Graves' disease — *Thyrotoxicosis* (broader); Guillain-Barré syndrome —
  *Miller-Fisher syndrome* / *MFS* / *Fisher syndrome* (a variant, already a subtype);
  Hemophilia B Leyden — *Autoimmune hemophilia B* (acquired haemophilia B, a different
  disease); Immune thrombocytopenia — *Immune-mediated thrombotic thrombocytopenic purpura
  (iTTP)* (a different disease); Immunoglobulin G4 related disease — 14 organ-manifestation
  names (*Riedel's thyroiditis*, *Küttner's tumor*, *Mikulicz's syndrome*, *retroperitoneal
  fibrosis* / *Ormond's disease*, *periaortitis*, *inflammatory pseudotumor*, …).
- **Pre-existing note for a curator:** ARI:0001098 *Hemophilia B Leyden* is a genetic
  F9-promoter variant; its place in an autoimmune registry is questionable.
- **Batch 5 — 20 diseases (ARI:0002, 0001115–0001142), 70 synonym strings.** 48 kept, 11 kept
  with a note, **11 withdrawn across 9 diseases**: 5 `subtype`, 3 `broader`, 3 `distinct`.
- Batch 5 withdrawn: Juvenile RA — *Pediatric rheumatic disease* (broader); Lichen sclerosus —
  *Balanitis xerotica obliterans* (the male genital form); Linear IgA dermatosis —
  *Chronic bullous dermatosis of childhood* (the childhood form); Lipomatosis dolorosa —
  *Juxta-Articular adiposis dolorosa*; Mooren's ulcer — *Peripheral Ulcerative Keratitis*,
  *Corneal Ulcer* (broader); MOG antibody disease — *Anti-MAG disease* and its full name
  (anti-MAG neuropathy is a different disease — MAG vs MOG); Myocarditis due to autoimmune
  disease — *Coxsackie myocarditis* (viral); Myositis — *Juvenile myositis*; Neonatal lupus —
  *Congenital heart block due to maternal anti-Ro/SSA and anti-La/SSB* (the cardiac form).
- **Batch 6 — 20 diseases (ARI:0001143–0001173), 98 synonym strings.** 77 kept, 13 kept with
  a note, **8 withdrawn across 4 diseases**: 6 `broader`, 2 `subtype`.
- Batch 6 withdrawn: Opsoclonus-myoclonus syndrome — *Paraneoplastic opsoclonus-myoclonus*
  (×2, the cancer-associated subtype); Paraneoplastic cerebellar degeneration —
  *Paraneoplastic neurological syndrome* / *PNS* / *Paraneoplastic syndrome* (broader
  categories); PANDAS — *PANS* / *Pediatric Acute-onset Neuropsychiatric Syndrome* (the
  broader umbrella); Primary idiopathic dilated cardiomyopathy — bare *Dilated
  cardiomyopathy*.
- **Batch 7 — 20 diseases (ARI:0001176–0001199), 70 synonym strings.** 41 kept, 16 kept with
  a note, **13 withdrawn across 9 diseases**: 4 `non-disease`, 3 `broader`, 3 `distinct`,
  3 `subtype`.
- Batch 7 withdrawn: Relapsing polychondritis — *Relapsing polyneuropathy* (a nerve disease);
  Retinocochleocerebral vasculopathy — *retinal and encephalic tissue* / *Small infarctions
  of cochlear* (one term split on a comma); Rheumatic fever — *Acute rheumatic myocarditis*;
  Rheumatoid aortitis — *non-vasculitic)* / *Autoimmune aortitis (isolated* (one term split
  on a comma); Secondary Raynaud's phenomenon — bare *Raynaud's phenomenon*; Sjögren's
  disease — *Sicca syndrome*, *Keratoconjunctivitis sicca* (broader), *SJS* (Stevens-Johnson
  collision); Subacute bacterial endocarditis — *Subacute native valve endocarditis*;
  Systemic sclerosis — *Diffuse Systemic sclerosis*; SSc with limited cutaneous involvement —
  *dcSSc* (the diffuse form).
- **Pre-existing notes for a curator:** the comma-split imports on ARI:0001180 and ARI:0001183
  (the whole terms should be re-added); ARI:0001176 conflates primary and secondary Raynaud's;
  ARI:0001194 (subacute bacterial endocarditis, an infection) sits oddly in an autoimmune
  registry.
- **Batch 8 — 10 diseases (ARI:0001080, 0001200–0001211), 31 synonym strings.** 18 kept, 6 kept
  with a note, **7 withdrawn across 5 diseases**: 5 `broader`, 2 `subtype`.
- Batch 8 withdrawn: TIF1-gamma positive dermatomyositis — *Cancer-associated myositis*
  (broader); Transverse myelitis — *Secondary acute transverse myelitis*; Uveitis —
  *Idiopathic intermediate uveitis*; Vitiligo — *Leukoderma* (broader); Warm autoimmune
  haemolytic anaemia — *Immune hemolytic anemia*, *Acquired autoimmune hemolytic anemia*,
  *Immunohemolytic anemia* (broader — the whole AIHA / immune-haemolysis family, mirroring the
  cold-agglutinin-disease finding in batch 3).

### Review complete — all 146 diseases with synonyms

- **708 `ARI_Synonym` strings reviewed. 450 kept, 107 kept with a curator note,
  151 withdrawn across 56 diseases** — 63 name an existing or clear clinical subtype
  (`subtype`), 45 a broader parent (`broader`), 23 a different disease (`distinct`),
  20 an import artefact / downstream finding / split fragment (`non-disease`).
- `ARI_Synonym` 708 → 557; every removal carries an `ARI_SynonymWithdrawn` marker and its
  disease a dated `ARI_ChangeLog` line. No `ARI_ClinicalSubtype` line was added or rewritten —
  every `subtype`-reason withdrawal already had a matching subtype (or a clearly narrower
  clinical form) on the disease. `validate_mappings.py --since main` is clean.
- The 107 "kept (noted)" strings are left in place with a rationale in the findings tables for
  a curator: ambiguous broader/near-synonymous terms, historical eponyms, misspellings kept
  pending a spelling pass, and dangerous homonyms (e.g. *SJS*, *Carpenter syndrome*).
- Pre-existing issues surfaced but not fixed: label/definition mismatches (ARI:0001031,
  0001065, 0001076), comma-split imports (ARI:0001180, 0001183), and mis-imported sibling
  diseases in some `ARI_ClinicalSubtype` lists (ARI:0001069, 0001074).

## edit/KrishnaTO/mappings-review-1788817126

Fixes the 19 `validate` errors the review batch raised. Both were pre-existing gaps this
batch was the first to expose; neither is a fault in the judgments the curator recorded.

- **Morvan syndrome had no ARI id.** It was created on 2026-07-02, before the metadata
  manager started allocating sequential ids, so it kept a placeholder
  `#ARI_new_5199ce2a` IRI and carried no `ARI_ID` at all — the only such record left in the
  ontology. It went unnoticed until this batch exported the first mapping rows for it, and
  the empty subject reached both files spelled differently (`ARI:` in the equivalencies,
  empty in the SSSOM), so each file also reported the other as missing the row. Assigned
  `ARI:0001213` and moved the individual onto the registry namespace, matching every other
  disease. The number is the ontology's highest plus one, which is the same floor the
  manager's own allocator uses.
- **Recorded four judgments that were never written.** `ARI:0001158` (Polyglandular
  autoimmune syndrome type 2) lost DOID `0060234`, umls `C1275078`, ncit `C98873` and mesh
  `C563187`. Its changelog shows all four went through the disease record's field editor
  (`Edited: doid`, `Edited: nci`, `Edited: umls`, `Edited: mesh`) half an hour before the
  review was submitted. That path writes the ontology and nothing else, so the ids were
  dropped with no decision behind them — exactly what `xref-deleted` exists to catch. The
  replacements are right, so the four are now flagged wrong in both exports rather than
  restored. Note that the `mesh` `NoTermFound` row the review did write does not stand in
  for this: an absent-database verdict says nothing about the specific id that was there.

## fix-ms-omop-and-lost-judgments

- **Corrects an error `restore-overwritten-curation` introduced.** OMOP `4027727` is
  "Systemic sclerosis, diffuse" (SNOMED 128460000); OMOP `374919` is "Multiple sclerosis"
  (SNOMED 24700007). The SSSOM rows for ARI:0001135 had the two verdicts swapped,
  `ari.equivalencies.tsv` had them the right way round, and the earlier branch resolved that
  disagreement in favour of the SSSOM side without checking either concept's label. So `main`
  stored the systemic sclerosis concept on Multiple sclerosis and had dropped the correct one.
  The curator's own SNOMED verdicts settle it: they confirmed 24700007 and flagged 128460000,
  which are exactly 374919 and 4027727. Both exports and `ARI_OMOP` now say 374919.
- The lesson generalises: a mapping row is not self-validating. Every stored OMOP concept was
  re-checked against the SNOMED code it carries and the SNOMED codes its disease stores. Five
  more diseases hold an OMOP concept broader or narrower than their SNOMED one — ARI:0001057
  (Pemphigoid vs Bullous pemphigoid), ARI:0001117 (Juvenile idiopathic vs Juvenile Rheumatoid
  Arthritis), ARI:0001138, ARI:0001144 and ARI:0001196 (Lupus erythematosus vs SLE). Those are
  pre-existing curation questions, not errors introduced here, and are **left for a curator**.
- **Restored six confirmations on ARI:0001106** (IPEX). AnjaliRH recorded nine judgments on
  2026-08-03; `02938dd` wiped every row for the disease on the 4th, and her next publish on the
  7th restored four. The six confirmations — MONDO:0010580, OMIM:304790, ORPHA:37042,
  mesh:C580192, ncit:C131009, umls:C0342288 — never came back, though every id is still stored
  on the disease and her changelog entry still names them. The review page therefore showed six
  cells as never reviewed when they had been.
- This is the first confirmed loss of *mapping rows*, as opposed to ontology records. The
  earlier branch checked only back to PR #69 and found the mapping set additive over that
  window; the loss is older, from the 2026-08-04 save.
- **Added `umls:C0398650` on ARI:0001107** (Immune thrombocytopenia). The id is stored and a
  changelog entry names AnjaliRH confirming it on 2026-08-10, but no row was ever written.
  This creates the record that entry implies rather than restoring a deleted one.
- Audited every disease for the same shape — an id stored, or a changelog entry naming it, with
  no judgment in the mapping set. What remains is deliberate: 11 ICD-9 codes whose rows the
  ICD-9 retirement removed on purpose, and one entry on ARI:0003 whose row exists under the
  repaired `MONDO:0014523` spelling.
- **One finding needs a curator, not a fix.** ARI:0001143 (Neuromyelitis optica) carries a
  changelog entry from 2026-08-27 confirming OMOP `4027727` — systemic sclerosis again, on a
  third disease. The mapping set holds the correct `omop:380995`, so the data is right and only
  the note is wrong; but the same wrong concept reaching two diseases in one session suggests a
  mis-click worth knowing about.

## restore-overwritten-curation

- Restores curation that the editor app's saves reverted, and re-applies the cleanups they
  undid. The audit goes from **66 errors** back to **0 errors, 6 warnings**, and every
  confirmed mapping is now stored on its disease — `confirmed-not-stored` is at zero for the
  first time since the check was written.
- **The cause is not curation.** An editor save writes the whole ontology from a copy loaded
  when the session started, so it reverts anything merged into the branch since. `0f03b91` is
  labelled a review of one disease, ARI:0001143, and changed 453 lines. `295fb23` deleted a
  confirmation three seconds after `17e616c` merged it in cleanly. Two curators' saves on
  17 August landed on byte-identical stale content, which points at a shared server-side copy
  rather than per-user browser state. **The fix for that belongs in
  [`KrishnaTO/ARI-metadata-manager`](https://github.com/KrishnaTO/ARI-metadata-manager) and is
  not in this change** — until a save applies a diff instead of a snapshot, the next publish
  can revert this one.
- **Restored 95 changelog entries, 10 synonyms and 17 clinical subtypes** from the merged
  history, plus **208 synonyms and 57 clinical subtypes** from PR #69, the last commit before
  the 17 August cliff. Only commits reachable from `main` were read, so nothing arrives from a
  branch that was never accepted. Synonyms 490 → 708, clinical subtypes 355 → 429, recorded
  cross-reference reviews 194 → 305. Verified afterwards: every distinct (disease, author,
  review) record that ever reached `main` is present, and none was invented — 603 of 603.
- **Stored 30 confirmed cross-references that had never been written to a disease**, across
  16 diseases — 12 MONDO, 10 Orphanet, 3 UMLS and one each of DOID, NCIt, MeSH, ICD-10 and
  OMIM. Confirming a term only ever affirmed an id the disease already held, so confirming one
  the registry lacked recorded a judgment with no data behind it. That skews to MONDO and
  Orphanet because the original ARI import carried almost nothing from either. Hemophilia B
  Leyden (ARI:0001098) now holds MONDO:0850054 and ORPHA:617930, confirmed by linikujp on
  21 August and absent ever since. **Writing the id at confirmation time is also an app-side
  fix and is not in this change.**
- **Re-applied the reverted cleanups**: 61 ICD-9 codes filed under `ARI_ICD10`, the two
  `MONDO:`-prefixed values on ARI:0001080 and ARI:0002, and the ranges `I00-I02` and
  `390-392.99` on Rheumatic fever. All three had landed on 16 August and were overwritten the
  next day. Cross-references are now derived from the mapping set rather than from either
  snapshot: a value flagged `predicate_modifier: Not` is dropped, a confirmed one is stored.
  That reproduces aaronabend's own correction in `1f18f16` — Multiple sclerosis keeps the
  single OMOP concept 4027727 and SNOMED 24700007 — without special-casing it.
- **Fixed three mapping-file errors that had been invisible.** `ari.equivalencies.tsv` and
  `ari.sssom.tsv` disagreed about which OMOP concept is Multiple sclerosis; the equivalencies
  rows for 374919 and 4027727 were the inverted pair and now match the SSSOM side and the
  ontology. Three judgments were recorded twice — a curator reviewed a pair, the record was
  wiped, the pair resurfaced as unreviewed, and a second curator confirmed the same terms
  again. The first judgment is kept in each case, so linikujp keeps the credit for
  ARI:0001019 that was taken once already.
- **`Validate mappings` can now fail on absence.** It ran with `--since BASE_SHA` and reported
  only rows a branch added or rewrote, so a save that deleted 385 lines passed clean. The new
  `check_deletions` compares the ontology against the pull request's base and reports
  `record-deleted`, `xref-deleted` and `disease-deleted`. A cross-reference may still go — that
  is what flagging one wrong on the review page does, and the judgment is in the mapping set —
  but a synonym, a subtype, a changelog entry or an id no curator ruled against may not.
  Removing a malformed value is exempt, so repairing an ICD-9 code or a doubled prefix is not
  mistaken for a reversal. Replayed against `0f03b91`, the commit that started this: **24
  errors**, where CI previously reported none.
- **Restored the weekly audit's sight.** The editor began writing a tenth `comment` column into
  `ari.sssom.tsv`; the header check rejected it, `split_rows` returned nothing, and every SSSOM
  row check was skipped in silence — including the two that exist to catch precisely this. Ports
  the header fix from `fix/sssom-comment-column` (validator only, none of that branch's data),
  and widens `mapping_date` to accept the ISO 8601 timestamp the app writes: all 548 rows carry
  one, and a timestamp sorts after the bare date it falls on, which made every row today read as
  tomorrow.
- **Judged the four OMOP concepts on Chronic Lyme disease (ARI:0001065)**, which the union had
  left unreviewed. The disease is Post-Treatment Lyme Disease Syndrome, not Lyme disease: its
  confirmed cross-references are MeSH D000077342 "Post-Lyme Disease Syndrome", MONDO:0700280,
  NCIt C119039 and UMLS C3890422, and the curator had already rejected DOID:11729 and
  icd10cm:A69.2 — both plain "Lyme disease" — and recorded no term in SNOMED. Resolved against
  the local Athena vocabulary in `data/2-databases`:
  - `omop:19137845` is MeSH D000077342, the same term already confirmed — **confirmed**.
  - `omop:440638` is SNOMED 23502006 "Lyme disease" and `omop:4141757` is SNOMED 33937009
    "Lyme arthritis" — the active infection and one of its manifestations, so both are
    **flagged wrong**. Storing them contradicted the curator's own "no term in SNOMED" finding.
  - `omop:37365579` appears in no local vocabulary file, in any column. It is left stored and
    unjudged: an id nobody can look up is not an id anybody can rule on. **Still needs
    Athena.**
  - `ARI_DXCODE` held 23502006 and 33937009 — the SNOMED codes behind the two rejected OMOP
    concepts. Flagging only the OMOP form would have left the same two concepts on the disease
    under a second property, so both SNOMED codes are flagged too and the property is now empty.
    That also clears one of the standing `dxcode-without-snomed` warnings, taking them from 6
    to 5.
- **Fixed a latent bug in the `date-future` check** found while recording the above. The app
  stamps `mapping_date` in UTC and the check compared it against `date.today()`, the local date,
  so an evening publish anywhere west of UTC read as tomorrow's work. CI runners are UTC and
  never saw it; a curator in Toronto running the validator after 20:00 would have.
- One thing is deliberately left alone. Some diseases now carry the same review recorded more
  than once under different timestamps, an artifact of the app re-recording a judgment whose
  record had been wiped; collapsing them is a curator's call and does not belong in a
  restoration, particularly one that adds a rule saying `ARI_ChangeLog` is append-only.
- The five remaining warnings are the standing `dxcode-without-snomed` debt.

## disease-target-mapping-sheet

- Added `data/4-reports/8_Disease_Target_Mappings.xlsx`: one row per (disease, target
  database) pair across all 213 mapping subjects and all 10 target databases in the ARI
  mapping set, so an unreviewed pair is as visible in the sheet as a curated one. Each row
  carries the disease ID, name and synonyms, the target database, and — where a mapping
  exists — its status (confirmed / rejected / no term found), SSSOM predicate and modifier,
  target ID, target label, and the curator and date. 2,216 rows covering all 501 mappings.
- Added `notebook/ari-grounding/resolve_target_labels.py`, which resolves a label for every
  `object_id` in `ari.sssom.tsv` (the mapping set stores no `object_label`). All 480 distinct
  object ids resolve. Local vocabulary copies cover SNOMED CT, OMOP, ICD-10-CM, MeSH, DOID,
  Mondo and OMIM; Orphanet and NCI Thesaurus come from the EBI OLS4 API because no usable
  local copy exists, and UMLS CUIs are labelled from the DOID or Mondo term that
  cross-references them. Every row records its label source.
- Added `notebook/ari-grounding/build_disease_target_matrix.py`, which builds the workbook.
- Added predicted matches to the report: 1,467 rows now carry a candidate, 1,022 of them on
  pairs no curator has reviewed. `notebook/ari-grounding/predict_target_matches.py` combines
  the existing Gilda lexical matches with cross-reference expansion through Mondo and DOID
  hub terms, which reaches the seven databases lexical grounding does not cover. Hubs are
  scored by how many of the disease's own identifiers reach them, so a candidate corroborated
  by several hubs outranks one reached through a single broad cross-reference.
- Two filters keep predictions from contradicting curation or the source vocabularies: a term
  already rejected for that disease and database is never predicted, and predicted SNOMED
  codes are restricted to standard, non-retired concepts — ontology xrefs still point at codes
  SNOMED has deprecated, which was the largest source of wrong predictions before the filter
  (top-1 agreement with curated mappings rose from 283/367 to 330/367).
- New columns: Predicted Mapping ID / Name, Prediction Method, Prediction Support, Prediction
  Evidence, Prediction vs Curated (colour-coded), Other Predicted IDs, Predicted URL. Where a
  curator recorded "no term in database" but a prediction still surfaced (5 rows), the verdict
  reads `Contradicts no-term finding` rather than being hidden.
- Flagged rather than dropped two mapping subjects that are not in
  `1_Core_ARI_Diseases.xlsx`: `ARI:0001212` (CREST Syndrome) and `ARI:0003` (Fulminant
  type 1 diabetes, whose ID does not follow the `ARI:0001XXX` format).

## fix-sssom-duplicate-key

- Fixed a false `duplicate-row` error in `.github/scripts/validate_mappings.py`. The
  SSSOM duplicate check keyed rows on `object_id`, but every `manual-absent` row carries
  the same literal `sssom:NoTermFound` object — the vocabulary that was searched lives in
  `object_source`. So five rows recording "no ORPHA term", "no DOID term", "no SNOMEDCT
  term", "no icd10cm term" and "no OMIM term" for one subject all collapsed to one key,
  and four of them were reported as duplicates of the first.
- The file already resolved this correctly in `sssom_key()` for the cross-file
  comparison; only the intra-file duplicate check missed it. Factored that resolution
  into `distinct_object_id()` and used it in both places, so the two cannot drift again.
- The same value now feeds the `contradiction` check, which likewise needs to compare
  per-vocabulary — and its message reads `ORPHA:NoTermFound` rather than a bare
  `sssom:NoTermFound` that names no vocabulary.
- No change to the counts on `main` (0 errors, 17 warnings before and after). PR #67,
  which added 24 `manual-absent` rows and tripped 7 of these false errors, goes to 0.

## port-icd9-retirement-to-main

- Ports #57 to `main`. That PR retired ICD-9 but merged into
  `feature/metadata-manager_v2/ARI`, so none of it reached this branch — `main` still
  listed ICD9/ICD9CM as active sources, still grouped ICD-9 into the report's ICD column,
  and still drew the ICD9 node in the ontology diagram.
- Removed the `ICD9` and `ICD9CM` rows from `data/3-meta-database-sources/meta-databases.csv`.
- Narrowed the xref grouping in `notebook/ari-grounding/make_match_reports.py` from
  `["ICD10", "ICD9", "ICD-10", "ICD-9"]` to `["ICD10", "ICD-10"]`, so the report's "ICD
  xrefs" column stops picking up ICD-9.
- Removed the ICD9 node and its edge from `connecting_ontologies.drawio`.
- Carries no data change. The ICD-9 codes themselves are removed separately.
## ci-workflows-mapping-files

- Added `.github/scripts/validate_mappings.py` and two workflows that run it. The checks
  were derived from problems that actually reached `main` — the `mesh:null` and
  `DOID:null` ids caught by hand in code review on #49 and #52, the ICD-9 codes #57
  retired from the source list but not from the data, the `MONDO:MONDO:0014523` double
  prefix, and the flagged-but-still-stored ids #60 had to clear out.
- **`Validate mappings`** gates pull requests that touch `mappings/` or `ontologies/`. It
  reports only rows the branch added or rewrote, so a curator submitting one disease is
  never blocked by debt they did not introduce. Findings appear as inline annotations on
  the changed line.
- **`Audit mappings`** runs the same checks over every row, weekly and on demand, so the
  standing backlog stays visible without turning every merge red.
- The validator is standard library only, so CI needs no install step, and it runs
  locally with `python .github/scripts/validate_mappings.py`.
- The first full audit against `main` reports **193 errors and 17 warnings**, all
  pre-existing and none corrected here. Two follow-up branches clear the bulk mechanically
  — `remove-icd9-codes-from-data` (88 ICD-9 codes filed under ICD-10 fields) and
  `fix-ari-id-padding` (69 rows whose ARI id is not padded the way the ontology spells
  it) — which takes the audit to **25 errors and 17 warnings**.
- What remains after those is the part that needs a curator, not a script: 18 literal
  `null` identifiers, the `MONDO:MONDO:0014523` double prefix, two MONDO values stored
  with their prefix where the other 55 are bare, the ICD-10 range `I00-I02`, and one
  cross-file drift where `ari.sssom.tsv` has `DOID:0111157` against the equivalencies
  export's `DOID:111157`.
## fix-remaining-mapping-errors

- Clears the last 25 validation errors. The audit is now **0 errors, 17 warnings**.
- **Removed 9 `null` cross-reference rows from each export.** Four were flagged-wrong rows,
  which recorded a curator rejecting nothing at all. Five were *confirmations* — a mapping
  asserted to exist against an identifier that was never written. The rows are removed
  rather than repaired: supplying the real id is a curation judgment, and asserting
  `NoTermFound` instead would claim the vocabulary has no term, which is demonstrably
  false in at least one case. The nine pairs need re-review: ARI:0001005 and ARI:0001010
  (NCIt), ARI:0001017, ARI:0001094 and ARI:0003 (DOID), ARI:0001105, ARI:0001110 and
  ARI:0001113 (MeSH), ARI:0001108 (OMIM).
- Worth noting on that last point: #49 supplied `mesh:C580192` for ARI:0001105 by review
  suggestion on 2026-08-03, and a `mesh:null` row dated 2026-08-07 has since replaced it.
  A hand-corrected value was overwritten by the same defect four days later, which is the
  regression the new CI check exists to stop.
- **`MONDO:MONDO:0014523` → `MONDO:0014523`** in both exports — the prefix had been
  concatenated onto a value that already carried it.
- **`DOID:111157` → `DOID:0111157`** in `ari.equivalencies.tsv`, resolving the last drift
  between the two exports. The ontology stores `0111157` for ARI:0001011, so the leading
  zeros were lost on the equivalencies side, not invented on the SSSOM side.
- **Two `ARI_MONDO` values de-prefixed** in the ontology — ARI:0001080 and ARI:0002 stored
  `MONDO:0005147` and `MONDO:0011027` where the other 55 MONDO values are bare digits.
- **Removed the ICD-10 range `I00-I02`** from Rheumatic fever (ARI:0001182). Nothing is
  lost: the disease already records `I00` as a single code alongside it, and a range is
  not an exact match.
- The 17 remaining warnings are unchanged and non-blocking: 11 confirmed mappings that are
  not stored on their disease, and 6 diseases holding a DXCODE with no SNOMED counterpart.

## fix-ari-id-padding

- Zero-padded the `source_id` column on **69 rows in `mappings/ari.equivalencies.tsv`**,
  covering 12 diseases that were written as `1001` where the ontology and
  `mappings/ari.sssom.tsv` both spell them `0001001`.
- The ontology's `ARI_ID` is the one spelling; the fix reads the correct form from
  `ontologies/ari_t1d.owl` rather than assuming a width, which matters because ARI:0002
  and ARI:0003 are genuinely four digits there and must not be re-padded to seven.
- Nothing else changed — only column 2 differs on every rewritten row, and no row was
  added or removed. The effect is that all three files now join on disease id without
  normalisation, which is what made the earlier drift between the two exports hard to see.

## remove-icd9-codes-from-data

- Removed **89 ICD-9-CM codes** filed under ICD-10 fields: 61 `ARI_ICD10` values in
  `ontologies/ari_t1d.owl` across 53 diseases, and the 14 matching rows in each of
  `mappings/ari.sssom.tsv` and `mappings/ari.equivalencies.tsv`.
- The rule is unambiguous: every ICD-10-CM code begins with a letter, so a digit-led value
  in an ICD-10 field is an ICD-9 code under the wrong vocabulary. `446.1`, `720.0` and
  `390-392.99` are ICD-9; `M30.3`, `M45` and `E10` are not. Letter-led values were left
  alone, including the range `I00-I02` on Rheumatic fever, which is a separate problem.
- **4 diseases now have no ICD-10 code at all** because every code they held was ICD-9:
  ARI:0001032, ARI:0001033, ARI:0001119 and ARI:0001201. Those cells now read as no term
  recorded, which is the honest state.
- Of the 14 mapping rows, 4 were confirmations and **10 were negative judgments** — a
  curator had already reviewed the code and rejected it. Dropping them removes a record,
  but a rejection of a code that cannot be represented in the target vocabulary carries no
  information forward; 9 of the 10 already had no stored id to guard. The affected
  diseases are ARI:0001012, 0001014, 0001061, 0001062, 0001063, 0001065, 0001068,
  0001073, 0001074 and 0001107.
- Three unrelated errors fall out of this. `ARI:0001012 -> icd10cm:720.0` was recorded as
  both confirmed and flagged wrong, and was the one id still stored after #60 despite
  being flagged; both rows and the stored value are ICD-9, so all three go together. Two
  of the six cross-file drifts (`362.50`/`362.5` and `720.0`/`720`) go with them.
- Note that #57 retired ICD-9 from `meta-databases.csv`, `make_match_reports.py` and the
  ontology diagram, but it merged into `feature/metadata-manager_v2/ARI` rather than
  `main`, so none of that reached this branch. This change covers the data only; porting
  #57 to `main` is still outstanding.

## remove-false-xref-mappings

- Removed **140 database cross-reference ids across 32 diseases** that curators had already flagged as wrong. Flagging a mapping on the [cross-reference review page](https://aurint.ca/ari-editor/ref-edits/) records the judgment in `mappings/ari.sssom.tsv` as an `skos:exactMatch` row with `predicate_modifier: Not`, but it never removed the id from the ontology — so 125 negative judgments had accumulated with the wrong ids still stored and still served.
- Scope is exactly the ids explicitly flagged negative; unreviewed ids were left alone. Verified before and after against the curated positives: no confirmed mapping was affected (the 25 confirmed-but-unstored ids all pre-date this change). Stored cross-reference ids: 1639 -> 1499.
- By database: SNOMED 36, DXCODE 38, OMOP 37, ICD-10 14, UMLS 4, DOID 4, MeSH 3, NCI 1, MONDO 1, Orphanet 1, OMIM 1. DXCODE is included because it shares SNOMED's CURIE prefix and mirrors its values, so a wrong SNOMED code would otherwise survive under a second property.
- **19 database/disease pairs are now empty** because every id they held was flagged — Chronic Lyme disease loses all its SNOMED, DOID and ICD-10 codes; Immune thrombocytopenia its only DOID and both ICD-10 codes. Those cells now read as "no term recorded", which is the honest state.
- Annotation values that pack several ids into one comma-separated string were filtered and rejoined in place, so the diff stays confined to the affected `ARI_*` properties. No changelog annotations were appended to the individual diseases — the SSSOM negatives already carry each judgment and its author.
- Advances #23 ("Remove multiple IDs in favour of exact matches to disease"); the remaining subtasks on that issue are untouched.

## docs/ari-editor-readme

- Added a root `README.md` focused on the public ARI Disease Metadata Manager at `https://aurint.ca/ari-editor/`.
- Documented the editor's visible workflow, project scope, key outputs, and local grounding process.
- Added this root `changelog.md` to track branch-level updates.
