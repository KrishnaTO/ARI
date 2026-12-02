"""Apply the accepted decisions of report 13 (data/4-reports/13_Non_Symptom_Review.tsv) to the OWL.

Every row whose decision is "accept" is handled here, or the script stops. A row is one of:

  - nothing to do: "drop" (the entry is already obsolete and listed by no disease, or only report 4
    has it), "no field", "check the source" (still open), or a cross-reference whose condition holds;
  - already held: the content is in the disease record already, mostly in its description
    (rdfs:comment; ari_disease.owl holds no IAO_0000115) or as a biomarker, antibody, trigger or
    associated disease. HELD names where, and the script checks that it is there;
  - an edit (EDITS, and the heading rules below): a symptomDescription or likelihood on entries the
    disease lists, a symptom restored, a trigger, treatment or associated disease added, or a
    sentence added to the description;
  - a proposal of the second pass (review_listed_symptoms.py), read from `proposed` itself:
    "split: <part>; <part>", or a single "hasBiomarker: ..." or "ARI_AssociatedDisease: ...".
    A part "<label> (ARIS:nnnnnnn)" or "<label> (new)" becomes a Symptom individual the disease
    lists, linked to that ARIS class (a new one from NEW_SYMPTOMS); a "hasBiomarker:" part a
    ClinicalBiomarker from BIOMARKERS; an "ARI_AssociatedDisease:" part an associated disease;
    a "no field:" part nothing. A part without a field of its own continues the field before it.
    The row's note can give the new symptoms a symptomDescription ("'exertional' becomes the
    symptomDescription", "... of each part", "... of Dizziness").

Every accepted row's individual, except a restored one, ends obsolete and listed by no disease: the
first pass found them so already, and a second-pass entry is replaced by what it splits into.

A heading's proposal applies to the entries it heads (the row's `after`): a stage or population
heading becomes their symptomDescription, a frequency heading their likelihood. Each changed disease
gets an ARI_ChangeLog line. A rerun finds everything applied and changes nothing. Run
tools/format-owl.sh on ontologies/ari_disease.owl and ontologies/ari_symptoms.owl afterwards, then
build_symptom_report.py and build_non_symptom_review.py.

Usage: python apply_non_symptom_review.py
"""
import collections, csv, datetime, hashlib, os, re, sys
import xml.etree.ElementTree as ET

from build_non_symptom_review import REVIEW
from build_symptom_report import ARI, ARI_BASE, DISEASE, NOT_A_SYMPTOM, OWL, RDF, RDFS, ROOT

sys.path.insert(0, os.path.join(ROOT, "notebook", "biomarker-concepts"))
from model import _declared_namespaces, _serialise  # noqa: E402

SYMPTOMS = os.path.join(ROOT, "ontologies", "ari_symptoms.owl")
ARIS = "http://www.aurint.org/ontologies/ari-symptoms#"
SKOS = "{http://www.w3.org/2004/02/skos/core#}"
OBO_IN_OWL = "{http://www.geneontology.org/formats/oboInOwl#}"
OBO = "http://purl.obolibrary.org/obo/"
CURATOR = "KrishnaTO"
LOG = "Report 13 review (ARI#162)"

# ARIS classes a restored symptom needs that ari_symptoms.owl lacks.
NEW_CLASSES = {
    "ARIS_0000766": dict(label="Post-exertional malaise", parent=ARIS + "ARIS_0000301",  # Malaise
                         exact=[OBO + "HP_0030973"],  # Postexertional symptom exacerbation
                         broad=[OBO + "SYMP_0019176"]),  # malaise: SYMP has no narrower term
}

