import os
import matplotlib
matplotlib.use("Agg")  # non-interactive backend
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
from typing import List, Dict, Any


def save_confusion_matrix_chart(cm: dict, labels: List[str], output_path: str) -> str:
    """Save a styled confusion matrix heatmap."""
    matrix = np.array([
        [cm.get("TN", 0), cm.get("FP", 0)],
        [cm.get("FN", 0), cm.get("TP", 0)],
    ])
    fig, ax = plt.subplots(figsize=(5, 4))
    fig.patch.set_facecolor("#0f172a")
    ax.set_facecolor("#1e293b")
    im = ax.imshow(matrix, cmap="Blues")
    ax.set_xticks([0, 1])
    ax.set_yticks([0, 1])
    ax.set_xticklabels(["Predicted 0", "Predicted 1"], color="white")
    ax.set_yticklabels(["Actual 0", "Actual 1"], color="white")
    for i in range(2):
        for j in range(2):
            ax.text(j, i, str(matrix[i, j]), ha="center", va="center",
                    color="white", fontsize=14, fontweight="bold")
    ax.set_title("Confusion Matrix", color="white", fontsize=13, pad=10)
    plt.tight_layout()
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.savefig(output_path, dpi=120, bbox_inches="tight", facecolor="#0f172a")
    plt.close()
    return output_path


def save_feature_importance_chart(
    features: List[Dict[str, Any]], output_path: str
) -> str:
    """Save a horizontal bar chart of feature importances."""
    names = [f["feature"] for f in features[:10]]
    values = [f["importance"] for f in features[:10]]
    colors = ["#3b82f6" if i < 3 else "#64748b" for i in range(len(names))]
    fig, ax = plt.subplots(figsize=(7, 4))
    fig.patch.set_facecolor("#0f172a")
    ax.set_facecolor("#1e293b")
    bars = ax.barh(names[::-1], values[::-1], color=colors[::-1], edgecolor="none")
    ax.set_xlabel("Importance", color="white")
    ax.set_title("Top Feature Importances", color="white", fontsize=13)
    ax.tick_params(colors="white")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["bottom"].set_color("#334155")
    ax.spines["left"].set_color("#334155")
    plt.tight_layout()
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.savefig(output_path, dpi=120, bbox_inches="tight", facecolor="#0f172a")
    plt.close()
    return output_path


def save_bias_comparison_chart(
    fairness_results: List[dict], output_path: str
) -> str:
    """Save a grouped bar chart of approval rates by sensitive attribute group."""
    if not fairness_results:
        return ""
    result = fairness_results[0]
    groups = list(result.get("groups", {}).keys())
    approval_rates = [result["groups"][g]["approval_rate"] for g in groups]
    x = np.arange(len(groups))
    fig, ax = plt.subplots(figsize=(6, 4))
    fig.patch.set_facecolor("#0f172a")
    ax.set_facecolor("#1e293b")
    bars = ax.bar(x, approval_rates, color=["#3b82f6", "#f59e0b", "#10b981", "#ef4444"][:len(groups)])
    ax.set_xticks(x)
    ax.set_xticklabels(groups, color="white")
    ax.set_ylabel("Approval Rate", color="white")
    attr = result.get("attribute", "Attribute")
    ax.set_title(f"Approval Rate by {attr}", color="white", fontsize=12)
    ax.tick_params(colors="white")
    ax.set_ylim(0, 1)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["bottom"].set_color("#334155")
    ax.spines["left"].set_color("#334155")
    plt.tight_layout()
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.savefig(output_path, dpi=120, bbox_inches="tight", facecolor="#0f172a")
    plt.close()
    return output_path
