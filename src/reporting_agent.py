import re
import sys
from datetime import datetime
from pathlib import Path
from investigation_agent import investigate
from llm import ask

RULES = """Describe the evidence in three short sentences of plain text.
Use only the evidence. Copy numbers exactly and do not calculate new ones.
Mention the late rate, the delivery stages and the state with the most late orders.
Do not give advice, causes or headings."""

def numbers(value):
    value = re.sub(r"(?<=\d),(?=\d)", "", value)
    return {float(n) for n in re.findall(r"\d+(?:\.\d+)?", value)}

def decide(evidence):
    stages = {row[0]: [float(v) for v in row[1:]] for row in re.findall(
        r"^\s*(current|previous 3 months)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*$",
        evidence, re.M)}
    top = re.search(r"^\s*([A-Z]{2})\s+\d", evidence, re.M)
    if len(stages) < 2 or not top:
        return "Not enough data to name a factor.", "Check the data before acting."
    state = top[1]
    now, before = stages["current"], stages["previous 3 months"]
    slower = [name for name, new, old in
              zip(["seller handling", "carrier transit"], now[1:], before[1:]) if new > old]
    factors, actions = [], []
    if now[0] < before[0]:
        factors.append(f"a shorter promise ({before[0]} to {now[0]} days, all states)")
        actions.append(f"Review delivery date estimates for {state}.")
    for name in slower:
        factors.append(f"slower {name}")
        actions.append(f"Check {name} for {state} orders.")
    if not factors:
        return ("The evidence does not point to a likely factor.",
                f"Look at {state} orders in more detail.")
    return "Likely contributing factor: " + " and ".join(factors) + ".", " ".join(actions)

def write_report(evidence):
    finding, action = decide(evidence)
    summary = ask(RULES, evidence)
    report = (f"**Finding:** {finding}\n\n**Evidence:** {summary}\n\n"
              f"**Recommended action:** {action}\n\n"
              "**Limitations:** Observational, delivered orders only. Not proof of cause.")
    unknown = numbers(summary) - numbers(evidence)
    if unknown:
        report += f"\n\nWARNING: numbers not in evidence: {sorted(unknown)}"
    return report

def save_report(month, report, evidence):
    Path("reports").mkdir(exist_ok=True)
    path = Path("reports") / f"report_{month}_{datetime.now():%H%M%S}.md"
    path.write_text(f"{report}\n\n## Data used\n\n```\n{evidence}\n```\n",
                    encoding="utf-8")
    return path

if __name__ == "__main__":
    month = sys.argv[1]
    evidence = investigate(month)
    report = write_report(evidence)
    print(evidence, "\n\n----------\n\n", report, sep="")
    if input("\nApprove this report? (y/n) ").strip().lower() == "y":
        print("Saved", save_report(month, report, evidence))