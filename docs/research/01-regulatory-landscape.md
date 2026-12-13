# 01 — Regulatory landscape and FDA predicate rules

Which regimes bind Contoso Health Partners, which we adopt voluntarily, and what each one forces on
the architecture.

**Who consumes this:**

| Consumer | What it takes from here |
|---|---|
| **Act 3.1** — PHI scoping | §*Why all of it is PHI* — the two independent legs that foreclose scoping down |
| **Act 3.3** — applicability analysis | All of it. This doc *is* the input; 3.3 is the signed conclusion |
| **Act 3.4** — control matrix | The §-level citations in both halves become matrix columns |
| **Act 4.1–4.2** — buy vs build | BAA availability per tier; the PHI boundary |
| **Act 6** — audit and retention | §11.10(e), and the predicate that sets the retention floor |
| **Interlude I** — *The framework with no instructions* | §*The instructional gap* |
| **Interlude II** — *What a "citation" actually is* | The citation discipline demonstrated here |

**Standing rule for this doc:** every regulatory claim carries a section-level citation or is
marked 🔍 unverified. A paraphrase of a regulation is not a citation of it. Secondary sources are
labelled as such and never stand in for the CFR text.

---

## Regulatory landscape (verified 2026-09-10)

Established early because it drives every downstream design decision — and because two items in
the original brief needed correcting.

### Corrections to the brief

- *
- **Part 11 and Annex 11 may not actually bind us.** Part 11 applies to records an FDA-regulated
  entity must keep under a *predicate rule* (drugs, devices, biologics, clinical trials). EU
  Annex 11 is EU **GMP** — manufacturing. A care-delivery org is squarely under HIPAA and
  probably neither of the others. **Act 3.3 does an honest applicability analysis.** We will still
  engineer to Part 11 and Annex 11 because they are the strictest audit-trail and data-integrity
  bar available, and clearing them makes HIPAA straightforward — but we will state plainly which
  controls are *required* versus *voluntarily adopted*. Claiming compliance you don't have is its
  own liability.

### What actually applies

| Regime | Status | What it forces on us |
|---|---|---|
| **HIPAA Security Rule** (45 CFR 164 Subpart C) | In force | Access control, unique user ID, automatic logoff, encryption (currently *addressable*), audit controls, integrity, transmission security |
| **HIPAA Privacy / Breach Notification** | In force | Minimum necessary, accounting of disclosures, 60-day breach notice |
| **HIPAA Security Rule NPRM** | **Proposed, not final.** Published 2025-01-06; comments closed 2025-03-07; OMB targets ~July 2027. Current rule remains in effect. | Would make **MFA mandatory** and **encryption at rest and in transit mandatory** (removing "addressable"), plus asset inventory and network mapping. **We build to this now** — it is where the puck is going, and good practice regardless. |
| **HITECH** | In force | Business-associate liability, breach economics |
| **21 CFR Part 11** | Applicability TBD (Act 3.3) | §11.10(e) secure, computer-generated, time-stamped audit trails that never obscure prior values; §11.10(d) access limited to authorized individuals; §11.300 password/ID controls; Subpart C electronic signatures |
| **EU GMP Annex 11** | Applicability TBD. **Draft revision published 2025-07-07**, consultation closed 2025-10-07, final expected mid-2026. | Grows 5 → 19 pages, 17 chapters. First time **cybersecurity is a core GMP requirement** (~20 subsections). New identity-and-access-management chapter, ~10 subsections on audit trails, cloud services explicitly in scope, supplier and contract obligations. Companion **new Annex 22 (AI)** limits GMP-critical AI to static deterministic models. Directly relevant to us. |
| **ALCOA+** | Guidance, universally expected | **A**ttributable, **L**egible, **C**ontemporaneous, **O**riginal, **A**ccurate, plus **C**omplete, **C**onsistent, **E**nduring, **A**vailable |
| **GDPR** | If any EU data subjects | Lawful basis, DSARs, erasure, residency, processor DPA |
| **NIST SP 800-63B** | Not law; the reference standard | Authenticator assurance levels — what "MFA" concretely means |
| **42 CFR Part 2**, state law (CCPA/CPRA, TX HB 300) | Situational | Substance-use records, state privacy overlays |

