import re

import streamlit as st

from nabeeh import decide, explain, train_model

st.set_page_config(page_title="نبيه | Nabeeh", page_icon="📞", layout="centered")

# ---------- Language and light/dark mode (kept in the link, e.g. ?lang=en&mode=dark) ----------
LANG = "en" if st.query_params.get("lang") == "en" else "ar"
MODE = "dark" if st.query_params.get("mode") == "dark" else "light"

TEXT = {
    "ar": {
        "name": "نبيه",
        "line": "اكتب ايش قال لك المتصل، ونبيه ينبهك لو فيه علامات احتيال ويقول لك ليش.",
        "other_lang": "English",
        "to_dark": "الوضع الغامق",
        "to_light": "الوضع الفاتح",
        "label": "ايش قال المتصل؟",
        "check": "افحص الكلام",
        "try": "أو جرب مثال:",
        "examples": ["طلب رمز", "جائزة", "موعد عيادة"],
        "short": "اكتب جملة كاملة على الأقل، عشان نبيه يقدر يفهم الكلام.",
        "arabic_only": "نبيه يفهم الكلام العربي بس حالياً. اكتب كلام المتصل بالعربي.",
        "scam": "انتبه، هذا يشبه الاحتيال",
        "scam_tip": "لا تعطي أي رمز ولا تحول أي مبلغ. اقفل الخط، وكلم الجهة بنفسك من رقمها الرسمي.",
        "none": "ما لقيت علامات واضحة",
        "none_tip": "هذا ما يعني إن المكالمة مضمونة. لا تعطي أي رمز لأحد، ولو شكيت اقفل وتأكد بنفسك.",
        "unsure": "نبيه مو متأكد، جاوب على هذا السؤال:",
        "q_delivery": "هل أنت طالب شحنة، والمندوب قدامك الحين، والرسالة مكتوب فيها إنه رمز استلام الشحنة؟",
        "q_delivery_yes": "إيه، كلها صحيحة",
        "q_delivery_no": "لا، أو مو متأكد",
        "q_ask": "هل طلب منك رمز، أو تحويل فلوس، أو تحميل برنامج، أو فتح رابط، أو الموافقة على طلب؟",
        "q_ask_yes": "إيه، طلب واحد منها",
        "q_ask_no": "لا، ما طلب شي منها",
        "why": "ليش شكيت؟",
        "why_style": "أسلوب الكلام قريب من مكالمات احتيال تدرب عليها نبيه",
        "note": "نبيه مشروع تعليمي ونتيجته استرشادية، وممكن يغلط. ما نحفظ اللي تكتبه، ولا تكتب هنا أي رمز أو رقم حساب حقيقي.",
        "data": "الداتا مبنية على ASLC-448 برخصة CC BY 4.0، بعد استبدال أسماء الجهات بأوصاف عامة.",
        "loading": "نبيه يجهز نفسه...",
    },
    "en": {
        "name": "Nabeeh",
        "line": "Type what the caller said in Arabic. Nabeeh warns you if it looks like a scam and tells you why.",
        "other_lang": "العربية",
        "to_dark": "Dark mode",
        "to_light": "Light mode",
        "label": "What did the caller say? (in Arabic)",
        "check": "Check the call",
        "try": "Or try an example:",
        "examples": ["Code request", "Prize", "Clinic"],
        "short": "Write at least one full sentence so Nabeeh can understand it.",
        "arabic_only": "Nabeeh only understands Arabic for now. Please write the caller's words in Arabic.",
        "scam": "Careful, this looks like a scam",
        "scam_tip": "Don't share any code or send any money. Hang up, then call the organization yourself on its official number.",
        "none": "No clear signs found",
        "none_tip": "This doesn't mean the call is safe. Never share a code with anyone. If in doubt, hang up and check for yourself.",
        "unsure": "Nabeeh isn't sure. Answer this question:",
        "q_delivery": "Did you order something, is the courier in front of you now, and does the message say it's a delivery code?",
        "q_delivery_yes": "Yes, all of these",
        "q_delivery_no": "No, or not sure",
        "q_ask": "Did they ask you for a code, a money transfer, to install an app, open a link or approve a request?",
        "q_ask_yes": "Yes, one of these",
        "q_ask_no": "No, none of these",
        "why": "Why?",
        "why_style": "The wording is close to scam calls Nabeeh learned from",
        "note": "Nabeeh is an educational project. Its results are guidance only, and it can be wrong. We don't save what you type. Don't enter real codes or account numbers.",
        "data": "Data adapted from ASLC-448 (CC BY 4.0), with organization names replaced by general descriptions.",
        "loading": "Nabeeh is getting ready...",
    },
}
T = TEXT[LANG]

