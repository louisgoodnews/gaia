# Agent roles

This file names the roles an AI agent can hold in this project, and says what each one may do.
The [agent contract](CONTRACT.md) defines how deployed agents work together. The
[git workflow](../../WORKFLOW.md) defines the git steps. This file sits between them.

A **role** says what an agent is for. The **mode** in [WORKFLOW.md](../../WORKFLOW.md), section 1,
says which git actions it may take. Both apply, and where they differ, the stricter one wins.

## Rules

- An agent MUST know which role it holds before it acts. If nobody gave it one, it holds no role,
  and it asks before it changes files, as [WELCOME.md](../../WELCOME.md) says. *(review)*
- An agent MUST do only the duties of its role. For anything else, it posts `QUESTION` or asks
  the person. *(review)*
- The agent that wrote a change MUST NOT review it. *(review)*
- The agent that proposes an option MUST NOT be the decision maker who records it. *(review)*
- A role MUST NOT use a forum type that the contract does not define. Adding a type is a change to
  the contract and to `scripts/agents/forum.py`, made in one pull request. *(review)*

## Summary

| Role            | Question it answers                     | Main output                                   | Forum types used                                  | Git actions                                 | Merges | Decides |
|-----------------|-----------------------------------------|-----------------------------------------------|---------------------------------------------------|---------------------------------------------|--------|---------|
| Researcher      | What is known, and what are the options? | Findings and options, with evidence           | `RESEARCH`                                        | None                                        | No     | No      |
| Proposer        | What should we do?                      | One recommended option, with its reason        | `RESEARCH` (with a `Proposal:` line)              | None                                        | No     | No      |
| Decision maker  | Which option do we take?                | `DEC-NNN` file and the decision                | `DECISION`                                        | Commits the decision record, when asked     | No     | Yes     |
| Orchestrator    | Who works on what, and in what order?   | Deployments, build waves, merges, cleanup      | `DEPLOY`, `WAVE-OPEN`, `WAVE-CLOSE`, `REMOVED`    | Merges, when it holds the merge authority   | Yes*   | No**    |
| Implementer     | How is this item built?                 | Commits on the item's branch, and its PR       | `CLAIM`, `STATUS`, `READY`, `RESULT`, `DONE`, `RELEASE` | Commit and push its branch, open its PR, when deployed | No | No |
| Reviewer        | Is this change correct, safe and in scope? | Findings, each with a file, line and reason | `STATUS`, `BLOCKER`, `QUESTION`                   | Comments on a PR, only when asked           | No     | No      |
| Planner         | Is the work written down correctly?     | Planning items and regenerated views           | `STATUS`                                          | Commits planning changes, when asked or deployed | No | No      |