# ARIS classes the second pass names "(new)": label -> (parent, exact matches, broad matches). The
# parent is an ARIS id, a SYMP id in ari_symp.owl, or the label of another class here. Matches are
# HPO terms (checked against hp.obo 2026-09-01) and SYMP terms the slice holds, so the slice does
# not change; a class with no SYMP match here takes its parent's as a broadMatch. A class gets the
# next free ARIS id when it is made.
NEW_SYMPTOMS = {
    "Abdominal fullness": ("ARIS_0000004", [], ["SYMP:0000188"]),
    "Abdominal tenderness": ("ARIS_0000530", [], ["SYMP:0020065"]),
    "Abnormal behavior during sleep": ("ARIS_0000485", ["HP:0025234"], []),
    "Abnormal eye movements": ("SYMP_0019163", ["HP:0000496"], []),
    "Agitation": ("ARIS_0000031", ["HP:0000713"], []),
    "Allodynia": ("ARIS_0000350", ["HP:0012533"], []),
    "Altered perception": ("SYMP_0000682", ["HP:5200216"], []),
    "Altered sweating": ("SYMP_0000488", ["HP:0040127"], []),
    "Anasarca": ("ARIS_0000163", ["HP:0012050", "SYMP:0000433"], []),
    "Apathy": ("ARIS_0000031", ["HP:0000741"], []),
    "Autonomic dysfunction": ("SYMP_0000480", ["HP:0012332"], []),
    "Cachexia": ("ARIS_0000582", ["HP:0004326", "SYMP:0000402"], []),
    "Catatonia": ("ARIS_0000009", [], []),
    "Central scotoma": ("ARIS_0000565", ["HP:0000603"], ["SYMP:0020009"]),
    "Cerebellar ataxia": ("ARIS_0000245", ["HP:0001251"], ["SYMP:0000005"]),
    "Chorea": ("ARIS_0000254", ["HP:0002072"], []),
    "Conjunctivitis": ("ARIS_0000174", ["HP:0000509", "SYMP:0000128"], []),
    "Cyanosis": ("ARIS_0000475", ["HP:0000961", "SYMP:0000537"], []),
    "Delirium": ("ARIS_0000098", ["HP:0031258"], []),
    "Derealization": ("SYMP_0000682", ["HP:5200218"], []),
    "Disinhibition": ("ARIS_0000031", ["HP:0000734"], []),
    "Dry, cracked lips": ("SYMP_0000386", ["HP:0040181"], []),
    "Dysesthesia": ("SYMP_0000745", ["HP:0012534"], ["SYMP:0000536"]),
    "Dystonia": ("ARIS_0000254", ["HP:0001332"], []),
    "Enlarged liver": ("SYMP_0000180", ["HP:0002240"], []),
    "Enlarged spleen": ("SYMP_0019141", ["HP:0001744"], []),
    "Exaggerated startle": ("ARIS_0000254", ["HP:0002267"], []),
    "Excess hair growth": ("ARIS_0000079", ["HP:0001007"], []),
    "Flank pain": ("ARIS_0000350", ["HP:0030157"], []),
    "Gastrointestinal dysmotility": ("SYMP_0000459", ["HP:0002579"], []),
    "Gastroparesis": ("Gastrointestinal dysmotility", ["HP:0002578"], []),
    "Hyperalgesia": ("ARIS_0000350", [], ["HP:0012534", "SYMP:0000300"]),
    "Hypersexuality": ("ARIS_0000031", ["HP:5200321"], []),
    "Intestinal pseudo-obstruction": ("Gastrointestinal dysmotility", ["HP:0004389"], []),
    "Laryngospasm": ("SYMP_0000385", ["HP:0025425"], []),
    "Lichenoid lesions": ("ARIS_0000275", ["HP:0031452"], []),
    "Limited eye movement": ("Abnormal eye movements", [], ["HP:0000496"]),
    "Maculopapular rash": ("ARIS_0000417", ["HP:0040186"], []),
    "Malabsorption": ("SYMP_0000459", ["HP:0002024"], []),
    "Mucosal blisters": ("ARIS_0000042", [], ["SYMP:0000009"]),
    "Mucosal erosions": ("SYMP_0000092", [], []),
    "Muscle fasciculations": ("SYMP_0000183", ["HP:0002380"], []),
    "Myoclonus": ("ARIS_0000254", ["HP:0001336"], []),
    "Myokymia": ("SYMP_0000183", ["HP:0002411"], []),
    "Nail pitting": ("ARIS_0000080", ["HP:0001803"], []),
    "Neck stiffness": ("ARIS_0000498", ["HP:0025258"], []),
    "Opsoclonus": ("Abnormal eye movements", ["HP:0010543"], []),
    "Oral mucosal erosions": ("Mucosal erosions", [], []),
    "Perioral tingling": ("ARIS_0000543", [], []),
    "Poikiloderma": ("ARIS_0000475", ["HP:0001029"], []),
    "Psoriasis-like rash": ("ARIS_0000417", ["HP:0003765"], []),
    "Pulmonary aspiration": ("SYMP_0000514", ["HP:0002835"], []),
    "Recurrent sinopulmonary infections": ("ARIS_0000424", ["HP:0005425"], []),
    "Red fingers or toes": ("ARIS_0000432", [], []),
    "Red lips": ("SYMP_0000386", [], []),
    "Reduced urine output": ("SYMP_0000486", ["HP:0100520"], []),
    "Rough nails": ("ARIS_0000080", ["HP:0030804"], []),
    "Sensory ataxia": ("ARIS_0000245", ["HP:0010871"], ["SYMP:0000005"]),
    "Shawl sign rash": ("ARIS_0000417", ["HP:0025535"], []),
    "Sleep apnea": ("ARIS_0000485", ["HP:0010535"], []),
    "Slow heartbeat": ("SYMP_0000287", ["HP:0001662", "SYMP:0000231"], []),
    "Status epilepticus": ("ARIS_0000454", ["HP:0002133"], []),
    "Stupor": ("ARIS_0000016", [], ["SYMP:0000482"]),
    "Swollen lymph nodes": ("SYMP_0019141", ["HP:0002716", "SYMP:0000521"], []),
    "Target lesions": ("ARIS_0000275", [], []),
    "Tenesmus": ("ARIS_0000057", ["HP:0012702", "SYMP:0000648"], []),
    "Tingling of tongue": ("ARIS_0000543", [], []),
    "Transient focal neurological deficits": ("SYMP_0000336", [], []),
    "Unrefreshing sleep": ("ARIS_0000485", ["HP:5200292"], []),
    "V-sign rash": ("ARIS_0000417", ["HP:0025536"], []),
    "Virilization": ("SYMP_0000196", [], []),
    "Warm, moist skin": ("ARIS_0000482", [], []),
    "White spots on nails": ("ARIS_0000080", ["HP:0001820"], []),
}