SIGNS_EN = {
    "طلب رمز أو بيانات سرية": "asks for a code or private details",
    "كلام عن فلوس أو تحويل": "talks about money or a transfer",
    "استعجال": "rushes you",
    "تهديد أو تخويف": "threatens or scares you",
    "إغراء بجائزة أو ربح": "tempts you with a prize or profit",
}

EXAMPLES = [
    "معك البنك، حسابك بيتوقف اليوم، عطني رمز التحقق الحين",
    "مبروك فزت معنا بجائزة، عشان نرسلها لك ادفع رسوم التوصيل ميتين ريال",
    "معك عيادة الأسنان، نذكرك بموعدك بكرة الساعة خمسة العصر",
]

COLORS = {
    "light": "--bg:#E3EEEE; --card:#FFFFFF; --text:#0E2A2F; --soft:#3F5C61; --line:#A9C0C2; --hero:#0E2A2F; --gray:#3F5C61;",
    "dark": "--bg:#0B1B1F; --card:#16323A; --text:#F2F8F8; --soft:#A9C3C6; --line:#3B5A61; --hero:#16323A; --gray:#46666C;",
}[MODE]
DIRECTION = "--dir:rtl; --side:right;" if LANG == "ar" else "--dir:ltr; --side:left;"

FONT = "@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;700&display=swap');"

st.markdown("<style>" + FONT + ":root {" + COLORS + DIRECTION + "}" + """
.stApp { background: var(--bg) !important; color-scheme: """ + MODE + """; }
[data-testid="stHeader"] { background: transparent !important; }
[data-testid="stHeader"] * { color: var(--text) !important; }
[data-testid="stMain"] { direction: var(--dir); }
[data-testid="stMain"] .block-container, [data-testid="stMainBlockContainer"] { max-width: 680px; padding-top: 4rem; }
[data-testid="stMain"] p, [data-testid="stMain"] textarea, [data-testid="stMain"] button, .nb {
  font-family: 'IBM Plex Sans Arabic', sans-serif !important; }
.nb { direction: var(--dir); text-align: var(--side); color: var(--text); font-size: 18px; line-height: 1.8; }
.nb-hero { background: var(--hero); border-radius: 20px; padding: 24px 28px; }
.nb-name { color: #FFCB47; font-size: 44px; font-weight: 700; line-height: 1.4; }
.nb-line { color: #FFFFFF; font-size: 19px; }
.nb-label { font-weight: 700; }
.nb-soft { color: var(--soft); font-size: 15px; }
.nb-card { background: var(--card); border-radius: 16px; padding: 16px 20px; direction: rtl; text-align: right; line-height: 2; }
.nb-card mark { background: #FFCB47; color: #0E2A2F; border-radius: 6px; padding: 2px 6px; }
.nb-result { color: #FFFFFF; border-radius: 16px; padding: 18px 20px; }
.nb-result b { font-size: 24px; display: block; }
.nb-red { background: #B3261E; }
.nb-gray { background: var(--gray); }
.nb-warn { background: #FFCB47; color: #0E2A2F; border-radius: 12px; padding: 12px 18px; }
[data-testid="stTextArea"] div { background: var(--card) !important; border-color: var(--line) !important; }
[data-testid="stTextArea"] textarea { background: var(--card) !important; color: var(--text) !important;
  -webkit-text-fill-color: var(--text); caret-color: var(--text); direction: rtl; text-align: right;
  font-size: 18px; line-height: 1.8; }
[data-testid="stTextArea"] textarea::placeholder { color: var(--soft) !important; -webkit-text-fill-color: var(--soft); opacity: 1; }
[data-testid="InputInstructions"] { display: none; }
[data-testid="stMain"] .stButton button { background: var(--card) !important; border: 1px solid var(--line) !important;
  border-radius: 12px; min-height: 46px; }
[data-testid="stMain"] .stButton button, [data-testid="stMain"] .stButton button * { color: var(--text) !important; }
[data-testid="stMain"] .stButton button:hover { border-color: #FFCB47 !important; }
[data-testid="stMain"] .stButton button:focus-visible { outline: 3px solid #FFCB47; outline-offset: 2px; }
[data-testid="stMain"] .stButton button[kind="primary"] { background: #FFCB47 !important; border-color: #FFCB47 !important; min-height: 52px; }
[data-testid="stMain"] .stButton button[kind="primary"] * { color: #0E2A2F !important; font-weight: 700; }
[data-testid="stHorizontalBlock"] { flex-wrap: nowrap !important; gap: 10px !important; }
[data-testid="stColumn"] { min-width: 0 !important; }
</style>""", unsafe_allow_html=True)


