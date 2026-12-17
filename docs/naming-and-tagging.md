# Azure naming and tagging conventions

Applies to every Azure resource in the Contoso Health Partners subscription, created by any repo.
Act 1.3 (MSS-7) sets the naming convention, which applies from the first resource group because a
name can't be changed later. The tagging standard arrives in Act 2.1. `patient-directory` is a 2016
app, and its resources go into Azure untagged. Tagging starts with `referral-intake`, a 2021 app
built with Bicep from the start, and the org then back-fills tags onto `patient-directory`.

Azure has supported tags since 2014, so the 2016 team could have tagged its resources and didn't.
Bicep became production-ready in March 2021
([Bicep FAQ](https://learn.microsoft.com/azure/azure-resource-manager/bicep/frequently-asked-questions)),
in time for the 2021 team.

Based on the Cloud Adoption Framework (CAF):
[Define your naming convention](https://learn.microsoft.com/azure/cloud-adoption-framework/ready/azure-best-practices/resource-naming#choose-naming-components)
and
[Define your tagging strategy](https://learn.microsoft.com/azure/cloud-adoption-framework/ready/azure-best-practices/resource-tagging#use-foundational-tagging-categories).

## Names

```text
<type>-<workload>-<env>[-<instance>]
```

| Component | Rule | Example |
|---|---|---|
| `type` | The CAF [resource abbreviation](https://learn.microsoft.com/azure/cloud-adoption-framework/ready/azure-best-practices/resource-abbreviations). | `rg`, `app`, `sql`, `kv`, `st` |
| `workload` | The workload code from the table below. | `patdir` |
| `env` | `test` or `prod`. No other value exists (PLAN.md, *Environments*). | `test` |
| `instance` | Three digits, only when two resources would otherwise share a name. | `001` |

- Lowercase, hyphen-delimited. A resource type that forbids hyphens (storage accounts) drops
  them: `stpatdirtest`.
- 🏛 **No region component.** The `guardrail-allowed-locations` policy permits only `westus2`
  (`contoso-base-infra/guardrails/main.bicep`), so a region in the name carries no information. A
  name can't be changed after creation
  ([Organize your Azure resources](https://learn.microsoft.com/azure/cloud-adoption-framework/ready/azure-setup-guide/organize-resources#establish-a-consistent-naming-convention)),
  so if a second region is ever allowed, that is the point to add the component, before anything
  is created there.
- Workload codes are short because some names have tight limits: Key Vault and storage account
  names allow 24 characters, so `kv-patient-directory-prod` (25) does not fit.

| Workload code | Repo | Defined |
|---|---|---|
| `patdir` | `patient-directory` | Act 1.3 |

Each app adds its row when it first creates an Azure resource. Subscription-wide resources in
`contoso-base-infra` use the purpose as the workload (`rg-guardrail-probe`); budgets and policy
assignments keep the names in `guardrails/README.md`.

## Tags

From Act 2.1, every resource group and every resource that accepts tags carries all five. Keys and
values are lowercase.

| Key | Values | Category (CAF) | What it is evidence of |
|---|---|---|---|
| `app` | Repo name: `patient-directory`, `referral-intake`, `caretasks`, `contoso-base-infra` | Functional | Which system a resource belongs to: the system inventory Act 3 needs. |
| `env` | `test` or `prod` | Functional | Which resources are production. |
| `owner` | The owning team: `enterprise` for `patient-directory`, `platform` for `contoso-base-infra` | Ownership | Who is accountable for the resource. |
| `data-class` | `phi` if the resource stores or processes patient data; otherwise `none` | Classification | Which resources are in HIPAA scope. |
| `repo` | GitHub repo that defines it: `pjfitzgibbons/contoso-patient-directory` | Functional | Where its change history lives. |

- `data-class: phi` is set by what the resource *would* hold in the fiction. Every byte is
  synthetic, but the scope question is the one an auditor asks.
- A tag value is never sensitive. Tags are stored as plain text and show up in cost reports,
  deployment history and exported templates
  ([Use tags](https://learn.microsoft.com/azure/azure-resource-manager/management/tag-resources#tag-usage-and-recommendations)).
- 🏛 **Resources do not inherit resource group tags**
  ([Inherit tags](https://learn.microsoft.com/azure/azure-resource-manager/management/tag-resources#inherit-tags)).
  Each Bicep resource sets `tags` itself, from one `tags` object per template.
- The back-fill is done by hand and nothing enforces it. A tag missing at Act 3 is a control-matrix
  finding. Enforcement through Azure Policy (*Require a tag*, *Inherit a tag from the resource group*)
  belongs to Act 7.5.

## First resource group

`rg-patdir-test`, in `westus2`, untagged on purpose. Resource groups have no cost.

```bash
az group create -n rg-patdir-test -l westus2
az group show -n rg-patdir-test --query '{name:name, location:location, tags:tags}'
```

From Act 1.6 the group is defined in Bicep in `patient-directory`, under the same name and still
without tags. Act 2.1's back-fill adds the tags there.
