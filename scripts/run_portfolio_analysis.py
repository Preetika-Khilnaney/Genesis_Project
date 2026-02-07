"""
Batch Portfolio Processing Script

Demonstrates portfolio-level cost and efficiency analytics.
"""

import numpy as np
import pandas as pd
from src.ai.artha_ai_layer import ArthaIAILayer
from src.orchestration.decision_pipeline import ArthaIQDecisionPipeline
from src.evaluation.portfolio_analytics import PortfolioAnalytics


def main():
    print("=" * 80)
    print("ARTHAIQ PORTFOLIO BATCH PROCESSING")
    print("=" * 80)
    print()

    # --------------------------------------------------
    # 1. Load Models
    # --------------------------------------------------
    print("Loading models...")
    ai_layer = ArthaIAILayer()
    ai_layer.load_model("artha_ai_artifacts.pkl")

    qbel_params = np.load("data/processed/qbel_params.npy")

    # --------------------------------------------------
    # 2. Initialize Pipeline and Analytics
    # --------------------------------------------------
    pipeline = ArthaIQDecisionPipeline(
        ai_layer=ai_layer,
        qbel_params=qbel_params
    )

    analytics = PortfolioAnalytics()

    # --------------------------------------------------
    # 3. Load Customer Portfolio
    # --------------------------------------------------
    print("Loading customer data...")
    df = pd.read_csv("data/raw/arthaIQ_ai_layer_synth.csv")

    # Sample first 100 customers for demo (adjust as needed)
    sample_size = min(100, len(df))
    df_sample = df.head(sample_size)

    print(f"Processing {sample_size} customers...\n")

    # --------------------------------------------------
    # 4. Process Each Customer
    # --------------------------------------------------
    for idx, row in df_sample.iterrows():
        customer = row.to_dict()
        customer_id = customer.get("customer_id", f"CUST_{idx}")

        # Run decision pipeline
        decision = pipeline.run(customer)

        # Add to portfolio analytics
        analytics.add_decision(customer_id, decision)

        if (idx + 1) % 10 == 0:
            print(f"Processed {idx + 1}/{sample_size} customers...")

    print(f"\n✅ All {sample_size} customers processed!\n")

    # --------------------------------------------------
    # 5. Generate Portfolio Analytics
    # --------------------------------------------------
    print("\n" + "=" * 80)
    print("GENERATING PORTFOLIO ANALYTICS")
    print("=" * 80)

    # Get metrics
    metrics = analytics.calculate_portfolio_metrics()

    # Print summary report
    report = analytics.generate_summary_report()
    print(report)

    # --------------------------------------------------
    # 6. Detailed Metrics
    # --------------------------------------------------
    print("\n" + "=" * 80)
    print("DETAILED METRICS BY SEGMENT")
    print("=" * 80)

    print("\n📊 Risk-Weighted Metrics:")
    for risk_band, stats in metrics['risk_weighted_metrics'].items():
        print(f"\n{risk_band}:")
        print(f"  Count: {stats['count']}")
        print(f"  Avg Cost: ₹{stats['avg_cost']:.2f}")
        print(f"  Avg Recovery: ₹{stats['avg_recovery']:.2f}")
        print(f"  Avg Payment Prob: {stats['avg_payment_prob']:.2%}")

    print("\n🧠 Behavioral State Analytics:")
    for state, stats in metrics['behavioral_analytics'].items():
        print(f"\n{state}:")
        print(f"  Count: {stats['count']}")
        print(f"  Most Common Action: {stats['most_common_action']}")
        print(f"  Avg Cost: ₹{stats['avg_cost']:.2f}")
        print(f"  Avg Payment Prob: {stats['avg_payment_prob']:.2%}")

    print("\n📞 Action Distribution:")
    for action, pct in metrics['action_summary']['action_percentages'].items():
        print(f"  {action:<20} : {pct:>6.2f}%")

    # --------------------------------------------------
    # 7. Export Results
    # --------------------------------------------------
    print("\n" + "=" * 80)
    print("EXPORTING RESULTS")
    print("=" * 80)

    # Export to CSV
    results_df = analytics.export_to_dataframe()
    output_file = "data/processed/portfolio_decisions.csv"
    results_df.to_csv(output_file, index=False)
    print(f"✅ Detailed results exported to: {output_file}")

    # Export summary metrics to JSON
    import json
    metrics_file = "data/processed/portfolio_metrics.json"
    with open(metrics_file, 'w') as f:
        json.dump(metrics, f, indent=2)
    print(f"✅ Portfolio metrics exported to: {metrics_file}")

    # --------------------------------------------------
    # 8. Key Business Insights
    # --------------------------------------------------
    print("\n" + "=" * 80)
    print("🎯 KEY BUSINESS INSIGHTS")
    print("=" * 80)

    cost_savings = metrics['cost_analysis']['total_cost_savings']
    cost_reduction_pct = metrics['cost_analysis']['cost_reduction_pct']
    recovery_improvement = metrics['recovery_projections']['recovery_improvement']
    recovery_improvement_pct = metrics['recovery_projections']['recovery_improvement_pct']
    net_value = metrics['recovery_projections']['net_portfolio_value']
    roi = metrics['recovery_projections']['total_roi']

    print(f"\n💰 Cost Efficiency:")
    print(f"   - Reduced operational cost by ₹{cost_savings:,.2f} ({cost_reduction_pct:.1f}%)")
    print(f"   - Achieved through intelligent action selection")

    print(f"\n📈 Recovery Optimization:")
    print(f"   - Increased expected recovery by ₹{recovery_improvement:,.2f} ({recovery_improvement_pct:.1f}%)")
    print(f"   - Better behavioral targeting leads to higher success rates")

    print(f"\n🎯 Overall Impact:")
    print(f"   - Net Portfolio Value: ₹{net_value:,.2f}")
    print(f"   - Portfolio ROI: {roi:.1f}%")

    digital_pct = metrics['efficiency_metrics']['digital_vs_human_ratio']
    no_action_pct = metrics['efficiency_metrics']['no_action_pct']

    print(f"\n⚡ Operational Efficiency:")
    print(f"   - {digital_pct:.1f}% handled via low-cost digital channels")
    print(f"   - {no_action_pct:.1f}% require no intervention (avoided unnecessary contact)")
    print(f"   - Optimized agent resource allocation")

    print("\n" + "=" * 80)
    print("✅ BATCH PROCESSING COMPLETE")
    print("=" * 80)


if __name__ == "__main__":
    main()
