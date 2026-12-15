import streamlit as st

from nabeeh import decide, explain, train_model

st.set_page_config(page_title="نبيه | Nabeeh", page_icon="📞", layout="centered")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;700&display=swap');
.stApp, .stApp p, .stApp label, .stApp button, .stApp textarea, .stApp h1, .stApp h2 {
  font-family: 'IBM Plex Sans Arabic', sans-serif;
}
[data-testid="stMain"], .stApp textarea { direction: rtl; text-align: right; }
.block-container { max-width: 680px; padding-top: 3.5rem; }
.stApp textarea { font-size: 18px; line-height: 1.8; }
button[kind="primary"], button[kind="primary"] p { color: #0E2A2F !important; font-weight: 700; }
.hero { background: #0E2A2F; border-radius: 20px; padding: 28px; margin-bottom: 12px; }
.hero .name { color: #FFCB47; font-size: 44px; font-weight: 700; line-height: 1.3; }
.hero .line { color: #FFFFFF; font-size: 19px; line-height: 1.7; }
.card { background: #FFFFFF; color: #0E2A2F; border-radius: 16px; padding: 18px 20px; margin: 10px 0; font-size: 18px; line-height: 2; }
.card mark { background: #FFCB47; color: #0E2A2F; border-radius: 6px; padding: 2px 6px; }
.result { color: #FFFFFF; border-radius: 16px; padding: 18px 20px; margin: 10px 0; font-size: 18px; line-height: 1.8; }
.result b { font-size: 24px; display: block; }
.red { background: #B3261E; } .gray { background: #3F5C61; }
.note { color: #3F5C61; font-size: 15px; line-height: 1.8; margin-top: 20px; }
</style>
""", unsafe_allow_html=True)


@st.cache_resource(show_spinner="نبيه يجهز نفسه...")
def load_model():
    return train_model("nabeeh_clean_dataset.xlsx", "saudi_examples.xlsx")


def show_scam():
    st.markdown("""<div class="result red"><b>انتبه، هذا يشبه الاحتيال</b>
    لا تعطي أي رمز ولا تحول أي مبلغ. اقفل الخط، وكلم الجهة بنفسك من رقمها الرسمي.</div>""",
                unsafe_allow_html=True)


def show_no_signs():
    st.markdown("""<div class="result gray"><b>ما لقيت علامات واضحة</b>
    هذا ما يعني إن المكالمة مضمونة. لا تعطي أي رمز لأحد، ولو شكيت اقفل وتأكد بنفسك.</div>""",
                unsafe_allow_html=True)


def use_example(text):
    st.session_state.call_text = text
    st.session_state.checked = text


model = load_model()

st.markdown("""<div class="hero"><div class="name">نبيه</div>
<div class="line">اكتب ايش قال لك المتصل، ونبيه ينبهك لو فيه علامات احتيال ويقول لك ليش.</div></div>""",
            unsafe_allow_html=True)

text = st.text_area("ايش قال المتصل؟", key="call_text", height=140, max_chars=1000,
                    placeholder="مثال: معك البنك، حسابك بيتوقف اليوم، عطني رمز التحقق")

if st.button("افحص الكلام", type="primary", width="stretch"):
    st.session_state.checked = text

st.caption("أو جرب مثال:")
a, b, c = st.columns(3)
a.button("طلب رمز", width="stretch", on_click=use_example,
         args=("معك البنك، حسابك بيتوقف اليوم، عطني رمز التحقق الحين",))
b.button("جائزة", width="stretch", on_click=use_example,
         args=("مبروك فزت معنا بجائزة، عشان نرسلها لك ادفع رسوم التوصيل ميتين ريال",))
c.button("موعد عيادة", width="stretch", on_click=use_example,
         args=("معك عيادة الأسنان، نذكرك بموعدك بكرة الساعة خمسة العصر",))

checked = st.session_state.get("checked")
if checked is not None and checked != text:
    checked = None  # the text was edited after the last check

if checked is not None and len(checked.split()) < 3:
    st.warning("اكتب جملة كاملة على الأقل، عشان نبيه يقدر يفهم الكلام.")
elif checked:
    decision, score = decide(model, checked)
    marked, signs = explain(checked)

    if decision == "scam":
        show_scam()
    elif decision == "no_signs":
        show_no_signs()
    elif decision == "ask_delivery":
        st.markdown("**نبيه مو متأكد، جاوب على هذا السؤال:**")
        answer = st.radio(
            "هل أنت طالب شحنة، والمندوب قدامك الحين، والرسالة مكتوب فيها إنه رمز استلام الشحنة؟",
            ["إيه، كلها صحيحة", "لا، أو مو متأكد"], index=None, key="d_" + checked)
        if answer and answer.startswith("إيه"):
            show_no_signs()
        elif answer:
            show_scam()
    else:
        st.markdown("**نبيه مو متأكد، جاوب على هذا السؤال:**")
        answer = st.radio(
            "هل طلب منك رمز، أو تحويل فلوس، أو تحميل برنامج، أو فتح رابط، أو الموافقة على طلب؟",
            ["إيه، طلب واحد منها", "لا، ما طلب شي منها"], index=None, key="q_" + checked)
        if answer and answer.startswith("إيه"):
            show_scam()
        elif answer:
            show_no_signs()

    if decision != "no_signs":
        st.markdown(f'<div class="card">{marked}</div>', unsafe_allow_html=True)
        why = "، ".join(signs) or "أسلوب الكلام قريب من مكالمات احتيال تدرب عليها نبيه"
        st.markdown("**ليش شكيت؟** " + why)

st.markdown("""<div class="note">نبيه مشروع تعليمي ونتيجته استرشادية، وممكن يغلط. ما نحفظ اللي تكتبه،
ولا تكتب هنا أي رمز أو رقم حساب حقيقي.<br>الداتا مبنية على ASLC-448 (CC BY 4.0) بعد استبدال أسماء الجهات بأوصاف عامة.</div>""",
            unsafe_allow_html=True)
