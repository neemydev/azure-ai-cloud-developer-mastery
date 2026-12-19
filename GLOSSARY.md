# Glossary

Short, simple explanations of the terms, services and ideas used in this project.
Each entry is 2-3 lines. Grouped by topic, A-Z inside each group.

**Contents:** [Azure basics](#azure-basics) · [Networking](#networking) · [Agent and RAG](#agent-and-rag) · [AI data](#ai-data) · [Events and Functions](#events-and-functions) · [Containers](#containers) · [Secure and observe](#secure-and-observe) · [How we work (SDLC)](#how-we-work-sdlc) · [Claude Code](#claude-code)

---

## Azure basics

### Azure CLI (`az`)
A program you type commands into to manage Azure, for example `az group list`.
It does the same things as the portal (the website), but you can repeat and save the commands.

### Budget
A spending limit you set on a subscription, for example $20 a month. It only sends you an alert.
It does **not** stop your resources, so you must still delete what you don't use.

### Control plane
Requests that **manage** a resource: create, change, delete. They all go to Resource Manager
(`management.azure.com`). Example: "create a Cosmos DB account".

### Data plane
Requests that **use** a resource while your app runs. They go to the service's own address.
Example: "read product `JKT-204`" goes to `<account>.documents.azure.com`.

### DefaultAzureCredential
One line of Python that finds a way to sign in to Azure by itself. On your PC it uses your `az login`.
In Azure it uses the app's managed identity. So the same code works in both places, with no keys.

### Landing zone
Microsoft's ready-made layout for big companies: management groups, subscriptions and a shared network.
Platform landing zones hold shared things. Application landing zones hold one app each.

### Managed identity
An app's own identity in Azure, like a staff badge. Azure creates and rotates its password, so your code holds
no secret. System-assigned lives and dies with one resource. User-assigned is separate and can be shared.

### Microsoft Entra ID
Azure's ID system (it used to be called Azure Active Directory). It knows every user, app and
managed identity in your organization (your **tenant**), and gives out tokens.

### Region
A group of datacenters in one area, for example `swedencentral`. You pick a region for every resource.
Keep the app, the database and the model in the same region: it is faster and cheaper.

### Resource
One thing you create in Azure: a database, a container app, a key vault. Each resource lives in exactly
one resource group.

### Resource group
A folder for resources that belong together, for example `rg-pinepeak`. Deleting the group deletes
everything in it. That is how we clean up after each Azure session.

### Role assignment
The rule that says who may do what, and where. Three parts: **who** (a user or identity),
**which role** (for example `AcrPull`), and **where** (the scope, for example one registry).

### Subscription
The billing box in Azure. Every resource sits in one subscription, and its cost goes on that
subscription's bill. Use only your own learning subscription for this course.

### Token
A short-lived pass from Entra ID that says "this is Sam" or "this is the agent app".
Your code sends it with each request. It expires after about an hour, then a new one is fetched.

## Networking

### CNAME
A DNS record that says "this name is another name for that name". Example:
`pinepeak-cosmos.documents.azure.com` → `pinepeak-cosmos.privatelink.documents.azure.com`.

### DNS (Domain Name System)
The internet's phone book. It turns a name (`learn.microsoft.com`) into an IP address (`2.20.34.90`).
"Name not resolved" errors come from here.

### NSG (network security group)
A list of allow and deny rules on a subnet, for example "allow port 443, deny everything else".
Rules are numbered 100 to 4096. The lowest number is checked first.

### Private DNS zone
A phone book that only your VNet can read, for example `privatelink.documents.azure.com`.
It must be **linked** to the VNet. Then names inside it turn into private addresses like `10.0.1.5`.

### Private endpoint
A private address (`10.0.1.5`) inside your VNet that leads to one service, like Cosmos DB.
It needs a private DNS zone, and you should turn the service's public access off.

### Subnet
A slice of a VNet's addresses, for example `10.0.1.0/24` (256 addresses). Like one floor of a building.
Each floor can have its own rules. Some services need a whole subnet to themselves.

### VNet (virtual network)
Your own private network inside Azure, in one region, for example `10.0.0.0/16`.
Things inside can talk to each other. Things outside cannot get in unless you open a door. The VNet itself is free.

## Agent and RAG

### Agent
A program where an AI model decides which tools to use to answer a question.
Our agent answers Pine & Peak customers using five tools.

### Agent loop
The small loop at the heart of an agent: send the chat to the model; if it asks for a tool, run the tool
and send back the result; repeat until the model gives a final answer (or a step limit is reached).

### Fake
A pretend version of a tool or service that keeps its data in Python, for example a dictionary instead of
Cosmos DB. It is free, fast and gives the same result every time, so tests use it.

### Fake model
A pretend AI model that follows a script ("first ask for `lookup_item`, then answer"). Tests use it
instead of a real model, so they need no internet, cost nothing and never fail by chance.

### RAG (retrieval-augmented generation)
Look up the right facts first (retrieval), then give them to the model so it answers from them (generation).
Example: find the returns policy, then let the model answer "can I return my boots?".

### SKU
A product code that names exactly one item, for example `JKT-204` for a jacket.
(Azure also uses "SKU" for a service's price tier, for example the Basic or Premium tier.)

### Tool
A plain Python function the model may ask to use, for example `lookup_item(sku)`.
The model only asks. Our program runs it.

### Tool call
The model's request to use a tool: a tool name plus inputs, for example `lookup_item` with `{"sku": "JKT-204"}`.
The loop runs it and sends the result back.

## AI data

## Events and Functions

## Containers

### Container app
An Azure resource that holds a **definition**: image, CPU and memory, settings, ingress, scale rules.
It is **not** one container. Azure runs it as revisions → replicas → containers (often many at once).

### Container image
A frozen package of your app and everything it needs to run, for example `pinepeak.azurecr.io/agent-api:1.0`.
It is stored in a registry (ACR) and pulled when a copy of the app starts.

### Ingress
An app's front door in Container Apps. **External**: reachable from the internet. **Internal**: only from
inside the environment or VNet. **Off**: nobody can call it (right for a queue worker).

### Replica
One running copy of a **revision** of a container app. All replicas of a revision are identical.
With more requests, Azure starts more replicas. With none, it can go down to zero, so you pay no usage charge.

### Revision
A frozen snapshot (one version) of a container app's definition, for example `agent-api--v2`.
Changing the image or the scale rules creates a new revision. Old ones are kept, so you can roll back.

## Secure and observe

## How we work (SDLC)

### Hook (Claude Code hook)
A script Claude Code runs before a tool call. It can block the call.
Here: `protect_env` keeps `.env` private, `spec_gate` blocks code without an approved plan,
and `azure_cost_guard` leaves Azure changes (create, deploy, delete) to you.

### Intent, spec, plan
The three files written before code. Intent = what and why, in your words. Spec = how it must behave.
Plan = which files change, in what order, and how we prove it works.

### Plan mode
A read-only mode of Claude Code: it can read and think, but not change files.
We use it to make the build plan before any code is written.

## Claude Code

### MCP server
A plug-in that gives Claude extra tools. Here: `microsoft-learn`, which searches the official
Microsoft Learn docs, so Azure facts come from the docs and not from memory.

### Slash command
A saved prompt you run by typing `/name`. Here: `/lesson`, `/new-spec`, `/plan`, `/log-progress`.
They live in `.claude/commands/`.
