# 04 — Embeddings and vector search, by hand

**Section:** 4 of 26 · **Project:** shop_agent · **Date:** 2026-12-19

## In one sentence

An **embedding** turns a piece of text into a list of numbers. Texts with a similar **meaning** get similar
numbers. **Vector search** turns the customer's question into numbers too, compares them with the numbers of
every FAQ piece, and keeps the closest ones.

## Why it matters

Our `search_knowledge_base` from section 2 looks for **words**. Customers don't use our words.
Here are three real questions, run through the section 2 keyword search:

| Customer asks                    | The FAQ line that answers it                                    | Keyword search finds         |
| -------------------------------- | --------------------------------------------------------------- | ---------------------------- |
| "Can I send my boots back?"      | "**Returns** are accepted within 60 days..."              | nothing: no word `return`  |
| "How much does delivery cost?"   | "**Shipping** is free on orders over $100."               | nothing: no word `ship`    |
| "My zip broke. Will you fix it?" | "We repair broken zips for free during the **warranty**." | nothing: no word `warrant` |

All three come back **empty**, so the agent has no facts and has to guess. Vector search finds the right line
for all three, because it compares **meaning**, not spelling.

This is the "R" in **RAG** (retrieval-augmented generation): first **retrieve** the right facts, then let the
model **generate** an answer from them. If the retrieval step finds the wrong facts, the answer is wrong too.

## How it works

### 1. Cut the documents into chunks

A **chunk** is one small piece of a document, a sentence or a short paragraph. We search chunks, not whole
documents, for three reasons:

- **A precise answer.** The question "can I return boots?" needs one line, not the whole policy page.
- **A size limit.** An embedding model takes at most **8,192 tokens** per text. (A **token** is a small piece of
  text, often a short word or part of a longer word.)
- **A cheaper prompt.** Later we send the found chunks to the chat model, and it charges per token.

Pine & Peak's FAQ is already short, so each sentence is one chunk. That gives 6 chunks:

| # | Chunk                                               |
| - | --------------------------------------------------- |
| 1 | Returns are accepted within 60 days of delivery.    |
| 2 | Refunds go back to your card within 5 working days. |
| 3 | Standard shipping takes 3 to 5 working days.        |
| 4 | Shipping is free on orders over $100.               |
| 5 | Jackets and boots have a 2-year warranty.           |
| 6 | We repair broken zips for free during the warranty. |

### 2. Give each chunk a list of numbers

A **vector** is just a list of numbers, like `[0.9, 0.2, 0.0, 0.1]`. An **embedding** is a vector that an
**embedding model** made from a text, so that close meanings get close numbers.

Each position in the list is called a **dimension**. "How many dimensions?" means "how many numbers in the list?".

In this lesson we make the embeddings **by hand**, with only 4 dimensions. We give each position a meaning, so
you can read it:

| Position         | 0         | 1        | 2       | 3     |
| ---------------- | --------- | -------- | ------- | ----- |
| Means "about..." | returning | delivery | repairs | money |

| Chunk                                               | Our hand-made embedding                                        |
| --------------------------------------------------- | -------------------------------------------------------------- |
| Returns are accepted within 60 days of delivery.    | `[0.9, 0.2, 0.0, 0.1]` (mostly returning, a little delivery) |
| Refunds go back to your card within 5 working days. | `[0.6, 0.0, 0.0, 0.8]` (returning + money)                   |
| Standard shipping takes 3 to 5 working days.        | `[0.0, 1.0, 0.0, 0.1]` (delivery)                            |
| Shipping is free on orders over $100.               | `[0.0, 0.6, 0.0, 0.8]` (delivery + money)                    |
| Jackets and boots have a 2-year warranty.           | `[0.0, 0.0, 1.0, 0.1]` (repairs)                             |
| We repair broken zips for free during the warranty. | `[0.1, 0.0, 0.9, 0.4]` (repairs + money)                     |

**A real embedding model is different in two ways:**

- It makes **many more numbers**: `text-embedding-3-small` makes **1,536**, and `text-embedding-3-large`
  makes **3,072**.
- The positions have **no names**. Nobody decides "position 7 means delivery". The model learned the numbers
  from a huge amount of text. You can't read one number, but you can **compare** two lists. That is all we need.

### 3. Picture it: an embedding is an arrow

Draw a list of numbers as an arrow from zero. Similar meanings point the **same way**:

![Embeddings drawn as arrows: the question and the returns chunk point almost the same way](img/04-vectors-as-arrows.svg)

The question "Can I send my boots back?" shares **no word** with "Returns are accepted...". But its arrow
points almost the same way. That small angle is what vector search finds.

### 4. Measure "the same way": cosine similarity

**Cosine similarity** is a number that says how much two arrows point the same way:

