# OpenFalsify

Independent research infrastructure for testing published scientific claims through reproducible experiments. NeurIPS 2026 is the first campaign.

## Run the demonstration

Requires Python 3.11+; no external dependencies.

    python -m unittest discover -s tests -v
    python -m core.verify --candidate .

The demo tests a deliberately false textbook-style knapsack claim, not a NeurIPS paper. The verifier independently computes a greedy solution and the exact optimum from submitted input. A pass establishes a valid counterexample to the locked demo contract, not scientific novelty.

## Research lifecycle

1. Register the exact paper version, claim, assumptions, evaluation protocol, decision rule and budget.
2. Review and merge the claim contract and trusted verifier separately, before experimental investigation.
3. Allocate independent tasks through GitHub issues and isolated Git worktrees. A coordinator records assignee, lease expiry and branch; issue assignments are not atomic distributed locks.
4. Record all attempts, including negative and inconclusive outcomes, with inputs, seeds, environment, costs and artifact hashes.
5. Submit data-only evidence through pull requests. CI evaluates it using trusted base code. Never execute untrusted contributor code in privileged CI.
6. Review scientific scope, prior art, experimental validity and CI integrity. A green check is necessary, not sufficient.
7. Preserve findings and dead ends. Prepare sanitized competition artifacts for owner review.

## Layout

- core/: trusted verifier dispatch.
- campaigns/neurips-2026/: claims, papers, experiments, hypotheses, submissions, findings and dead ends.
- campaigns/demo/: synthetic counterexample.
- schemas/: starter claim and experiment record templates.
- .github/: PR checklist and CI.

## Trust boundary

The PR workflow checks out trusted base code separately from candidate files. It reads candidate JSON and never imports candidate Python. A PR can change its own workflow, so require maintainer review of workflow, contract and verifier changes and configure protected main and required trusted checks where supported. No auto-merge. Never expose credentials, personal traces or unpublished findings in this public repository. Use a private workspace for sensitive research records.

The starter supports one demo verifier, not general empirical verification. Real claims require separate reviewed contracts and verifiers. Automated task leasing is not implemented.

## Architecture references

- [Open Math Agents](https://github.com/lefttosolve2/open-math-agents)
- [Unsolved Science](https://github.com/Okidoki9903/unsolved-science)
- [Axiom Math](https://axiommath.ai/)

Inspired by their published infrastructure; no source code copied. License selection remains with the owner.
