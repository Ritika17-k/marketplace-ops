import json
import sys
from datetime import datetime

import streamlit as st

sys.path.insert(0, "src")
from orchestrator import LOG, handle, log
from reporting_agent import save_report

st.set_page_config(page_title="Marketplace Operations", layout="wide")
st.title("Marketplace Operations Assistant")
st.write("Ask about orders, late deliveries, sellers or states.")

question = st.text_input("Your question", "Why did deliveries get worse?")

if st.button("Ask") and question.strip():
    trace = {}
    with st.spinner("Working on it..."):
        answer = handle(question, approve=None, trace=trace)
    st.session_state.result = (answer, trace)


def decide(trace, approved):
    record = {"time": datetime.now().isoformat(timespec="seconds"),
              "question": trace["question"], "month": trace["month"], "approved": approved}
    if approved:
        record["saved"] = str(save_report(trace["month"], trace["report"], trace["evidence"]))
    log(record)
    st.session_state.message = f"Saved {record['saved']}" if approved else "Report rejected."
    del st.session_state.result


if "message" in st.session_state:
    st.success(st.session_state.pop("message"))

if "result" in st.session_state:
    answer, trace = st.session_state.result
    st.caption(f"Agent used: {trace['route']} (chosen by {trace['routed_by']})")

    if "evidence" in trace:
        st.subheader("Evidence")
        st.code(trace["evidence"], language=None)

    if "report" in trace:
        st.subheader("Report")
        st.markdown(trace["report"])
        left, right = st.columns(2)
        left.button("Approve", on_click=decide, args=(trace, True), type="primary")
        right.button("Reject", on_click=decide, args=(trace, False))
    else:
        st.code(answer, language=None)

    with st.expander("Steps and queries"):
        st.json(trace["steps"])

st.subheader("Approval history")
history = []
if LOG.exists():
    for line in LOG.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        if "approved" in row:
            history.append({key: row.get(key) for key in ["time", "question", "approved", "saved"]})
if history:
    st.dataframe(history[::-1])
else:
    st.write("No reports approved or rejected yet.")