- **1.0**: exactly the same direction. Very similar meaning.
- **0.0**: at right angles. Unrelated.
- **−1.0**: opposite directions.

It only looks at the **direction**, not the length of the arrow. In plain steps:

1. Multiply the two lists number by number, and add it all up. This is the **dot product**.
2. Find each arrow's **length**: square each number, add them up, and take the square root.
3. Divide the dot product by the two lengths multiplied together.

A small example with 2 numbers, so you can check it on paper:

| a          | b            | dot product                   | lengths  | cosine similarity        | Why                         |
| ---------- | ------------ | ----------------------------- | -------- | ------------------------ | --------------------------- |
| `[3, 4]` | `[4, 3]`   | 3×4 + 4×3 = **24**    | 5 and 5  | 24 / 25 = **0.96** | almost the same direction   |
| `[3, 4]` | `[−4, 3]` | 3×(−4) + 4×3 = **0** | 5 and 5  | 0 / 25 = **0.0**   | at right angles             |
| `[3, 4]` | `[6, 8]`   | 18 + 32 = **50**        | 5 and 10 | 50 / 50 = **1.0**  | same direction, just longer |

The last row matters. `[6, 8]` is twice as long as `[3, 4]`, but it points the same way, so the score is 1.0.

### 5. Vector search: score every chunk, keep the best

1. Turn the question into a vector (with the **same** model as the chunks).
2. Compute the cosine similarity between the question and **every** chunk.
3. Sort from the highest score to the lowest.
4. Keep the top few. This is called **top k**. Here k = 2.

For "Can I send my boots back?" (`[0.9, 0.3, 0.1, 0.0]`), here are all 6 scores:

| Score          | Chunk                                                        |
| -------------- | ------------------------------------------------------------ |
| **0.98** | Returns are accepted within 60 days of delivery. ← top 1    |
| **0.57** | Refunds go back to your card within 5 working days. ← top 2 |
| 0.31           | Standard shipping takes 3 to 5 working days.                 |
| 0.19           | Shipping is free on orders over $100.                        |
| 0.10           | Jackets and boots have a 2-year warranty.                    |
| 0.19           | We repair broken zips for free during the warranty.          |

### 6. Two moments: store once, search many times

```text
 ONCE, when the FAQ changes  ("indexing")
   FAQ document ──► cut into chunks ──► embedding model ──► store (chunk text + its vector)

 EVERY customer question  ("query time")
   question ──► embedding model ──► question vector ──► compare with every stored vector
                                                         ──► top k chunks ──► chat model writes the answer (RAG)
```

- Chunks are embedded **once** and stored. We don't re-embed them for every question.
- The question is embedded **every time**, with the **same model**. If you change the model, you must re-embed
  every chunk. Vectors from two different models can't be compared, even when they have the same length.

### 7. What real systems add (later sections)

Our search is **exact**: it compares the question with **every** chunk. Exact search is also called **kNN**
(k-nearest neighbours). It is perfect for 6 chunks, but too slow for 10 million.

Real databases add a **vector index**. This is a structure that makes the search faster. Most vector indexes are a
**shortcut**: they check only the most promising vectors. That is very fast, but it can sometimes miss a good match.
This kind of search is called **ANN** (approximate nearest neighbour).

You will meet these indexes by name:

| Index         | Where                                | How it searches                                                    | Section |
| ------------- | ------------------------------------ | ------------------------------------------------------------------ | ------- |
| HNSW, IVFFlat | PostgreSQL with pgvector             | Shortcut (ANN)                                                     | 6, 7    |
| DiskANN       | Cosmos DB, and also Azure PostgreSQL | Shortcut (ANN)                                                     | 7, 9    |
| flat          | Cosmos DB                            | Checks **every** vector (exact)                              | 9       |
| quantizedFlat | Cosmos DB                            | Checks **every** vector, but uses smaller, compressed copies | 9       |

So `quantizedFlat` is **not** a shortcut. It is faster because the copies are smaller. The price is a little accuracy.

There is one more naming trap. Some tools give you a **similarity** (higher = closer). Others give you a
**distance** (lower = closer):

- **Cosine similarity**: higher means closer. This is what our code computes.
- **Cosine distance**: 1 − cosine similarity, so **lower** means closer. pgvector's `<=>` operator gives cosine
  distance, so you sort it from low to high.
- **Euclidean distance**: the straight-line gap between the two arrow tips. Lower means closer.
- **Dot product**: higher means closer. If both vectors have length 1, it gives the same number as cosine
  similarity.

## In code

The whole idea in plain Python, with no libraries. It is a lesson script, not part of the project yet.

