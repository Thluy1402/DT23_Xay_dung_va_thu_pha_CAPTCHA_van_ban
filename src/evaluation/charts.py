"""Export aggregate figures with consistent method colours."""
import csv
from pathlib import Path

from matplotlib.figure import Figure
from src.common.contracts import validate_summary


def plot(summary: Path, output: Path) -> Path:
    with summary.open(encoding='utf-8', newline='') as stream:
        rows = list(csv.DictReader(stream))
    validate_summary(rows)
    palette = {'Human': '#0d9488', 'OCR': '#6366f1', 'CNN': '#e58a26'}
    fig = Figure(figsize=(11, 9), layout='constrained')
    axes = fig.subplots(3, 1)
    labels = [r['method'] + '\n' + r['level'] for r in rows]
    for ax, key, title in zip(axes, ['accuracy_pct', 'mean_ms', 'median_ms'],
                              ['Đúng (%)', 'Trung bình (ms)', 'Trung vị (ms)']):
        ax.set_axisbelow(True)
        ax.grid(axis='y', color='#e2e8f0')
        ax.spines[['top', 'right', 'left']].set_visible(False)
        ax.set_ylim(0, 115 if key == 'accuracy_pct' else max(
            [1.] + [float(r[key])*1.25 for r in rows if r[key] != 'CHƯA ĐO']))
        for i, row in enumerate(rows):
            value = row[key]
            if value == 'CHƯA ĐO':
                ax.text(i, 0, 'Chưa đo', ha='center', color='#64748b')
            else:
                bars = ax.bar(i, float(value), width=.64, color=palette[row['method']])
                ax.bar_label(bars, fmt='%.2f', padding=3)
        ax.set_xticks(range(len(rows)), labels)
        ax.set_xlim(-.6, len(rows)-.4)
        ax.set_ylabel(title)
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=150)
    return output