### Why all of it is PHI

*(Established 2026-09-11. This governs Act 3.1 and every scoping argument after it.)*

**The identity model, stated precisely** *(corrected 2026-09-11 — an earlier draft of this section
had patients holding accounts. They do not.)*:

| Table | Who | Classification |
|---|---|---|
| **Users** | App users: Contoso internal staff **and external healthcare-partner staff** | **Confidential, not PHI.** No protected-individual data lives here |
| **Customers** | The protected individuals themselves — patients | **Strictly PHI** |

Patients are the *subjects* of the data, not *users* of the systems. With that settled, the
scoping move every team reaches for is still foreclosed, on two independent legs, either
sufficient:

1. **The association is the health information.** PHI is individually identifiable information
   relating to health status, the **provision of health care**, or payment for it, held by a
   covered entity. For a care-delivery org, the fact that a named person is a patient *of a
   specialty care organization* is itself information about the provision of care. There is no
   neutral demographics table inside a covered entity's patient system — the record's existence
   is the disclosure.

2. **The cross-app reference IDs are linking identifiers.** Safe Harbor de-identification
   (§164.514(b)(2)) requires removing 18 identifiers, among them *any other unique identifying
   number, characteristic, or code*, and separately bars re-identification codes derived from the
   data. 🔍 **R15** A `patient_id` in `caretasks` that joins to `patient-directory` **is** such an
   identifier. `caretasks` cannot be scoped out for holding no clinical fields; it holds a pointer
   into a PHI system, and the pointer is the identifier. The same applies to `referral-intake`.

**Two user populations, and the harder split is not the obvious one.** The Users table mixes
**internal staff** with **external healthcare-partner staff** — people employed by organizations
Contoso does not control. That is materially harder than a staff/consumer split:

- **No HR feed for partner employees — and this is a different *kind* of failure.** 🏛 Internal
  deprovisioning is a **process failure**: you had the information and fumbled it. That is the
  2008 story in Act 3.2, and in principle a good runbook, a central directory, and a checklist
  fix it. Partner deprovisioning is an **information failure**: the event happens inside an
  organization that has no obligation to tell you, and you may not learn of it for years. **No
  amount of discipline reaches it.** Only architecture does:
  - **Federation** is the real answer — the partner authenticates against their own IdP, so their
    offboarding propagates to you for free, because you never held the credential. (Act 5.1)
  - **Time-bounded access** that expires by default rather than persisting until revoked, for the
    smaller partners who have no IdP to federate with. (Act 5.7)
  - **Access recertification** — periodic re-attestation *by the partner*, which converts an
    unanswerable question into a scheduled one. (Act 8.3)

  📝 That progression — a control you cannot fix with care, only with design — is the strongest
  argument for the Act 5 work anywhere in the project.
- **Delegated administration** becomes a genuine requirement — who creates and removes partner
  accounts, under whose authority, with what evidence.
- **Minimum necessary across an organizational boundary** — a partner's staff should see only the
  patients attached to their own referrals. A cleaner and more forceful case for Act 5.8 than a
  purely internal one.
- **One policy for two risk profiles.** Naive state: partner staff and internal coordinators share
  the same flow, the same MFA posture (none), the same session length, the same recovery path.
- **`referral-intake`'s `FIRST_SUPERUSER`** sits in this table alongside everyone else.

**Consequences, which run through the whole plan:**
- **Act 3.1 collapses in an instructive way.** 📝 The expected finding is *"good, we can scope down
  — only the Rolodex is really in scope."* The analysis destroys that hope and the three buckets
  turn out to be one. That is the moment that feeds 3.4.
- **Act 2.5 is worse than labeled.** Nightly prod restores put **PHI**, not PII, onto unmanaged
  developer endpoints.
