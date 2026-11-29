# -*- coding: utf-8 -*-
"""Figure of the SHAP contribution of the predictors of the neonatal model (M4), stage S10.

Reads only the table that notebook 06 already wrote ("Contribution of each predictor", top 25, temporal test, weighted)
in data/outputs_06_e10_action.txt; it does not refit the model. Writes figures/06_shap_contribution.png and
figures/06_shap_contribution_es.png. Descriptive, not causal. Run from the root of the repository:
python scripts/shap_contribution_figure.py
"""
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

ROOT = Path(__file__).resolve().parent.parent
TXT = ROOT / "data" / "outputs_06_e10_action.txt"
FIG = ROOT / "figures"

lines = TXT.read_text(encoding="utf-8").splitlines()
i = next(k for k, l in enumerate(lines) if l.startswith("== Contribution of each predictor"))
rows = []
for l in lines[i + 2:]:
    if not l.strip():
        break
    m = re.match(r"^(\S+)\s+([\d.]+)\s+([\d.]+)\s*(yes)?\s*$", l)
    assert m, f"unexpected line: {l!r}"
    rows.append((m.group(1), float(m.group(3)), m.group(4) == "yes"))
assert len(rows) == 25
STATE = {"apgar5", "birthweight", "gestational_age"}
other_share = round(100 - sum(r[1] for r in rows), 1)

LABELS = {
    "apgar5": ("Apgar at 5 minutes", "Apgar a los 5 minutos"),
    "birthweight": ("Birth weight", "Peso al nacer"),
    "gestational_age": ("Gestational age", "Edad gestacional"),
    "delivery_cesarean": ("Cesarean delivery", "Parto por cesárea"),
    "educ_bachelor_plus": ("Mother: bachelor's degree or more", "Madre con pregrado o más"),
    "prenatal_visits": ("Number of prenatal visits", "Número de controles prenatales"),
    "male": ("Male newborn", "Recién nacido masculino"),
    "bmi": ("Pre-pregnancy body mass index", "Índice de masa corporal antes del embarazo"),
    "care_after_first_trimester": ("Prenatal care started after 1st trimester", "Control prenatal iniciado después del 1.er trimestre"),
    "presentation_breech": ("Breech presentation", "Presentación podálica"),
    "age": ("Mother's age", "Edad de la madre"),
    "cyanotic_heart_disease": ("Cyanotic congenital heart disease", "Cardiopatía congénita cianótica"),
    "gestational_hypertension": ("Gestational hypertension", "Hipertensión gestacional"),
    "weight_gain": ("Weight gain in pregnancy", "Ganancia de peso en el embarazo"),
    "wic": ("WIC food program", "Programa de alimentación WIC"),
    "pay_medicaid": ("Delivery paid by Medicaid", "Parto pagado por Medicaid"),
    "race_hispanic": ("Mother: Hispanic", "Madre de origen hispano"),
    "twin": ("Twin", "Gemelar"),
    "born_out_of_hospital": ("Born out of hospital", "Nacido fuera del hospital"),
    "smoked_during_pregnancy": ("Smoked during pregnancy", "Fumó durante el embarazo"),
    "prior_cesarean": ("Previous cesarean", "Cesárea previa"),
    "antibiotics_in_labor": ("Antibiotics during labor", "Antibióticos en el trabajo de parto"),
    "prior_living_2plus": ("Two or more previous live children", "Dos o más hijos vivos previos"),
    "prior_living_1": ("One previous live child", "Un hijo vivo previo"),
    "prior_child_died": ("A previous child died", "Hijo previo fallecido"),
}
COL = {"state": "#2F5D8A", "care": "#D98C2B", "other": "#A9B4BF"}

def draw(lang):
    k = 0 if lang == "en" else 1
    T = [{"state": "Newborn's state at birth", "care": "Related to prenatal or delivery care", "other": "Other",
          "x": "Share of the total SHAP contribution (%)",
          "title": "What drives the risk of the neonatal model (M4): top 25 of 71 predictors",
          "note": f"Mean absolute SHAP value of XGBoost in the temporal test 2022–2023, weighted to the population. "
                  f"The other 46 predictors add {other_share}%. Descriptive, not causal."},
         {"state": "Estado del recién nacido al nacer", "care": "Relacionado con la atención prenatal o del parto", "other": "Otro",
          "x": "Parte de la contribución SHAP total (%)",
          "title": "Qué mueve el riesgo del modelo neonatal (M4): 25 principales de 71 predictores",
          "note": f"Media del valor SHAP absoluto de XGBoost en la prueba temporal 2022–2023, ponderada a la población. "
                  f"Los otros 46 predictores suman {str(other_share).replace('.', ',')}%. Descriptivo, no causal."}][k]
    fig, ax = plt.subplots(figsize=(9.2, 8.6))
    data = list(reversed(rows))
    y = range(len(data))
    cats = ["state" if v in STATE else "care" if care else "other" for v, _, care in data]
    ax.barh(list(y), [s for _, s, _ in data], color=[COL[c] for c in cats], height=0.72)
    ax.set_yticks(list(y)); ax.set_yticklabels([LABELS[v][k] for v, _, _ in data], fontsize=9.5)
    for yy, (_, s, _) in zip(y, data):
        ax.text(s + 0.4, yy, (f"{s:.1f}" if lang == "en" else f"{s:.1f}".replace(".", ",")), va="center", fontsize=8.5)
    ax.set_xlabel(T["x"], fontsize=10); ax.set_xlim(0, 45)
    ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="x", color="#E5E5E5", lw=0.6); ax.set_axisbelow(True)
    ax.legend(handles=[Patch(color=COL[c], label=T[c]) for c in ["state", "care", "other"]], loc="lower right",
              fontsize=9, frameon=False)
    import textwrap
    fig.suptitle(T["title"], fontsize=11.5, x=0.5, y=0.985)
    fig.text(0.5, 0.008, "\n".join(textwrap.wrap(T["note"], 125)), fontsize=8, color="#444444", ha="center", va="bottom")
    fig.tight_layout(rect=(0, 0.04, 1, 0.965))
    FIG.mkdir(exist_ok=True)
    fig.savefig(FIG / ("06_shap_contribution_es.png" if lang == "es" else "06_shap_contribution.png"), dpi=200)
    plt.close(fig)

draw("en"); draw("es")
print("top-25 share:", round(sum(r[1] for r in rows), 1), "| other 46:", other_share)