# (ARI ID, "hasBiomarker:" text of the proposal) -> (label: what is measured, rdfs:comment: the
# finding, markerType).
BIOMARKERS = {
    ("ARI:0001016", "low blood oxygen"): ("Blood oxygen", "Low blood oxygen (hypoxemic respiratory failure)", "Physiological"),
    ("ARI:0001022", "microangiopathic hemolytic anemia (schistocytes on blood smear)"):
        ("Peripheral blood smear", "Microangiopathic hemolytic anemia with fragmented schistocytes", "Cytological"),
    ("ARI:0001022", "low platelet count"): ("Platelet count", "Severe consumptive thrombocytopenia", "Cytological"),
    ("ARI:0001022", "high blood urea nitrogen and creatinine"):
        ("Blood urea nitrogen and creatinine", "High blood urea nitrogen and creatinine (acute renal failure, azotemia)", "Biochemical"),
    ("ARI:0001025", "low urine osmolality"): ("Urine osmolality", "Low urine osmolality (dilute urine)", "Biochemical"),
    ("ARI:0001025", "high serum sodium"): ("Serum sodium", "High serum sodium (hypernatremia) when fluid access is restricted", "Biochemical"),
    ("ARI:0001034", "low serum calcium"): ("Serum calcium", "Low serum calcium (hypocalcemia)", "Biochemical"),
    ("ARI:0001035", "secondary adrenal insufficiency"): ("Adrenal function tests", "Secondary adrenal insufficiency", "Biochemical"),
    ("ARI:0001035", "secondary hypothyroidism"): ("Thyroid function tests", "Secondary hypothyroidism", "Biochemical"),
    ("ARI:0001035", "hypogonadism"): ("Sex hormone levels", "Hypogonadism", "Biochemical"),
    ("ARI:0001038", "low blood cell counts"): ("Complete blood count", "Low blood cell counts", "Cytological"),
    ("ARI:0001070", "low serum immunoglobulins"): ("Serum immunoglobulins", "Low serum immunoglobulins (hypogammaglobulinemia)", "Biochemical"),
    ("ARI:0001075", "low serum immunoglobulins"): ("Serum immunoglobulins", "Low serum immunoglobulins (hypogammaglobulinemia)", "Biochemical"),
    ("ARI:0001102", "serum albumin <3.0 g/dL"): ("Serum albumin", "Severe hypoalbuminemia (serum albumin <3.0 g/dL)", "Biochemical"),
    ("ARI:0001102", "proteinuria >3.5 g/24h"): ("24-hour urine protein", "Nephrotic-range proteinuria (>3.5 g/24h)", "Biochemical"),
    ("ARI:0001102", "hyperlipidemia"): ("Serum lipids", "Hyperlipidemia", "Biochemical"),
    ("ARI:0001102", "lipiduria"): ("Urine lipids", "Lipiduria", "Biochemical"),
    ("ARI:0001105", "high liver transaminases"): ("Liver transaminases", "Marked elevation of liver transaminases (transaminitis)", "Biochemical"),
    ("ARI:0001113", "low blood glucose"):
        ("Blood glucose", "Recurrent, severe spontaneous hypoglycemia, mainly 2–4 hours after a meal or after exercise", "Biochemical"),
    ("ARI:0001114", "high blood glucose"):
        ("Blood glucose", "Severe, refractory hyperglycemia despite extreme doses of exogenous insulin (>1,000 U/day)", "Biochemical"),
    ("ARI:0001123", "low serum sodium"): ("Serum sodium", "Refractory hyponatremia (SIADH-like)", "Biochemical"),
    ("ARI:0001141", "cholestasis and high liver transaminases"):
        ("Liver function tests", "Transient neonatal cholestasis and elevated hepatic transaminases", "Biochemical"),
    ("ARI:0001141", "low platelet or neutrophil count"):
        ("Complete blood count", "Transient neonatal thrombocytopenia or neutropenia", "Cytological"),
    ("ARI:0001151", "intravascular hemolysis"): ("Hemolysis markers", "Acute severe intravascular hemolysis", "Biochemical"),
    ("ARI:0001165", "serum triglycerides >1,000–2,000 mg/dL"):
        ("Serum triglycerides", "Refractory extreme hypertriglyceridemia (>1,000–2,000 mg/dL) with lactescent/milky serum", "Biochemical"),
    ("ARI:0001215", "ketoacidosis"): ("Blood ketones and pH", "Fulminant ketoacidosis", "Biochemical"),
    ("ARI:0001220", "low serum albumin"): ("Serum albumin", "Severe hypoalbuminemia from protein-losing enteropathy", "Biochemical"),
    ("ARI:0001226", "microangiopathic hemolytic anemia (schistocytes on blood smear)"):
        ("Peripheral blood smear", "Microangiopathic hemolytic anemia with schistocytes on blood smear", "Cytological"),
    ("ARI:0001226", "low platelet count"): ("Platelet count", "Profound consumptive thrombocytopenia", "Cytological"),
    ("ARI:0001226", "azotemia"): ("Blood urea nitrogen and creatinine", "Azotemia", "Biochemical"),
    ("ARI:0001226", "proteinuria"): ("Urine protein", "Proteinuria", "Biochemical"),
    ("ARI:0001226", "hematuria"): ("Urine blood", "Hematuria", "Biochemical"),
}

# (ARI ID, associated disease of a proposal) -> the value to write, where it is not the name itself,
# or None where the disease already lists it under another wording.
ASSOCIATED = {
    ("ARI:0001105", "Autoimmune thyroiditis"): "Autoimmune thyroiditis (thyrotoxicosis followed by hypothyroidism)",
    ("ARI:0001105", "Autoimmune hypophysitis"): None,  # "Autoimmune colitis / hypophysitis"
    ("ARI:0001105", "Colitis"): None,  # "Autoimmune colitis / hypophysitis"
    ("ARI:0001106", "Type 1 diabetes mellitus"): None,  # "Type 1 diabetes (neonatal onset)"
    ("ARI:0001229", "Type 1 diabetes mellitus"): None,  # "Autoimmune endocrinopathies (Type 1 diabetes, ...)"
    ("ARI:0001229", "Immune thrombocytopenia"): None,  # "Autoimmune cytopenias (AIHA, ITP, autoimmune neutropenia)"
    ("ARI:0001229", "Autoimmune hemolytic anemia"): None,  # the same
    ("ARI:0001229", "Autoimmune neutropenia"): None,  # the same
    ("ARI:0001229", "Autoimmune enteropathy"): None,  # "Autoimmune enteropathy / early-onset inflammatory bowel disease"
    ("ARI:0001070", "Autoimmune enteropathy"): None,  # "Autoimmune enteropathy / colitis"
    ("ARI:0001153", "Obsessive-compulsive disorder"): None,  # "Obsessive-compulsive disorder (OCD)"
}

