# Quick recap

Everything learned so far, in lesson order. Read it top to bottom in a few minutes.
Need more detail? Click the lesson name.

---

## 1. [Azure basics](lessons/01-azure-basics.md)

**In one line:** everything in Azure is a resource, inside a resource group, inside a subscription that pays.

- **Subscription** = who pays. **Resource group** = a folder. **Resource** = one service, like a database.
- Delete the resource group, and everything in it is deleted. This is how we clean up.
- **Region** = where the machines are. Keep the app and its data in the same region.
- A **budget** only sends an email. It does **not** stop the spending.
- **Managed identity** = a badge Azure gives to an app, so there is no password in the code.
- A badge alone opens nothing. It also needs a **role assignment** (the permission).
- **System-assigned** badge: one app only, deleted with the app. **User-assigned**: shared by many apps.
- `DefaultAzureCredential()` uses your `az login` on your computer, and the managed identity in Azure. Same code.

## 2. [The agent skeleton](lessons/02-agent-skeleton.md)

**In one line:** an agent is a small loop: ask the model, run the tool it wants, send the result back, repeat.

- The model never runs anything. **It only asks. Our program does the work.**
- A **tool** is a plain Python function, like `lookup_item("JKT-204")`.
- The loop stops when the model answers with plain text, or after 5 rounds.
- We start with **fakes** (pretend tools and a pretend model). Tests are free and always give the same result.
- Later, each fake becomes a real Azure service. The loop does not change.

## 3. [The big picture of Azure](lessons/03-azure-big-picture.md)

**In one line:** every Azure app sits on the same layers, so ask "which layer is this?".

- The layers: buildings → Resource Manager → identity → network → services → logs.
- **Control plane** = managing a thing ("create a database"). **Data plane** = using it ("read product `JKT-204`").
- **VNet** = your private network. **Subnet** = one part of it. **NSG** = its allow and deny rules.
- **DNS** = the phone book that turns a name into an address.
- **Private endpoint** = a private door to a service. It needs 3 steps: the endpoint, a linked private DNS zone,
  and public access turned off.
- A **container app** is a definition, not one container. It runs as revisions → replicas → containers.
- When something breaks: "name not resolved" = DNS, "timed out" = network, "403" = identity.

## 4. [Embeddings and vector search](lessons/04-embeddings-by-hand.md)

**In one line:** turn text into numbers, then find the text whose numbers are closest to the question.

- **Embedding** = a list of numbers for a text. Similar meaning gives similar numbers.
- So "Can I send my boots back?" finds "Returns are accepted...", even with no word in common.
- **Chunk** = one small piece of a document. We search chunks, not whole documents.
- **Cosine similarity**: 1.0 = same direction, 0 = unrelated. **Higher** is closer.
- **Cosine distance** (`<=>` in pgvector) is the opposite: **lower** is closer.
- **RAG** = find the right facts first, then let the model answer from them.
- Use the **same model** for chunks and questions. If you change it, embed everything again.
- **Exact search** checks every vector. **ANN** takes a shortcut: faster, but it can miss a match.
