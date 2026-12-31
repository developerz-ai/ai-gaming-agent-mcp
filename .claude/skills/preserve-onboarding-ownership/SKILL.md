---
name: preserve-onboarding-ownership
description: Apply when changing or rerunning onboarding in this repository, to distinguish generated run evidence from maintainer-owned files.
---

1. Treat `.dz/onboarding/scorecard.md` as a snapshot of the latest onboarding run, not a durable place for manual edits. Replace the snapshot as a whole and keep the run ID, timestamp, command results, and remaining gaps together.
2. Treat `docs/idea/` pages and `docs/standards/README.md` as maintainer-owned once created. Correct existing pages in place and make onboarding seed only missing pages. Preserve existing maintainer policy and lifecycle scripts on reruns rather than reapplying templates.
3. When changing onboarding behavior, verify that a rerun refreshes the scorecard while leaving an edited documentation page and an existing lifecycle script unchanged. Report successful checks separately from unresolved access or layout gaps.