- **The Coordinator Console (2.7) joins three PHI systems**, not one plus two auxiliaries.
- **For Contoso, Azure is a business associate across the entire estate** — so every service
  touching any of the three must be BAA-covered, which widens 🔍 **R3** considerably for Acts 6–7.
  *(This does not change our own position: our data is synthetic, so no BAA is required for
  anything we deploy.)*

### The instructional gap

**Every regime above is deliberately technology-neutral, and they are neutral in overlapping ways
that leave a hole exactly where the engineering cost is.** Stacked together they form a rigorous,
mutually-reinforcing description of *what a compliant system is* — and contain almost nothing
about *how to build one*. This is the thesis of **Interlude I — The framework with no
instructions**; see `PLAN.md`. The one partial exception is documented in *FDA predicate rules*
below: three of the six predicates do state record-content requirements prescriptively.

### Business associate agreements

The *why* belongs in **Act 3.3** — a BAA is the legal mechanism by which HIPAA obligations flow
downhill to vendors and their subcontractors, which is the natural companion to "which regimes
bind us." The *how* belongs in **Act 4.1**, as a scored requirement.

Two hard inputs already known:
- **Auth0 signs a BAA only on enterprise/contracted tiers**, not self-service ones. That is a
  direct input to the Act 4 decision.
- 🔍 **R3** Microsoft offers a BAA covering HIPAA for *in-scope* Azure services under its data
  protection addendum, and the in-scope list is specific — not every Azure service is covered.

