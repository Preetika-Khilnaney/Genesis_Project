import argparse
import os
import sys
from datetime import datetime

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Add project root to path (same pattern as other scripts)
sys.path.insert(0, os.path.abspath("."))

from src.ai.artha_ai_layer import ArthaIAILayer
from src.orchestration.decision_pipeline import ArthaIQDecisionPipeline
from src.quantum.qbel_model import create_behavioral_labels


def _ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)


def _save_fig(path: str, title: str = None) -> None:
    if title:
        plt.title(title)
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate analytics reports and plots.")
    parser.add_argument("--csv", default="data/raw/arthaIQ_ai_layer_synth.csv")
    parser.add_argument("--ai-model", default="artha_ai_artifacts.pkl")
    parser.add_argument("--qbel-params", default="data/processed/qbel_params.npy")
    parser.add_argument("--qbel-meta", default="data/processed/qbel_meta.json")
    parser.add_argument("--out-dir", default=None)
    parser.add_argument("--sample-size", type=int, default=int(os.getenv("REPORT_SAMPLE_SIZE", "1000")))
    return parser.parse_args()


def _load_data(csv_path: str) -> pd.DataFrame:
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"CSV not found: {csv_path}")
    return pd.read_csv(csv_path)


def _sample_df(df: pd.DataFrame, sample_size: int) -> pd.DataFrame:
    if sample_size <= 0 or len(df) <= sample_size:
        return df.copy()
    return df.sample(n=sample_size, random_state=42).reset_index(drop=True)


def _load_models(ai_model_path: str, qbel_params_path: str, qbel_meta_path: str):
    if not os.path.exists(ai_model_path):
        raise FileNotFoundError(f"AI model not found: {ai_model_path}")
    if not os.path.exists(qbel_params_path):
        raise FileNotFoundError(f"QBEL params not found: {qbel_params_path}")

    ai_layer = ArthaIAILayer()
    ai_layer.load_model(ai_model_path)

    qbel_params = np.load(qbel_params_path)
    qbel_meta = qbel_meta_path if os.path.exists(qbel_meta_path) else None

    pipeline = ArthaIQDecisionPipeline(
        ai_layer=ai_layer,
        qbel_params=qbel_params,
        qbel_meta_path=qbel_meta,
    )
    return pipeline


def _run_pipeline(df: pd.DataFrame, pipeline: ArthaIQDecisionPipeline) -> pd.DataFrame:
    records = []
    for row in df.to_dict(orient="records"):
        result = pipeline.run(row)
        record = {
            **row,
            "pred_risk_score": result["ai_layer"]["risk_score"],
            "pred_risk_category": result["ai_layer"]["risk_category"],
            "pred_payment_probability": result["ai_layer"]["payment_probability"],
            "pred_expected_delay_days": result["ai_layer"]["expected_delay_days"],
            "qbel_dominant_state": result["quantum_layer"]["dominant_state"],
            "qbel_willing": result["quantum_layer"]["psi"][0],
            "qbel_constrained": result["quantum_layer"]["psi"][1],
            "qbel_avoidant": result["quantum_layer"]["psi"][2],
            "quantum_stress": result["quantum_stress"],
            "final_risk_band": result["final_risk_band"],
            "recommended_action": result["recommended_action"],
            "roi": result["cost_metrics"]["roi"],
            "expected_recovery": result["cost_metrics"]["expected_recovery"],
            "net_value": result["cost_metrics"]["net_value"],
        }
        records.append(record)
    return pd.DataFrame(records)


def _plot_counts(series: pd.Series, path: str, title: str) -> None:
    counts = series.value_counts(dropna=False)
    plt.figure(figsize=(8, 4))
    counts.plot(kind="bar")
    _save_fig(path, title=title)


def _plot_hist(series: pd.Series, path: str, title: str, bins: int = 30) -> None:
    plt.figure(figsize=(8, 4))
    plt.hist(series.dropna(), bins=bins, color="#1f77b4", alpha=0.85)
    _save_fig(path, title=title)


def _plot_scatter(x: pd.Series, y: pd.Series, path: str, title: str, xlabel: str, ylabel: str) -> None:
    plt.figure(figsize=(6, 6))
    plt.scatter(x, y, s=10, alpha=0.6)
    min_val = min(x.min(), y.min())
    max_val = max(x.max(), y.max())
    plt.plot([min_val, max_val], [min_val, max_val], linestyle="--", color="#444444")
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    _save_fig(path, title=title)


def _plot_box(df: pd.DataFrame, x_col: str, y_col: str, path: str, title: str) -> None:
    plt.figure(figsize=(8, 4))
    df.boxplot(column=y_col, by=x_col)
    plt.suptitle("")
    _save_fig(path, title=title)


def _plot_confusion(matrix: pd.DataFrame, path: str, title: str) -> None:
    plt.figure(figsize=(6, 5))
    plt.imshow(matrix.values, cmap="Blues")
    plt.xticks(range(len(matrix.columns)), matrix.columns)
    plt.yticks(range(len(matrix.index)), matrix.index)
    for i in range(matrix.shape[0]):
        for j in range(matrix.shape[1]):
            plt.text(j, i, str(matrix.iloc[i, j]), ha="center", va="center", color="#111111")
    plt.xlabel("Predicted")
    plt.ylabel("Actual")
    _save_fig(path, title=title)


