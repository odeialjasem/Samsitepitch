"""Design: layers. You go down through the drive as you scroll: blocks, sand, stone, drain, ground. The bar shows how deep you are.

For driveway and drainage firms. Extra facts: summary, about.facts as [[bold, text]]. Page text is general advice, never a claim about the firm.
"""
from designs import pages

META = {"palette": "hedge green / wet stone / dry block / smoke glass", "fonts": "Schibsted Grotesk + Public Sans",
        "sections": ["drive and rating", "then it rains", "five layers with questions", "ask the council", "who they are", "quote form"]}


def render(f):
    return pages.page(f, "layers", "family=Public+Sans:wght@300;400;600;700&family=Schibsted+Grotesk:wght@600;700;800", {})
