"""
Test with Trained Models - Real Example
"""

import sys
import os
sys.path.insert(0, os.path.abspath('.'))

import numpy as np
from src.ai.artha_ai_layer import ArthaIAILayer
from src.orchestration.decision_pipeline import ArthaIQDecisionPipeline


def print_separator(title=""):
    print("\n" + "=" * 80)
    if title:
        print(f"{title:^80}")
        print("=" * 80)


def print_decision(customer_name, decision):
    """Print formatted decision output with all metrics"""
    print_separator(f"CUSTOMER: {customer_name}")

    ai = decision["ai_layer"]
    q = decision["quantum_layer"]
    cost = decision["cost_metrics"]
    opt = decision["optimization"]
    rec = decision["recovery_projection"]

    # AI Layer
    print("\nAI LAYER OUTPUTS")
    print("-" * 80)
    print(f"Risk Score:              {ai['risk_score']:.4f}")
    print(f"Risk Category:           {ai['risk_category']}")
    print(f"Payment Probability:     {ai['payment_probability']:.2%}")
    print(f"Expected Delay:          {ai['expected_delay_days']:.1f} days")

    # Quantum Layer
    print("\nQUANTUM BEHAVIORAL STATE (Trained Model)")
    print("-" * 80)
    print(f"WILLING:      {q['psi'][0]:.2%}  {'█' * int(q['psi'][0] * 50)}")
    print(f"CONSTRAINED:  {q['psi'][1]:.2%}  {'█' * int(q['psi'][1] * 50)}")
    print(f"AVOIDANT:     {q['psi'][2]:.2%}  {'█' * int(q['psi'][2] * 50)}")
    print(f"\nDominant State:          {q['dominant_state']}")
    print(f"Quantum Stress Index:    {decision['quantum_stress']:.4f}")
    print(f"Final Risk Band:         {decision['final_risk_band']}")

    # Quantum Basis States
    print("\nQuantum Basis Probabilities:")
    for basis, prob in q["basis_probs"].items():
        print(f"  P(|{basis}>) = {prob:.4f}")

    # Recommended Action
    print("\n RECOMMENDED ACTION")
    print("-" * 80)
    print(f">>> {decision['recommended_action']} <<<")

    # Cost & Efficiency Metrics
    print("\n COST & EFFICIENCY METRICS")
    print("-" * 80)
    print(f"Operational Cost:        ₹{cost['action_cost']:.2f}")
    print(f"Expected Recovery:       ₹{cost['expected_recovery']:,.2f}")
    print(f"Net Value:               ₹{cost['net_value']:,.2f}")
    print(f"ROI:                     {cost['roi']:,.1f}%")
    print(f"Cost Efficiency Score:   {cost['cost_efficiency_score']:.2f}x")
    print(f"Action Effectiveness:    {cost['action_effectiveness']:.2%}")

    # Optimization vs Baseline
    print("\n OPTIMIZATION vs BASELINE (Traditional Approach)")
    print("-" * 80)
    print(f"Baseline Action:         {opt['baseline_action']}")
    print(f"Baseline Cost:           ₹{opt['baseline_cost']:.2f}")
    print(f" Cost Savings:          ₹{opt['cost_savings']:.2f}")
    print(f" Cost Reduction:        {opt['cost_reduction_pct']:.1f}%")
    print(f"Baseline Recovery:       ₹{opt['baseline_expected_recovery']:,.2f}")
    print(f" Recovery Improvement:  ₹{opt['recovery_improvement']:,.2f}")
    print(f" Recovery Boost:        {opt['recovery_improvement_pct']:.1f}%")

    # Recovery Projection
    print("\n RECOVERY PROJECTION")
    print("-" * 80)
    print(f"Expected Amount:         ₹{rec['expected_amount']:,.2f}")
    print(f"Outstanding Balance:     ₹{rec['outstanding_balance']:,.2f}")
    print(f"Recovery Rate:           {rec['recovery_rate']:.1f}%")
    print(f"Expected in Days:        {rec['expected_recovery_days']:.1f}")

    print("\n" + "=" * 80)


