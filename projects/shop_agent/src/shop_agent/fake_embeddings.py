"""A fake embedding model: a table from text to hand-made numbers (lesson 4).

A real embedding model (section 6) accepts any text. This one knows only the texts below.
"""

# A dictionary: the text on the left (the key) leads to the list on the right (the value).
# The 4 positions mean: [returning, delivery, repairs, money]
# Example: [0.9, 0.2, 0.0, 0.1] = a lot about returning, a little about delivery, nothing about repairs.
FAKE_VECTORS = {
    # The FAQ chunks
    "Returns are accepted within 60 days of delivery.": [0.9, 0.2, 0.0, 0.1],
    "Refunds go back to your card within 5 working days.": [0.6, 0.0, 0.0, 0.8],
    "Standard shipping takes 3 to 5 working days.": [0.0, 1.0, 0.0, 0.1],
    "Shipping is free on orders over $100.": [0.0, 0.6, 0.0, 0.8],
    "Jackets and boots have a 2-year warranty.": [0.0, 0.0, 1.0, 0.1],
    "We repair broken zips for free during the warranty.": [0.1, 0.0, 0.9, 0.4],
    # The questions
    "Can I send my boots back?": [0.9, 0.3, 0.1, 0.0],
    "How much does delivery cost?": [0.0, 0.7, 0.0, 0.7],
    "My zip broke. Will you fix it?": [0.2, 0.0, 0.8, 0.4],
    "return policy": [1.0, 0.0, 0.0, 0.0],
}


def fake_embed(text):
    """Text in, vector out. An unknown text raises a KeyError that names the text."""
    # Look the text up in the dictionary and give back its list of 4 numbers.
    # Example: fake_embed("return policy") gives [1.0, 0.0, 0.0, 0.0]
    return FAKE_VECTORS[text]