def _metrics_summary(df: pd.DataFrame) -> dict:
    summary = {}
    if "risk_score" in df.columns and "pred_risk_score" in df.columns:
        diff = df["pred_risk_score"] - df["risk_score"]
        summary["risk_score_mae"] = float(np.mean(np.abs(diff)))
        summary["risk_score_rmse"] = float(np.sqrt(np.mean(diff ** 2)))

    if "prob_payment_30d_proxy" in df.columns and "pred_payment_probability" in df.columns:
        diff = df["pred_payment_probability"] - df["prob_payment_30d_proxy"]
        summary["payment_prob_mae"] = float(np.mean(np.abs(diff)))
        summary["payment_prob_rmse"] = float(np.sqrt(np.mean(diff ** 2)))

    if "avg_payment_delay_days_6m" in df.columns and "pred_expected_delay_days" in df.columns:
        diff = df["pred_expected_delay_days"] - df["avg_payment_delay_days_6m"]
        summary["delay_days_mae"] = float(np.mean(np.abs(diff)))
        summary["delay_days_rmse"] = float(np.sqrt(np.mean(diff ** 2)))

    if "qbel_dominant_state" in df.columns and "qbel_actual_state" in df.columns:
        summary["qbel_accuracy"] = float(np.mean(df["qbel_dominant_state"] == df["qbel_actual_state"]))

    return summary


def main() -> None:
    args = _parse_args()

    run_stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_dir = args.out_dir or os.path.join("reports", f"report_{run_stamp}")
    _ensure_dir(out_dir)

    df_raw = _load_data(args.csv)
    df_sample = _sample_df(df_raw, args.sample_size)

    pipeline = _load_models(args.ai_model, args.qbel_params, args.qbel_meta)
    df_pred = _run_pipeline(df_sample, pipeline)

    # Customer insights
    if "risk_bucket" in df_pred.columns:
        _plot_counts(df_pred["risk_bucket"], os.path.join(out_dir, "risk_bucket_counts.png"), "Risk Bucket Distribution")

    if "loan_type" in df_pred.columns:
        _plot_counts(df_pred["loan_type"], os.path.join(out_dir, "loan_type_counts.png"), "Loan Type Distribution")

    if "snapshot_date" in df_pred.columns:
        snapshot_dt = pd.to_datetime(df_pred["snapshot_date"], errors="coerce", dayfirst=True)
        monthly = snapshot_dt.dt.to_period("M").value_counts().sort_index()
        plt.figure(figsize=(8, 4))
        monthly.plot(kind="line", marker="o")
        _save_fig(os.path.join(out_dir, "snapshot_monthly_count.png"), "Snapshot Volume by Month")

    if "response_rate" in df_pred.columns and "risk_bucket" in df_pred.columns:
        _plot_box(df_pred, "risk_bucket", "response_rate", os.path.join(out_dir, "response_rate_by_risk.png"), "Response Rate by Risk Bucket")

    if "current_dpd" in df_pred.columns:
        _plot_hist(df_pred["current_dpd"], os.path.join(out_dir, "current_dpd_hist.png"), "Current DPD Distribution")

    # Model evaluation plots (AI)
    if "risk_score" in df_pred.columns:
        _plot_scatter(
            df_pred["risk_score"],
            df_pred["pred_risk_score"],
            os.path.join(out_dir, "risk_score_actual_vs_pred.png"),
            "Risk Score: Actual vs Predicted",
            "Actual Risk Score",
            "Predicted Risk Score",
        )

    if "prob_payment_30d_proxy" in df_pred.columns:
        _plot_scatter(
            df_pred["prob_payment_30d_proxy"],
            df_pred["pred_payment_probability"],
            os.path.join(out_dir, "payment_prob_actual_vs_pred.png"),
            "Payment Probability: Actual vs Predicted",
            "Actual Payment Probability",
            "Predicted Payment Probability",
        )

    if "avg_payment_delay_days_6m" in df_pred.columns:
        _plot_scatter(
            df_pred["avg_payment_delay_days_6m"],
            df_pred["pred_expected_delay_days"],
            os.path.join(out_dir, "delay_days_actual_vs_pred.png"),
            "Expected Delay: Actual vs Predicted",
            "Actual Avg Delay (Days)",
            "Predicted Expected Delay (Days)",
        )

    # Model evaluation plots (QBEL)
    qbel_labels = create_behavioral_labels(df_pred)
    qbel_states = np.array(["WILLING", "CONSTRAINED", "AVOIDANT"])
    df_pred["qbel_actual_state"] = qbel_states[np.argmax(qbel_labels, axis=1)]
    conf = pd.crosstab(df_pred["qbel_actual_state"], df_pred["qbel_dominant_state"])
    _plot_confusion(conf, os.path.join(out_dir, "qbel_confusion_matrix.png"), "QBEL Confusion Matrix")

    # Portfolio outputs
    _plot_counts(df_pred["final_risk_band"], os.path.join(out_dir, "final_risk_band_counts.png"), "Final Risk Band Distribution")
    _plot_counts(df_pred["recommended_action"], os.path.join(out_dir, "recommended_action_counts.png"), "Recommended Action Distribution")
    _plot_hist(df_pred["roi"].replace([np.inf, -np.inf], np.nan).dropna(), os.path.join(out_dir, "roi_distribution.png"), "ROI Distribution")

    # Summary
    summary = _metrics_summary(df_pred)
    summary_path = os.path.join(out_dir, "summary.md")
    with open(summary_path, "w", encoding="utf-8") as f:
        f.write("# Report Summary\n\n")
        f.write(f"Rows analyzed: {len(df_pred)}\n\n")
        if summary:
            for key, value in summary.items():
                f.write(f"- {key}: {value:.4f}\n")
        else:
            f.write("No evaluation metrics available.\n")

    print(f"Report written to: {out_dir}")


if __name__ == "__main__":
    main()
