---
id: MS-008
type: milestone
title: "M8: Agent control"
status: done
target_date: null
references: [docs/vision/VISION.md, docs/engine/CONTRACT.md, docs/engine/FRAME-LEDGER.md, docs/engine/SYSTEM-MANIFEST.md]
created: 2027-01-01
updated: 2027-01-01
---
# MS-008: M8: Agent control

## Goal

An AI agent can fully control Gaia through a versioned control protocol: every action available through the CLI, now or in the future, is available to the agent, and it can observe and check a running scene without direct access to the engine's internals.

## Exit criteria

- [x] An agent can list a running scene's systems and manifests, step the scene, and read the frame ledger, using only the protocol. (EPIC-023, STORY-027)
- [x] Every protocol command is versioned, and its request and response schemas are checked in the gate. (EPIC-022, STORY-026)
- [x] A scripted agent finds and explains a seeded fault through the protocol alone, and the protocol refuses any command outside the agent's declared rights. (EPIC-024, STORY-028; EPIC-026, STORY-030)
- [x] Every action in the Gaia CLI has a protocol command with the same effect, and a test checks that no CLI action is missing from the protocol. (EPIC-025, STORY-029)

## Out of scope

- A graphical interface for people.
- Any command that changes engine source code or the repository.
- Remote control over a network, until the protocol's local form is measured.

## Risks

- The protocol may grow past what the ledger and manifests can back, so each command needs a reason to exist.
- Giving an agent control of a running scene is a security surface, so the rights model must be tested, not assumed.
- Exit criterion 3 is a scripted agent, not an LLM, until an LLM is measured against the same task.
