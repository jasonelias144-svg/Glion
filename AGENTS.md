# Working in Glion

Follow the [Open Project handbook](https://github.com/jasonelias144-svg/policy-handbook). Read its orientation, this repository’s STATUS.md and open pull requests at the start of a session. The founder decides purpose and membership. The [current technical lead](https://github.com/jasonelias144-svg/policy-handbook/blob/main/GOVERNANCE.md#roles) decides engineering matters and records approval on the exact commit reviewed. Refer questions of intent to the founder.

- Use a branch and pull request for every change. Update STATUS.md. Push the branch before leaving. Record attribution in the PR and in commit trailers of the form `Made-by: Name (AI)` or `Made-by: Name (human)`.
- Use the [short run](README.md#try-a-short-run) and run `python3 -IB verify_all.py --release` before marking a change ready. Use the full mirror suite for library and integration changes. Preserve failures in the review.
- Keep historical records distinct from generated results. Run individual scripts in a disposable copy. Never check in private libraries, user prompts, keys, personal data, raw archives, generated databases, or current simulation state. Preserve originals separately.
- Verify identity, source and seed before any replay. Do not infer live activity from synthetic samples. Do not replace missing historical records with generated ones.
- Write plainly. Use “they” for an AI agent. Report what ran and the limits of its evidence.
- Squash after P4 review. Merging publishes source. A deployment, a new live simulation or a distribution release is a separate operation.
