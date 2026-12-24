from eval_sql import C, F, M, S, main

CASES = [
    ("What was the average review score in November 2017?", f"SELECT avg_review {M} = '2017-11-01'"),
    ("Which state has the highest average review score?",
     f"SELECT customer_state {S} ORDER BY avg_review DESC NULLS LAST LIMIT 1"),
    ("Which state has the lowest late rate?", f"SELECT customer_state {S} ORDER BY late_rate LIMIT 1"),
    ("Which month in 2017 had the most orders?",
     f"SELECT month {M} >= '2017-01-01' AND month < '2018-01-01' ORDER BY orders DESC LIMIT 1"),
    ("What is the late rate in BA?", f"SELECT late_rate {S} WHERE customer_state = 'BA'"),
    ("How many delivered orders were on time?", f"SELECT COUNT(*) {F} WHERE is_late = 0"),
    ("How many late orders were there in SP?",
     f"SELECT COUNT(*) {F} WHERE is_late = 1 AND customer_state = 'SP'"),
    ("How many orders were delivered to customers in MG?",
     f"SELECT delivered_orders {S} WHERE customer_state = 'MG'"),
    ("How many sellers have a late rate of zero?", f"SELECT COUNT(*) {C} WHERE late_rate = 0"),
    ("What was delivered revenue in January 2018?", f"SELECT delivered_revenue {M} = '2018-01-01'"),
]

if __name__ == "__main__":
    main(CASES, "docs/sql_eval_new.md")
    