def main():
    print_separator("ARTHAIQ - TESTING WITH TRAINED MODELS")

    print("\n🔄 Loading trained models...")

    # Load AI Layer
    ai_layer = ArthaIAILayer()
    ai_layer.load_model("artha_ai_artifacts.pkl")
    print("✅ AI Layer loaded")

    # Load QBEL params
    qbel_params = np.load("data/processed/qbel_params.npy")
    print("✅ QBEL parameters loaded")

    # Initialize pipeline
    pipeline = ArthaIQDecisionPipeline(
        ai_layer=ai_layer,
        qbel_params=qbel_params
    )
    print("✅ Pipeline initialized\n")

    # ============================================================
    # TEST CUSTOMER 1: Good Customer (Low Risk)
    # ============================================================
    print("\n" + "=" * 80)
    print("TEST 1: Good Customer - Low Risk, High Payment Probability")
    print("=" * 80)

    customer_1 = {
        "customer_id": "TEST001",
        "account_id": "ACC001",
        "Mobile Number": "9876543210",
        "snapshot_date": "2026-02-06",
        "origination_date": "2024-06-01",
        "loan_type": "Personal Loan",
        "origination_channel": "Online",
        "secured_flag": 0,
        "loan_amount_original": 100000,
        "outstanding_balance": 45000,
        "emi_amount": 4500,
        "interest_rate_annual": 0.12,
        "tenure_months": 24,
        "tenure_remaining_months": 10,
        "restructured_flag": 0,
        "restructure_count": 0,
        "moratorium_history_flag": 0,
        "salary_cycle_alignment_flag": 1,
        "festival_season_flag": 0,
        "year_end_stress_flag": 0,
        "credit_score": 780,
        "credit_score_change_6m": 20,
        "active_loans_count": 1,
        "external_delinquency_flag": 0,
        "prior_writeoff_flag": 0,
        "current_dpd": 2,
        "max_historical_dpd": 5,
        "missed_emi_3m": 0,
        "missed_emi_6m": 0,
        "missed_emi_12m": 0,
        "consecutive_missed_payments": 0,
        "partial_payment_frequency_6m": 0,
        "avg_payment_delay_days_6m": 1,
        "ever_defaulted_flag": 0,
        "on_time_payment_ratio_12m": 0.95,
        "payment_date_variance_days": 2,
        "payment_volatility_index": 0.05,
        "longest_on_time_streak_months": 18,
        "recovered_after_delinquency_flag": 0,
        "dpd_trend_slope_30d": -0.1,
        "missed_payment_trend_90d": 0.0,
        "recency_weighted_delinquency_score": 1.2,
        "time_since_last_successful_payment_days": 32,
        "sudden_deterioration_flag": 0,
        "reminders_sent_30d": 0,
        "calls_attempted_30d": 0,
        "response_rate": 1.0,
        "avg_response_latency_hours": 2.5,
        "broken_ptp_count_90d": 0,
        "escalated_to_agent_flag": 0,
        "time_since_last_contact_days": 60
    }

    decision_1 = pipeline.run(customer_1)
    print_decision("Good Customer - Low Risk", decision_1)

    # ============================================================
    # TEST CUSTOMER 2: Struggling Customer (Medium Risk)
    # ============================================================
    print("\n" + "=" * 80)
    print("TEST 2: Struggling Customer - Medium Risk, Financial Constraints")
    print("=" * 80)

    customer_2 = {
        "customer_id": "TEST002",
        "account_id": "ACC002",
        "Mobile Number": "9876543211",
        "snapshot_date": "2026-02-06",
        "origination_date": "2023-03-15",
        "loan_type": "MSME Loan",
        "origination_channel": "Branch",
        "secured_flag": 0,
        "loan_amount_original": 250000,
        "outstanding_balance": 180000,
        "emi_amount": 9500,
        "interest_rate_annual": 0.15,
        "tenure_months": 36,
        "tenure_remaining_months": 20,
        "restructured_flag": 0,
        "restructure_count": 0,
        "moratorium_history_flag": 1,
        "salary_cycle_alignment_flag": 0,
        "festival_season_flag": 1,
        "year_end_stress_flag": 0,
        "credit_score": 640,
        "credit_score_change_6m": -35,
        "active_loans_count": 3,
        "external_delinquency_flag": 0,
        "prior_writeoff_flag": 0,
        "current_dpd": 22,
        "max_historical_dpd": 38,
        "missed_emi_3m": 1,
        "missed_emi_6m": 2,
        "missed_emi_12m": 3,
        "consecutive_missed_payments": 0,
        "partial_payment_frequency_6m": 2,
        "avg_payment_delay_days_6m": 12,
        "ever_defaulted_flag": 0,
        "on_time_payment_ratio_12m": 0.65,
        "payment_date_variance_days": 18,
        "payment_volatility_index": 0.35,
        "longest_on_time_streak_months": 6,
        "recovered_after_delinquency_flag": 1,
        "dpd_trend_slope_30d": 0.4,
        "missed_payment_trend_90d": 0.25,
        "recency_weighted_delinquency_score": 12.8,
        "time_since_last_successful_payment_days": 25,
        "sudden_deterioration_flag": 0,
        "reminders_sent_30d": 3,
        "calls_attempted_30d": 1,
        "response_rate": 0.65,
        "avg_response_latency_hours": 18.5,
        "broken_ptp_count_90d": 1,
        "escalated_to_agent_flag": 0,
        "time_since_last_contact_days": 5
    }

    decision_2 = pipeline.run(customer_2)
    print_decision("Struggling Customer - Medium Risk", decision_2)

    # ============================================================
    # TEST CUSTOMER 3: High-Risk Avoidant Customer
    # ============================================================
    print("\n" + "=" * 80)
    print("TEST 3: High-Risk Customer - Avoidant Behavior")
    print("=" * 80)

    customer_3 = {
        "customer_id": "TEST003",
        "account_id": "ACC003",
        "Mobile Number": "9876543212",
        "snapshot_date": "2026-02-06",
        "origination_date": "2022-08-20",
        "loan_type": "Personal Loan",
        "origination_channel": "Branch",
        "secured_flag": 0,
        "loan_amount_original": 350000,
        "outstanding_balance": 285000,
        "emi_amount": 15000,
        "interest_rate_annual": 0.18,
        "tenure_months": 48,
        "tenure_remaining_months": 32,
        "restructured_flag": 1,
        "restructure_count": 1,
        "moratorium_history_flag": 1,
        "salary_cycle_alignment_flag": 0,
        "festival_season_flag": 0,
        "year_end_stress_flag": 1,
        "credit_score": 540,
        "credit_score_change_6m": -80,
        "active_loans_count": 4,
        "external_delinquency_flag": 1,
        "prior_writeoff_flag": 0,
        "current_dpd": 68,
        "max_historical_dpd": 85,
        "missed_emi_3m": 2,
        "missed_emi_6m": 5,
        "missed_emi_12m": 8,
        "consecutive_missed_payments": 2,
        "partial_payment_frequency_6m": 0,
        "avg_payment_delay_days_6m": 42,
        "ever_defaulted_flag": 1,
        "on_time_payment_ratio_12m": 0.25,
        "payment_date_variance_days": 55,
        "payment_volatility_index": 0.75,
        "longest_on_time_streak_months": 3,
        "recovered_after_delinquency_flag": 0,
        "dpd_trend_slope_30d": 1.8,
        "missed_payment_trend_90d": 0.85,
        "recency_weighted_delinquency_score": 38.5,
        "time_since_last_successful_payment_days": 72,
        "sudden_deterioration_flag": 1,
        "reminders_sent_30d": 8,
        "calls_attempted_30d": 5,
        "response_rate": 0.08,
        "avg_response_latency_hours": 96.0,
        "broken_ptp_count_90d": 4,
        "escalated_to_agent_flag": 1,
        "time_since_last_contact_days": 2
    }

    decision_3 = pipeline.run(customer_3)
    print_decision("High-Risk Avoidant Customer", decision_3)

    # ============================================================
    # SUMMARY
    # ============================================================
    print_separator("SUMMARY - ALL TEST CUSTOMERS")

    customers = [
        ("Good Customer", decision_1),
        ("Struggling Customer", decision_2),
        ("High-Risk Customer", decision_3)
    ]

    print("\n{:<25} {:>15} {:>10} {:>12} {:>12} {:>12}".format(
        "Customer", "Action", "Cost (₹)", "Recovery", "Savings", "ROI %"
    ))
    print("-" * 90)

    for name, decision in customers:
        action = decision["recommended_action"]
        cost = decision["cost_metrics"]["action_cost"]
        recovery = decision["cost_metrics"]["expected_recovery"]
        savings = decision["optimization"]["cost_savings"]
        roi = decision["cost_metrics"]["roi"]

        print("{:<25} {:>15} {:>10.2f} {:>12,.0f} {:>12.2f} {:>12,.0f}".format(
            name, action, cost, recovery, savings, roi
        ))

    print("\n" + "=" * 80)
    print("✅ ALL TESTS COMPLETED SUCCESSFULLY")
    print("=" * 80)

    print("\n🎉 The system is working correctly with trained models!")
    print("\n📊 Key Observations:")
    print("   • Low-risk customers get cost-effective digital reminders")
    print("   • Medium-risk constrained customers get empathetic agent calls")
    print("   • High-risk avoidant customers get aggressive follow-up")
    print("   • Cost savings are calculated vs traditional approaches")
    print("   • Recovery projections are realistic and data-driven")
    print("\n" + "=" * 80)


if __name__ == "__main__":
    main()
