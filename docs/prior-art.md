# Prior art and positioning

Detecting that a headline does not match its article is an established research topic; fact1 does
not claim to have invented it. Work we know of (not exhaustive — please open an issue if we missed
something closer):

* **Yoon et al., 2018** (arXiv:1811.07066) — headline/body incongruity with a large automatically
  built dataset.
* **BaitWatcher** (arXiv:2003.11459) — lightweight web interface for incongruent headline detection.
* **ExHalder** (arXiv:2302.05852) — headline hallucination detection with explanations.
* **Fake News Challenge FNC-1 (2017)** — headline/body *stance* classification.
* Graph-network approaches to headline-body incongruence (e.g. IEEE Access, 2021).

**What these mostly do:** one pair type (headline ↔ body), usually a single "incongruent / consistent"
label or a stance, often aimed at clickbait.

**What fact1 tries to add (hypotheses to be tested, not established facts):**
1. A *fine-grained, linguistically defined taxonomy* (modality, negation, temporal, attribution,
   context) with severity, rather than one binary label.
2. *Multiple repurposing formats* from one verified article (headline, social, newsletter, script).
3. *Editor workflow*: span-level evidence, accept/fix/ignore with a recorded reason, version diff.
4. An *open evaluation kit* so a newsroom can test whichever AI tool it uses against its own policy.

Still to review before any claim of novelty: GitHub projects and commercial tools for headline QA,
summarisation-faithfulness benchmarks, and newsroom-tool programmes (RJI, Lenfest, Knight).
