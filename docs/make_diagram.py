"""Render docs/architecture.png. Run: python docs/make_diagram.py"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from pathlib import Path

PURPLE = "#6E56CF"
DARK = "#1f2330"
GRAY = "#d9d9e3"
LGRAY = "#f4f4f8"

fig, ax = plt.subplots(figsize=(11, 7.4), dpi=150)
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)
ax.axis("off")

CX, W = 25, 50


def box(y, h, title, body="", fc="white", ec=GRAY, tc=DARK, title_color=None):
    ax.add_patch(FancyBboxPatch((CX, y), W, h, boxstyle="round,pad=0.6,rounding_size=2",
                                linewidth=1.6, edgecolor=ec, facecolor=fc))
    if body:
        top = y + h - 2.8
        ax.text(CX + W / 2, top, title, ha="center", va="top",
                fontsize=13, fontweight="bold", color=title_color or tc)
        ax.text(CX + W / 2, top - 4.3, body, ha="center", va="top", fontsize=9.3, color=tc)
    else:
        ax.text(CX + W / 2, y + h / 2, title, ha="center", va="center",
                fontsize=13, fontweight="bold", color=title_color or tc)


def arrow(y1, y2, label=""):
    ax.add_patch(FancyArrowPatch((CX + W / 2, y1), (CX + W / 2, y2), arrowstyle="-|>",
                                 mutation_scale=18, linewidth=1.7, color=PURPLE))
    if label:
        ax.text(CX + W / 2 + 2, (y1 + y2) / 2, label, ha="left", va="center",
                fontsize=8.8, color=PURPLE, style="italic")


ax.text(50, 98, "mcp-listings", ha="center", va="top", fontsize=10, color="#8a8a99")

box(84, 11, "Claude", "Desktop  ·  claude.ai connector  ·  API",
    fc=PURPLE, ec=PURPLE, title_color="white", tc="white")
arrow(84, 74, "MCP   ·   stdio / Streamable HTTP")

box(54, 20, "mcp-listings server",
    "app/server.py  ·  official MCP SDK\n\n5 typed tools:\nsearch_listings · get_listing · market_stats\ncomparable_sales · price_trends")
arrow(54, 45, "plain function calls")

box(33, 12, "query layer  ·  app/data.py",
    "search · market stats · haversine comps · monthly trends")
arrow(33, 24)

box(13, 11, "data source", "listings.json  (synthetic sample)", fc=LGRAY)

ax.text(50, 5, "The MCP layer is thin: swap app/data.py for a real MLS, CRM or REST API and the tools stay the same.",
        ha="center", va="center", fontsize=9, color=PURPLE, style="italic")

out = Path(__file__).resolve().parent / "architecture.png"
plt.savefig(out, bbox_inches="tight", facecolor="white", dpi=150)
print("wrote", out)
