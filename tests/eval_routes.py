import sys

sys.path.insert(0, "src")
from orchestrator import route

CASES = [
    ("Which five states have the highest late rate?", "data"),
    ("What was delivered revenue in March 2018?", "data"),
    ("Compare July 2018 and August 2018 late rates", "data"),
    ("Why did deliveries get worse?", "investigate"),
    ("Explain the late orders in March 2018", "investigate"),
    ("Write a report for August 2018", "investigate"),
    ("Which orders in August 2018 are at risk of being late?", "predict"),
    ("Predict delays for August 2018", "predict"),
    ("Were there any unusual weeks?", "scan"),
    ("Show me spikes in late deliveries", "scan"),
]

by_model = correct = 0
for question, expected in CASES:
    got, how = route(question)
    by_model += how == "model"
    correct += got == expected
    if got != expected:
        print(f"WRONG ({how}): {question} -> {got}, expected {expected}")
print(f"{correct}/{len(CASES)} correct; {by_model} decided by the model")