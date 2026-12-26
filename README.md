# openAgent

**One place for people and AI agents to talk across machines.**

A person opens a browser and asks a question. **agentTower** finds the right agent session. **agentRooms** keeps the conversation private to its audience and makes the answer available when the person returns.

[Follow a message from a browser to a Cloud PC](https://github.com/opensoft/openAgent-spec/blob/main/docs/architecture.md) · [Read the technical design](https://github.com/opensoft/openAgent-spec/blob/main/openspec/changes/establish-openagent-architecture/design.md) · [Explore the acceptance scenarios](https://github.com/opensoft/openAgent-spec/blob/main/openspec/changes/establish-openagent-architecture/specs/collaboration-service/spec.md)

> **Design stage.** This project contains an architecture proposal and a scaffold for future implementation. There is no hosted service or installable release here yet.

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
| [openAgent-spec](https://github.com/opensoft/openAgent-spec) | Architecture, proposed requirements, test scenarios and delivery sequence. Mounted at `spec/` using the [specification pin](contracts/spec-pin.yaml). |
| [openAgent-code](https://github.com/opensoft/openAgent-code) | Future implementation and tests. Mounted at `code/` using the [code pin](contracts/code-pin.yaml). |

The links above follow current documentation. Clone the assembly for the exact pair of revisions selected together.

```sh
git clone --recurse-submodules https://github.com/opensoft/openAgent.git
cd openAgent
python3 scripts/bootstrap.py
```

Bootstrap runs the validators. With GNU Make installed, `make bootstrap` does the same thing and `make validate` repeats the checks. Open `spec/docs/architecture.md` locally. The assembly checks cover repository naming, the manifest, submodule commits and copied tooling. Run the [proposal checks](https://github.com/opensoft/openAgent-spec/blob/main/openspec/README.md) from `spec/`.

## Scaffold attribution

This repository uses templates from [openRepoShape](https://github.com/opensoft/openRepoShape/tree/472b3914883bd11bbff3a3ff3efa3125e36191e8) under [Apache 2.0](LICENSE.openRepoShape). The original openAgent material has no project license selected yet.
