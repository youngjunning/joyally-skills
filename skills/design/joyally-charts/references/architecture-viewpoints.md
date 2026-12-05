# Architecture viewpoints

Choose the view from the reader's question before choosing a renderer. A diagram type describes a visual grammar; it does not certify a modelling standard.

| Reader question | First view | Current route |
| --- | --- | --- |
| Who uses the system and which neighbouring systems does it contact? | System context | `architecture` with `meta.architecture_view: "c4-system-context"` |
| Which applications and data stores make up one system? | Container view | Generic `architecture`; do not label it C4 conformant until system ownership and container semantics have been checked separately |
| Which modules collaborate inside a container? | Component or layered view | Generic `architecture` or the layered HTML route; verify scope and dependencies against source |
| How does one request or failure execute? | Runtime view | `sequence`, `workflow`, or `lifecycle` |
| Where do instances run and which boundaries do they cross? | Deployment view | `architecture`; use `deployment-ownership` only when the owner, region, private state and crossing facts are known |
| How is data structured or transferred? | Data view | `erd` or `dataflow` |

The C4 system context profile is an opt-in semantic gate on the existing architecture renderer. It is limited to one in-scope software system and directly related people or neighbouring software systems. Set `meta.system_id` to the in-scope node and `c4_kind` on every component (`person` or `software-system`). Give each component a short responsibility in `sublabel`, and label every directed relationship. The renderer displays the C4 kind; `tag` is reserved for that label in this view. Keep infrastructure and nested deployment boundaries in a separate diagram. See [the example](../runtime/diagram/examples/appointment-portal.c4-context.architecture.json).

The profile checks authored semantics and the ordinary renderer checks geometry. Neither discovers the real system, proves the labels from source, validates relationship wording against behaviour, or implements the full C4 model. A context diagram's technology level should remain low; C4 container diagrams describe applications and data stores, while deployment diagrams map instances to infrastructure. Verify those claims with the relevant source before publication.

Primary C4 references: [system context](https://c4model.com/diagrams/system-context), [container](https://c4model.com/diagrams/container), [deployment](https://c4model.com/diagrams/deployment), and [notation](https://c4model.com/diagrams/notation).
