# KPI definitions

| KPI | Definition | Source |
|---|---|---|
| Late rate | Delivered orders arriving after the estimated date / delivered orders with a delivery date | order_facts.is_late |
| Delivered revenue | Sum of item prices for delivered orders, excluding freight | kpi_monthly |
| Average review | Mean of order-level review scores; monthly and state figures include all reviewed orders | order_facts.review_score |
| Adjusted late rate | (late orders + 50 x overall late rate) / (seller orders + 50) | seller_scorecard |
| Repeat customer rate | Customers with more than one delivered order / customers with a delivered order | retention |

## Assumptions and limits
- The weight of 50 orders is a chosen setting, not a tested one.
- Multi-seller orders count against every seller in the order.
- Seller rankings use sellers with at least 30 delivered orders.