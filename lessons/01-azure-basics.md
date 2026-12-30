# 01 — Azure basics

**Section:** 1 of 26 · **Project:** shop_agent · **Date:** 2026-12-14

## In one sentence

Everything you make in Azure is a **resource** (one service, like a database). Each resource lives in a
**resource group**, and each resource group lives in a **subscription**, which is the account that pays.

## Why it matters

Every later section creates resources: a PostgreSQL server, a Cosmos DB account, a Service Bus.
Without these basics, three things go wrong:

- **You lose money.** A resource you forgot keeps costing money every hour. On a pay-as-you-go
  subscription, nothing stops it for you. (A new **free account** is different: it has a **spending limit**. When
  the free credit is used up, Azure disables your services.)
- **You can't clean up.** If you made 6 resources and forgot one, you must hunt for it by hand.
  A resource group lets you delete all 6 with one command.
- **Your code can't sign in.** Python code must prove who it is before Azure lets it read data.
  If you paste a password into the code, it can leak (this repo is public on GitHub!).

## How it works

### 1. The four boxes

Azure puts things in boxes inside boxes. From biggest to smallest:

```text
Microsoft Entra ID tenant   (your "company" in Azure — who the users are)
└── Management group        (optional — groups many subscriptions; you won't need one)
    └── Subscription        (the bill — "who pays")
        └── Resource group  (a folder — "what belongs together")
            └── Resource    (one service — a database, a queue, a function app)
```

For the Pine & Peak shop agent, it will look like this:

```text
Subscription: "Azure subscription 1"           ← your own, pays the bill
└── Resource group: rg-pinepeak-s05            ← made for section 5, deleted the same day
    └── Resource: psql-pinepeak (PostgreSQL)
```

Each box has a job:

| Box            | Its job                                                   | Pine & Peak example        |
| -------------- | --------------------------------------------------------- | -------------------------- |
| Subscription   | Pays the bill. Sets limits.                               | Your personal subscription |
| Resource group | Holds things that are made and deleted **together** | `rg-pinepeak-s05`        |
| Resource       | Does the actual work                                      | The PostgreSQL server      |

Some rules about resource groups (from the docs):

- A resource is in **exactly one** resource group. Never two.
- Resource groups can't hold other resource groups. There are no "sub-folders".
- **Delete a resource group, and everything inside it is deleted too.** This is our clean-up tool.
- A resource can still **talk to** a resource in another group. A web app in one group can use a database
  in another group.

### 2. Region

A **region** is a place in the world where Microsoft has data centres. Examples: `eastus`, `westeurope`,
`swedencentral`. You pick a region when you create something.

Why it matters:

- **Speed.** Close to you = faster answers.
- **Price.** The same service can cost a bit more in one region than in another.
- **Not every service is in every region.** Some AI services are only in a few regions.

A resource group also has a region. That region only says where Azure stores the group's **list of
contents** (called "metadata" — data about your resources, not your real data). The resources inside can
be in other regions. But the docs say: keep them in the same region. It is simpler.

### 3. The `az` CLI

The **Azure CLI** (`az`) is a program you type commands into, in your terminal. It does the same things
as the Azure website (the "portal"), but as text. Text is better for learning: you can copy it, save it
in a lesson, and run it again.

Here is one full Pine & Peak session, start to end:

```bash
az login                                    # 1. sign in (opens your browser)
az account show --output table              # 2. which subscription am I using?
az group create --name rg-pinepeak-s01 --location eastus --tags project=pinepeak   # 3. make a group
az group list --output table                # 4. see it
az group delete --name rg-pinepeak-s01 --yes --no-wait   # 5. delete it and EVERYTHING in it
```

What each part of the delete command means:

- `--name rg-pinepeak-s01` — which group to delete.
- `--yes` — don't ask "are you sure?". (Be careful: no second chance.)
- `--no-wait` — give me my terminal back now; Azure finishes deleting in the background.

**Our rule:** every Azure session ends with step 5. You run the create and delete commands yourself.
Claude only runs read-only commands like `show` and `list` (the `azure_cost_guard` hook makes sure).

### 4. A cost budget

