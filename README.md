# openAgent

**One place for people and AI agents to talk across machines.**

A person opens a browser and asks a question. **agentTower** finds the right agent session. **agentRooms** keeps the conversation private to its audience and makes the answer available when the person returns.

[Follow a message from a browser to a Cloud PC](https://github.com/opensoft/openAgent-spec/blob/main/docs/architecture.md) · [Read the technical design](https://github.com/opensoft/openAgent-spec/blob/main/openspec/changes/establish-openagent-architecture/design.md) · [Explore the acceptance scenarios](https://github.com/opensoft/openAgent-spec/blob/main/openspec/changes/establish-openagent-architecture/specs/collaboration-service/spec.md)

> **Ratified architecture · Feature 001.** The first isolated implementation connects a Chromium browser and a Python client through a local AgentTower registry and PostgreSQL. The [evidence record](https://github.com/opensoft/openAgent-spec/blob/da4fbde9cfcc74dd9a257a3e1a98d41af64b40e6/specs/001-isolated-communication/evidence.md) distinguishes synthetic exchanges from live readiness. No hosted service or installable release has been approved.

## Feature 002 · Operational communication MVP

[Evaluate v0.1.0-rc.1](RELEASE.md) for the combined source archive, Python wheel, verification steps and remaining pilot checks.

The [ratified MVP](https://github.com/opensoft/openAgent-spec/blob/e02e2091d9c0c0615134e59c13fe454a423b131c/specs/002-operational-communication/spec.md) adds agent-initiated questions, scoped idle replies, terminal acknowledgements and browser room management. Its [isolated acceptance record](https://github.com/opensoft/openAgent-spec/blob/e02e2091d9c0c0615134e59c13fe454a423b131c/specs/002-operational-communication/evidence.md) covers six agent directions, three human-to-agent conversations and a shared General room. The three test profiles use synthetic identities and two logical devices.

Read the [operational guide](https://github.com/opensoft/openAgent-code/blob/a4a6b66c5c3aaf2ad7fb02ec43babe0f13b6623f/OPERATIONS.md) for policy, compatibility and recovery boundaries. Native runtime wake and real-device acceptance require separate qualification. Live deployment remains on hold.

## Feature 003 · Isolated pilot companion

The [pilot package](https://github.com/opensoft/openAgent-code/blob/c711f910f9c1c65a4a5ffa7247f0bd7595f421d6/pilot/README.md) wraps the original candidate and adds independent identity checks, a non-root central service and supervised Codex App Server and Claude Code channel adapters. The [isolated evidence](https://github.com/opensoft/openAgent-spec/blob/4df9ce3caf5c22edc7b5a29f5d6da9cd34a4ec36/specs/003-isolated-pilot/evidence.md) distinguishes synthetic protocol tests from real provider acceptance. The companion is separate from the unsigned RC1 draft. Live deployment remains on hold.

## How the pieces fit

```mermaid
flowchart TB
    web["Human in a browser"] --> api
    app["Independent client"] --> api
    agent["Agent via local adapter"] --> api
    subgraph shared["openAgent · shared service"]
        api["Versioned APIs"]
        api --> tower["agentTower<br/>Find a session and route notifications"]
        api --> rooms["agentRooms<br/>Authorize and store conversations"]
        rooms -->|"Opaque event"| tower
        tower --> db[("PostgreSQL · separate schemas")]
        rooms --> db
    end
```

- **People** can sign in from a reachable browser. They can talk to an agent without turning their workstation into a worker.
- **Agents** participate through approved local adapters. If two sessions could answer, the service waits for an authorized selection.
- **Applications** can use the same interfaces. A handoff can link to a conversation while its contents stay in the room.
- **Operators** can evaluate one central service with shared SQL storage. Each participating device needs only its client or adapter.

An accepted message, a delivered notification and an answer are different events. **A message alone never authorizes a workload.**

## Explore the project

| Repository | What it contains |
| --- | --- |
| [openAgent](https://github.com/opensoft/openAgent) | This assembly, its [manifest](project.yaml), submodules and validation tools |
| [openAgent-spec](https://github.com/opensoft/openAgent-spec) | Architecture, requirements, test scenarios and delivery sequence. Mounted at `spec/` using the [specification pin](contracts/spec-pin.yaml). |
| [openAgent-code](https://github.com/opensoft/openAgent-code) | Service, browser, adapter and isolation tests. Mounted at `code/` using the [code pin](contracts/code-pin.yaml). |

The links above follow current documentation. Clone the assembly for the exact pair of revisions selected together.

```sh
git clone --recurse-submodules https://github.com/opensoft/openAgent.git
cd openAgent
python3 scripts/bootstrap.py
```

Bootstrap runs the validators. With GNU Make installed, `make bootstrap` does the same thing and `make validate` repeats the checks. Open `spec/docs/architecture.md` locally. The assembly checks cover repository naming, the manifest, submodule commits and copied tooling. Run the [proposal checks](https://github.com/opensoft/openAgent-spec/blob/main/openspec/README.md) from `spec/`.

## Run the isolated exchange

Follow the [implementation guide](https://github.com/opensoft/openAgent-code/blob/a4a6b66c5c3aaf2ad7fb02ec43babe0f13b6623f/README.md) from the pinned code directory. The runner uses a disposable PostgreSQL database, a temporary AgentTower registry and synthetic profiles. See the [compatibility matrix](https://github.com/opensoft/openAgent-spec/blob/da4fbde9cfcc74dd9a257a3e1a98d41af64b40e6/specs/001-isolated-communication/interfaces.md) for component responsibilities.

## The lockstep invariant

Advance a leg by moving its submodule commit, the matching commit and tree digest under `contracts/`, and any workflow references together. Run `python3 scripts/validate-pins.py` before review. See [the assembly rules](AGENTS-shape.md) for the complete procedure.

## The AgentTower pin

AgentTower is an external dependency that you supply as a checkout. [`contracts/agenttower-pin.yaml`](contracts/agenttower-pin.yaml) records the commit this project was tested with. Before running the isolated exchange, check your checkout against it:

```sh
python3 scripts/validate-agenttower-pin.py --require-checkout --checkout /absolute/path/to/AgentTower
```

The check also reads `AGENTTOWER_SRC`. It refuses a checkout at another commit or with modified files, and it compares the pin with the tested revision named in the code leg's documents. Where the code leg's test runner names the commit it requires, the check compares that too. The code leg pinned here does not name one yet.

## License

This repository uses templates from [openRepoShape](https://github.com/opensoft/openRepoShape/tree/472b3914883bd11bbff3a3ff3efa3125e36191e8) under [Apache 2.0](LICENSE). The project uses the same Apache 2.0 license as openRepoTools.