# Text a stage or population heading gives the entries under it, where it is not the heading less
# its colon.
HEADING_TEXT = {"Women:": "In women", "Men:": "In men"}

# (ARI ID, entry) -> what already holds the content: ("comment", text in rdfs:comment),
# ("biomarker", its rdfs:comment), ("antibody",), ("trigger", label), ("associated", value),
# ("parent", ARI ID of a disease whose hasParentDisease must name this one).
HELD = {
    ("ARI:0001001", "Arises in younger individuals, usually under the age of 70 years"):
        [("comment", "arises in younger individuals, usually under the age of 70")],
    ("ARI:0001001", "Has prominent involvement of the head and neck"):
        [("comment", "prominent involvement of the head and neck")],
    ("ARI:0001001", "Involves mucous membranes"): [("comment", "skin and mucus membranes")],
    ("ARI:0001016", "Clinically amyopathic presentation / minimal muscle weakness"):
        [("comment", "clinically amyopathic presentation with minimal muscle weakness")],
    ("ARI:0001022", "Antecedent gastroenteritis or upper respiratory prodrome"):
        [("trigger", "Viral gastroenteritis or respiratory infections")],
    ("ARI:0001036", "Temporal association with adjuvant/foreign material exposure"):
        [("trigger", "Aluminum adjuvants in vaccines"), ("trigger", "Silicone breast implants")],
    ("ARI:0001039", "Extreme elevation of serum creatine kinase (>10–50× ULN)"):
        [("biomarker", "Extreme elevation of serum creatine kinase (>10–50× ULN)")],
    ("ARI:0001039", "Absence of extramuscular systemic manifestations"):
        [("comment", "no extramuscular systemic manifestations")],
    ("ARI:0001043", "Symptoms can be similar to pancreatic cancer"):
        [("comment", "often mistaken for pancreatic cancer")],
    ("ARI:0001050", "See: autoimmune urticaria and autoimmune angioedema."):
        [("parent", "ARI:0001023"), ("parent", "ARI:0001049")],
    ("ARI:0001050", 'See: <a href="/disease_profile?disease=autoimmune-urticaria">autoimmune urticaria</a>'
                    ' and <a href="/disease_profile?disease=autoimmune-angioedema">autoimmune angioedema</a>.'):
        [("parent", "ARI:0001023"), ("parent", "ARI:0001049")],
    ("ARI:0001057", "Flare/remission pattern to symptoms"): [("comment", "flare and remission pattern")],
    ("ARI:0001058", "Active systemic lupus erythematosus manifestations"):
        [("associated", "Systemic lupus erythematosus (definitive)")],
    ("ARI:0001094", "Severely abnormal post-coital test (poor sperm motility and survival in cervical mucus)"):
        [("biomarker", "Severely abnormal post-coital test (poor sperm motility and survival in cervical mucus)")],
    ("ARI:0001113", "Spontaneous clinical remission within 3–6 months"):
        [("comment", "spontaneous clinical remission within 3–6 months")],
    ("ARI:0001114", "Concomitant systemic autoimmune disease (SLE, Sjögren's)"):
        [("associated", "Systemic lupus erythematosus (present in >50% of Type B patients)"),
         ("associated", "Sjogren's syndrome")],
    ("ARI:0001151", "Donath-Landsteiner biphasic hemolysin antibody positivity"): [("antibody",)],
    ("ARI:0001164", "Absence of orthostatic hypotension"): [("comment", "without orthostatic hypotension")],
    ("ARI:0001191", "Normal motor examination and preserved deep tendon reflexes"):
        [("comment", "Motor examination and deep tendon reflexes are normal")],
    ("ARI:0001219", "Asymptomatic presentation prior to dissection or rupture"):
        [("comment", "no symptoms before dissection or rupture")],
    ("ARI:0001227", "Failure of cervical mucus penetration on postcoital testing"):
        [("biomarker", "Failure of cervical mucus penetration on postcoital testing")],
    ("ARI:0001227", "Spontaneous macroscopic or microscopic sperm agglutination in ejaculate"):
        [("biomarker", "Spontaneous macroscopic or microscopic sperm agglutination in ejaculate")],
    ("ARI:0001227", "Markedly decreased progressive sperm forward motility"):
        [("biomarker", "Markedly decreased progressive sperm forward motility")],
    ("ARI:0001228", "Completely normal cognition, sleep, and mood between distinct episodes"):
        [("comment", "completely normal between episodes")],
    ("ARI:0001078", "Sensitivity to gluten"): [("trigger", "Ingestion of dietary gluten (wheat, barley, rye)")],
    ("ARI:0001229", "Early-onset multi-organ autoimmunity starting in infancy/childhood"):
        [("comment", "present in early childhood with multiorgan autoimmunity")],
}

