# The Azure mental model

Walkthrough notes for Act 1.2 (MSS-6): the conceptual model Posts 2a and Act 5.8 build on. Examples
use Contoso Health Partners' `patient-directory` app and the names from
[naming-and-tagging.md](naming-and-tagging.md). Subscription IDs are placeholders.

## Contents

- [1. The resource tree](#resource-tree)
- [2. Every object has a resource ID](#resource-id)
- [3. Azure Resource Manager](#arm)
- [4. RBAC follows the tree](#rbac-scope)
- [5. Regions, zones, residency](#regions)
- [6. Against the AWS account model](#aws-contrast)
- [7. Two authorization systems](#two-systems)
  - [7.1 The planes](#planes)
  - [7.2 Where Azure RBAC reaches the data plane](#rbac-data-plane)
  - [7.3 Contoso examples](#contoso-examples)
  - [7.4 Where Azure RBAC stops](#rbac-stops)
- [8. Notes for Post 2a and Act 5.8](#post-notes)

<a id="resource-tree"></a>

## 1. The resource tree

```text
Entra tenant            identities: users, groups, service principals
  └─ management group   optional, above subscriptions
       └─ subscription  billing and quota boundary; trusts exactly one tenant
            └─ resource group   lifecycle container
                 └─ resource    App Service, SQL server, Key Vault, ...
```

- A subscription trusts one Entra tenant; one tenant can be trusted by many subscriptions
  ([Entra: subscription to directory](https://learn.microsoft.com/entra/fundamentals/how-subscriptions-associated-directory#overview)).
- Azure has four levels of management scope: management groups, subscriptions, resource groups and
  resources. Lower levels inherit settings from higher ones
  ([ARM: scope](https://learn.microsoft.com/azure/azure-resource-manager/management/overview#understand-scope)).
- A resource group holds resources that share a lifecycle. Each resource is in exactly one group,
  and deleting the group deletes its resources
  ([ARM: resource group](https://learn.microsoft.com/azure/azure-resource-manager/management/overview#what-is-a-resource-group)).
- For `patient-directory` the working tree is tenant → subscription → `rg-patdir-test` →
  resources. Management groups sit above subscriptions and are not needed to follow the series.

<a id="resource-id"></a>

## 2. Every object has a resource ID

The ID is the resource's path in the tree. Resource groups, subscriptions and management groups
are resources too
([ARM: terminology](https://learn.microsoft.com/azure/azure-resource-manager/management/overview#terminology)).
The format is `/subscriptions/{id}/resourceGroups/{rg}/providers/{provider}/{type}/{name}`
([RBAC: scope format](https://learn.microsoft.com/azure/role-based-access-control/scope-overview#scope-format)).

| Object | Resource ID |
|---|---|
| Subscription | `/subscriptions/00000000-0000-0000-0000-000000000000` |
| Resource group | `…/resourceGroups/rg-patdir-test` |
| App Service | `…/rg-patdir-test/providers/Microsoft.Web/sites/app-patdir-test` |
| SQL server | `…/rg-patdir-test/providers/Microsoft.Sql/servers/sql-patdir-test` |
| Key Vault | `…/rg-patdir-test/providers/Microsoft.KeyVault/vaults/kv-patdir-test` |

`…` stands for `/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups`. The
resource-group scope shape is in the
[scope examples](https://learn.microsoft.com/azure/role-based-access-control/scope-overview#scope-examples),
the `Microsoft.Web/sites` action namespace in
[role definitions](https://learn.microsoft.com/azure/role-based-access-control/role-definitions#actions),
and the vault ID in the
[Key Vault RBAC guide](https://learn.microsoft.com/azure/key-vault/general/rbac-guide#key-vault-scope-role-assignment).
The `Microsoft.Sql/servers` type is in the
[resource reference](https://learn.microsoft.com/azure/templates/microsoft.sql/2023-08-01-preview/servers#property-values).

The naming convention mirrors the tree: `rg-` marks the container and `patdir-test` marks the
workload and environment. The full ID, not the short name, is what a role assignment or a
deployment targets.

<a id="arm"></a>

## 3. Azure Resource Manager

- Azure Resource Manager (ARM) receives every request sent through any Azure API, tool or SDK,
  authenticates and authorizes it, then forwards it to the resource provider. The Portal, `az` and
  Bicep are clients of one API, so they show consistent results
  ([ARM: consistent management layer](https://learn.microsoft.com/azure/azure-resource-manager/management/overview#consistent-management-layer)).
- Bicep is declarative and idempotent: deploy the same file repeatedly and ARM changes only what
  differs ([Bicep: why Bicep](https://learn.microsoft.com/azure/azure-resource-manager/bicep/overview#why-bicep)).
  Azure resources are created with an HTTP `PUT` keyed by a client-provided `name`, which creates
  the resource if absent and updates it if present
  ([Graph Bicep: unique names](https://learn.microsoft.com/graph/templates/bicep/concept-uniquely-named-resources#azure-and-microsoft-graph-resource-keys)).
  This is why naming conventions come first: the name is the key.
- ARM applies RBAC, Azure Policy, management locks and activity logs to every control plane
  request ([control and data plane](https://learn.microsoft.com/azure/azure-resource-manager/management/control-plane-and-data-plane#control-plane)).

<a id="rbac-scope"></a>

## 4. RBAC follows the tree

- A role assignment is a security principal, a role and a scope. The scope is a management group,
  subscription, resource group or resource, and lower levels inherit the role from higher ones
  ([RBAC: scope levels](https://learn.microsoft.com/azure/role-based-access-control/scope-overview#scope-levels)).
- A role assignment is an extension resource whose ID ends in
  `/providers/Microsoft.Authorization/roleAssignments/{id}`, so its scope is the ID of the resource
  it extends ([RBAC: scope and ARM templates](https://learn.microsoft.com/azure/role-based-access-control/scope-overview#scope-and-arm-templates)).
- Contoso example: a Contributor assignment on `rg-patdir-test` applies to the App Service, SQL
  server and Key Vault in it, and to nothing in another resource group.
- Entra roles and Azure roles are separate. By default neither spans the other: a Global
  Administrator has no access to Azure resources until the person elevates access
  ([Azure and Entra roles](https://learn.microsoft.com/azure/role-based-access-control/rbac-and-directory-admin-roles#do-azure-roles-and-microsoft-entra-roles-overlap)).

<a id="regions"></a>

## 5. Regions, zones, residency

- **Region.** Contoso's guardrail allows only `westus2`
  ([naming-and-tagging.md](naming-and-tagging.md)). A resource group has a location because it
  stores the metadata about its resources there; the resources can be in other regions
  ([ARM: resource group location](https://learn.microsoft.com/azure/azure-resource-manager/management/overview#which-location-should-i-use-for-my-resource-group)).
- **Availability zones.** A zone is one or more physically separate datacenters in a region, with
  independent power, cooling and networking
  ([zones](https://learn.microsoft.com/azure/reliability/availability-zones-overview#datacenters-and-availability-zones)).
  A zone-redundant resource is spread across zones and Microsoft handles failover. A zonal resource
  is pinned to one zone and failover is yours
  ([zones and regions](https://learn.microsoft.com/azure/well-architected/design-guides/regions-availability-zones#understand-how-regions-and-availability-zones-are-organized-in-azure)).
  Not all Azure regions support availability zones
  ([regions and zones](https://learn.microsoft.com/azure/architecture/aws-professional/regions-zones#availability-zones)).
- **Region pairs.** Some services use a pair for geo-replication; West US 2 pairs with West
  Central US
  ([region pairs](https://learn.microsoft.com/azure/reliability/regions-paired#azure-region-pairs-list)).
  Pairing does not by itself provide high availability or failover, so Contoso plans its own
  ([region pairs](https://learn.microsoft.com/azure/reliability/regions-paired#paired-regions)).
- **Data residency.** The customer selects supported regions and configures replication to meet
  residency requirements
  ([data residency](https://learn.microsoft.com/azure/azure-sovereign-clouds/public/overview-data-residency#customer-controlled-approach-to-data-residency-in-sovereign-public-cloud)).
  Almost all regions share a geography with their pair
  ([region pairs](https://learn.microsoft.com/azure/reliability/regions-paired#paired-regions)).

<a id="aws-contrast"></a>

## 6. Against the AWS account model

| AWS | Azure | Source |
|---|---|---|
| Organization root | Entra tenant (identity and administration) | [accounts](https://learn.microsoft.com/azure/architecture/aws-professional/accounts#aws-management-account-vs-azure-tenant) |
| Organizational unit | Management group | [accounts](https://learn.microsoft.com/azure/architecture/aws-professional/accounts#aws-ous-vs-azure-management-groups) |
| Account: logical and billing boundary | Subscription: boundary for resources, management, billing and quotas | [accounts](https://learn.microsoft.com/azure/architecture/aws-professional/accounts#aws-accounts-vs-azure-subscriptions) |
| Service control policy | Azure RBAC assignments plus Azure Policy | [accounts](https://learn.microsoft.com/azure/architecture/aws-professional/accounts#service-control-policies-vs-azure-policy) |

The extra level is the resource group. Azure requires every resource to be in one, and permissions
can be applied at that level
([accounts](https://learn.microsoft.com/azure/architecture/aws-professional/accounts#managing-account-hierarchy)).
For `patient-directory`, `rg-patdir-test` is the unit that holds the test resources and carries
their role assignments.

<a id="two-systems"></a>

## 7. Two authorization systems

<a id="planes"></a>

### 7.1 The planes

- The **control plane** manages resources. Requests go to ARM at `management.azure.com`, and ARM
  applies Azure RBAC, Policy, locks and activity logs
  ([control plane](https://learn.microsoft.com/azure/azure-resource-manager/management/control-plane-and-data-plane#control-plane)).
- The **data plane** uses what a resource exposes. Requests go to an endpoint specific to the
  instance, and "might require other credentials, such as logging in to a virtual machine or
  database server"
  ([data plane](https://learn.microsoft.com/azure/azure-resource-manager/management/control-plane-and-data-plane#data-plane)).
- The control plane can be unavailable while the data plane keeps working
  ([control plane](https://learn.microsoft.com/azure/azure-resource-manager/management/control-plane-and-data-plane#control-plane)).
- Governance features may not apply to the data plane. A lock that prevents deleting a database
  does not prevent deleting data through queries
  ([data plane](https://learn.microsoft.com/azure/azure-resource-manager/management/control-plane-and-data-plane#data-plane)).

<a id="rbac-data-plane"></a>

### 7.2 Where Azure RBAC reaches the data plane

Azure RBAC also covers some data plane actions. A role definition has `Actions` and `NotActions` (control
plane) and `DataActions` and `NotDataActions` (data plane)
([role definitions](https://learn.microsoft.com/azure/role-based-access-control/role-definitions#control-and-data-actions)).

- **Separation by default.** Control plane access is not inherited into the data plane. A Reader on
  a subscription can view a storage account but, by default, not its data. An Owner has `*`
  actions and no `DataActions`, so cannot read blobs without taking further steps
  ([role definitions](https://learn.microsoft.com/azure/role-based-access-control/role-definitions#data-actions-example)).
- **Who authorizes.** ARM authorizes all control plane calls. Data plane calls are authorized by
  "either a resource provider or Azure Resource Manager"
  ([role definitions](https://learn.microsoft.com/azure/role-based-access-control/role-definitions#control-and-data-actions)).
- **Storage.** `Storage Blob Data Reader` grants the data action
  `Microsoft.Storage/storageAccounts/blobServices/containers/blobs/read`
  ([role definitions](https://learn.microsoft.com/azure/role-based-access-control/role-definitions#control-and-data-actions)).
- **Key Vault.** Reading a secret is a data plane operation (the vault's `secrets` operations are
  get, list, set, delete and others). Its authorization is either Azure RBAC for the data plane or
  a Key Vault access policy, which is legacy
  ([Key Vault access model](https://learn.microsoft.com/azure/key-vault/general/rbac-guide#key-vault-access-model-overview)).
  - Under the RBAC permission model, `Key Vault Secrets User` reads secret contents
    ([built-in roles](https://learn.microsoft.com/azure/key-vault/general/rbac-guide#azure-built-in-roles-for-key-vault-data-plane-operations)).
  - `Key Vault Contributor` is control plane only and does not allow access to keys, secrets or
    certificates (same section).
  - The access-policy model has a trap: a Contributor on the vault can grant themselves data plane
    access by setting an access policy
    ([access policy](https://learn.microsoft.com/azure/key-vault/general/assign-access-policy)).
  - Azure RBAC is the default model for newly created key vaults from API version 2026-02-01
    ([Key Vault RBAC guide](https://learn.microsoft.com/azure/key-vault/general/rbac-guide)).

<a id="contoso-examples"></a>

### 7.3 Contoso examples

| Operation | Plane | Authorized by | Reference |
|---|---|---|---|
| Restart `app-patdir-test` | Control | Azure RBAC action `microsoft.web/sites/restart/Action` | [role definitions](https://learn.microsoft.com/azure/role-based-access-control/role-definitions#actions) |
| Create or alter `sql-patdir-test` | Control | Azure RBAC on `Microsoft.Sql/servers` | [control plane](https://learn.microsoft.com/azure/azure-resource-manager/management/control-plane-and-data-plane#control-plane) |
| Create or delete `kv-patdir-test` | Control | Azure RBAC | [Key Vault access model](https://learn.microsoft.com/azure/key-vault/general/rbac-guide#key-vault-access-model-overview) |
| App reads secret from `kv-patdir-test` | Data | Azure RBAC data role (`Key Vault Secrets User`) or access policy | [built-in roles](https://learn.microsoft.com/azure/key-vault/general/rbac-guide#azure-built-in-roles-for-key-vault-data-plane-operations) |
| HTTP request to the `patient-directory` web app | Data | The application (its own sign-in and rules) | [data plane](https://learn.microsoft.com/azure/azure-resource-manager/management/control-plane-and-data-plane#data-plane) |
| Run `SELECT` on the patient table | Data | SQL database roles and permissions | [Azure SQL authorization](https://learn.microsoft.com/azure/azure-sql/database/logins-create-manage#authentication-and-authorization) |
| Clinician A opens patient P's row | Application data | The application's authorization model | [section 7.4](#rbac-stops) |

<a id="rbac-stops"></a>

### 7.4 Where Azure RBAC stops

- Azure RBAC data actions cover what the resource provider exposes: blobs, queue messages, Key
  Vault secrets. Contoso's patient rows live in a SQL database, where "authorization ... is
  managed by using database roles and explicit permissions" held in the database
  ([Azure SQL authorization](https://learn.microsoft.com/azure/azure-sql/database/logins-create-manage#authentication-and-authorization)).
  Entra can authenticate the caller to SQL; the `db_datareader` role then grants read on every
  table, which "is more than is strictly necessary" (same page, *Using fixed and custom database
  roles*).
- Row-Level Security limits which rows a database user can access (same page, *Using groups*).
  It is a SQL Database feature, not an Azure RBAC scope.
- Azure RBAC answers "may this principal act on this resource in the tree". It cannot express
  "may clinician A see patient P", because P is a row and not a node in the tree. That question
  belongs to the application, and Act 5.8 builds that model.
- The two systems share words: "role" and "permission" appear in Azure RBAC and in SQL database
  roles. A "Reader" role on the resource says nothing about what `db_datareader` returns.

<a id="post-notes"></a>

## 8. Notes for Post 2a and Act 5.8

- Post 2a: walk sections 1 to 3 with `rg-patdir-test`, then section 7.1 as the closing teaser. The
  Azure-versus-AWS contrast (section 6) is one table.
- Act 5.8: open with section 7.4. The argument is that resource-tree RBAC has one node per
  resource, and patient rows are not nodes.
- Terms to keep fixed across the series: **control plane / management plane** (one thing; Learn
  uses "control plane"), **data plane**, **application data authorization**.
- Reading a Key Vault secret is a data plane operation (section 7.2), authorized by Azure RBAC
  `DataActions` or a Key Vault access policy. Series wording: "Azure RBAC governs the management
  plane and some resource data planes; it does not govern application data."
