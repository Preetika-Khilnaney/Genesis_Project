"""
Portfolio-level Analytics Module

Provides batch processing and aggregate metrics for cost/efficiency analysis.
"""

import pandas as pd


class PortfolioAnalytics:
    """
    Aggregates decision pipeline results for portfolio-level insights.
    """

    def __init__(self):
        self.decisions = []

    def add_decision(self, customer_id: str, decision: dict):
        """
        Add a customer decision result to the portfolio.

        Parameters
        ----------
        customer_id : str
            Unique customer identifier
        decision : dict
            Output from ArthaIQDecisionPipeline.run()
        """
        self.decisions.append({
            "customer_id": customer_id,
            **decision
        })

    def calculate_portfolio_metrics(self) -> dict:
        """
        Calculate comprehensive portfolio-level metrics.

        Returns
        -------
        dict with portfolio summary, cost analysis, efficiency metrics, and recovery projections
        """
        if not self.decisions:
            return {"error": "No decisions available"}

        df = pd.DataFrame(self.decisions)

        # -------------------------------------------------
        # 1. Portfolio Segmentation Summary
        # -------------------------------------------------
        segmentation = {
            "total_customers": len(df),
            "risk_band_distribution": df["final_risk_band"].value_counts().to_dict(),
            "behavioral_distribution": df.apply(
                lambda row: row["quantum_layer"]["dominant_state"], axis=1
            ).value_counts().to_dict(),
            "ai_risk_distribution": df.apply(
                lambda row: row["ai_layer"]["risk_category"], axis=1
            ).value_counts().to_dict()
        }

        # -------------------------------------------------
        # 2. Action Distribution
        # -------------------------------------------------
        action_dist = df["recommended_action"].value_counts().to_dict()
        total = len(df)

        action_summary = {
            "action_distribution": action_dist,
            "action_percentages": {k: v/total*100 for k, v in action_dist.items()}
        }

        # -------------------------------------------------
        # 3. Cost Analysis
        # -------------------------------------------------
        total_cost = df.apply(lambda row: row["cost_metrics"]["action_cost"], axis=1).sum()
        baseline_cost = df.apply(lambda row: row["optimization"]["baseline_cost"], axis=1).sum()
        total_savings = df.apply(lambda row: row["optimization"]["cost_savings"], axis=1).sum()

        cost_analysis = {
            "total_operational_cost": float(total_cost),
            "avg_cost_per_customer": float(total_cost / len(df)),
            "baseline_total_cost": float(baseline_cost),
            "total_cost_savings": float(total_savings),
            "cost_reduction_pct": float(total_savings / baseline_cost * 100) if baseline_cost > 0 else 0.0,
            "cost_by_action": df.groupby("recommended_action").apply(
                lambda x: x.apply(lambda row: row["cost_metrics"]["action_cost"], axis=1).sum()
            ).to_dict()
        }

        # -------------------------------------------------
        # 4. Efficiency Metrics
        # -------------------------------------------------
        digital_actions = ["NO_ACTION", "DIGITAL_REMINDER"]
        human_actions = ["SOFT_CALL", "AGENT_CALL", "FIELD_VISIT"]

        digital_count = df["recommended_action"].isin(digital_actions).sum()
        human_count = df["recommended_action"].isin(human_actions).sum()
        no_action_count = (df["recommended_action"] == "NO_ACTION").sum()

        efficiency = {
            "digital_vs_human_ratio": float(digital_count / total * 100),
            "no_action_pct": float(no_action_count / total * 100),
            "high_touch_pct": float(human_count / total * 100),
            "low_touch_pct": float(digital_count / total * 100),
            "avg_quantum_stress": float(df["quantum_stress"].mean()),
            "avg_roi": float(df.apply(lambda row: row["cost_metrics"]["roi"], axis=1).mean())
        }

        # -------------------------------------------------
        # 5. Recovery Projections
        # -------------------------------------------------
        total_expected_recovery = df.apply(
            lambda row: row["cost_metrics"]["expected_recovery"], axis=1
        ).sum()

        baseline_recovery = df.apply(
            lambda row: row["optimization"]["baseline_expected_recovery"], axis=1
        ).sum()

        recovery_improvement = total_expected_recovery - baseline_recovery

        recovery = {
            "total_expected_recovery": float(total_expected_recovery),
            "avg_recovery_per_customer": float(total_expected_recovery / len(df)),
            "baseline_total_recovery": float(baseline_recovery),
            "recovery_improvement": float(recovery_improvement),
            "recovery_improvement_pct": float(recovery_improvement / baseline_recovery * 100) if baseline_recovery > 0 else 0.0,
            "total_roi": float((total_expected_recovery - total_cost) / total_cost * 100) if total_cost > 0 else float('inf'),
            "net_portfolio_value": float(total_expected_recovery - total_cost)
        }

        # -------------------------------------------------
        # 6. Risk-Weighted Metrics
        # -------------------------------------------------
        risk_weighted = {}
        for risk_band in ["LOW", "MEDIUM", "HIGH"]:
            subset = df[df["final_risk_band"] == risk_band]
            if len(subset) > 0:
                risk_weighted[risk_band] = {
                    "count": len(subset),
                    "avg_cost": float(subset.apply(lambda row: row["cost_metrics"]["action_cost"], axis=1).mean()),
                    "avg_recovery": float(subset.apply(lambda row: row["cost_metrics"]["expected_recovery"], axis=1).mean()),
                    "avg_payment_prob": float(subset.apply(lambda row: row["ai_layer"]["payment_probability"], axis=1).mean())
                }

        # -------------------------------------------------
        # 7. Behavioral State Analytics
        # -------------------------------------------------
        behavioral_analytics = {}
        for state in ["WILLING", "CONSTRAINED", "AVOIDANT"]:
            subset = df[df.apply(lambda row: row["quantum_layer"]["dominant_state"] == state, axis=1)]
            if len(subset) > 0:
                behavioral_analytics[state] = {
                    "count": len(subset),
                    "avg_cost": float(subset.apply(lambda row: row["cost_metrics"]["action_cost"], axis=1).mean()),
                    "most_common_action": subset["recommended_action"].value_counts().index[0],
                    "avg_payment_prob": float(subset.apply(lambda row: row["ai_layer"]["payment_probability"], axis=1).mean())
                }

        # -------------------------------------------------
        # Final Output
        # -------------------------------------------------
        return {
            "portfolio_summary": segmentation,
            "action_summary": action_summary,
            "cost_analysis": cost_analysis,
            "efficiency_metrics": efficiency,
            "recovery_projections": recovery,
            "risk_weighted_metrics": risk_weighted,
            "behavioral_analytics": behavioral_analytics
        }

    def export_to_dataframe(self) -> pd.DataFrame:
        """
        Export all decisions to a flat DataFrame for further analysis.
        """
        if not self.decisions:
            return pd.DataFrame()

        records = []
        for decision in self.decisions:
            record = {
                "customer_id": decision["customer_id"],
                "risk_score": decision["ai_layer"]["risk_score"],
                "risk_category": decision["ai_layer"]["risk_category"],
                "payment_probability": decision["ai_layer"]["payment_probability"],
                "expected_delay_days": decision["ai_layer"]["expected_delay_days"],
                "dominant_state": decision["quantum_layer"]["dominant_state"],
                "psi_willing": decision["quantum_layer"]["psi"][0],
                "psi_constrained": decision["quantum_layer"]["psi"][1],
                "psi_avoidant": decision["quantum_layer"]["psi"][2],
                "quantum_stress": decision["quantum_stress"],
                "final_risk_band": decision["final_risk_band"],
                "recommended_action": decision["recommended_action"],
                "action_cost": decision["cost_metrics"]["action_cost"],
                "expected_recovery": decision["cost_metrics"]["expected_recovery"],
                "net_value": decision["cost_metrics"]["net_value"],
                "roi": decision["cost_metrics"]["roi"],
                "baseline_action": decision["optimization"]["baseline_action"],
                "cost_savings": decision["optimization"]["cost_savings"],
                "cost_reduction_pct": decision["optimization"]["cost_reduction_pct"]
            }
            records.append(record)

        return pd.DataFrame(records)

    def generate_summary_report(self) -> str:
        """
        Generate a human-readable summary report.
        """
        metrics = self.calculate_portfolio_metrics()

        if "error" in metrics:
            return "No data available for reporting."

        report = []
        report.append("=" * 80)
        report.append("ARTHAIQ PORTFOLIO ANALYTICS REPORT")
        report.append("=" * 80)
        report.append("")

        # Portfolio Summary
        report.append(" PORTFOLIO SUMMARY")
        report.append("-" * 80)
        report.append(f"Total Customers: {metrics['portfolio_summary']['total_customers']}")
        report.append(f"Risk Band Distribution: {metrics['portfolio_summary']['risk_band_distribution']}")
        report.append(f"Behavioral Distribution: {metrics['portfolio_summary']['behavioral_distribution']}")
        report.append("")

        # Cost Analysis
        report.append(" COST ANALYSIS")
        report.append("-" * 80)
        report.append(f"Total Operational Cost: ₹{metrics['cost_analysis']['total_operational_cost']:,.2f}")
        report.append(f"Baseline Cost (Traditional): ₹{metrics['cost_analysis']['baseline_total_cost']:,.2f}")
        report.append(f" Total Cost Savings: ₹{metrics['cost_analysis']['total_cost_savings']:,.2f}")
        report.append(f" Cost Reduction: {metrics['cost_analysis']['cost_reduction_pct']:.2f}%")
        report.append("")

        # Efficiency Metrics
        report.append("⚡ EFFICIENCY METRICS")
        report.append("-" * 80)
        report.append(f"Digital Actions: {metrics['efficiency_metrics']['digital_vs_human_ratio']:.2f}%")
        report.append(f"No Action Required: {metrics['efficiency_metrics']['no_action_pct']:.2f}%")
        report.append(f"High-Touch (Agent/Field): {metrics['efficiency_metrics']['high_touch_pct']:.2f}%")
        report.append(f"Average ROI: {metrics['efficiency_metrics']['avg_roi']:.2f}%")
        report.append("")

        # Recovery Projections
        report.append(" RECOVERY PROJECTIONS")
        report.append("-" * 80)
        report.append(f"Expected Recovery: ₹{metrics['recovery_projections']['total_expected_recovery']:,.2f}")
        report.append(f"Baseline Recovery: ₹{metrics['recovery_projections']['baseline_total_recovery']:,.2f}")
        report.append(f" Recovery Improvement: ₹{metrics['recovery_projections']['recovery_improvement']:,.2f}")
        report.append(f" Recovery Improvement %: {metrics['recovery_projections']['recovery_improvement_pct']:.2f}%")
        report.append(f"Net Portfolio Value: ₹{metrics['recovery_projections']['net_portfolio_value']:,.2f}")
        report.append("")

        report.append("=" * 80)

        return "\n".join(report)