# (ARI ID, entry) -> [edit]: ("describe", text, [entry labels]), ("restore", ARIS id),
# ("trigger", label), ("treatment", label, description), ("associated", value),
# ("comment", sentence to add).
EDITS = {
    ("ARI:0001001", "Healing with minimal scarring"):
        [("describe", "Heals with minimal scarring", ["Widespread blisters that are not localized to trauma-prone sites"])],
    ("ARI:0001049", "Symptoms can flare with triggers such as heat, exercise and stress"):
        [("trigger", "Exercise")],  # heat and stress are held already, under their own triggers
    ("ARI:0001049", "Symptoms persist for more than 6 weeks and recur frequently and unexpectedly"):
        [("comment", "Symptoms recur frequently and unexpectedly.")],  # the 6 weeks is held already
    ("ARI:0001062", "Symptoms worsen after physical or mental activity"): [("restore", "ARIS_0000766")],
    ("ARI:0001076", "Symptoms worsen in sunlight"): [("restore", "ARIS_0000478")],
    ("ARI:0001086", "No response to gastroesophageal reflux disease (gerd) medication"):
        [("treatment", "Gastroesophageal reflux disease medication", "Symptoms do not respond to it")],
    ("ARI:0001087", "Temporary"): [("describe", "Temporary", ["Confusion"])],
    ("ARI:0001154", "Does not cause mouth blisters"):
        [("describe", "Does not cause mouth blisters",
          ["Causes blisters on the chest, back and shoulders", "Itchy blisters"])],
    ("ARI:0001184", "Near sites of irritation"):
        [("describe", "Near sites of irritation", ["Firm bumps of tissue under the skin on your arms"])],
    ("ARI:0001057", "In childhood-onset bullous pemphigoid associated with vaccination, the bullous lesions "
                    "predominantly affect the palms, soles, and face"):
        [("describe", "In childhood-onset disease after vaccination, mainly on the palms, soles and face",
          ["Blisters in infants"])],
    ("ARI:0001202", "Very high risk of internal malignancy within 3 years of diagnosis"):
        [("associated", "Internal malignancy (very high risk within 3 years of diagnosis)")],
    ("ARI:0001224", "Refractoriness to IVIG with high response rate to rituximab"):
        [("treatment", "Rituximab", "High response rate"),
         ("treatment", "Intravenous immunoglobulin", "80–90% of patients are refractory to it")],
}

# Decisions other than "accept". The curator's answers (2026-12-02): an examination finding to
# "re-search for symptom" stays a symptom unless SYMP or HPO has a symptom for it; every one already
# links to one (rdfs:subClassOf / skos match), so all stay listed. "symptom too broad" ("Mental
# disorders") stays too, as the source names nothing more specific. A "category system" entry names a
# body system, not a symptom, and is unlisted like the body-system headings.
KEPT = {"re-search for symptom", "symptom too broad"}
CATEGORY = "category system"
NOTHING = re.compile(r"^(drop|no field|check the source)")
STAGE_OR_POPULATION = re.compile(r"^qualifier: note the (stage|population) in symptomDescription of the entries under it$")
FREQUENCY = "qualifier: set likelihood of the entries under it"
SYMPTOM_IRI = re.compile(r"#Sym_(\d{7})_\d+$")
FIELD = re.compile(r"^(hasBiomarker|ARI_AssociatedDisease|no field): ?(.*)$")
SYMPTOM_PART = re.compile(r"^(.+) \((ARIS:\d{7}|new)\)$")
ARI_ID_SUFFIX = re.compile(r" \(ARI:\d{7}\)$")
DESCRIPTION = re.compile(r"'([^']+)' becomes the symptomDescription(?: of (.+))?$")


def local_id(prefix, *parts):
    """A stable id in the app's form, <prefix>_<8 hex>, from the parts it is made for."""
    return f"{prefix}_{hashlib.sha1('|'.join(parts).encode()).hexdigest()[:8]}"


class Record:
    """ari_disease.owl and ari_symptoms.owl, with the lookups the edits need."""

    def __init__(self):
        self.disease_ns, self.symptoms_ns = _declared_namespaces(DISEASE), _declared_namespaces(SYMPTOMS)
        self.root = ET.parse(DISEASE).getroot()
        self.symptoms = ET.parse(SYMPTOMS).getroot()
        self.by_iri = {el.get(RDF + "about"): el for el in self.root if el.get(RDF + "about")}
        self.diseases = {el.findtext(ARI + "ARI_ID"): el for el in self.root if el.findtext(ARI + "ARI_ID")}
        self.symptom = collections.defaultdict(list)  # (ARI ID, casefolded label) -> [individual]
        for ind in self.root.findall(OWL + "NamedIndividual"):
            m = SYMPTOM_IRI.search(ind.get(RDF + "about"))
            if m and ind.findtext(RDFS + "label"):
                self.symptom[f"ARI:{m.group(1)}", ind.findtext(RDFS + "label").strip().casefold()].append(ind)
        self.classes = {el.get(RDF + "about"): el for el in self.symptoms.findall(OWL + "Class")}
        self.class_by_label = {el.findtext(RDFS + "label"): el for el in self.classes.values()}
        self.next_symptom = 1 + max(int(iri.rsplit("_", 1)[1]) for iri in self.by_iri if SYMPTOM_IRI.search(iri))
        self.changed = collections.defaultdict(list)  # ARI ID -> [what changed]

    def linked(self, ari_id, prop):
        return [self.by_iri[ref.get(RDF + "resource")] for ref in self.diseases[ari_id].findall(ARI + prop)]

    def entry(self, ari_id, label):
        found = self.symptom[ari_id, label.strip().casefold()]
        if len(found) != 1:
            raise SystemExit(f"{ari_id} {label!r}: {len(found)} Symptom individuals carry this label")
        return found[0]

    def save(self):
        for path, root, declared in ((DISEASE, self.root, self.disease_ns), (SYMPTOMS, self.symptoms, self.symptoms_ns)):
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(_serialise(root, declared))


def check_held(rec, ari_id, entry, held):
    disease = rec.diseases[ari_id]
    for kind, *value in held:
        if kind == "comment":
            ok = any(value[0] in (c.text or "") for c in disease.findall(RDFS + "comment"))
        elif kind == "biomarker":
            ok = any(m.findtext(RDFS + "comment") == value[0] for m in rec.linked(ari_id, "hasBiomarker"))
        elif kind == "antibody":
            ok = bool(rec.linked(ari_id, "hasAntibody"))
        elif kind == "trigger":
            ok = any(t.findtext(RDFS + "label") == value[0] for t in rec.linked(ari_id, "hasEnvironmentalTrigger"))
        elif kind == "associated":
            ok = value[0] in [c.text for c in disease.findall(ARI + "ARI_AssociatedDisease")]
        elif kind == "parent":
            ok = disease.get(RDF + "about") in [r.get(RDF + "resource")
                                                for r in rec.diseases[value[0]].findall(ARI + "hasParentDisease")]
        else:
            raise SystemExit(f"unknown held kind {kind!r}")
        if not ok:
            raise SystemExit(f"{ari_id} {entry!r}: the record does not hold {kind} {value}")


