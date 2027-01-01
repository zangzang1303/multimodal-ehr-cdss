"""Tổng hợp thí nghiệm che giờ khám (phân tích bổ sung, hậu kiểm).

Chỉ đọc file dự đoán: kết quả gốc ở data/predictions, kết quả che giờ ở extra/.
Không ghi vào results/ hay generated/. Cách tính giống scripts/build_results_registry.py.
Chạy từ thư mục gốc: python extra/tong_hop_che_gio.py
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.evaluation.stats import bootstrap_indices, holm  # noqa: E402

GOC = ROOT / "data" / "predictions"
RQ1_MOI = ROOT / "extra" / "rq1_che_gio" / "rq1"
B2_MOI = ROOT / "extra" / "buoc2_che_gio"
SEEDS = (7, 13, 42, 101, 2024)
MOT_LAN = ("lr_tabular", "tfidf_lr")
RQ1 = ("lr_tabular", "catboost", "ft_transformer", "tfidf_lr", "bert_frozen", "bert_ft",
       "concat_frozen", "xattn_frozen", "xattn_ft", "ensemble")


def softmax(z):
    e = np.exp(z - z.max(1, keepdims=True))
    return e / e.sum(1, keepdims=True)


def auroc(y, p):
    out = []
    for c in range(4):
        r, m = rankdata(p[:, c]), y == c
        n = m.sum()
        out.append((r[m].sum() - n * (n + 1) / 2) / (n * (len(y) - n)))
    return float(np.mean(out))


def doc(folder, model, seed, scen=None):
    """Trả về y_test, xác suất test, NLL validation."""
    if model == "ensemble":
        a, b = doc(folder, "catboost", seed, scen), doc(folder, "bert_ft", seed, scen)
        pv = (a[3] + b[3]) / 2
        return a[0], (a[1] + b[1]) / 2, float(-np.log(pv[np.arange(len(pv)), a[4]]).mean()), pv, a[4]
    # FT-Transformer không đọc ghi chú nên dùng lại kết quả gốc
    base = GOC / "rq1" if model == "ft_transformer" else folder
    z = np.load(base / f"{model}_seed{0 if model in MOT_LAN else seed}.npz")
    t = float(z["temperature"])
    key = f"test_logits__{scen}" if scen and f"test_logits__{scen}" in z.files else "test_logits"
    return (z["y_test"], softmax(z[key].astype(float) / t), float(z["val_nll"]),
            softmax(z["val_logits"].astype(float) / t), z["y_val"])


def tb(v):
    return {"mean": round(float(np.mean(v)), 4),
            "sd": round(float(np.std(v, ddof=1)), 4) if len(v) > 1 else 0.0,
            "values": [round(float(x), 4) for x in v]}


def rq1(folder):
    out, rep = {}, {}
    for m in RQ1:
        runs = {s: doc(folder, m, s) for s in ((0,) if m in MOT_LAN else SEEDS)}
        s = min(runs, key=lambda k: runs[k][2])
        y, rep[m] = runs[s][0], runs[s][1]
        out[m] = {"auroc": tb([auroc(r[0], r[1]) for r in runs.values()]), "rep_seed": s,
                  "copd_recall": round(float(np.mean([(r[1].argmax(1)[r[0] == 1] == 1).mean()
                                                      for r in runs.values()])), 4),
                  "no_text": tb([auroc(r[0], doc(folder, m, k, "no_text")[1]) for k, r in runs.items()]),
                  "no_tabular": tb([auroc(r[0], doc(folder, m, k, "no_tabular")[1]) for k, r in runs.items()])}
    idx = bootstrap_indices(len(y), 2000, 2026, y)
    boot = {m: np.array([auroc(y[i], rep[m][i]) for i in idx]) for m in RQ1}
    others = [m for m in RQ1 if m != "xattn_frozen"]
    ps = []
    for m in others:
        d = boot["xattn_frozen"] - boot[m]
        p = min(1.0, 2 * min((np.sum(d <= 0) + 1), (np.sum(d >= 0) + 1)) / (len(d) + 1))
        ps.append(p)
        out[m]["xattn_minus"] = {"delta": round(auroc(y, rep["xattn_frozen"]) - auroc(y, rep[m]), 4),
                                 "ci95": np.quantile(d, [.025, .975]).round(4).tolist(), "p": round(p, 4)}
    for m, p in zip(others, holm(ps)):
        out[m]["xattn_minus"]["p_holm"] = round(p, 4)
    return out


def buoc2(goc):
    root = GOC if goc else B2_MOI
    get = lambda f, m, s: auroc(*doc(root / f, m, s)[:2])  # noqa: E731
    res = {"cv": {m: tb([get(f"cv/fold{k}", m, 42) for k in range(5)]) for m in
                  ("lr_tabular", "catboost", "tfidf_lr", "bert_frozen", "bert_ft", "xattn_frozen", "ensemble")},
           "temporal": {m: tb([get("temporal", m, 42)]) for m in
                        ("catboost", "tfidf_lr", "bert_frozen", "xattn_frozen")}}
    for v in ("full", "no_vitals"):
        res[f"rq2_{v}"] = {m: tb([get(f"rq2/{v}", m, s) for s in ((0,) if m == "tfidf_lr" else (13, 42, 101))])
                           for m in ("tfidf_lr", "bert_frozen", "bert_ft", "xattn_frozen")}
    return res


if __name__ == "__main__":
    kq = {"goc": {"rq1": rq1(GOC / "rq1"), **buoc2(True)}, "che_gio": {"rq1": rq1(RQ1_MOI), **buoc2(False)}}
    (ROOT / "extra" / "ket_qua_che_gio.json").write_text(json.dumps(kq, indent=1, ensure_ascii=False), "utf-8")
    ten = {"lr_tabular": "Logistic Regression", "catboost": "CatBoost", "ft_transformer": "FT-Transformer",
           "tfidf_lr": "TF-IDF + LR", "bert_frozen": r"Bio\_ClinicalBERT (đóng băng)",
           "bert_ft": r"Bio\_ClinicalBERT (fine-tune)", "concat_frozen": "Concat fusion",
           "xattn_frozen": r"\textbf{Cross-attention (đóng băng)}", "xattn_ft": "Cross-attention (fine-tune)",
           "ensemble": "Ensemble CatBoost + BERT-FT"}
    f = lambda a: f"{a['mean']:.3f}" + (f" $\\pm$ {a['sd']:.3f}" if a["sd"] else "")  # noqa: E731
    dong = []
    for m in RQ1:
        o = [ten[m]]
        for part in ("rq1", "cv"):
            for k in ("goc", "che_gio"):
                x = kq[k][part].get(m)
                o.append("-" if x is None else f(x["auroc"] if part == "rq1" else x))
        dong.append(" & ".join(o) + r" \\")
    (ROOT / "extra" / "bang_che_gio.tex").write_text("\n".join(dong) + "\n", "utf-8")