📝 **The trigger is the data, not the industry and not the platform.** Readers routinely assume
"healthcare app on cloud ⇒ we need a BAA." No PHI, no business-associate relationship, no BAA.
**This project never needs one**, because the synthetic-data rule keeps us permanently out of
scope — which is worth saying out loud, since it is the clearest demonstration of why that rule is
load-bearing beyond ethics. R3 is therefore subject-matter research for Acts 3.3 and 4.2, **not an
operational gate on deploying anything.** *(Amended 2026-09-11: previously flagged as blocking Act
1. It doesn't.)*

The residual concern is narrower and lands later: designing on services a real covered entity
could not use would teach an architecture that has to be unwound in production. That risk is in
Acts 6–7 (Event Hub, Log Analytics, Blob immutability), not Act 1, where App Service and Azure SQL
are core services.

Either way it points at the same design: **keep PHI out of the identity provider entirely.**
Auth0 holds identifiers and authorization facts; PHI stays in our own databases.

---

## FDA predicate rules (researched 2026-10-10)

The landscape above lists 21 CFR Part 11 with status *"Applicability TBD (Act 3.3)."* This section
closes most of that gap. It answers the question Act 3.3 has to answer out loud: **Part 11 does not
apply to anyone on its own terms, so which underlying FDA regulation would drag us into it, and
does the choice change the architecture?**

### The trigger

Part 11 is parasitic on other regulations. **§ 11.1 — Scope** reaches electronic records
"created, modified, maintained, archived, retrieved, or transmitted under any records requirements
set forth in agency regulations," plus records submitted to FDA under the FD&C Act or the PHS Act
even where no regulation names them. **§ 11.2** then permits electronic records in place of paper.

**"Predicate rule" is not regulatory text.** It appears nowhere in Part 11. It is the term FDA's
*Scope and Application* guidance uses for those underlying requirements — the guidance names
Parts 211, 820 and 58 as its own examples. 📝 That is a small but genuinely useful thing to know:
the single most-cited phrase in computer-system-validation practice is a term of art from a
non-binding guidance document, not a defined term in the rule it governs.

🔍 **R23** — The *Scope and Application* guidance states FDA will interpret Part 11 narrowly and
exercise **enforcement discretion over the validation, audit trail, record retention and record
copying requirements** specifically, while predicate-rule obligations remain fully enforceable.
Those four are exactly the four Act 6 is built around. This needs to be read and quoted from the
guidance directly, not paraphrased, and its current status confirmed — it dates to 2003 and we have
not verified it is unrevised.

### Acronyms used below

| Acronym | Expansion |
|---|---|
| **CFR** | Code of Federal Regulations |
| **eCFR** | electronic Code of Federal Regulations (`ecfr.gov`) — the authoritative online CFR |
| **LII** | Legal Information Institute, Cornell Law School (`law.cornell.edu`) |
| **FDA** | Food and Drug Administration (U.S.) |
| **FD&C Act** | Federal Food, Drug, and Cosmetic Act |
| **PHS Act** | Public Health Service Act |
| **FR** | Federal Register |
| **cGMP** | current Good Manufacturing Practice |
| **GLP** | Good Laboratory Practice |
| **HCT/P** | Human Cells, Tissues, and Cellular and Tissue-Based Product |
| **QSR** | Quality System Regulation — legacy name of Part 820, non-operative since 2026-02-02 |
| **QMSR** | Quality Management System Regulation — current name of Part 820 |
| **QSIT** | Quality System Inspection Technique — FDA's device inspection method, retired 2026-02-02 |
| **ISO** | International Organization for Standardization. **ISO 13485:2016** = *Medical devices — Quality management systems — Requirements for regulatory purposes*, incorporated by reference into QMSR |
| **UDI** | Unique Device Identification (21 CFR Part 830) |
| **OTC** | over-the-counter |
| **CLIA** | Clinical Laboratory Improvement Amendments of 1988 (42 CFR Part 493; CMS, not FDA) |
| **CMS** | Centers for Medicare & Medicaid Services |
| **WORM** | Write Once, Read Many — immutable storage |

### The candidates

Full titles are verbatim from the source. eCFR is the authoritative citation; LII is what was
actually read, because eCFR blocks automated fetches.

**The triggering rule — not itself a predicate**

**21 CFR Part 11 — Electronic Records; Electronic Signatures**
Subpart A, General Provisions · Subpart B, Electronic Records · Subpart C, Electronic Signatures
- **§ 11.1 — Scope.** — <https://www.ecfr.gov/current/title-21/section-11.1> · [LII](https://www.law.cornell.edu/cfr/text/21/11.1)
- **§ 11.10 — Controls for closed systems.** — <https://www.ecfr.gov/current/title-21/section-11.10> · [LII](https://www.law.cornell.edu/cfr/text/21/11.10)
- Part: <https://www.ecfr.gov/current/title-21/chapter-I/subchapter-A/part-11>

**Predicate 1 — blood**
**21 CFR Part 606 — Current Good Manufacturing Practice for Blood and Blood Components**
Subpart I — Records and Reports (§§ 606.160–606.171)
- **§ 606.160 — Records.** — <https://www.ecfr.gov/current/title-21/section-606.160> · [LII](https://www.law.cornell.edu/cfr/text/21/606.160)
- Part: <https://www.ecfr.gov/current/title-21/chapter-I/subchapter-F/part-606>

**Predicate 2 — tissue**
**21 CFR Part 1271 — Human Cells, Tissues, and Cellular and Tissue-Based Products**
Subpart D — Current Good Tissue Practice (§§ 1271.145–1271.320)
- **§ 1271.270 — Records.** — <https://www.ecfr.gov/current/title-21/section-1271.270> · [LII](https://www.law.cornell.edu/cfr/text/21/1271.270)
- Part: <https://www.ecfr.gov/current/title-21/chapter-I/subchapter-L/part-1271>

**Predicate 3 — clinical investigations**
**21 CFR Part 312 — Investigational New Drug Application**
Subpart D — Responsibilities of Sponsors and Investigators (§§ 312.50–312.70)
- **§ 312.62 — Investigator recordkeeping and record retention.** — <https://www.ecfr.gov/current/title-21/section-312.62> · [LII](https://www.law.cornell.edu/cfr/text/21/312.62)
- Part: <https://www.ecfr.gov/current/title-21/chapter-I/subchapter-D/part-312>

**Predicate 4 — devices**
**21 CFR Part 820 — Quality Management System Regulation**
Subpart B — Supplemental Provisions (§§ 820.20–820.45). Subparts C–O are **[Reserved]**; the legacy
§ 820.180 is gone from operative text.
- **§ 820.35 — Control of records.** — <https://www.ecfr.gov/current/title-21/section-820.35> · [LII](https://www.law.cornell.edu/cfr/text/21/820.35)
  Subsections: (a) records of complaints · (b) records of servicing activities · (c) Unique Device
  Identification · (d) confidentiality
- Part: <https://www.ecfr.gov/current/title-21/chapter-I/subchapter-H/part-820>
- Legacy § 820.180 "General requirements", for historical comparison only: [LII](https://www.law.cornell.edu/cfr/text/21/820.180)

**Predicate 5 — drugs**
**21 CFR Part 211 — Current Good Manufacturing Practice for Finished Pharmaceuticals**
Subpart J — Records and Reports (§§ 211.180–211.198)
- **§ 211.180 — General requirements.** — <https://www.ecfr.gov/current/title-21/section-211.180> · [LII](https://www.law.cornell.edu/cfr/text/21/211.180)
- Part: <https://www.ecfr.gov/current/title-21/chapter-I/subchapter-C/part-211>

**Predicate 6 — nonclinical laboratories**
**21 CFR Part 58 — Good Laboratory Practice for Nonclinical Laboratory Studies**
Subpart J — Records and Reports (§§ 58.185–58.195)
- **§ 58.195 — Retention of records.** — <https://www.ecfr.gov/current/title-21/section-58.195> · [LII](https://www.law.cornell.edu/cfr/text/21/58.195)
- Part: <https://www.ecfr.gov/current/title-21/chapter-I/subchapter-A/part-58>

**The registration exemption that constrains the choice**
**21 CFR Part 607 — Establishment Registration and Product Listing for Manufacturers of Human
Blood and Blood Products and Licensed Devices**
- **§ 607.65 — Exemptions for blood product establishments.** — <https://www.ecfr.gov/current/title-21/section-607.65> · [LII](https://www.law.cornell.edu/cfr/text/21/607.65)

### What each one demands, and for how long

| Predicate | Records in scope | Retention floor |
|---|---|---|
| **§ 606.160(a), (d)** | Every significant step of collection, processing, compatibility testing, storage and distribution, per unit — "so all steps can be clearly traced", legible and indelible, **identifying the person performing the work**, with entry dates, detailed enough to be "a complete history of the work performed" | **≥10 years** after processing records complete, or 6 months past latest expiration, whichever is later. **Indefinite** if the product has no expiration date |
| **§ 1271.270(a)–(d)** | Records made as each step is performed; "accurate, indelible, and legible"; must **identify the person performing the work** and entry dates; prompt retrieval across locations; **electronic records must be backed up** | **10 years** from administration (or distribution / disposition / expiration, whichever is latest) |
| **§ 312.62(a)–(c)** | Drug disposition; case histories, case report forms, signed and dated consent forms, medical records | **2 years** post-approval, or post-discontinuation if never approved |
| **§ 820.35(a)–(d)** | Complaint review/evaluation/investigation; servicing activity records; UDI per device or batch; confidentiality marking. Via ISO 13485 cl. 4.2.5 | Set by ISO 13485 and device lifetime. Legacy § 820.180(b) read: device design + expected life, never <2 years from first commercial distribution |
| **§ 211.180(a)–(e)** | Batch production, control and distribution records; (c) readily available for inspection, electronic retrieval from another location suffices; (e) at least annual quality review | 1 year past expiry; 3 years for § 211.137-exempt OTC |
| **§ 58.195(b)** | Raw data, documentation, specimens | Shortest of: 2 years post-approval / 5 years post-submission / 2 years post-completion |

### 🏛 The finding: the control bar is predicate-independent

**For the control architecture, every predicate raises exactly the same bar.** § 11.10(a)–(k) does
not vary by what dragged you into it. Whichever predicate applies, the same list is owed:

| § 11.10 | Requirement | Where it lands for us |
|---|---|---|
| (a) | Validation, including ability to detect invalid or altered records | Act 8 |
| (b) | Accurate, complete copies in human-readable **and** electronic form | 6.3 export path |
| (c) | Protection and ready retrieval throughout the retention period | 6.3 |
| (d) | Limiting system access to authorized individuals | Act 5 |
| (e) | Secure, computer-generated, time-stamped audit trails; changes must not obscure prior values; **trail retained as long as the record** | **6.1**, and 6.3 |
| (f) | Operational system checks enforcing permitted sequencing | 6.1 |
| (g) | Authority checks — who may use, sign, alter, or perform the operation | **5.8** |
| (h) | Device checks on validity of the data-input source | 7.x |
| (i) | Personnel education, training and experience for their assigned tasks | Act 8 |
| (j) | Written accountability policies for acts under an electronic signature | 6.5 |
| (k) | Controls over systems documentation, with its own time-sequenced change audit trail | repo + ADRs |

**The predicate moves exactly two dials: which records are in scope, and how long the trail must
survive.** That second dial is the whole of 6.3 — § 11.10(e) requires the audit trail to be kept as
long as the records it describes, so the predicate, and nothing else, sizes our WORM retention
policy. Choosing Part 606 over Part 312 is the difference between a 10-year-plus immutability
policy and a 2-year one. Nothing above it in the stack changes.

**Three predicates also state record-content requirements *in the predicate itself* that § 11.10
leaves to the implementer** — and these are the useful ones, because they are prescriptive exactly
where § 11.10 is adjectival. This is the Interlude thesis with a counter-example attached:

- **§ 606.160(a)(1)** — "all steps can be clearly traced" plus "a complete history of the work
  performed". The closest thing in the CFR to a requirement for a per-entity **event stream**
  rather than a row-level changelog. That is a schema decision, mandated.
- **§ 606.160(a)(1)** and **§ 1271.270(a)** — the record must **identify the person performing the
  work**. That is the actor column, required by the predicate rather than inferred from ALCOA+'s
  *Attributable*. 📝 It is also precisely the `referral-intake` defect in 6.1: a side table whose
  actor field reads `FIRST_SUPERUSER`. The gap is not a style problem; a named regulation requires
  the field we are failing to populate.
- **§ 1271.270(c)** — electronic records **must be backed up**, stated as a rule rather than left
  to good sense.

### Recommendation: anchor on § 606.160

Act 3.3 should adopt **21 CFR Part 606, § 606.160** as the single named predicate, with a blood
program added to the Contoso fiction.

1. **It needs no change to the premise.** Contoso stays a care-delivery organization. It does not
   have to become a device manufacturer (820), a pharmaceutical manufacturer (211), a nonclinical
   laboratory (58), or a clinical trial site (312). A health system operating a blood program is
   unremarkable.
2. **It is the strictest bar, so clearing it clears the others** — a 10-year floor, indefinite
   where there is no expiration date, against Part 312's 2 years. Retention and immutability get
   sized by the worst case, which is the only sizing worth doing once.
3. **Its traceability language is the most demanding and the most concrete** of the six, which
   makes it the best available counterweight to the Interlude's "no worked example" complaint.

**The constraint, and it is real.** § 607.65(f) exempts transfusion services that are part of a
CLIA-certified facility and engaged in compatibility testing and transfusion **but that do not
routinely collect or process blood**. So the fiction must give Contoso **collection or processing**
— a donor center, or component preparation — not merely cross-matching and transfusing. That is a
one-sentence addition to the premise, and a better story regardless: it makes Contoso an
FDA-registered establishment that nobody on the application team knows is one.

**The alternative, if currency beats severity.** Anchor on **§ 312.62** instead and Contoso becomes
a trial site. That pulls in FDA's **October 2024** final guidance *Electronic Systems, Electronic
Records, and Electronic Signatures in Clinical Investigations: Questions and Answers* — 29
questions covering electronic records, IT service providers, digital health technologies and
e-signatures, finalizing the March 2023 draft (88 FR 16268) and superseding the May 2007
*Computerized Systems Used in Clinical Investigations* guidance. Notably the final widened scope
from systems "owned or controlled by" to systems **"deployed by"** regulated entities. That is a
better anchor if we want the cloud-and-vendor argument in Acts 4 and 7 to be FDA-sourced rather
than resting on the Annex 11 draft. The cost is the weakest retention floor of the six.

### Open 🔍 rows this section adds

| ID | Question | Feeds | Source |
|---|---|---|---|
| 🔍 **R23** | *Scope and Application* enforcement-discretion language quoted verbatim, and confirmation the 2003 guidance is unrevised | Act 3.3 required-vs-voluntary split; Act 6 | FDA guidance page |
| 🔍 **R24** | Whether **Part 606 recordkeeping** binds a transfusion-only service independently of Part 607 registration. § 607.65 is a *registration* exemption; Part 606 applicability runs through its own scope provisions | Act 3.3; sizes the Contoso fiction | eCFR Part 606 scope, § 606.3 |
| 🔍 **R25** | If Contoso has a blood program, **CLIA (42 CFR Part 493)** becomes a second records regime layered on Part 606. Scope and record requirements | Act 3.3; Act 3.4 matrix columns | eCFR 42 CFR 493; CMS |

### Sources

CFR text read via Cornell LII (eCFR blocks automated retrieval); authoritative eCFR URLs given
with each section above.

- [21 CFR 11.1](https://www.law.cornell.edu/cfr/text/21/11.1) · [21 CFR 11.10](https://www.law.cornell.edu/cfr/text/21/11.10)
- [21 CFR 606.160](https://www.law.cornell.edu/cfr/text/21/606.160) · [21 CFR 607.65](https://www.law.cornell.edu/cfr/text/21/607.65)
- [21 CFR 1271.270](https://www.law.cornell.edu/cfr/text/21/1271.270) · [21 CFR 312.62](https://www.law.cornell.edu/cfr/text/21/312.62)
- [21 CFR 820.35](https://www.law.cornell.edu/cfr/text/21/820.35) · [21 CFR 820.180 — legacy text](https://www.law.cornell.edu/cfr/text/21/820.180)
- [21 CFR 211.180](https://www.law.cornell.edu/cfr/text/21/211.180) · [21 CFR 58.195](https://www.law.cornell.edu/cfr/text/21/58.195)
- [FDA — *Part 11, Electronic Records; Electronic Signatures — Scope and Application*](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/part-11-electronic-records-electronic-signatures-scope-and-application)
- [FDA — *Electronic Systems, Electronic Records, and Electronic Signatures in Clinical Investigations*, final, 2024-10-02](https://www.govinfo.gov/content/pkg/FR-2024-10-02/pdf/2024-22580.pdf)

Secondary, labelled as such — used only for the QMSR transition dates, which should be confirmed
against the Federal Register before they appear in the control matrix:

- [FDA QMSR slide deck](https://www.fda.gov/media/181434/download)
- [NSF — *FDA QMSR: what changed and why it matters*](https://www.nsf.org/life-science-regulatory-news/fda-qmsr-what-changed-and-why-it-matters)
- [Cooley — *FDA finalizes guidance on Part 11 electronic systems in clinical investigations*](https://cooley.com/news/insight/2024/2024-10-24-fda-finalizes-guidance-on-use-of-part-11-electronic-systems-records-and-signatures-in-clinical-investigations)
- [Hogan Lovells — *Final FDA electronic systems guidance offers greater compliance flexibility*](https://hlc.com/en/publications/final-fda-electronic-systems-guidance-offers-greater-compliance-flexibility)
