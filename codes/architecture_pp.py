import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrow


def box(ax, x, y, w, h, label):
    ax.add_patch(Rectangle((x, y), w, h, fill=False, linewidth=1.5))
    ax.text(x + w/2, y + h/2, label, ha="center", va="center", fontsize=10)


def arrow(ax, x1, y1, x2, y2):
    ax.add_patch(FancyArrow(
        x1, y1, x2-x1, y2-y1,
        width=0.02, head_width=0.15, head_length=0.15,
        length_includes_head=True
    ))


fig, ax = plt.subplots(figsize=(8, 14))
ax.set_xlim(0, 10)
ax.set_ylim(0, 16)
ax.axis("off")

x = 2
w = 6
h = 1.2

ys = [
    14.2,
    12.4,
    10.6,
    8.8,
    7.0,
    5.2,
    3.4
]

labels = [
    "POLICY INPUTS\n(Draft • Objectives • Constraints)",

    "1. Stakeholder & Context Ingestion\n(Historical + Administrative Signals)",

    "2. Generative Hypothesis Generator (LLM)\n(No Scoring • No Decisions)",

    "3. Hypothesis Graph\n(Failure / Success Futures)",

    "4. Bayesian Belief Update Engine\n(Probabilistic, Non-LLM)",

    "5. Counterfactual Trajectory Simulator\n(Multiple Futures)",

    "6. Policymaker Decision Interface\n(Human-in-the-Loop)"
]

# Draw boxes
for y, label in zip(ys, labels):
    box(ax, x, y, w, h, label)

# Draw arrows
for i in range(len(ys) - 1):
    arrow(ax, x + w/2, ys[i], x + w/2, ys[i+1] + h)

plt.tight_layout()
plt.show()
