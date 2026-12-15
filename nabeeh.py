"""Nabeeh | نبيه: the scam-call detection logic (model + rules)."""
import html
import re

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

TURNS = ["caller_turn_1", "caller_turn_2", "caller_turn_3"]

SECRET = r"(رمز|الرمز|رموز|كود|الكود|كلمه المرور|كلمه السر|باسوورد|الرقم السري|رقم سري|cvv|الارقام اللي|ارقام اللي ورا)"
ASK = r"(عطني|عطيني|اعطني|اعطيني|اعطنا|عطنا|تعطيني|تعطينا|ارسل|ارسله|ارسليه|ترسل|ابعت|ابعث|اقرا|تقرا|قول|تقول|نبغي|ابغي|ابغا|نحتاج|احتاج|محتاج|وش|ايش)"
SAFE = r"(لا تعطي|لا تعطين|لا تشارك|لا ترسل|ما نطلب|ما نحتاج|لن نطلب|ما راح نطلب)"
DIRECT = r"(عطني|عطيني|اعطني|اعطيني|اقراه|تقراه)"
DELIVERY = r"(مندوب|المندوب|توصيل|التوصيل)"

# Word-level signs, used only to explain the result to the user.
SIGNS = {
    "طلب رمز أو بيانات سرية": r"^(ال)?(رمز|كود|باسوورد|سري|cvv|مرور)$",
    "كلام عن فلوس أو تحويل": r"^(و|ف)?(حول|حولي|حوليها|حولها|تحول|تحولي|ادفع|ادفعي|تدفع|سدد|سددي|سددت|رسوم|عربون|استثمر)$",
    "استعجال": r"^(و)?(الحين|ذحين|دحين|فورا|ضروري|بسرعه|حالا)$",
    "تهديد أو تخويف": r"^(و)?(بيتوقف|توقف|تتوقف|يتوقف|بتوقف|موقوفه|مخالفه|مخترق|اختراق|غرامه)$",
    "إغراء بجائزة أو ربح": r"^(و)?(مبروك|فزت|فزتي|ربحت|ربحتي|جايزه|الجايزه|جائزه|بجائزه|الجائزه|مضمون|مضمونه)$",
}


def clean(text):
    """Unify Arabic spelling so different writings of a word match."""
    text = re.sub(r"[ً-ْـ]", "", str(text))
    text = re.sub("[أإآ]", "ا", text)
    text = text.replace("ى", "ي").replace("ة", "ه")
    text = re.sub(r"[^\w\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def train_model(data_path, examples_path):
    df = pd.read_excel(data_path)
    sa = pd.read_excel(examples_path)
    sa = sa[sa["split"] == "train"]
    X = pd.concat([df[TURNS].agg(" ".join, axis=1), sa["text"]]).apply(clean)
    y = pd.concat([df["label"], sa["label"]])
    model = make_pipeline(
        TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5)),
        LogisticRegression(max_iter=1000, class_weight="balanced"),
    )
    return model.fit(X, y)


def asks_for_secret(text):
    t = clean(text).lower()
    if re.search(SAFE, t) and not re.search(DIRECT, t):
        return False
    return bool(re.search(SECRET, t) and re.search(ASK, t))


def explain(text):
    """Return the text as safe HTML with suspicious words marked, and the signs found."""
    found, parts = [], []
    for token in re.split(r"(\s+)", text):
        word = clean(token).lower()
        sign = next((name for name, p in SIGNS.items() if word and re.search(p, word)), None)
        if sign and sign not in found:
            found.append(sign)
        safe = html.escape(token)
        parts.append(f"<mark>{safe}</mark>" if sign else safe)
    return "".join(parts).replace("\n", "<br>"), found


def decide(model, text):
    """Return (decision, score). Decisions: scam, ask, ask_delivery, no_signs."""
    score = model.predict_proba([clean(text)])[0][list(model.classes_).index("scam")]
    if asks_for_secret(text):
        is_delivery = re.search(DELIVERY, clean(text))
        return ("ask_delivery" if is_delivery else "scam"), score
    if score >= 0.6:
        return "scam", score
    if score >= 0.4:
        return "ask", score
    return "no_signs", score