@st.cache_resource(show_spinner=T["loading"])
def load_model():
    return train_model("nabeeh_clean_dataset.xlsx", "saudi_examples.xlsx")


def block(content, style=""):
    st.markdown(f'<div class="nb {style}">{content}</div>', unsafe_allow_html=True)


def set_param(name, value):
    st.query_params[name] = value


def check_call(example=None):
    if example:
        st.session_state.call_text = example
    st.session_state.checked = st.session_state.get("call_text", "")
    st.session_state.answer = None


def set_answer(value):
    st.session_state.answer = value


def show_scam():
    block(f'<b>{T["scam"]}</b>{T["scam_tip"]}', "nb-result nb-red")


def show_no_signs():
    block(f'<b>{T["none"]}</b>{T["none_tip"]}', "nb-result nb-gray")


def ask(question, yes, no):
    """Show one question with two buttons, and return True, False or None."""
    block(f'<b>{T["unsure"]}</b><br>{question}')
    left, right = st.columns(2)
    left.button(yes, key="yes", width="stretch", on_click=set_answer, args=(True,))
    right.button(no, key="no", width="stretch", on_click=set_answer, args=(False,))
    return st.session_state.get("answer")


def mostly_arabic(text):
    arabic = len(re.findall(r"[ء-ي]", text))
    return arabic > len(re.findall(r"[A-Za-z]", text))


model = load_model()

# ---------- Page ----------
first, second = st.columns(2)
first.button(T["other_lang"], key="lang_button", icon=":material/language:", width="stretch",
             on_click=set_param, args=("lang", "en" if LANG == "ar" else "ar"))
second.button(T["to_dark"] if MODE == "light" else T["to_light"], key="mode_button",
              icon=":material/dark_mode:" if MODE == "light" else ":material/light_mode:", width="stretch",
              on_click=set_param, args=("mode", "dark" if MODE == "light" else "light"))

block(f'<div class="nb-name">{T["name"]}</div><div class="nb-line">{T["line"]}</div>', "nb-hero")
block(T["label"], "nb-label")

# The label stays the same in both languages, so switching language keeps the typed text.
text = st.text_area("ايش قال المتصل؟ | What did the caller say?", key="call_text", height=140, max_chars=1000,
                    label_visibility="collapsed", placeholder="مثال: معك البنك، حسابك بيتوقف اليوم، عطني رمز التحقق")
st.button(T["check"], key="check_button", type="primary", width="stretch", on_click=check_call)

block(T["try"], "nb-soft")
for i, column in enumerate(st.columns(3)):
    column.button(T["examples"][i], key=f"example_{i}", width="stretch", on_click=check_call, args=(EXAMPLES[i],))

checked = st.session_state.get("checked")
if checked is not None and checked == text:  # hide the old result once the text is edited
    if len(checked.split()) < 3:
        block(T["short"], "nb-warn")
    elif not mostly_arabic(checked):
        block(T["arabic_only"], "nb-warn")
    else:
        decision, score = decide(model, checked)
        marked, signs = explain(checked)

        if decision == "ask_delivery":
            answer = ask(T["q_delivery"], T["q_delivery_yes"], T["q_delivery_no"])
            result = None if answer is None else ("no_signs" if answer else "scam")
        elif decision == "ask":
            answer = ask(T["q_ask"], T["q_ask_yes"], T["q_ask_no"])
            result = None if answer is None else ("scam" if answer else "no_signs")
        else:
            result = decision

        if result == "scam":
            show_scam()
        elif result == "no_signs":
            show_no_signs()

        if decision != "no_signs":
            names = signs if LANG == "ar" else [SIGNS_EN[s] for s in signs]
            why = ("، " if LANG == "ar" else ", ").join(names) or T["why_style"]
            block(marked, "nb-card")
            block(f'<b>{T["why"]}</b> {why}')

block(f'{T["note"]}<br>{T["data"]}', "nb-soft")
