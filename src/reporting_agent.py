import re
import sys
from datetime import datetime
from pathlib import Path
from investigation_agent import investigate
from llm import ask

RULES = """You write a short operations report using only the evidence.
Use these headings: Finding, Evidence, Recommended action, Limitations.
First compare promised days, seller_handling and carrier_transit.
Lower values mean less time. A shorter promise gives less room for delay.
Never recommend investigating a delivery stage that got faster.
Focus on the state with the most late orders now.
Copy numbers exactly and do not calculate new ones.
Say 'likely contributing factor', never 'cause'.
Limitations must say this is observational and covers delivered orders only.
Do not use numbered lists. Keep it under 150 words."""

def numbers(value):
    value = re.sub(r"(?<=\d),(?=\d)", "", value)
    return {float(n) for n in re.findall(r"\d+(?:\.\d+)?", value)}

def write_report(evidence):
    report = ask(RULES, evidence)
    unknown = numbers(report) - numbers(evidence)
    if unknown:
        report += f"\n\nWARNING: numbers not in evidence: {sorted(unknown)}"
    return report

if __name__ == "__main__":
    month = sys.argv[1]
    evidence = investigate(month)
    report = write_report(evidence)
    print(evidence, "\n\n----------\n\n", report, sep="")
    if input("\nApprove this report? (y/n) ").strip().lower() == "y":
        Path("reports").mkdir(exist_ok=True)
        path = Path("reports") / f"report_{month}_{datetime.now():%H%M%S}.md"
        path.write_text(f"{report}\n\n## Data used\n\n```\n{evidence}\n```\n",
                        encoding="utf-8")
        print("Saved", path)