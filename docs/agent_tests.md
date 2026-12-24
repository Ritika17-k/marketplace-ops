# Agent tests

| Agent | Test | Result |
|---|---|---|
| SQL Analyst | Month in 2018 with the highest late rate | Correct: March, about 19% |
| Reporting, first try | August 2018 report | Rejected: missed the shorter promise, highlighted a state with few orders, weak action |
| Reporting, after changes | Same month | Approved: numbers correct, but the recommended action is still vague |
| Prediction | August 2018 replay | Runs, but flags are no better than random: 6.3% precision vs 6.2% late rate |
| Orchestrator | Routing, 10 questions | 10/10, all decided by the model |
| Reporting, prompt rules only | August 2018 report | Rejected: copied an instruction into the report |
| Reporting, rules moved to code | Same month | Approved: named the shorter promise and a specific action |
| SQL Analyst | Original 25 questions, before and after prompt rules | 20/25, then 23/25 (two earlier passes now fail) |
| SQL Analyst | 10 new questions, before and after | 5/10, then 9/10 |
Changes made: excluded states with under 100 orders and gave clearer rules.
These are only a few tests, so they do not prove the agents are reliable.