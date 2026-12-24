# Agent tests

| Agent | Test | Result |
|---|---|---|
| SQL Analyst | Month in 2018 with the highest late rate | Correct: March, about 19% |
| Reporting, first try | August 2018 report | Rejected: missed the shorter promise, highlighted a state with few orders, weak action |
| Reporting, after changes | Same month | Approved: numbers correct, but the recommended action is still vague |
| Prediction | August 2018 replay | Runs, but flags are no better than random: 6.3% precision vs 6.2% late rate |
Changes made: excluded states with under 100 orders and gave clearer rules.
These are only a few tests, so they do not prove the agents are reliable.