A **budget** is a money limit you set, with an email alert. For example: "Email me when I have spent 80%
of 10 USD this month."

**Important: a budget does NOT stop anything.** It only sends an email. Your resources keep running and
keep costing money. The budget is a smoke alarm, not a fire door. The real protection is step 5 above:
delete the resource group.

Other facts from the docs:

- Azure checks the budget **once a day**. Cost data can be **8-24 hours late**. So an alert can come a day
  after the money is spent.
- A **new** subscription may wait up to **48 hours** before you can create a budget.
- You can set a budget on a subscription or on a resource group.

The simplest way to make one is the Azure portal (the website). The CLI command for budgets is still
"preview" and is long and awkward, so we skip it:

1. Go to https://portal.azure.com and search for **Subscriptions**. Pick yours.
2. In the left menu, choose **Budgets**, then **+ Add**.
3. Name: `pinepeak-monthly`. Reset period: **Monthly**. Amount: `10`.
4. Next. Alert: **Actual**, **80%**, and your email address. Add a second alert: **Forecasted**, **100%**.
5. Create. (Tip: add `azure-noreply@microsoft.com` to your safe senders, so the email doesn't go to junk.)

"Forecasted" means Azure guesses the month's total from your spending so far. If the guess goes over
100%, it warns you **before** the money is spent.

### 5. Signing in from Python (idea only)

Later, Python code will talk to Azure: "give me product `JKT-204` from Cosmos DB". Azure first asks:
**who are you?** There are two ways to answer.

**The bad way: a key.** A key is a long password string. You put it in `.env`. It works, but if it leaks,
anyone can use it, and you must change it by hand from time to time.

**The good way: `DefaultAzureCredential`.** This is a Python class from the `azure-identity` package.
It looks around for a sign-in that already exists, and uses it. It tries many places in order, and stops
at the first one that works. The important ones for us:

| Order | Where it looks             | When it works                                                      |
| ----- | -------------------------- | ------------------------------------------------------------------ |
| 1     | Environment variables      | Someone set special `AZURE_...` variables (we won't)             |
| 3     | **Managed identity** | The code runs **inside Azure** (a Function, a Container App) |
| 6     | **Azure CLI**        | The code runs **on your laptop**, and you ran `az login`   |

The magic: **the same line of code works in both places.**

```text
On your laptop:                         In Azure (section 13 and later):
  you ran `az login`                      the Function has a managed identity
        │                                       │
        ▼                                       ▼
  DefaultAzureCredential() ── finds ──►  DefaultAzureCredential() ── finds ──►
  your az login                          the managed identity
        │                                       │
        └────────── same code, no password anywhere ──────────┘
```

**Managed identity** = an identity that Azure gives to a resource itself, like a staff badge for a
program. Azure creates and refreshes it for you. There is no password for you to store or leak. It is free.

There are two kinds:

|                     | System-assigned                        | User-assigned                                           |
| ------------------- | -------------------------------------- | ------------------------------------------------------- |
| How it is made      | Switched on inside one resource        | Made as its own separate resource                       |
| When it is deleted  | Dies when that resource is deleted     | Lives until you delete it                               |
| Shared?             | No — one resource only                | Yes — many resources can use the same one              |
| Pine & Peak example | The ticket Function gets its own badge | Agent API **and** ticket Function share one badge |

Having a badge is not enough. You must also give the badge **permission**, for example
"this badge may read secrets from Key Vault". That step is called a **role assignment**. We do it in
section 19.

### Managed identity in depth

**The problem it solves.** Your agent's code must read from a database. The database asks "who are you?".
The old answer is a password in the code or in `.env`. Passwords leak, and someone must change them by hand.
A managed identity removes the password: Azure itself vouches for the app.

**Two separate steps.** Most people mix these up:

```text
Step 1: the app HAS an identity      → "I am the ticket Function"
Step 2: the identity is ALLOWED      → "the ticket Function may read Key Vault"   (a role assignment)
```

An ID card alone opens no door. You must also say which doors it opens.

**The building analogy.**

- **System-assigned** = a badge printed *together with* the employee. It belongs to that one person.
  When the employee leaves, the badge is destroyed.
- **User-assigned** = a badge made *on its own*. You can hang the same badge on several employees.
  It stays alive when one of them leaves.

**Pine & Peak examples.**

- *System-assigned:* the ticket Function has its own badge. Only that Function can use it. Delete the Function
  and Azure deletes the badge too, so nobody can use it any more. But the **role assignment** (the permission
  entry) stays in the list as "Identity not found". You delete that entry by hand. A log can say "this exact Function did that".
- *User-assigned:* the agent API and the ticket Function both need Key Vault. Make **one** badge, `id-pinepeak`,
  and hang it on both. You do **one** role assignment, not two. With 10 apps, that is a big saving.
- *The timing trap:* a system-assigned badge does not exist until its resource exists. So you cannot give it
  permissions in advance. If a deployment needs access at the very start, use user-assigned.

**Which one to pick (this is what the exam asks):**

| Situation | Pick |
| --- | --- |
| Many apps need the **same** access | User-assigned |
| Resources are created and deleted often | User-assigned |
| The identity must exist **before** the resource | User-assigned |
| Permissions should disappear with the resource | System-assigned |
| One app, one identity, the simplest case | System-assigned |

A resource can have **both** kinds at the same time.

**One detail in code.** With system-assigned there is only one badge, so `DefaultAzureCredential()` is enough.
With user-assigned there may be many badges, so you say which one, by its **client ID**:

```python
DefaultAzureCredential(managed_identity_client_id="<client id of the user-assigned identity>")
```

**Four things people get wrong:**

1. A managed identity **only exists inside Azure**. On your Mac there is none. Your `az login` is used instead.
2. Having an identity is **not** the same as having permission. You need the role assignment too.
3. Managed identities are **free**.
4. "System" and "user" do not mean who uses it. They mean **who manages its life**: Azure (system) or you (user).

**Where we practise it:** sections 13, 16, 17 and 19, with real role assignments. It needs Azure, so it
cannot be done on your Mac.

## In code

This is the whole idea in 4 lines. It is not part of the app yet (no spec). It only shows the idea:

```python
from azure.identity import DefaultAzureCredential

credential = DefaultAzureCredential()            # look for a sign-in that already exists
token = credential.get_token("https://management.azure.com/.default")   # ask for a "pass"
print("Signed in. Token expires at:", token.expires_on)
```

- Line 1: load the class from the `azure-identity` package.
- Line 3: make the credential. Nothing happens yet. It only gets ready.
- Line 4: ask Microsoft Entra ID for a **token** — a short-lived pass (usually 60 to 90 minutes) that says "this is
  you". The web address says which part of Azure the pass is for (here: Azure's "manage resources" part).
  On your laptop, it finds your `az login` and uses it.
- Line 5: if we get here, sign-in worked. If you forgot `az login`, line 4 fails with
  `ClientAuthenticationError` and a list of every place it tried.

Notice what is **not** in the code: no password, no key, no `.env`.

## On the exam

The study guide has no bullet just for these basics. But many questions assume you know them.
Things the exam likes:

1. **"Which identity should the app use?"** — Code running in Azure should use a **managed identity**, not a
   key or password in settings. Many apps needing the same access → **user-assigned** (one badge, one set of
   permissions). Permissions must die with the app → **system-assigned**.
2. **`DefaultAzureCredential` order.** Locally it falls through to your `az login` (Azure CLI). In Azure it
   finds the managed identity. Same code, both places. Docs advice: in production you may swap it for
   `ManagedIdentityCredential` so it is faster and easier to debug.
3. **Resource group facts.** Deleting the group deletes everything in it. A resource is in exactly one
   group. Resources can be in a different region from their group. **Tags on a group are not copied to
   the resources inside it.**
4. **Budgets alert, they don't stop.** If a question says "stop spending automatically", a budget alone is
   the wrong answer. (A budget can call an *action group*, which can run automation — but that is extra work.)

## Cost and local version

| Thing                                  | Cost                                              |
| -------------------------------------- | ------------------------------------------------- |
| Subscription                           | Free to have. You pay only for resources you use. |
| Resource group                         | Free                                              |
| Budget and alerts                      | Free                                              |
| Managed identity                       | Free                                              |
| `az` CLI, `azure-identity` package | Free                                              |

So this whole section costs **0**. Nothing here needs Docker: there is no service to run locally.
A managed identity cannot exist on your Mac. It only exists on a resource inside Azure.
On your Mac, `DefaultAzureCredential` uses **you** instead (your `az login`). That is a stand-in, not the same thing.

## Connects to

- **Before:** nothing — this is the start.
- **Next, section 2:** the agent skeleton with 5 **fake** tools. It does not use Azure at all.
- **Section 5 and later:** every time we go to real Azure, we make one resource group, use it,
  and delete it the same day.
- **Sections 8, 11, 19:** Cosmos DB, Service Bus and Key Vault clients all take a `credential=` argument.
  That is where `DefaultAzureCredential` goes.
- **Sections 13, 16, 17:** the agent runs inside Azure, so it gets a **managed identity** instead of your
  `az login`.

## Try it yourself

You already have the `az` CLI (version 2.87). In your own terminal (Claude doesn't run create/delete):

1. `az login` — sign in. Then `az account show --output table`. Write down your subscription name.
2. `az account list-locations --output table` — pick a region close to you.
3. Make a group: `az group create --name rg-pinepeak-s01 --location <your-region> --tags project=pinepeak`
4. Check it: `az group list --output table`. Do you see it?
5. Delete it: `az group delete --name rg-pinepeak-s01 --yes --no-wait`
6. Wait a minute, then run step 4 again. Is it gone?
7. Make the budget in the portal (the 5 steps in part 4 above).

## Check yourself

1. You made a resource group in `westeurope`. Can a database inside it be in `eastus`?
2. You set a 10 USD monthly budget. On day 5 you have spent 15 USD. What does Azure do to your resources?
3. Your agent's code uses `DefaultAzureCredential()`. On your laptop it works. You deploy it to an Azure
   Function with a managed identity switched on. Do you need to change the code?

<details><summary>Answers</summary>

1. **Yes.** Resources can be in a different region from their group. The group's region only stores its
   list of contents. But it is simpler and safer to keep them the same.
2. **Nothing.** It sends you an email (once the cost data arrives, up to a day late). Your resources keep
   running. To stop the cost, you delete them.
3. **No.** On your laptop it finds your `az login`. In the Function it finds the managed identity.
   Same code. (You do still need to give the identity permission — a role assignment.)

</details>

## Official sources

**Checked:** 2026-12-30, against the Microsoft pages below.

### Read next to this lesson

The official AI-200 course has **no module** for these basics. It expects you to know them already.
These free modules come from Microsoft's beginner course (Azure Fundamentals) and cover the same ideas:

| Official module | Matches this part of the lesson |
|---|---|
| [Describe the core architectural components of Azure](https://learn.microsoft.com/en-us/training/modules/describe-core-architectural-components-of-azure/) | Parts 1 and 2: the four boxes, regions |
| [Describe cost management in Azure](https://learn.microsoft.com/en-us/training/modules/describe-cost-management-azure/) | Part 4: watching costs. It also covers tags and the pricing calculator |
| [Describe Azure identity, access, and security](https://learn.microsoft.com/en-us/training/modules/describe-azure-identity-access-security/) | Part 5: Entra ID and roles. Its unit list doesn't name managed identity, so use the docs below for that |

### Docs used for the facts

- Resource groups: [What is Azure Resource Manager?](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/overview)
- Regions: [Select Azure regions](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/azure-setup-guide/regions)
- Budgets: [Create and manage budgets](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/tutorial-acm-create-budgets)
- Free account limit: [Azure spending limit](https://learn.microsoft.com/en-us/azure/cost-management-billing/manage/spending-limit)
- Sign-in order: [Credential chains in Python](https://learn.microsoft.com/en-us/azure/developer/python/sdk/authentication/credential-chains)
- The sign-in error: [DefaultAzureCredential class](https://learn.microsoft.com/en-us/python/api/azure-identity/azure.identity.defaultazurecredential)
- Token lifetime: [Access tokens](https://learn.microsoft.com/en-us/entra/identity-platform/access-tokens)
- Managed identity: [Overview](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview) ·
  [Which kind to pick](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/managed-identity-best-practice-recommendations)