```python
import math

# Each FAQ chunk with a hand-made embedding: [returning, delivery, repairs, money].
CHUNKS = [
    ("Returns are accepted within 60 days of delivery.",     [0.9, 0.2, 0.0, 0.1]),
    ("Refunds go back to your card within 5 working days.", [0.6, 0.0, 0.0, 0.8]),
    ("Standard shipping takes 3 to 5 working days.",         [0.0, 1.0, 0.0, 0.1]),
    ("Shipping is free on orders over $100.",                [0.0, 0.6, 0.0, 0.8]),
    ("Jackets and boots have a 2-year warranty.",            [0.0, 0.0, 1.0, 0.1]),
    ("We repair broken zips for free during the warranty.",  [0.1, 0.0, 0.9, 0.4]),
]

# The questions, with the vectors an embedding model might give them.
QUESTIONS = [
    ("Can I send my boots back?",      [0.9, 0.3, 0.1, 0.0]),
    ("How much does delivery cost?",   [0.0, 0.7, 0.0, 0.7]),
    ("My zip broke. Will you fix it?", [0.2, 0.0, 0.8, 0.4]),
]

def dot(a, b):
    return sum(x * y for x, y in zip(a, b))

def length(a):
    return math.sqrt(dot(a, a))

def cosine_similarity(a, b):
    return dot(a, b) / (length(a) * length(b))

def vector_search(query_vector, chunks, top_k=2):
    scored = [(cosine_similarity(query_vector, vector), text) for text, vector in chunks]
    scored.sort(reverse=True)
    return scored[:top_k]
```

- `zip(a, b)` pairs the two lists position by position: `(0.9, 0.9), (0.3, 0.2), ...`.
  (This is Python's `zip`. It has nothing to do with the jacket's zip.)
- `dot` multiplies each pair and adds it all up.
- `length(a)` is the square root of a vector's dot product with itself, which is the length of the arrow.
- `cosine_similarity` divides the dot product by both lengths. This is step 3 from the list above.
- `vector_search` scores every chunk, sorts from high to low (`reverse=True`), and keeps the first `top_k`.
  Each score sits first in its pair, so `sort` orders the pairs by score.

**What it prints** (I ran it). Each question also shows section 2's keyword search, for comparison:

```text
2D example: 0.96 0.0 1.0

Question: Can I send my boots back?
  keyword search: []
  0.98  Returns are accepted within 60 days of delivery.
  0.57  Refunds go back to your card within 5 working days.

Question: How much does delivery cost?
  keyword search: []
  0.99  Shipping is free on orders over $100.
  0.77  Standard shipping takes 3 to 5 working days.

Question: My zip broke. Will you fix it?
  keyword search: []
  0.99  We repair broken zips for free during the warranty.
  0.91  Jackets and boots have a 2-year warranty.
```

The keyword search finds nothing for all three questions. Vector search puts the right chunk first every time.

**Be honest about the trick:** we chose the question vectors ourselves. In a real app, an embedding model makes
them. That is the only part we faked. The search code above stays the same with real 1,536-number vectors.

## On the exam

The exam doesn't ask you to write cosine similarity. It asks how the **services** do vector search. This
lesson is the base for the exam bullets "store and retrieve embeddings and execute vector similarity search"
(Cosmos DB) and "run vector similarity search ... RAG ... by using metadata filter" (PostgreSQL). Facts it likes:

- **The dimensions must match the model.**

  - `text-embedding-3-small` gives up to **1,536** numbers.
  - `text-embedding-3-large` gives up to **3,072**.
  - The older `text-embedding-ada-002` always gives 1,536.
  - Only the `-3` models accept a `dimensions` setting to make the list shorter.

  The vector column (pgvector) or the vector policy (Cosmos DB) must use the **same** number.
- **Use the same model** for chunks and questions. Change the model, and you must re-embed everything.
- **Similarity vs distance.**

  - pgvector `<=>` is cosine **distance**: lower is closer, so use `ORDER BY ... <=> ...` with no `DESC`.
  - In Cosmos DB, **Cosine** is the default. Its score is higher for closer vectors. **Euclidean** is lower for
    closer vectors.
- **Exact vs approximate.** kNN compares every vector: exact but slow at scale. ANN indexes (HNSW, IVFFlat,
  DiskANN) are fast but can miss a match. `quantizedFlat` is **not** ANN: it still checks every vector.
- **Input limit.** An embedding model takes up to **8,192 tokens** per text. Longer documents must be cut into chunks.

## Cost and local version

- **This lesson costs nothing.** It is plain Python on your computer.
- **Real embeddings** come from an Azure OpenAI embedding model (in Microsoft Foundry). You pay **per token**
  you send. You embed the FAQ only once, and again only when its text changes.
- **Locally, for tests:** we will use a **fake embedding function** that returns fixed vectors, like the ones in
  this lesson. So the tests are free and give the same result every time. This is the same idea as the fake
  model in section 2.

