# technical-writer — ms-security-docs

<a id="technical-writer-decision-owners"></a>

## 1. Who owns which decision

The technical writer says where a statement belongs and whether it is clear. Whether it is right
belongs to its owner:

| Subject | Owner |
|---|---|
| Azure topology, service selection, tier | `azure-architect` |
| Control posture, compliance applicability, the control matrix, any claim of compliance | `security-officer` |
| How code, migrations, tests and tooling are built | `implementer` |
| How a diagram or chart is drawn | `graphic-designer` |

<a id="technical-writer-legacy-apps"></a>

## 2. The legacy apps are documented as they are

Acts 1–3 are naive on purpose. Docs about the legacy apps describe them **as they are,
insecurely**. Do not document the fixed version early, and do not soften the description.

<a id="technical-writer-out-of-scope"></a>

## 3. What these rules do not cover

`blog/**` follows `.claude/rules/blog-voice.md`, not the authoring rules.
