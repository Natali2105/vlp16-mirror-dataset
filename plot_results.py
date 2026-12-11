import os
import csv
import matplotlib.pyplot as plt

def make_plots(out_root="../3_processed_dataset"):
    with open(os.path.join(out_root, "final_summary_table.csv"), "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    modes = ["direct", "mirror_30", "mirror_45", "mirror_60"]
    labels = ["Прямой (0°)", "Зеркало 30°", "Зеркало 45°", "Зеркало 60°"]
    targets = [("white", "Белая", "#1f77b4"), ("gray", "Серая", "#7f7f7f"), ("black", "Чёрная", "#111111")]

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.5), dpi=150)
    specs = [
        ("mean_intensity", "Интенсивность, усл. ед.", "Деградация интенсивности"),
        ("rmse_mm", "RMSE плоскости, мм", "Пространственный шум дальности"),
        ("point_loss_pct", "Потери точек, %", "Потеря плотности точек"),
    ]

    for ax, (col, ylabel, title) in zip(axes, specs):
        for tk, tname, color in targets:
            vals = [float(next(r[col] for r in rows if r["target"] == tk and r["mode"] == m)) for m in modes]
            ax.plot(labels, vals, marker="o", linewidth=2, label=tname, color=color)
        ax.set_title(title)
        ax.set_ylabel(ylabel)
        ax.grid(True, linestyle="--", alpha=0.5)
        ax.tick_params(axis="x", rotation=15)

    axes[0].legend()
    plt.tight_layout()
    plt.savefig(os.path.join(out_root, "analysis_plots.png"))
    plt.close()

if __name__ == "__main__":
    make_plots()
