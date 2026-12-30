# 03 — The big picture: how Azure is built

**Section:** 3 of 26 · **Project:** shop_agent · **Date:** 2026-12-19

## In one sentence

Every Azure app sits on the same **layers**:

- buildings and machines;
- one front desk that creates everything (**Resource Manager**);
- an ID system (**Entra ID**);
- private networks (**VNets**);
- the services that run your code and keep your data;
- a place where all the logs go.

Once you see these layers, every new service is just "which layer does this live in?".

## Why it matters

Without this map, three things go wrong:

- **Errors make no sense.** "Name not resolved", "403 Forbidden" and "connection timed out" come from three
  different layers. With the map, you know where to look first.
  - "Name not resolved" is DNS.
  - "403 Forbidden" is identity.
  - "Connection timed out" is network.
- **Each new service feels like starting from zero.** In fact, Cosmos DB, PostgreSQL, Service Bus and Key Vault
  all plug into the network and identity layers in the **same way**. Learn the pattern once, and use it every time.
- **You can't follow a request.** In section 17 you will deploy the agent to Container Apps. If you can't say
  how a request travels from your PC to the database and back, you can't fix it when it breaks.

This lesson is **ideas only**. There is no code to build and nothing to pay for. The diagrams are the lesson.

## How it works

### 1. The whole map in one picture

![The layers every Azure app sits on](img/03-layers.svg)

Read it **from the bottom up**. Each layer stands on the one below it:

| Layer | Question it answers | Pine & Peak example |
|---|---|---|
| 1 Physical | **Where** is the machine? | Everything in one region, `swedencentral` |
| 2 Management | **Who creates** things, and where are they filed? | `az group create` asks Resource Manager |
| 3 Identity | **Who are you**, and what may you do? | The agent API reads Key Vault with its own identity |
| 4 Network | **Who can reach whom**? | Only the agent API faces the internet |
| 5 Services | **What runs** your code and keeps your data? | Container Apps, PostgreSQL, Cosmos DB, Service Bus, Azure OpenAI |
| 6 Observe | **What happened**? | One chat traced from agent → tool → queue → function |

Identity and Observe are drawn as tall bars on the sides. That is because they touch **every** layer.

The next sections walk up the layers one at a time.

---

### 2. Layer 1 — Physical: geography, region, zone

Azure is real buildings full of computers. They are grouped like this, from biggest to smallest:

- A **geography** is a market area, for example "Europe".
  Your data stays inside it (for law and privacy).
- A **region** is a group of datacenters close together, for example `swedencentral` or `eastus2`.
  Azure has over 70 of them.
  **You pick a region for every resource you create.**
- An **availability zone** is one or more datacenters inside a region. Each zone has its own power, cooling and
  network. A region with zones has **at least three**. If one zone has a fire or a power cut, the other zones
  keep going.
- A **region pair** is two regions in the same geography that Microsoft links for disaster recovery.
  Many newer regions have no pair. They use zones instead.