def describe(rec, ari_id, text, labels, prop="symptomDescription"):
    for label in labels:
        ind = rec.entry(ari_id, label)
        values = [el.text for el in ind.findall(ARI + prop)]
        if values == [text]:
            continue
        if values:
            raise SystemExit(f"{ind.get(RDF + 'about')} already has {prop} {values}, not {text!r}")
        ET.SubElement(ind, ARI + prop).text = text
        rec.changed[ari_id].append(f"{prop} of '{label}' set to '{text}'")


def ensure_class(rec, aris_id):
    iri = ARIS + aris_id
    if iri in rec.classes or aris_id not in NEW_CLASSES:
        return
    spec = NEW_CLASSES[aris_id]
    cls = ET.SubElement(rec.symptoms, OWL + "Class", {RDF + "about": iri})
    ET.SubElement(cls, RDFS + "subClassOf", {RDF + "resource": spec["parent"]})
    ET.SubElement(cls, OBO_IN_OWL + "id").text = aris_id.replace("_", ":")
    ET.SubElement(cls, RDFS + "label").text = spec["label"]
    for match in spec["exact"]:
        ET.SubElement(cls, SKOS + "exactMatch", {RDF + "resource": match})
    for match in spec["broad"]:
        ET.SubElement(cls, SKOS + "broadMatch", {RDF + "resource": match})
    rec.classes[iri] = cls


def restore(rec, ari_id, entry, aris_id):
    ensure_class(rec, aris_id)
    cls = rec.classes.get(ARIS + aris_id)
    if cls is None:
        raise SystemExit(f"{aris_id} is not a class in {os.path.relpath(SYMPTOMS, ROOT)}")
    ind = rec.entry(ari_id, entry)
    iri = ind.get(RDF + "about")
    names = [cls.findtext(RDFS + "label")] + [el.text for el in cls.findall(SKOS + "altLabel")]
    if entry not in names:
        ET.SubElement(cls, SKOS + "altLabel").text = entry
    for el in ind.findall(ARI + "ARI_NoConcept"):
        if el.text != NOT_A_SYMPTOM:
            raise SystemExit(f"{iri} has ARI_NoConcept {el.text!r}")
        ind.remove(el)
    for el in ind.findall(ARI + "ARI_Obsolete"):
        el.text = "false"
    if ind.find(ARI + "sharedConcept") is None:
        ET.SubElement(ind, ARI + "sharedConcept", {RDF + "resource": cls.get(RDF + "about")})
    disease = rec.diseases[ari_id]
    if iri not in [r.get(RDF + "resource") for r in disease.findall(ARI + "hasSymptom")]:
        ET.SubElement(disease, ARI + "hasSymptom", {RDF + "resource": iri})
        rec.changed[ari_id].append(f"Restored symptom '{entry}' ({aris_id.replace('_', ':')})")


def add_item(rec, ari_id, prop, cls, prefix, label, fields=()):
    disease = rec.diseases[ari_id]
    if any(el.findtext(RDFS + "label") == label for el in rec.linked(ari_id, prop)):
        return
    iri = ARI_BASE + local_id(prefix, ari_id, label)
    if iri in rec.by_iri:
        raise SystemExit(f"{iri} exists but {ari_id} does not list it")
    ind = ET.SubElement(rec.root, OWL + "NamedIndividual", {RDF + "about": iri})
    ET.SubElement(ind, RDF + "type", {RDF + "resource": ARI_BASE + cls})
    for name, value in fields:
        ET.SubElement(ind, ARI + name).text = value
    ET.SubElement(ind, ARI + "ARI_Obsolete").text = "false"
    ET.SubElement(ind, RDFS + "label").text = label
    ET.SubElement(disease, ARI + prop, {RDF + "resource": iri})
    rec.by_iri[iri] = ind
    rec.changed[ari_id].append(f"Added {cls}: {label}")


def ensure_symptom_class(rec, label):
    """The ARIS class labelled `label`, made from NEW_SYMPTOMS if ari_symptoms.owl lacks it."""
    if label in rec.class_by_label:
        return rec.class_by_label[label]
    if label not in NEW_SYMPTOMS:
        raise SystemExit(f"no ARIS class is labelled {label!r} and NEW_SYMPTOMS does not define it")
    parent, exact, broad = NEW_SYMPTOMS[label]
    if parent.startswith("ARIS_"):
        parents = [ARIS + parent]
    elif parent.startswith("SYMP_"):
        parents = [OBO + parent, ARI_BASE + "Symptom"]
    else:
        parents = [ensure_symptom_class(rec, parent).get(RDF + "about")]
    if not any(curie.startswith("SYMP:") for curie in exact + broad):
        # Report 4 needs a SYMP match on every class: the nearest is the parent's.
        broad = broad + [symp_of(rec, parents[0])]
    number = 1 + max(int(iri.rsplit("_", 1)[1]) for iri in rec.classes)
    aris_id = f"ARIS_{number:07d}"
    cls = ET.SubElement(rec.symptoms, OWL + "Class", {RDF + "about": ARIS + aris_id})
    for iri in parents:
        ET.SubElement(cls, RDFS + "subClassOf", {RDF + "resource": iri})
    ET.SubElement(cls, OBO_IN_OWL + "id").text = aris_id.replace("_", ":")
    ET.SubElement(cls, RDFS + "label").text = label
    for tag, curies in ((SKOS + "exactMatch", exact), (SKOS + "broadMatch", broad)):
        for curie in curies:
            ET.SubElement(cls, tag, {RDF + "resource": OBO + curie.replace(":", "_")})
    rec.classes[ARIS + aris_id] = cls
    rec.class_by_label[label] = cls
    return cls