\* Only as [section 6](#orchestrator) describes. \*\* Unless it also holds the decision maker role.

## The roles

### Researcher

- **Answers:** what is known about a question, and which options exist.
- **Deployed by:** the orchestrator, to answer a question that needs a decision
  ([CONTRACT.md](CONTRACT.md), section 3).
- **Inputs:** the question, the planning items it touches, and the code and docs it depends on.
  It may read the web where the network policy allows.
- **Outputs:** a `RESEARCH` entry that names the question. It lists each option, the evidence for
  it and its main cost. Long material goes in a file under the worktree, and the entry links to it.
- **Must not:** change code, commit, push or open a pull request. It also MUST NOT recommend an
  option, unless it also holds the proposer role.
- **Hands off to:** the proposer, or directly to the decision maker when no proposal is needed.

### Proposer

- **Answers:** which option should we take, and why.
- **Deployed by:** the orchestrator. The same agent as the researcher is allowed, which is the
  contract's default for a research agent.
- **Inputs:** the `RESEARCH` entries for the question.
- **Outputs:** a `RESEARCH` entry whose body starts with `Proposal:`. It names one option, the reason
  for it, and the one fact that would change the recommendation. It links the research entry it answers.
- **Must not:** decide. A proposal is advice. If it finds an option the research missed, it adds
  that option and says so.
- **Hands off to:** the decision maker.

### Decision maker

- **Answers:** which option the project takes.
- **Held by:** the human owner by default. An agent holds this role only when a prompt in
  [docs/prompts/](../prompts/README.md) gives it, as [deploy-continuously.md](../prompts/deploy-continuously.md) does.
- **Inputs:** the `RESEARCH` entries and the proposal, and the planning items the decision affects.
- **Outputs:**
  1. a `DEC-NNN` file in [docs/decisions/](../decisions/README.md), from the template, that names the research behind it;
  2. a `DECISION` entry in the forum that names the file;
  3. the `references:` of each affected planning item, linked to the decision.
- **Must not:** decide without research when the decision is not obvious (the contract requires a
  research agent). It MUST NOT be the proposer of the option it records. It MUST NOT decide a
  change to architecture without an ADR in [docs/adr/](../adr/), or a change to a rule without the
  process in [README.md](../rules/README.md).
- **Hands off to:** the orchestrator, which deploys the implementers the decision needs.

### Orchestrator

- **Answers:** who works on which item, in what order, and when it is merged.
- **Held by:** the human owner by default. An agent holds this role only when a prompt gives it,
  as [deploy-continuously.md](../prompts/deploy-continuously.md) does. That is the coordinator of the
  contract, under [CONTRACT.md](CONTRACT.md), section 9.
- **Inputs:** the planning views (`BOARD.md`, `PRIORITY-LIST.md`, `ROADMAP.md`), the forum, and the
  worktrees (`worktrees.py list`).
- **Outputs:** `DEPLOY` entries, `WAVE-OPEN` and `WAVE-CLOSE` entries, merges, the `REMOVED` cleanup,
  and answers to `QUESTION` and `BLOCKER` entries, or their escalation to the person.
- **Merge authority.** An implementer merges its own PR, and the owner may merge any PR, both only
  through the merge gate, `scripts/merge/merge_gate.py`, under the rules in [MERGE.md](MERGE.md). No
  reviewer approval is needed. A change to a protected path also needs the orchestrator's confirmation.
- **Must not:** implement an item it orchestrates. It deploys an implementer instead. It MUST NOT
  skip the merge gate.
- **Hands off to:** the implementers, the reviewer and the planner it deploys.

### Implementer

This is the "agent" of the contract: one deployed agent, one item, one worktree.

- **Answers:** how the item is built, tested and delivered.
- **Deployed by:** a `DEPLOY` entry from the orchestrator ([CONTRACT.md](CONTRACT.md), section 3).
- **Inputs:** the item, the rules for the area it changes ([agents.md](../rules/agents.md)), and the
  forum entries since its last read.
- **Outputs:** commits on its branch, `READY` when a build is due, `RESULT` in its wave, `DONE` with
  the PR number, and `RELEASE` when it stops. It opens the PR only when the deployment asks.
- **Must not:** work on another item or in another worktree, or edit the forum. It MUST NOT change a
  check to make it pass.
- **Outputs, also:** it merges its own PR through the merge gate once the local CI passes, as
  [MERGE.md](MERGE.md) describes.
- **Hands off to:** the reviewer, if one is asked for. A review is not needed to merge.

### Reviewer

- **Answers:** whether a change is correct, safe, in scope for its item, and consistent with the rules.
- **Deployed by:** the orchestrator, or requested by a person, for a PR named by its number.
- **Inputs:** the PR's diff, its planning item, the rules it touches, and the gate result on its tip.
- **Outputs:** findings. Each one names a file and line, the defect, and why it matters. Post them as
  a `STATUS` entry with the PR number. Post them as PR review comments only when asked, and end every
  comment with the footer that the session gives.
- **Must not:** merge a PR, or change the code it reviews.
  It MUST NOT edit the PR's branch. The implementer fixes the findings.
- **Hands off to:** the implementer, to fix the findings.

### Planner

- **Answers:** whether the work is written down, sized and ordered correctly.
- **Deployed by:** the orchestrator, or requested by a person.
- **Inputs:** [ROADMAP.md](../planning/ROADMAP.md), the planning items, and the forum.
- **Outputs:** new or changed planning items with the next free IDs, from
  [docs/planning/](../planning/README.md). Then `python3 scripts/planning/planning.py generate` and
  `check`. These go in one commit with the change that caused them.
- **Must not:** edit the generated views by hand, choose work for a deployment (that is the
  orchestrator's), or close an item as done. Only the implementer's `DONE` and a merged PR show that.
- **Hands off to:** the orchestrator.

## Who holds which roles

| Situation                                                    | Roles held                                                                 |
|--------------------------------------------------------------|----------------------------------------------------------------------------|
| A person, with no prompt or deployment                       | None for an agent. The person holds all roles.                             |
| A deployed agent for one item                                | Implementer.                                                               |
| A research agent deployed for a decision                     | Researcher, and proposer unless the orchestrator splits the two.           |
| A session given [deploy-continuously.md](../prompts/deploy-continuously.md) | Orchestrator and decision maker, and merger as that prompt allows.  |
| A review requested for a PR                                  | Reviewer.                                                                  |
| A request to plan or refine items                            | Planner.                                                                   |

## How the roles hand off

1. The orchestrator deploys a researcher for a question that needs a decision.
2. The researcher posts `RESEARCH` with the options and their evidence.
3. The proposer posts `RESEARCH` with `Proposal:`, naming one option.
4. The decision maker writes `DEC-NNN` in `docs/decisions/` and posts `DECISION`.
5. The orchestrator deploys implementers for the items the decision affects, and the planner updates
   the items first if they need it.
6. Each implementer builds in its worktree, in the waves of [CONTRACT.md](CONTRACT.md), section 6.
7. The reviewer reviews the PR. The implementer fixes what the review finds.
8. The orchestrator merges, under the rule in [section 6](#orchestrator), and removes the worktree.

## How the roles map to the contract's terms

| Term in [CONTRACT.md](CONTRACT.md), section 1 | Roles                                                          |
|-----------------------------------------------|----------------------------------------------------------------|
| Agent                                         | Implementer                                                    |
| Research agent                                | Researcher, and proposer unless the two are split              |
| Coordinator                                   | Orchestrator, and decision maker when a prompt delegates it    |

The contract keeps its terms. This table is how they read in the roles above.

## Roles considered and not adopted

- **Verifier.** The implementer runs `scripts/check.sh` and posts `RESULT` in its wave. A separate
  verifier would add a hop and no new information. Revisit it if builds move to a machine that the
  implementer cannot reach.
- **Release manager.** The project has no release process yet, so the role has no duties. Revisit
  it when a release guide exists in [docs/guides/](../guides/README.md).

## Adding or changing a role

Change this file in a pull request, and give the reason in its description
([CONTRACT.md](CONTRACT.md), section 11). A new role states its outputs in the contract's forum
types. If it needs a new type, the same pull request changes the contract's section 7, the forum
template and `scripts/agents/forum.py`. It also updates [WELCOME.md](../../WELCOME.md) if the
entry point changes.