## Connects to

- **Builds on:** section 2. `search_knowledge_base` is the keyword stand-in that this lesson replaces in idea.
- **Next:**
  - section 5 (PostgreSQL basics: tables and queries);
  - section 6 (**pgvector**: store these vectors in PostgreSQL and let the database run step 5 for us; this
    makes `search_knowledge_base` real);
  - section 7 (the indexes, HNSW and IVFFlat).
- **Later:**
  - section 9 does the same for products in Cosmos DB (`search_catalogue`);
  - section 10 uses it for a "semantic cache" in Redis: the same question in other words gets the saved answer.

## Try it yourself

1. Copy the code above into a file and run it with `uv run python <file>.py`.
2. Add a 7th chunk: `("Exchanges for a different size are free.", [0.7, 0.1, 0.0, 0.5])`.
   Run the boots question again. Where does the new chunk land, and why?
3. On paper: what is the cosine similarity of `[1, 0]` and `[1, 1]`? (Hint: the length of `[1, 1]` is √2.)
   Then check it with the code.
4. Make up a 4th question and its 4 numbers yourself. Predict the top chunk before you run it.

**The work this leads to:** a small piece of work, `002-vector-by-hand`. It adds `cosine_similarity` and
`vector_search` to the `shop_agent` package, with tests and a **fake embedding function**. Section 6 then plugs
in pgvector behind the same function. It is small, so like the example in `specs/README.md` it can use only a
plan: `/plan shop_agent/002-vector-by-hand`. Or use `/new-spec shop_agent vector-by-hand` if you want the full
intent and spec first.

## Check yourself

1. Why did the keyword search find nothing for "Can I send my boots back?", while vector search found the
   returns line?
2. What is the cosine similarity of `[3, 4]` and `[6, 8]`? Why?
3. You embedded all chunks with `text-embedding-3-small`. A teammate embeds the questions with
   `text-embedding-3-large`. What goes wrong?
4. pgvector's `<=>` gives `0.02` for chunk A and `0.40` for chunk B. Which chunk is closer to the question?

<details><summary>Answers</summary>

1. Keyword search looks for **the same letters**: the question has no `return`. Vector search compares
   **meaning**: the question's vector points almost the same way as the returns chunk's vector (0.98).
2. **1.0.** `[6, 8]` is just `[3, 4]` made twice as long. Cosine similarity looks only at the direction, and the
   direction is the same.
3. The vectors come from **different models**. Their lengths don't even match (1,536 vs 3,072). Even if they did,
   the numbers mean different things, so the comparison is meaningless. Use one model for both, and re-embed
   everything if you change it.
4. **Chunk A.** `<=>` is cosine **distance**, where lower means closer. 0.02 is almost the same direction.

</details>

## Official sources

**Checked:** 2026-12-30, against the Microsoft pages below.

### Read next to this lesson

The official AI-200 course has no "by hand" lesson. The same ideas are in its module
[Implement vector search with Azure Database for PostgreSQL](https://learn.microsoft.com/en-us/training/modules/implement-vector-search-azure-database-postgresql/).
Here is what to read now, and what to keep for later:

| Official unit                                                                                                                                                                        | Where we cover it                                                                               |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------- |
| [Store and query embeddings with pgvector](https://learn.microsoft.com/en-us/training/modules/implement-vector-search-azure-database-postgresql/2-store-query-embeddings-pgvector)    | **Read now** for the ideas: embeddings, dimensions, distance. The SQL comes in section 6. |
| [Perform fast vector similarity search](https://learn.microsoft.com/en-us/training/modules/implement-vector-search-azure-database-postgresql/3-perform-fast-vector-similarity-search) | **Read now** only "exact versus approximate search". The indexes come in section 7.       |
| The other units (index updates, semantic retrieval, RAG, the exercise)                                                                                                               | Later, in sections 6 and 7                                                                      |

### Docs used for the facts

- Token limit: [Generate embeddings with Azure OpenAI](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/embeddings)
- Dimensions of each model: [Azure OpenAI Embedding skill](https://learn.microsoft.com/en-us/azure/search/cognitive-search-skill-azure-openai-embedding)
- PostgreSQL indexes: [Optimize performance with pgvector](https://learn.microsoft.com/en-us/azure/postgresql/extensions/how-to-optimize-performance-pgvector)
- Cosmos DB indexes: [Vector search in Azure Cosmos DB for NoSQL](https://learn.microsoft.com/en-us/azure/cosmos-db/vector-search)
- Cosmos DB scores: [Distance metrics](https://learn.microsoft.com/en-us/azure/cosmos-db/quickstart-vector-store-python#distance-metrics)

The 4-number embeddings and the FAQ lines are **our own example**. They do not come from Microsoft.
