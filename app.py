import streamlit as st
from toneshift.generation import EmailGenerator
from toneshift.workflow import build_graph

st.set_page_config(page_title="ToneShift", page_icon="✉️")
st.title("ToneShift")
st.caption("تحويل الرسائل العامية السعودية إلى مراسلات عربية رسمية")
@st.cache_resource
def get_generator():
    return EmailGenerator()
if "messages" not in st.session_state: st.session_state.messages = []
if "pending" not in st.session_state: st.session_state.pending = None
for m in st.session_state.messages:
    with st.chat_message(m["role"]): st.markdown(m["content"])
prompt = st.chat_input("اكتب رسالتك...")
if prompt:
    st.session_state.messages.append({"role":"user","content":prompt})
    with st.chat_message("user"): st.markdown(prompt)
    try:
        gen = get_generator()
        graph = build_graph()
        if st.session_state.pending:
            original, facts = st.session_state.pending
            facts["recipient"] = prompt.strip()
            result = graph.invoke({"source":original,"confirmed":facts,"generator":gen})
            st.session_state.pending = None
        else:
            result = graph.invoke({"source":prompt,"generator":gen})
        if result.get("status") == "needs_clarification":
            st.session_state.pending = (prompt, result.get("facts",{}))
            answer = result["clarification"]
        else:
            report = result.get("verification",{})
            answer = result.get("output","") + "\n\n---\n**التحقق الآلي**\n"
            answer += f"- النتيجة: {'اجتاز الفحوص' if report.get('passed') else 'يتطلب المراجعة'}\n"
            answer += f"- الأرقام الناقصة: {report.get('missing_numeric_tokens', [])}\n"
            answer += f"- الحفاظ على المستلم: {report.get('recipient_preserved')}\n"
            answer += f"- {report.get('note','')}"
        st.session_state.messages.append({"role":"assistant","content":answer})
        with st.chat_message("assistant"): st.markdown(answer)
    except Exception as e:
        st.error(f"تعذر تشغيل النموذج: {type(e).__name__}: {e}")