![Azure geographies, regions and availability zones](https://learn.microsoft.com/en-us/azure/reliability/media/regions-overview/regions.svg)

*Source: Microsoft Learn, [What are Azure regions?](https://learn.microsoft.com/azure/reliability/regions-overview)*

**Why it matters for us:** put the app, the database and the model **in the same region**. Each call between
regions adds delay, and moving data between regions costs money.

---

### 3. Layer 2 — Management: Azure Resource Manager

You met the four boxes in lesson 1: management group → subscription → resource group → resource.
This picture is Microsoft's version:

![The four scope levels in Azure](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/media/overview/scope-levels.png)

*Source: Microsoft Learn, [What is Azure Resource Manager?](https://learn.microsoft.com/azure/azure-resource-manager/management/overview)*

Now the new idea. **Every create, change or delete goes through one front desk: Azure Resource Manager**
(ARM for short). It does not matter whether you click in the portal, type `az`, or deploy a Bicep file.
All of them send the same kind of request to the same address, `management.azure.com`.

![Portal, CLI, PowerShell and SDKs all go through Resource Manager](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/media/overview/consistent-management-layer.png)

*Source: Microsoft Learn, [What is Azure Resource Manager?](https://learn.microsoft.com/azure/azure-resource-manager/management/overview)*

#### Control plane and data plane

There are two kinds of request in Azure. This split comes up again and again.

| | **Control plane** | **Data plane** |
|---|---|---|
| In plain words | **Managing** the thing | **Using** the thing |
| Goes to | Resource Manager: `management.azure.com` | The service's own address, e.g. `pinepeak-cosmos.documents.azure.com` |
| Example | "Create a Cosmos DB account" | "Read product `JKT-204`" |
| Who does it | You, with `az` or Bicep | Your app, while it runs |

Three facts follow from this split:

- **If Resource Manager has a problem, your running app keeps working.** Data-plane calls do not go
  through it.
- **A role on one plane does not give you the other.** "Contributor" on a subscription lets you create a
  Cosmos DB account. It does **not** let you read the products inside it. That needs a separate data role.
- **A resource lock** (a "do not delete" flag) protects the **resource**. It does not stop someone from
  deleting the **data** inside with a query.

---

### 4. Layer 3 — Identity: who are you, and what may you do?

Lesson 1 covered this in depth. Here is the short version, so you can see where it sits on the map:

- **Microsoft Entra ID** is the **tenant**: the list of everyone and everything that exists in your organization.
  That means people, apps and managed identities. It hands out **tokens**. A token is a short-lived pass that
  says "this is Sam".
- **Azure RBAC** (role-based access control) decides what each one may do. A role assignment has three parts:
  - **who**, for example the app's identity;
  - **what role**, for example `AcrPull`;
  - **where** (the scope), for example one registry.

  A role given at a big box (a subscription) also counts for every box inside it.
- A **managed identity** is the app's own badge. Azure looks after its password, so your code has no secret to
  leak.

The pattern for **every** service in this course is the same: **app identity + a role on the resource**.
No keys in code.

---

### 5. Layer 4 — Network: who can reach whom

This is the layer most beginners skip. It is also the one that causes the most "it works on my PC but not in
Azure" problems.

#### Virtual network (VNet)

A **VNet** is your own private network inside Azure. Think of it as a building with its own internal phone
numbers. Things inside can call each other. Things outside cannot call in unless you open a door.

- You give it a range of **private IP addresses**. For example, `10.0.0.0/16` means "every address that starts
  with `10.0.`". That is 65,536 addresses.
- A VNet lives in **one region**.
- **A VNet itself is free.** You pay for what you put in it.

#### Subnets

A **subnet** is one floor of the building. It is a slice of the VNet's addresses, for example `10.0.1.0/24`.
That means "every address that starts with `10.0.1.`", which is 256 addresses. Azure keeps 5 of them for itself.

Why split into floors? So you can put different rules on each floor. For example:

- Floor 1 holds the apps.
- Floor 2 holds the "private doors" (private endpoints) to the databases.

Some services want a **whole floor to themselves**. For example, a Container Apps environment needs its own
subnet. Azure is told "this floor belongs to Container Apps". That is called **delegating** the subnet.

#### Network security group (NSG)

An **NSG** is a list of allow and deny rules on a subnet. For example: "allow port 443 from the internet,
deny everything else".

Each rule has a number from 100 to 4096. **The lowest number is checked first.** The first rule that matches wins.

#### DNS: the phone book

Computers talk using IP addresses, like `10.0.1.5`. People and code use names, like
`pinepeak-cosmos.documents.azure.com`. **DNS** (Domain Name System) turns a name into an address.

Azure has **two** phone books:

- **Public DNS** is the internet's phone book. Anyone can look up a name.
- **Private DNS zones** are a phone book that only **your VNet** can read. Inside the VNet, Azure's own DNS
  server answers at a fixed address: **`168.63.129.16`**. It checks your private zones first.

This is the trick that makes private databases work. Section 6 below shows it step by step.

#### Peering

Two VNets cannot talk to each other until you **peer** them, which means you connect them.
Peering is **not passed along**. If A is peered with B, and B with C, then A still cannot talk to C.

---

### 6. Layer 5a — Compute: where our code runs, and where its image comes from

Our agent will run on **Azure Container Apps**.

Careful: the name "container app" sounds like "one app in one container". **It is not.**
A container app is a **definition**: "run this image, with these settings, and scale it like this".
Azure runs that definition as **many identical copies**. Each copy holds one or more containers.

There are six levels. Zoom in from the biggest to the smallest:

![A container app is a definition, run as revisions, replicas and containers](img/03-container-app-parts.svg)

| Level | What it is | Pine & Peak example |
|---|---|---|
| 1. **Azure Container Apps** (the service) | The engine. It runs Kubernetes (a system that starts and stops containers on many machines), KEDA (the autoscaler) and the Envoy proxy for you. You never touch those parts. | — |
| 2. **Environment** | The shared building. All container apps in it share one network (subnet), one log workspace and one edge proxy. | `cae-pinepeak` |
| 3. **Container app** | An Azure resource that holds the **definition**: image, CPU and memory, environment variables, ingress, scale rules, identity. | `agent-api`, `ticket-worker` |
| 4. **Revision** | A **frozen snapshot** of the definition: one version. When you change the image or the scale rules, Azure makes a **new** revision. The old one stays, so you can go back to it. | `agent-api--v1` (image 1.0), `agent-api--v2` (image 1.1) |
| 5. **Replica** | One **running copy** of a revision. All replicas of a revision are identical: same image, same settings. Each one has its own private IP. | 3 copies of `agent-api--v2` when busy |
| 6. **Container** | What actually runs **inside** a replica. Usually one **main** container. Sometimes also a **sidecar** (a helper container, for example one that ships logs) or an **init container** (it runs first, once, to prepare things). | `main` with our FastAPI code |

Three things follow from this:

- **One container app can mean many containers.** With 3 replicas, `agent-api` runs at least 3 containers, all
  from the same image.
- **Scaling means adding or removing replicas.** The scale rules say "at least 0, at most 10" (those are the
  defaults; the limit is 1,000). With 0 replicas nothing runs, and you pay no usage charge.
- **Microsoft's advice:** put **one service per container app**. Use several containers in one replica only
  when they are tightly tied together, like the app and its log helper.

#### Ingress and the edge proxy

**Ingress** is the container app's front door. It has three settings:

- **External:** it can be reached from the internet.
- **Internal:** only other things inside the environment or VNet can reach it.
- **Off:** nobody can call it. This is right for a worker that only reads a queue, like `ticket-worker`.

Every request first reaches the environment's **edge proxy**. The proxy does three things:

- It **ends the HTTPS**. This is called "terminates TLS": it unwraps the secure connection.
- It reads the name the request asked for, so it knows which container app the request is for.
- It sends the request to **one replica** of that container app's active revision.

Each container app with external ingress gets a public name like this:
`agent-api.<unique-id>.swedencentral.azurecontainerapps.io`.

*Source for this part: Microsoft Learn,
[Containers in Azure Container Apps](https://learn.microsoft.com/azure/container-apps/containers),
[Revisions](https://learn.microsoft.com/azure/container-apps/revisions) and
[Scaling](https://learn.microsoft.com/azure/container-apps/scale-app).*

![A Container Apps environment holding several container apps](https://learn.microsoft.com/en-us/azure/container-apps/media/environments/azure-container-apps-environments.png)

*Source: Microsoft Learn, [Azure Container Apps environments](https://learn.microsoft.com/azure/container-apps/environment)*

Here is the same environment placed **inside your own VNet**, on its own subnet:

![A Container Apps environment inside a custom virtual network](https://learn.microsoft.com/en-us/azure/container-apps/media/networking/azure-container-apps-virtual-network.png)

*Source: Microsoft Learn, [Networking in Azure Container Apps](https://learn.microsoft.com/azure/container-apps/networking)*

**Subnet size:** an environment with **workload profiles** (the current default type) needs a subnet of at least
`/27`, which is 32 addresses. That subnet must be delegated to Container Apps.

#### Where the image comes from

Your code is packed into a **container image**. An image is a frozen copy of your app and everything it needs.
The image is stored in **Azure Container Registry** (ACR), for example `pinepeak.azurecr.io/agent-api:1.0`.

When a replica **starts**, Container Apps **pulls** (downloads) the image from ACR. It does not pull on every request.

To pull, the app signs in with its **managed identity**. That identity must have the role **`AcrPull`** on the
registry. That is the "app identity + a role" pattern again.

---

### 7. Layer 5b — Data, messaging and AI: the PaaS services

PostgreSQL, Cosmos DB, Service Bus, Key Vault and Azure OpenAI are **PaaS** services (Platform as a Service).
Microsoft runs the servers. You only use them.

Here is the surprising part: **by default, these services live outside your VNet.** Each one has a public
address on the internet. The question is how your app reaches them. There are three ways:

![Three ways to reach a PaaS service: public endpoint, service endpoint, private endpoint](https://learn.microsoft.com/en-us/azure/networking/design-guide/media/private-platform-as-a-service-three-access-methods.png)

*Source: Microsoft Learn, [Private PaaS access methods](https://learn.microsoft.com/azure/networking/design-guide/private-platform-as-a-service)*

| Way | In plain words | Pine & Peak |
|---|---|---|
| **Public endpoint** + firewall + sign-in | The door is on the street, but it checks your badge, and you can list which IPs may knock | Our **labs**: simple and cheap |
| **Service endpoint** | Your subnet gets a special lane to the service. The service still has a public address | Rarely used now |
| **Private endpoint** | The service gets a **private address inside your VNet**, like `10.0.1.5`. Then you turn its public door off | **Production** |

#### A private endpoint, step by step

A **private endpoint** is a network card (NIC) with a private IP address. It is placed in one of your subnets,
and it points to one service. Behind it is a feature called **Private Link**.

Making a service private takes three steps. **Missing any one of them is the most common mistake:**

1. **Create the private endpoint** in a subnet, for example `snet-pe`. It gets an address like `10.0.1.5`.
2. **Make the name point to the private address.** Create a private DNS zone, for example
   `privatelink.documents.azure.com` for Cosmos DB, and **link it to your VNet**.
3. **Turn off public access** on the service ("public network access: Disabled"). Without this step, the
   street door is still open.

Each service has its own zone name. You don't need to memorize them all. Just know the pattern
`privatelink.<the service's normal domain>`:

| Service | Private DNS zone |
|---|---|
| PostgreSQL Flexible Server | `privatelink.postgres.database.azure.com` |
| Cosmos DB (NoSQL) | `privatelink.documents.azure.com` |
| Key Vault | `privatelink.vaultcore.azure.net` |
| Service Bus | `privatelink.servicebus.windows.net` |
| Container Registry | `privatelink.azurecr.io` |
| Azure OpenAI | `privatelink.openai.azure.com` |

How the name lookup works inside the VNet:

1. Your code asks for `pinepeak-cosmos.documents.azure.com`.
2. Public DNS says: "that name is also called `pinepeak-cosmos.privatelink.documents.azure.com`". A second
   name like this is called a **CNAME** (an alias).
3. Inside your VNet, Azure DNS finds that alias in **your linked private zone**. It answers **`10.0.1.5`**.

From your PC (outside the VNet), the same name gives the **public** address. One name gives two answers,
depending on where you ask from.

![Private endpoint DNS inside one virtual network](https://learn.microsoft.com/en-us/azure/private-link/media/private-endpoint-dns/single-vnet-azure-dns.png)

*Source: Microsoft Learn, [Private endpoint DNS integration](https://learn.microsoft.com/azure/private-link/private-endpoint-dns-integration)*

Two notes for later sections:

- **PostgreSQL Flexible Server** has **two** private styles. It can live **inside** a delegated subnet
  ("VNet integration"). Or it can use public access plus a private endpoint. You choose when you create the
  server, and you cannot mix the two.
- **Container Registry** only supports private endpoints on its **Premium** tier, which is the costly one.

---

### 8. Layer 6 — Observe: what happened?

- **Azure Monitor** is the umbrella name for everything that watches Azure.
- **Log Analytics workspace** is the big store where logs live. You query it with **KQL**
  (Kusto Query Language), which is a bit like SQL.
- **Application Insights** watches your app. It shows requests, errors and how long each step took. It stores
  its data **in** a Log Analytics workspace.

A Container Apps environment sends the logs of **all** its apps to **one** workspace.

![Azure Monitor overview](https://learn.microsoft.com/en-us/azure/azure-monitor/fundamentals/media/overview/overview.svg)

*Source: Microsoft Learn, [Azure Monitor overview](https://learn.microsoft.com/azure/azure-monitor/fundamentals/overview)*

---

### 9. Putting it together: the Pine & Peak map

Here is our app with every layer filled in. This is the **production-style** version, where nothing private
faces the internet:

![Pine & Peak on Azure: the production-style map](img/03-pine-peak-map.svg)

How to read it:

- **Top row:** Resource Manager (control plane) and Entra ID (identity). Neither belongs to one region.
- **Grey dashed box:** one region, one subscription, one resource group.
- **Green box:** the VNet, with two subnets:
  - `snet-apps` holds the Container Apps environment.
  - `snet-pe` holds one private endpoint per service.
- **Right column:** the PaaS services. Each one has its public door **closed**. Each is reached only through
  its private endpoint (the purple dashed lines).
- **Bottom row:** the parts that help:
  - the managed identity (the badge);
  - the registry (the images);
  - the private DNS zones (the private phone book);
  - Application Insights (the logs).

**Our labs will be simpler.** Here is why: private endpoints cost money per hour and per GB, and they add
setup work. So our sections use the left column below. The exam asks you to understand the right column, not
to build it. If you want to try it once, a good time is after section 19 (Key Vault): add one private endpoint
for one service, test it, then delete it.

| | Lab version (our sections) | Production version |
|---|---|---|
| Databases, Service Bus, Key Vault | Public endpoint + **Entra sign-in**, no keys | Private endpoint, public access **Disabled** |
| Container Apps environment | No custom VNet | Inside our VNet, on `snet-apps` |
| DNS | Public names only | Private DNS zones linked to the VNet |
| Cost | Close to zero when idle | Each private endpoint costs per hour |

---

### 10. One request, step by step

A customer types "Do you have the JKT-204 jacket?". Here is everything that happens:

![One request from your PC to Cosmos DB and back](img/03-request-path.svg)

0. **Earlier, at start-up:** the replica pulled its image from ACR, signing in with the managed identity
   (`AcrPull`).
1. **Your PC asks public DNS:** "where is `agent-api.<id>.swedencentral.azurecontainerapps.io`?"
2. **DNS answers** with the environment's public IP address.
3. **Your PC sends** `POST /chat` over HTTPS (port 443) to that address.
4. **The edge proxy** ends the HTTPS. It reads the name, and it knows the request is for `agent-api`.
5. **The proxy forwards** the request to one replica of `agent-api`, on the app's **target port** (for example
   `8000`). The replica has a private IP from `snet-apps`.
6. **Our code** (the agent loop → `lookup_item`) asks: "where is `pinepeak-cosmos.documents.azure.com`?"
   Inside the VNet, that question goes to Azure DNS at `168.63.129.16`.
7. **Azure DNS follows the alias** (CNAME) to `pinepeak-cosmos.privatelink.documents.azure.com`. It finds it in
   the linked private zone. It answers **`10.0.1.5`**, a private address.
8. **Our code calls `10.0.1.5`** over HTTPS. It sends a token from its managed identity. The traffic goes through
   the private endpoint and **never crosses the public internet**.
9. **Cosmos DB checks the token's role** and returns the product.
10. **The answer goes back the same way.** The replica sends it to the edge proxy, the proxy wraps it in HTTPS
    again, and your PC receives it.

When something breaks, ask **"which step?"**:

| What you see | Likely step | Layer |
|---|---|---|
| `Name or service not known` | 1 or 6–7 | DNS |
| Connection timed out | 3 or 8 | Network: an NSG, or public access disabled with no private endpoint |
| `403 Forbidden` | 9 | Identity: the identity is missing a data role |
| App never starts, "image pull failed" | 0 | Identity: no `AcrPull` role |

---

### 11. How big companies arrange this: landing zones and hub-and-spoke

One app fits in one resource group. A company with 200 apps needs more order. Microsoft's answer is the
**landing zone**: a ready-made layout of management groups and subscriptions.

- **Platform landing zones** hold shared things: the network hub, identity and logging.
  A central team runs them.
- **Application landing zones** hold one subscription per app or team. Pine & Peak would get one of these.

![Azure landing zone hierarchy of management groups and subscriptions](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone/media/azure-landing-zone-hierarchy.svg)

*Source: Microsoft Learn, [What is an Azure landing zone?](https://learn.microsoft.com/azure/cloud-adoption-framework/ready/landing-zone/)*

The network usually has a **hub-and-spoke** shape:

- The **hub** is one VNet with the shared parts:
  - a firewall;
  - the VPN or ExpressRoute gateway (the private link to the company office);
  - Bastion (a safe way to log in to machines);
  - the shared private DNS zones.
- Each **spoke** is one app's VNet, peered to the hub.

![Hub-and-spoke network topology](https://learn.microsoft.com/en-us/azure/architecture/networking/architecture/_images/hub-spoke-network-topology-architecture.svg)

*Source: Microsoft Learn, [Hub-spoke network topology in Azure](https://learn.microsoft.com/azure/architecture/networking/architecture/hub-spoke)*

You don't build this in this course. But when you join a company, this is very likely what you will see.
Our Pine & Peak VNet is **one spoke**.

---

### 12. Microsoft's own reference design for a chat app

Microsoft publishes a full, tested design for a chat app like ours. It uses App Service instead of Container
Apps, but every idea from this lesson is in it:

- a VNet with one subnet per job;
- private endpoints for every service;
- private DNS zones;
- managed identities;
- Application Gateway with a firewall (WAF) at the front;
- Application Insights.

![Baseline Microsoft Foundry chat reference architecture](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/architecture/_images/baseline-microsoft-foundry.svg)

*Source: Microsoft Learn, [Baseline Microsoft Foundry chat reference architecture](https://learn.microsoft.com/azure/architecture/ai-ml/architecture/baseline-microsoft-foundry-chat)*

Try to find each layer from this lesson in that picture. That is a good test of the map in your head.

---

### 13. The same pattern in AWS and Google Cloud

Every big cloud has the same layers. Only the names change.
If you know the Azure map, you can read the other two.

| Layer | Azure | AWS | Google Cloud |
|---|---|---|---|
| Billing box | Subscription | Account | Project |
| Group of billing boxes | Management group | Organizations (OUs) | Folder |
| Group of resources you delete together | Resource group | *(no real match)* | *(a project is the nearest)* |
| Identity and roles | Entra ID + Azure RBAC | IAM | Cloud IAM |
| Private network | VNet (one region) | VPC (one region) | VPC network (**global**) |
| Subnet | Subnet (spans zones) | Subnet (**one zone**) | Subnet (one region) |
| Traffic rules | NSG | Security groups + network ACLs | Firewall rules |
| Private door to a service | Private endpoint (Private Link) | VPC endpoint (PrivateLink) | Private Service Connect |
| DNS | Azure DNS + private zones | Route 53 | Cloud DNS |
| Image registry | Container Registry | ECR | Artifact Registry |
| Run a container, no servers | Container Apps | App Runner / ECS on Fargate | Cloud Run |
| Kubernetes | AKS | EKS | GKE |
| Functions | Azure Functions | Lambda | Cloud Run functions |
| PostgreSQL | Azure Database for PostgreSQL | RDS for PostgreSQL | Cloud SQL for PostgreSQL |
| NoSQL database | Cosmos DB | DynamoDB | Firestore |
| Message queue | Service Bus | SQS (+ SNS for topics) | Pub/Sub |
| Secrets | Key Vault | Secrets Manager + KMS | Secret Manager + Cloud KMS |
| Logs and traces | Azure Monitor + App Insights | CloudWatch + X-Ray | Cloud Logging, Monitoring, Trace |
| AI models | Microsoft Foundry (Azure OpenAI) | Bedrock | Vertex AI |
| Infrastructure as code | Bicep / ARM templates | CloudFormation | Infrastructure Manager |
| Everyone uses this too | Terraform | Terraform | Terraform |

Three differences worth knowing:

- **Resource groups are special to Azure.** Deleting an Azure resource group deletes everything in it. In AWS,
  deleting a "resource group" only deletes the label.
- **Google's VPC is global.** One VPC can have subnets in many regions. Azure and AWS networks live in one region.
- **An AWS subnet lives in one zone.** An Azure subnet spans all zones in its region.

Microsoft keeps full side-by-side guides:
[Azure for AWS professionals](https://learn.microsoft.com/azure/architecture/aws-professional/) and
[Azure for Google Cloud professionals](https://learn.microsoft.com/azure/architecture/gcp-professional/).

## In commands

No code this time. Instead, you can see DNS layers yourself with `nslookup`. It works the same on the Mac and on
Windows, and it is free and read-only.

```bash
nslookup management.azure.com
```

The real output on our Mac (your IP addresses may be different):

```text
management.azure.com                      canonical name = management.privatelink.azure.com.
management.privatelink.azure.com          canonical name = arm-frontdoor-edge-geo.trafficmanager.net.
arm-frontdoor-edge-geo.trafficmanager.net canonical name = edge-management-azure-com.arm-0001.arm-msedge.net.
edge-management-azure-com.arm-0001.arm-msedge.net canonical name = arm-0001.arm-msedge.net.
Name:    arm-0001.arm-msedge.net
Address: 4.150.240.10
```

What it shows:

- **`canonical name`** means "this name is an alias for that name". That is a CNAME.
- On line 1, Resource Manager itself follows the `privatelink` pattern. This is the same trick from section 7.
- Your PC is **outside** any VNet. So the chain ends at a **public** address. A machine inside a VNet with a
  private zone for that name would get a private `10.x.x.x` address instead.

When you have an Azure subscription, these **read-only** commands show the layers in your own account:

```bash
az account show --query "{subscription:name, tenant:tenantId}" -o table   # layers 2 and 3
az group list -o table                                                      # layer 2: your resource groups
az network vnet list -o table                                               # layer 4: your VNets (empty for now)
```

## On the exam

To be honest: the AI-200 study guide has **no** bullet called "networking". This map is the ground that the real
bullets stand on. Those bullets include deploying to **Container Apps** (environment, ingress, image from ACR),
using **managed identities and RBAC**, and troubleshooting **connectivity**. Questions it likes:

- **"The app can't pull its image from ACR."** The fix: give the app's managed identity the **`AcrPull`** role
  on the registry.
- **"You added a private endpoint, but the app still reaches the public IP."** The private DNS zone is missing,
  or it is not linked to the VNet.
- **"Only other apps should call this API."** Use **internal** ingress. A worker that only reads a queue needs no
  ingress at all.
- **Control plane vs data plane.** Contributor can create a Cosmos DB account but cannot read its items. Data
  needs a **data** role.
- **Numbers to know:**
  - A workload-profiles environment needs a subnet of at least **`/27`**, delegated to Container Apps.
  - Azure DNS inside a VNet is **`168.63.129.16`**.
  - ACR private endpoints need **Premium**.

## Cost and local version

- **This lesson costs nothing.** There is nothing to create.
- **VNets, subnets, NSGs and private DNS zones** are free or almost free.
- **Private endpoints** cost money **per hour, each**, plus a small fee per GB of data. That is why our labs use
  public endpoints with Entra sign-in.
- **Peering** costs a small fee per GB that crosses it.
- **Locally:** Docker Compose makes its own small private network. Containers find each other by name
  (`postgres`, `cosmos`), just like private DNS. It is a tiny VNet on your Mac. You will see it in section 5.

## Connects to

- **Builds on:** lesson 1 (the four boxes, managed identity) and lesson 2 (the agent and its five tools).
- **Used by:**
  - Every Azure section, because each one plugs a service into layers 3 and 4.
  - Most of all: section 15 (Docker and ACR), section 17 (Container Apps), section 18 (connectivity checks)
    and Part E (Key Vault, monitoring).
- **Next:** section 4, embeddings. We go back to code and start building the real tools, one at a time.

## Try it yourself

1. Run `nslookup management.azure.com` and `nslookup login.microsoftonline.com`. For each one, count the
   `canonical name` lines. Find any name that contains `privatelink`.
2. Open the Microsoft reference design picture in section 12 above. Find and write down:
   - the VNet and its subnets;
   - one private endpoint;
   - the managed identity;
   - where the logs go.
3. On paper, draw the request path from section 10 without looking. Then compare it with the picture.

**Next step:** we go back to the paused `/new-spec shop_agent fake-tools` (Question 1 of 4).

## Check yourself

1. You run `az cosmosdb create`. Then your app reads product `JKT-204`. Which request is the control plane and
   which is the data plane? Which address does each one go to?
2. You add a private endpoint for Cosmos DB, but the app still connects to the public IP. What did you most
   likely forget?
3. The agent API has external ingress. The ticket worker only reads a Service Bus queue. What ingress should the
   worker have, and why?
4. Name the Azure, AWS and Google Cloud service that runs a container without you managing servers.
5. The container app `agent-api` has one container in its definition. It is busy and has 3 replicas.
   How many containers are running? You then deploy image `1.2`. What new thing does Azure create?

<details><summary>Answers</summary>

1. `az cosmosdb create` is the **control plane**. It goes to Resource Manager at `management.azure.com`.
   Reading `JKT-204` is the **data plane**. It goes to the account's own address,
   `<account>.documents.azure.com`.
2. The **private DNS zone** `privatelink.documents.azure.com`, or its **link to the VNet**. Without it, the name
   still turns into the public address. (Also turn public access off, so a mistake like this fails loudly.)
3. **No ingress.** Nobody calls the worker. It pulls messages from the queue itself. With no front door, there
   is nothing to attack.
4. **Azure Container Apps**, **AWS App Runner** (or ECS on Fargate), and **Google Cloud Run**.
5. **Three containers**: one in each replica, all from the same image. A container app is a definition, not one
   container. Deploying image `1.2` creates a **new revision** (for example `agent-api--v3`). Azure then starts
   replicas of that new revision.

</details>

## Official sources

**Checked:** 2026-12-19 (the day it was written). On 2026-12-30 only the links were tested. The facts were not checked again.

### Read next to this lesson

The official AI-200 course has **no module** for this big picture. These official pages cover the same ideas:

| Official page | Matches this part of the lesson |
|---|---|
| [Describe the core architectural components of Azure](https://learn.microsoft.com/en-us/training/modules/describe-core-architectural-components-of-azure/) | Datacentres, regions, zones, subscriptions, resource groups |
| [Networking in Azure Container Apps](https://learn.microsoft.com/en-us/azure/container-apps/networking) | The path of one request |
| [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/) | More reference designs |

### Docs used for the facts

Each source is linked inside the lesson, next to the part that uses it. Look for the lines that start with "Source".