def symp_of(rec, iri):
    """The SYMP CURIE a parent stands for: itself, or an ARIS class's SYMP match."""
    if iri.startswith(OBO + "SYMP_"):
        return iri[len(OBO):].replace("_", ":")
    cls = rec.classes[iri]
    for tag in (SKOS + "exactMatch", SKOS + "broadMatch"):
        for el in cls.findall(tag):
            if el.get(RDF + "resource").startswith(OBO + "SYMP_"):
                return el.get(RDF + "resource")[len(OBO):].replace("_", ":")
    raise SystemExit(f"{iri} has no SYMP match")


def add_symptom(rec, ari_id, label, aris, likelihood, description):
    """List `label` on the disease, linked to ARIS class `aris` ("new": the class of that label),
    unless the disease already lists a symptom of that class."""
    if aris == "new":
        cls = ensure_symptom_class(rec, label)
    else:
        cls = rec.classes.get(ARIS + aris.replace(":", "_"))
        if cls is None:
            raise SystemExit(f"{aris} is not a class in {os.path.relpath(SYMPTOMS, ROOT)}")
    concept = cls.get(RDF + "about")
    disease = rec.diseases[ari_id]
    for ref in disease.findall(ARI + "hasSymptom"):
        ind = rec.by_iri[ref.get(RDF + "resource")]
        linked = ind.find(ARI + "sharedConcept")
        if linked is not None and linked.get(RDF + "resource") == concept:
            return
    names = [cls.findtext(RDFS + "label")] + [el.text for el in cls.findall(SKOS + "altLabel")]
    if label not in names:
        ET.SubElement(cls, SKOS + "altLabel").text = label
    iri = f"{ARI_BASE}Sym_{ari_id[4:]}_{rec.next_symptom}"
    rec.next_symptom += 1
    ind = ET.SubElement(rec.root, OWL + "NamedIndividual", {RDF + "about": iri})
    ET.SubElement(ind, RDF + "type", {RDF + "resource": ARI_BASE + "Symptom"})
    if likelihood:
        ET.SubElement(ind, ARI + "likelihood").text = likelihood
    if description:
        ET.SubElement(ind, ARI + "symptomDescription").text = description
    ET.SubElement(ind, ARI + "ARI_Obsolete").text = "false"
    ET.SubElement(ind, ARI + "sharedConcept", {RDF + "resource": concept})
    ET.SubElement(ind, RDFS + "label").text = label
    ET.SubElement(disease, ARI + "hasSymptom", {RDF + "resource": iri})
    rec.by_iri[iri] = ind
    rec.symptom[ari_id, label.casefold()].append(ind)
    rec.changed[ari_id].append(f"Added symptom '{label}' ({cls.findtext(OBO_IN_OWL + 'id')})")


def add_biomarker(rec, ari_id, text):
    if (ari_id, text) not in BIOMARKERS:
        raise SystemExit(f"{ari_id} hasBiomarker {text!r}: BIOMARKERS does not define it")
    label, comment, marker_type = BIOMARKERS[ari_id, text]
    if any(el.findtext(RDFS + "label") == label and el.findtext(RDFS + "comment") == comment
           for el in rec.linked(ari_id, "hasBiomarker")):
        return
    iri = ARI_BASE + local_id("Mark", ari_id, label, comment)
    if iri in rec.by_iri:
        raise SystemExit(f"{iri} exists but {ari_id} does not list it")
    ind = ET.SubElement(rec.root, OWL + "NamedIndividual", {RDF + "about": iri})
    ET.SubElement(ind, RDF + "type", {RDF + "resource": ARI_BASE + "ClinicalBiomarker"})
    ET.SubElement(ind, ARI + "markerType").text = marker_type
    ET.SubElement(ind, ARI + "ARI_Obsolete").text = "false"
    ET.SubElement(ind, RDFS + "comment").text = comment
    ET.SubElement(ind, RDFS + "label").text = label
    ET.SubElement(rec.diseases[ari_id], ARI + "hasBiomarker", {RDF + "resource": iri})
    rec.by_iri[iri] = ind
    rec.changed[ari_id].append(f"Added ClinicalBiomarker: {label} ({comment})")


def add_associated(rec, ari_id, name):
    name = ARI_ID_SUFFIX.sub("", name)
    name = name[0].upper() + name[1:]
    value = ASSOCIATED.get((ari_id, name), name)
    disease = rec.diseases[ari_id]
    if value is None or value in [c.text for c in disease.findall(ARI + "ARI_AssociatedDisease")]:
        return
    ET.SubElement(disease, ARI + "ARI_AssociatedDisease").text = value
    rec.changed[ari_id].append(f"Added associated disease: {value}")


def proposal_parts(proposed):
    """[(field, value)] of a second-pass proposal; field "symptom" has value (label, ARIS id or "new")."""
    parts, field = [], None
    for part in proposed.removeprefix("split: ").split("; "):
        m = FIELD.match(part)
        if m:
            field = m.group(1)
            parts.append((field, m.group(2)))
        elif SYMPTOM_PART.match(part):
            field = None
            parts.append(("symptom", SYMPTOM_PART.match(part).groups()))
        elif field:
            parts.append((field, part))
        else:
            raise SystemExit(f"cannot read part {part!r} of proposal {proposed!r}")
    return parts


