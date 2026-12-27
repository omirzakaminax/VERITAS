import numpy as np
from scipy.optimize import minimize
from scipy.special import expit


def metric(truth, scores):
    y = np.array(truth, int)
    s = np.array(scores, float)
    pred = s >= 0.5
    tp, fp, fn, tn = [
        int(np.sum((y == a) & (pred == b))) for a, b in [(1, 1), (0, 1), (1, 0), (0, 0)]
    ]
    n = len(y)

    def div(a, b):
        return a / b if b else None

    roc = [[0, 0]]
    pr = [[0, 1]]
    calibration = []
    risk = []
    ece = 0.0
    for t in sorted(set(s), reverse=True):
        pos = s >= t
        hit = y[pos].sum()
        recall = hit / y.sum()
        roc.append([float((pos.sum() - hit) / (n - y.sum())), float(recall)])
        pr.append([float(recall), float(hit / pos.sum())])
    for idx in range(5):
        select = np.minimum((s * 5).astype(int), 4) == idx
        if select.any():
            x = float(s[select].mean())
            z = float(y[select].mean())
            ece += abs(x - z) * float(select.mean())
            calibration.append([x, z, int(select.sum())])
    for t in sorted(set(abs(s - 0.5)), reverse=True):
        sel = abs(s - 0.5) >= t
        risk.append([float(sel.mean()), float((pred[sel] != y[sel]).mean())])
    p = (tp + tn) / n
    k = 1.96
    center = (p + k * k / (2 * n)) / (1 + k * k / n)
    radius = k * np.sqrt(p * (1 - p) / n + k * k / (4 * n * n)) / (1 + k * k / n)

    def area(points):
        x, z = np.array(points).T
        return float(np.trapezoid(z, x))

    return dict(
        n=n,
        accuracy=p,
        interval=[center - radius, center + radius],
        confusion=[[tn, fp], [fn, tp]],
        precision=div(tp, tp + fp),
        recall=div(tp, tp + fn),
        f1=div(2 * tp, 2 * tp + fn + fp),
        fpr=div(fp, fp + tn),
        fnr=div(fn, fn + tp),
        balanced=(tp / (tp + fn) + tn / (tn + fp)) / 2,
        roc=roc,
        pr=pr,
        calibration=calibration,
        risk=risk,
        auc=area(roc),
        prAuc=area(pr),
        brier=float(np.mean((s - y) ** 2)),
        ece=ece,
    )


def grouped(rows, keys):
    """Out-of-fold predictions for a fixed L2 logistic baseline, no tuning."""
    x = np.array([[r["features"][k] for k in keys] for r in rows], float)
    y = np.array([r["truth"] == "AI" for r in rows], float)
    folds = np.array([r["fold"] for r in rows])
    scores = np.zeros(len(y))
    for fold in np.unique(folds):
        train = folds != fold
        scale = x[train].std(0)
        z = (x - x[train].mean(0)) / np.where(scale < 1e-8, 1, scale)

        def loss(w):
            v = z[train] @ w[:-1] + w[-1]
            return np.logaddexp(0, v).sum() - v @ y[train] + 0.5 * np.sum(w[:-1] ** 2)

        result = minimize(loss, np.zeros(len(keys) + 1), method="L-BFGS-B")
        if not result.success:
            raise ValueError(result.message)
        scores[~train] = expit(z[~train] @ result.x[:-1] + result.x[-1])
    return scores.tolist()
