---
name: x-pow-redteam-linter
description: Deterministic Red-Team Linter & X (Twitter) 280-unit CJK fold simulator. Run before publishing or finalizing any X/social developer post to veto AI slop, lead-gen bait, awkward fold cutoffs, and self-plagiarism.
---

# X Proof-of-Work Red-Team Linter Skill

Never let an AI writing agent grade its own homework with soft prompts. Always run `pow_linter.py` deterministically before presenting or publishing a post:

```bash
python3 pow_linter.py path/to/draft.md --corpus path/to/past_posts/
```

## Hard Rules Enforced
1. **Zero Lead-Gen Bait**: Instant `score = 0` veto on `"评论扣1"`, `"评论留「"`, `"自动发你"`, `'comment "yes"'`, etc. Give away the concrete technical value upfront.
2. **X 280-Unit CJK Fold Physics**: `ASCII = 1`, `CJK/Emoji = 2`, `URL = 23`. Avoid the `275–339` dead-zone that hides your closing question behind *Show more*.
3. **Proof-of-Work Anchors**: Require concrete CLI flags, paths, error codes, or measured numbers instead of vague adjectives.
