# Working on openAgent

Read [AGENTS-shape.md](AGENTS-shape.md) and [project.yaml](project.yaml) before changing the assembly. Start from this root to see both pinned repositories.

- Keep the manifest, pins, assembly validation and project navigation here.
- In `spec/`, use `docs/` for walkthroughs, `openspec/` for proposals and decisions, and `specs/` for numbered feature plans when needed. Run OpenSpec from `spec/`.
- In `code/`, keep future product code and implementation tests. Reuse the existing component interfaces. A design proposal grants no authority to deploy or enroll a participant.
- Use synthetic examples. Exclude private addresses, tenant and session identifiers, credentials, live transcripts and internal evidence from all three public repositories.
- Keep communication and workload authorization independent. Distinguish documentation validation from runtime, pilot and deployment evidence.

Run `make validate` at this root. When advancing a leg, update its gitlink, pin and any workflow references together as described in [the shape rules](AGENTS-shape.md).
