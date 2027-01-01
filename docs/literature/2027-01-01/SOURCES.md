# Sources and verification

[Review](README.md) · [Breakdown claims](BREAKDOWN.md) · [Water and control](WATER.md) · [Wider survey](SURVEY.md) · [Offline catalogue](index.html#catalogue) · [CSV](papers.csv)

**Snapshot on 1 January 2027.** I treated “recent” as calendar 2026 through the search on 1 January, with special attention to September onward. Earlier papers enter when they had a 2026 revision or identify an important comparison. The review emphasizes the three-dimensional incompressible problem and implications for the water project. It also covers weak solutions, control, turbulence, transition, compressible flow, simulation and observation.

## What I used from ai-works

I read the local [ai-works source guide](https://github.com/rharriszzz/ai-works/blob/3e0f5d7924eb0c2dec3256f0a1690ef7a8a363df/METHOD.md), [December source expansion](https://github.com/rharriszzz/ai-works/blob/3e0f5d7924eb0c2dec3256f0a1690ef7a8a363df/reports/sources-2026-12-28.md) and [feed code](https://github.com/rharriszzz/ai-works/blob/3e0f5d7924eb0c2dec3256f0a1690ef7a8a363df/tools/check_new.py) at `3e0f5d7924eb0c2dec3256f0a1690ef7a8a363df`. Its current feeds identify venues. I used dated listings, queries and primary sources to extend coverage back through the year. The source checkout was read only. I did not update its feeds, baselines or reports.

| Starting trail | Follow-through |
|---|---|
| [September history](https://github.com/rharriszzz/ai-works/blob/3e0f5d7924eb0c2dec3256f0a1690ef7a8a363df/reports/history/2026-09.md) and [recovered entries](https://github.com/rharriszzz/ai-works/blob/3e0f5d7924eb0c2dec3256f0a1690ef7a8a363df/reports/history/recovered-2026-09.md) | Original forced construction, Clay alternatives, dyadic models and the difference between forward and instantaneous breakdown |
| [Recovered October entries](https://github.com/rharriszzz/ai-works/blob/3e0f5d7924eb0c2dec3256f0a1690ef7a8a363df/reports/history/recovered-2026-10.md) and [December history](https://github.com/rharriszzz/ai-works/blob/3e0f5d7924eb0c2dec3256f0a1690ef7a8a363df/reports/history/2026-12.md) | Trefoil turbulence, point-vortex gases and the conditions in the radial compressible result |
| [27 December review](https://github.com/rharriszzz/ai-works/blob/3e0f5d7924eb0c2dec3256f0a1690ef7a8a363df/reports/math-year-2026-12-27.md) and [29 December digest](https://github.com/rharriszzz/ai-works/blob/3e0f5d7924eb0c2dec3256f0a1690ef7a8a363df/reports/evening-2026-12-29.md) | Formal versus printed arguments, then Baez's distinction between singular examples and typical dissipation |
| [31 December afternoon](https://github.com/rharriszzz/ai-works/blob/3e0f5d7924eb0c2dec3256f0a1690ef7a8a363df/reports/afternoon-2026-12-31.md) and [cylinder check](https://github.com/rharriszzz/ai-works/blob/3e0f5d7924eb0c2dec3256f0a1690ef7a8a363df/reports/cylinder-check-2026-12-31.md) | Draft wake theorem, original data, exact arithmetic and the effect of rounding |
| [Year-end report](https://github.com/rharriszzz/ai-works/blob/3e0f5d7924eb0c2dec3256f0a1690ef7a8a363df/reports/year-end-2026-12-31.md) | OpenAI's family 388, the five papers and their individual formal targets. I separately followed the Alpöge–Buckmaster release, data and audits. |

I also revisited [the project's November assessment](../../physics-first/INDEPENDENT_REVIEW.md) and [17 December follow-up](../../physics-first/FORCE_ENERGY_REVIEW.md#a-check-on-the-mathematical-claim). The earlier absence of a verifier and data from the November checkout is a dated observation. The [later program](https://github.com/tristanbuckmaster/navier-stokes/tree/04d6f97e4a3092e2ab0f210a319eb97b551068ee/certificate) and [dataset](https://huggingface.co/datasets/tristanbuckmaster/navier-stokes-certificate/tree/83451ddb400ab4fa43494dfa4ab9b722d8b0a8d6) make additional checks possible.

## Search coverage

| Catalogue source | Records | September onward | Cited in the four chapters |
|---|---:|---:|---:|
| arXiv first submitted in the window | 1,881 | 897 | 93 |
| Earlier arXiv submissions revised in the window | 328 | 100 | 11 |
| Crossref journal-type records meeting the title and date tests | 855 | 276 | 6 |
| Hexagon search for Navier | 44 | 44 | 18 |
| Additional Hexagon leads | 10 | 10 | 6 |
| Other journal records selected from references and searches | 13 | 5 | 13 |
| Direct releases and audits | 9 | 9 | 9 |
| Earlier journal context | 3 | 0 | 3 |
| **Total** | **3,143** | **1,341** | **159** |

These counts refer to **records**. Different records can describe the same discovery. Of the 159 chapter-linked records, 131 are preprints or other manuscripts, seven are published articles consulted in article or manuscript form, 17 use abstract or revision-note evidence, and four are cited only for their withdrawn status. I consulted selected pages, results, methods, figures or abstracts. I did not read 159 papers cover to cover. The 2,984 other records are searchable leads, with no endorsement of the results. The 46, 47, 4 and 70 chapter counts overlap. An article and its preprint can both occur.

### arXiv

I queried the [Atom API](https://info.arxiv.org/help/api/user-manual.html) across subjects, using inclusive monthly `submittedDate` ranges from 202601010000 through 202612312359 UTC and a 1 January check through 202701011645 UTC. Each search was sorted by submission date, 500 results per page. I checked the advertised totals. The first-version date determines inclusion. It can precede the month in the identifier.

| Query | Total | September onward |
|---|---:|---:|
| `ti:navier OR abs:navier OR ti:"Leray-Hopf" OR abs:"Leray-Hopf"` | 1,807 | 868 |
| Title or abstract with either quoted form “Navier-Stokes” or “Navier Stokes” | 1,740 | 837 |
| `ti:"Navier-Stokes"` | 789 | 422 |
| Title or abstract with “vortex ring”, “vortex rings”, “vortex stretching” or “vortex reconnection” | 97 | 42 |

The second and third queries are subsets of the first in this snapshot. The fourth shares 23 identifiers with it, giving 1,881. For earlier submissions, I repeated the first and fourth queries for 1990 through 2025, sorted by last update descending. In both 400-entry pages the dates fell below 2026. Keeping just updates in the review window gave 311 and 18 records with one overlap. A late revision replaces an earlier version in the search list. Papers citing an older version may describe different statements. The links preserve the versions inspected.

**Independent title check.** I cross-checked the 48 monthly title lists for [math.AP](https://arxiv.org/list/math.AP/2026-12?show=2000), [physics.flu-dyn](https://arxiv.org/list/physics.flu-dyn/2026-12?show=2000), [math-ph](https://arxiv.org/list/math-ph/2026-12?show=2000) and [physics.comp-ph](https://arxiv.org/list/physics.comp-ph/2026-12?show=2000). Their 27,550 listings gave 25,680 different identifiers. A case-insensitive search for `navier\W*stokes|leray\W*hopf` matched 686 titles. Of those, 685 had first submissions in the window. [The remaining record](https://arxiv.org/abs/2601.00034v2) was first submitted on 30 December 2025 and revised on 6 March. All 686 are in the combined catalogue. All 16 matches in 309 distinct records on the four new-list pages were present too. This cross-check tests titles in these lists only.

**Status check.** I checked the banners on the versioned abstract pages of all 2,209 arXiv records, including all 788 at version 2 or higher. The snapshot has **15 withdrawals**, four among new submissions and eleven among earlier papers revised this year. Only four had an explicit “withdraw” in their Atom comments. For instance [2609.10269v2](https://arxiv.org/abs/2609.10269v2) still lists an abstract and a brief comment about waiting for formalization. [2609.10262v4](https://arxiv.org/abs/2609.10262v4) records the later combination of the two studies. I used the latter's Theorem 4.7. A withdrawal is specific to an item and version. See [arXiv's guidance](https://info.arxiv.org/help/withdraw.html). Withdrawn records remain searchable, with a filter to hide them, and supply no scientific conclusions.

### Journals and direct sources

- I followed [Physical Review Fluids](https://journals.aps.org/prfluids/), [Physical Review Letters](https://journals.aps.org/prl/), [Journal of Fluid Mechanics](https://www.cambridge.org/core/journals/journal-of-fluid-mechanics), [Experiments in Fluids](https://link.springer.com/journal/348), related journals and author links. Targeted searches included oblique and head-on collisions, paired jets, vorticity amplification, circulation, volumetric tracking, PIV calibration, refraction, singularity verification and boundary actuation. Papers with experiments or comparisons bearing directly on the project were favored over general mentions.
- I supplemented this with [Crossref](https://api.crossref.org/works?query.title=Navier-Stokes&filter=type:journal-article,from-pub-date:2026-01-01,until-pub-date:2027-01-01&rows=5). I ran `query.title=Navier-Stokes`, type `journal-article`, from 2026-01-01 until 2027-01-01, on both publication and online-publication dates. With cursor pagination, 1,619 and 1,016 results produced 1,638 distinct lowercase DOIs. Fuzzy matches included unrelated uses of “Stokes”. Applying the title test above retained 897. Requiring a 2026 date or a full date of 2027-01-01 in published, online or print metadata retained 855. Forty-two records with only imprecise January 2027 or year-only 2027 dates were excluded. Publication year can differ from first online availability. The Crossref type is no peer review guarantee. Three SSRN withdrawals and six correction records are retained and labeled.
- I checked [Hexagon's Navier search](https://hexagonmath.org/search?q=navier) and the narrower hyphenated form. I opened all 44 returned matching records and ten additional leads from targeted searches on such terms as vortex, Leray, viscosity, Poiseuille, vorticity and dissipation. The supplementary searches were selective. [One submission](https://hexagonmath.org/2612.12536v1) was withdrawn. At [2612.05372v1](https://hexagonmath.org/2612.05372v1) the linked PDF itself says v2. The catalogue keeps the resolvable listing and labels the discrepancy. The host's text-generation and human-understanding labels are authors' disclosures. Across all sources I flagged 19 withdrawals, six correction records and one version discrepancy.
- I searched for challenges and follow-ups, including independent comparisons, corrected versions and releases outside the paper feeds. I used original PDFs, repository statements and author data where available. I did not treat social posts, platform-generated summaries or the presence of software as verification.

### Reading the catalogue

[Open the offline reader](index.html#catalogue) or filter [papers.csv](papers.csv). `date` is the first submission for new arXiv papers, latest update for older ones, displayed Hexagon date, release date, or online publication when available within the window, then publication or print date. The three earlier contextual articles retain their own dates. Month-only and year-only dates stay partial. The other date columns preserve the first submission and revision, or Crossref's published and online dates. For the five December papers they show manuscript and release dates.

The last column gives arXiv query membership (`ns`, `phrase`, `title`, `ring`), a Hexagon disclosure, or the print date. Journal author fields generally give surnames. Other records follow their source's attribution. `match` checks literal title and then abstract wording using the regular expression above. That is broader than the API's title phrase alone. `title_topics` are overlapping keyword suggestions using titles only. They can misclassify work, including other kinds of vortex, other meanings of “Navier” and modified equations. The search deliberately exposes those leads. `cited_in` links records to chapters. “Index only” means no claim in the chapters rests on that row.

I collapsed repeats within arXiv by identifier, within Crossref by DOI, and within Hexagon by listing. Across arXiv and the 855 Crossref rows, 27 arXiv records supply a directly matching DOI. There are also 87 shared normalized titles after lowercasing, decomposing accented characters and retaining ASCII letters and digits. Those sets can overlap. I kept separate versions available rather than guessing that a title match implies identical content.

Missing material can include unindexed work, work using only an acronym or a narrower flow name, very recent postings awaiting announcement, papers unavailable in full, journal papers with no matching title and prior papers with no recent revision. Journal corrections and withdrawals are flagged when apparent in the inspected records. This survey records the state of the literature on the search date. Many claims still await assessment.

### How much of each subject is discussed?

Use these title tags as a guide to the searchable leads. Counts overlap. A paper about turbulence and learning can appear twice. A highly relevant paper can have no matching keyword. The third column uses the catalogue date, so it includes new releases and recent revisions. The final column counts links in the four chapters, including status checks.

| Title tag | All records | Since September | Chapter links by record |
|---|---:|---:|---:|
| Analysis | 604 | 261 | 34 |
| Breakdown | 121 | 67 | 38 |
| Compressible | 529 | 236 | 9 |
| Computation | 505 | 204 | 5 |
| Control | 161 | 63 | 15 |
| Learning | 312 | 114 | 5 |
| Observation | 116 | 46 | 9 |
| Other titles | 536 | 214 | 6 |
| Related models | 475 | 192 | 13 |
| Stochastic | 192 | 78 | 5 |
| Turbulence | 391 | 177 | 21 |
| Verification | 74 | 32 | 9 |
| Vortices | 216 | 96 | 53 |
| Walls & stability | 569 | 266 | 31 |
| Weak solutions | 185 | 84 | 22 |

The main text goes deepest on vortex dynamics, singularity formation and the interpretation of measurements. Computation and learning have many more indexed papers than examples discussed here. The scientific checks are selective. **Claims under dispute** have two short, independent calculations in [the comparison of universal claims](BREAKDOWN.md#two-claims-that-really-do-conflict). The classic L⁴ energy criterion, the official problem formulation and other background sources are linked directly outside the 3,143 paper records.

## Boundary control follow-up

The first review cited 158 records. The extension added the [three-dimensional stabilization paper](https://arxiv.org/abs/2612.44243v1) from the catalogue and re-examined the [normal](https://arxiv.org/abs/2612.24492v1) and [line-field](https://arxiv.org/abs/2612.48905v1) theorems. I checked their submission histories, repeated searches for results on fixed profiles in 3D with no slip, and examined how the proofs use time and space. All three arXiv listings showed version 1. I compared the two wall papers byte for byte with the copies used in the first review. The following SHA-256 values identify the versions of the PDFs I read. A site can repackage a PDF without revising its mathematics.

| arXiv PDF | Pages | SHA-256 |
|---|---:|---|
| [2612.24492v1](https://arxiv.org/pdf/2612.24492v1) | 56 | `e08514d4f2cd7b74c6cd92c8ebf2053b9945e982907cda7266a5ff4f765b7513` |
| [2612.48905v1](https://arxiv.org/pdf/2612.48905v1) | 26 | `016aa018e23a88de080923855bf7f03e44cd6d8977ab13b549b69a497200c448` |
| [2612.44243v1](https://arxiv.org/pdf/2612.44243v1) | 17 | `c76b7b92889fa3e1455ec87eec985c0aad1fa4d213e6d017b17022c7e96eba63` |

[The wall comparison](WATER.md#which-wall-inputs-do-the-proofs-use) separates the preprints' statements from deductions about fixed ports and power. [The measurement argument](LOOPS.md) is our own. It uses the normal-control theorem only in its last step about reaching the readings from rest. Neither the observation example nor the application to the water project is attributed to the authors. I did not verify the full control proofs, find a hardware guarantee, or determine the smallest number of port profiles for this vessel.

### Checking the loop profile

For the [diagram](LOOPS.md#the-two-measurements) take s = |a|/h, put χ(s) = 1 for s ≤ ½ and zero for s ≥ 1. In between, take t = 2s−1 and χ(s) = exp(−1/(1−t)) / [exp(−1/(1−t)) + exp(−1/t)]. All derivatives match at both joins. Plot χ(s) + s χ′(s) against a/h. The mean over a centered interval of half-width b is χ(b/h), with the limiting value 1 at b = 0. This is the section across one arc at a position where q is nonzero. The square cancellation in the text follows separately by integration of a planar gradient.

The local check compares all 401 plotted values, then uses a composite midpoint sum with 32,768 subintervals on the positive half of each of seven symmetric windows. The numerical and analytic means agree within 5 × 10<sup>−9</sup>. This checks the illustration. The argument for arbitrary curves and the conditional statement about preparing the same readings are mathematical deductions.

## Twelve statements

I compared [the twelve links in family 388](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/docs/388.md#comparator-links) with the seven comparator configurations, the [manifest](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/formalization.yaml), and the declarations in the named solution files at `a2bbc6fd79ca59f967fa6599169d1e688ca75185`. I compared the text up to the start of the proof, collapsing whitespace. One module publicly imports the named declaration from a different file. All twelve headers match.

| Scope | Challenge | Solution |
|---|---|---|
| Whole space, zero force | [NavierStokes](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/ComparatorChallenges/NavierStokes.lean#L237-L239) | [`not_navier_stokes_existence_and_smoothness_R3`](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/OAI/MathematicalPhysics/NavierStokes/Millennium.lean#L82-L84) |
| Periodic, zero force | [NavierStokes](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/ComparatorChallenges/NavierStokes.lean#L243-L245) | [`not_navier_stokes_existence_and_smoothness_periodic`](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/OAI/MathematicalPhysics/NavierStokes/Millennium.lean#L89-L91) |
| Admissible force, whole space | [NavierStokes](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/ComparatorChallenges/NavierStokes.lean#L249-L252) | [`navier_stokes_breakdown_R3`](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/OAI/MathematicalPhysics/NavierStokes/Millennium.lean#L98-L101) |
| Admissible force, periodic | [NavierStokes](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/ComparatorChallenges/NavierStokes.lean#L256-L259) | [`navier_stokes_breakdown_periodic`](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/OAI/MathematicalPhysics/NavierStokes/Millennium.lean#L110-L113) |
| Three stable neighborhoods | [NavierStokesStableBlowup](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/ComparatorChallenges/NavierStokesStableBlowup.lean#L232-L248) | [`stable_first_singularities`](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/OAI/MathematicalPhysics/NavierStokes/WholeSpace/StableFirstSingularities.lean#L27-L43) |
| Event prescriptions over viscosities | [NavierStokesPrescribedBlowup](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/ComparatorChallenges/NavierStokesPrescribedBlowup.lean#L226-L247) | [`prescribe_first_singularities_holder`](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/OAI/MathematicalPhysics/NavierStokes/WholeSpace/JointFirstSingularities.lean#L72-L93) |
| Alternation along one ray | [NavierStokesPrescribedBlowup](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/ComparatorChallenges/NavierStokesPrescribedBlowup.lean#L254-L266) | [`alternate_on_ray`](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/OAI/MathematicalPhysics/NavierStokes/WholeSpace/FirstSingularities.lean#L75-L87) |
| Vorticity preparation | [NavierStokesVorticityPreparation](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/ComparatorChallenges/NavierStokesVorticityPreparation.lean#L173-L183) | [`prepare_vorticity`](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/OAI/MathematicalPhysics/NavierStokes/WholeSpace/VorticityPreparation.lean#L31-L41) |
| Forced Euler potential flows | [EulerLocalFlows](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/ComparatorChallenges/EulerLocalFlows.lean#L91-L108) | [`prescribed_local_flows`](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/OAI/MathematicalPhysics/Euler/WholeSpace/PrescribedLocalFlows.lean#L31-L48) |
| Approximation by a vortex layer | [EulerHarmonicJets](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/ComparatorChallenges/EulerHarmonicJets.lean#L154-L162) | [`emit_harmonic_jets`](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/OAI/MathematicalPhysics/Euler/WholeSpace/HarmonicJetEmission.lean#L108-L116) |
| Preparation at common time | [NavierStokesViscosityPreparation](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/ComparatorChallenges/NavierStokesViscosityPreparation.lean#L200-L215) | [`prepare_at_common_time`](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/OAI/MathematicalPhysics/NavierStokes/WholeSpace/ViscosityPreparation.lean#L30-L45) |
| Small-data obstruction | [NavierStokesViscosityPreparation](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/ComparatorChallenges/NavierStokesViscosityPreparation.lean#L220-L227) | [`small_data_cannot_prepare`](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/OAI/MathematicalPhysics/NavierStokes/WholeSpace/ViscosityPreparation.lean#L81-L88) |

I also compared 46 selected declarations after removing comments and spacing differences and expanding the challenge's local divergence notation. Eleven concern the [whole-space equations and energy](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/OAI/MathematicalPhysics/NavierStokes/Millennium/Formulation.lean), [periodic conditions](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/OAI/MathematicalPhysics/NavierStokes/Millennium/PeriodicFormulation.lean) and [force predicates](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/OAI/MathematicalPhysics/NavierStokes/Millennium.lean). Six define the [Sobolev space and metric](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/OAI/Analysis/Fourier/RealSobolev/Definition.lean). Twenty-nine describe the [evolution, balls and singular events](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/OAI/MathematicalPhysics/NavierStokes/WholeSpace/Formulation.lean) used in the stability target. All matched as text. In particular the whole-space formulation includes both square integrability at each time and an energy bound uniform in time. [The witnesses for C and D](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/OAI/MathematicalPhysics/NavierStokes/Millennium.lean#L98-L120) supply the zero function.

The [challenge files](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/ComparatorChallenges/README.md) are statement templates. Their proof placeholders are intentional. The proofs live separately. Source comparisons cannot establish how all names resolve after elaboration, whether every definition captures the prose, whether all imports and proof terms check, or whether the entire manuscript is correct. I did not find a public independent end-to-end replay of this new series in the sources examined. That is a search finding as of the snapshot.

## The certificate and the rebuild

| Material compared | Result |
|---|---|
| [20 November source](https://github.com/tristanbuckmaster/navier-stokes/tree/ad53419de079eb8f95f60313473374624a348546/lean) used by [Wildberger](https://hexagonmath.org/2612.05372v1) and [31 December source](https://github.com/tristanbuckmaster/navier-stokes/tree/04d6f97e4a3092e2ab0f210a319eb97b551068ee/lean) | Equal relative paths and SHA-256 digests of all 2,282 regular files under `lean/`. The later publication includes new material elsewhere. |
| [Verification program](https://github.com/tristanbuckmaster/navier-stokes/blob/04d6f97e4a3092e2ab0f210a319eb97b551068ee/README.md) | SHA-256 of the sorted, newline-terminated per-file SHA-256 values of the 153 Python, CUDA and CUDA header sources matches the authors' `975a6c1bd0b6abffe03e61fcf6b7a999b6915c1561ba88f05d2eb14ae652e142`. |
| [Data archive listing](https://huggingface.co/datasets/tristanbuckmaster/navier-stokes-certificate/tree/83451ddb400ab4fa43494dfa4ab9b722d8b0a8d6) | The seven reported large-file object identifiers match the seven entries of the posted part checksum list. Listed lengths total 1,362,896,250,880 bytes. This is a comparison of metadata. |
| [Internal input list](https://huggingface.co/datasets/tristanbuckmaster/navier-stokes-certificate/blob/83451ddb400ab4fa43494dfa4ab9b722d8b0a8d6/README.md) | Read the 7,595,850-byte manifest from the start of part 00 using a byte range. Its SHA-256 is `3f7a335b84b6c7631742cacc5343dfcd11cf72f5221ff79b2b9268790b4b22c5` as published. There are 80,670 distinct names, with 75,799 port files and 1,334 hold files, consistent with the [run guide](https://github.com/tristanbuckmaster/navier-stokes/blob/04d6f97e4a3092e2ab0f210a319eb97b551068ee/certificate/README.md). |
| Two spot checks | Retrieved the actual `count/block_options.json` from part 00 and `orbit/parameters.json` from part 06 by range. Both file digests match their manifest entries. They are convenient end samples, with no statistical inference about the rest. |

I did not fetch the whole dataset, rehash the seven parts, test all input files, rebuild Lean, rerun the CUDA/Arb computation or check a complete output log. In particular I did not establish the numerical hypothesis of the [final formal theorem](https://github.com/tristanbuckmaster/navier-stokes/blob/04d6f97e4a3092e2ab0f210a319eb97b551068ee/lean/Solution.lean#L338-L354).

## The cylinder wake

The [ai-works calculation](https://github.com/rharriszzz/ai-works/blob/3e0f5d7924eb0c2dec3256f0a1690ef7a8a363df/reports/cylinder-check-2026-12-31.md) uses stored Gram matrices over 11 radial intervals. The script checks them and their weights by digest. For a candidate root it tests a symmetric matrix for positive definiteness using exact arithmetic. I reran that script on the published inputs. This reproduces the owner's test. It is not a separately implemented interval integrator.

| Quantity before the jump correction | Printed upper value | Stored root lies strictly between | Ceiling allowing for stored error |
|---|---:|---|---:|
| N₀ | 1.319 | 1.31921895 and 1.31921896 | 1.319220 |
| N₁ | 0.856 | 0.85603934 and 0.85603935 | 0.856047 |
| N₂ | 0.782 | 0.78240092 and 0.78240093 | 0.782402 |
| N₃ | 0.0015 | 0.00152699 and 0.00152700 | 0.001528 |

With the [stated jump allowances](https://github.com/rharriszzz/ai-works/blob/3e0f5d7924eb0c2dec3256f0a1690ef7a8a363df/tools/wake_bounds.py), the propagated estimates remain E < 12.064 and Cₑ < 22.185. The latter has room below 22.2. A bound from a stored matrix can itself be conservative. Exceeding a printed ceiling in this calculation does not prove that the exact continuous quantity exceeds it.

## Repeating the checks

Run from this directory. [check_sources.py](check_sources.py) uses only the Python standard library. The first command checks the catalogue against the reader, the chapter references and the plotted example. The optional second command compares the three control PDFs by digest. The optional third command fetches the pinned public sources, two repository archives, metadata and small byte ranges. It stops if the server ignores a range request. It neither runs third-party code nor checks theorem proofs.

```sh
python3 -ISB check_sources.py
python3 -ISB check_sources.py --control
python3 -ISB check_sources.py --release
```

To reproduce the separate cylinder calculation, take [explicit_part.tar.xz](https://github.com/jaideepsaipadhi/the-strouhal-prize/blob/7133f34addb4ccad225891c550afb4a70cabc25e/prod/final_proof/data/re50/final/explicit_part.tar.xz) and [beta916.npz](https://github.com/jaideepsaipadhi/the-strouhal-prize/blob/7133f34addb4ccad225891c550afb4a70cabc25e/prod/final_proof/scripts/a909/beta916.npz) from the linked revision. In a temporary directory containing those files and [the pinned wake_bounds.py](https://github.com/rharriszzz/ai-works/blob/3e0f5d7924eb0c2dec3256f0a1690ef7a8a363df/tools/wake_bounds.py), the command is `python3 -ISB wake_bounds.py explicit_part.tar.xz beta916.npz`. No project simulation or numerical replay is part of this literature review.