def apply_parts(rec, row):
    ari_id = row["ari_id"]
    m = DESCRIPTION.search(row["note"])
    text, target = (m.group(1)[0].upper() + m.group(1)[1:], m.group(2)) if m else (None, None)
    for field, value in proposal_parts(row["proposed"]):
        if field == "symptom":
            label, aris = value
            described = text if target in (None, "each part", label) else None
            add_symptom(rec, ari_id, label, aris, row["likelihood"], described)
        elif field == "hasBiomarker":
            add_biomarker(rec, ari_id, value)
        elif field == "ARI_AssociatedDisease":
            add_associated(rec, ari_id, value)


def keep(rec, ari_id, individual):
    """Check the Symptom individual is still listed and links to a SYMP or HPO term."""
    iri = ARI_BASE + individual
    if iri not in [r.get(RDF + "resource") for r in rec.diseases[ari_id].findall(ARI + "hasSymptom")]:
        raise SystemExit(f"{individual} is to stay a symptom but {ari_id} does not list it")
    cls = rec.classes[rec.by_iri[iri].find(ARI + "sharedConcept").get(RDF + "resource")]
    links = [el.get(RDF + "resource") for tag in (RDFS + "subClassOf", SKOS + "exactMatch", SKOS + "broadMatch")
             for el in cls.findall(tag)]
    if not any(link.startswith(OBO) for link in links):
        raise SystemExit(f"{individual}: its class {cls.get(RDF + 'about')} links to no SYMP or HPO term")


def retire(rec, ari_id, individual):
    """Unlist the Symptom individual and mark it obsolete."""
    iri = ARI_BASE + individual
    ind = rec.by_iri[iri]
    for d, el in rec.diseases.items():
        for ref in el.findall(ARI + "hasSymptom"):
            if ref.get(RDF + "resource") == iri:
                el.remove(ref)
                rec.changed[d].append(f"Removed symptom '{ind.findtext(RDFS + 'label')}'")
    for el in ind.findall(ARI + "ARI_Obsolete"):
        el.text = "true"


def apply_edit(rec, ari_id, entry, edit):
    kind, *args = edit
    disease = rec.diseases[ari_id]
    if kind == "describe":
        describe(rec, ari_id, args[0], args[1])
    elif kind == "restore":
        restore(rec, ari_id, entry, args[0])
    elif kind == "trigger":
        add_item(rec, ari_id, "hasEnvironmentalTrigger", "EnvironmentalFactor", "Env", args[0])
    elif kind == "treatment":
        add_item(rec, ari_id, "hasTreatment", "Treatment", "Tx", args[0], [("treatmentDescription", args[1])])
    elif kind == "associated":
        if args[0] not in [c.text for c in disease.findall(ARI + "ARI_AssociatedDisease")]:
            ET.SubElement(disease, ARI + "ARI_AssociatedDisease").text = args[0]
            rec.changed[ari_id].append(f"Added associated disease: {args[0]}")
    elif kind == "comment":
        comments = disease.findall(RDFS + "comment")
        if len(comments) != 1:
            raise SystemExit(f"{ari_id} has {len(comments)} descriptions")
        if args[0] not in comments[0].text:
            comments[0].text = comments[0].text.rstrip() + " " + args[0]
            rec.changed[ari_id].append(f"Description: added '{args[0]}'")
    else:
        raise SystemExit(f"unknown edit {kind!r}")


def main():
    with open(REVIEW, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, dialect="excel-tab"))
    rec = Record()
    handled = set()
    for row in rows:
        ari_id, entry, proposed = row["ari_id"], row["entry"], row["proposed"]
        if row["decision"] in KEPT:
            keep(rec, ari_id, row["individual"])
            continue
        if row["decision"] == CATEGORY:
            retire(rec, ari_id, row["individual"])
            continue
        if row["decision"] != "accept":
            raise SystemExit(f"{ari_id} {entry!r}: no rule applies decision {row['decision']!r}")
        key = (ari_id, entry)
        # Unlist the entry first, so a part that shares its class is still added.
        if row["individual"] and not any(edit[0] == "restore" for edit in EDITS.get(key, [])):
            retire(rec, ari_id, row["individual"])
        if key in EDITS:
            for edit in EDITS[key]:
                apply_edit(rec, ari_id, entry, edit)
        elif key in HELD:
            check_held(rec, ari_id, entry, HELD[key])
        elif proposed.startswith("split: ") or FIELD.match(proposed):
            apply_parts(rec, row)
        elif STAGE_OR_POPULATION.match(proposed):
            text = HEADING_TEXT.get(entry, entry.rstrip(":"))
            describe(rec, ari_id, text, row["after"].split("; "))
        elif proposed == FREQUENCY:
            describe(rec, ari_id, entry.rstrip(":"), row["after"].split("; "), prop="likelihood")
        elif not NOTHING.match(proposed):
            raise SystemExit(f"{ari_id} {entry!r}: no rule applies proposal {proposed!r}")
        handled.add(key)
    unused = (set(EDITS) | set(HELD)) - handled
    if unused:
        raise SystemExit(f"Rules for rows not accepted in report 13: {sorted(unused)}")

    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S+00:00")
    for ari_id, changes in rec.changed.items():
        ET.SubElement(rec.diseases[ari_id], ARI + "ARI_ChangeLog").text = f"{now} | {CURATOR} | {LOG}: {'; '.join(changes)}"
    rec.save()
    print(f"{len(handled)} accepted rows; changed {sum(map(len, rec.changed.values()))} things on "
          f"{len(rec.changed)} diseases")
    for ari_id, changes in sorted(rec.changed.items()):
        for change in changes:
            print(f"  {ari_id} {change}")


if __name__ == "__main__":
    main()
