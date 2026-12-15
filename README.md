# Nabeeh | نبيه

**Arabic scam call detector.** Type what the caller said, and Nabeeh tells you whether it looks like a scam, why, and what to do next.

نبيه ينبهك قبل ما تنخدع: اكتب ايش قال لك المتصل، ونبيه يقول لك لو فيه علامات احتيال، وليش، وايش تسوي.

> Educational project. Results are guidance only, and Nabeeh can be wrong. It never says a call is "safe".

## How it works

1. **Classify:** a TF-IDF + Logistic Regression model scores the caller's words.
2. **Check the request:** a rule flags any caller who asks for a code, password or card details, whatever the score.
3. **Ask when unsure:** for a middle score, Nabeeh asks one question before deciding.
4. **Explain and advise:** it highlights suspicious words and suggests a next step.

The agent is rule-based. It does not use an LLM or any paid API.

## Data

- **Main data:** 448 Arabic call conversations in 9 dialects (246 scam, 202 legitimate), adapted from [ASLC-448](https://doi.org/10.17632/p384bgyzz3.5) by Mohammed Tawfik, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- **Changes made:** names of banks, companies, hospitals, restaurants and government bodies were replaced with general descriptions (256 sentences in 212 conversations).
- **Saudi examples:** 54 invented sentences, 24 for training and 30 for testing.

## Results

| Test | Result |
|---|---|
| Random cross-validation (original data) | 100%, misleading: many calls appear twice, in a long and a short version |
| Leave one call type out (cleaned data) | 96% accuracy: 3 of 246 scams missed, 14 of 202 legitimate calls flagged |

On the 30 Saudi test sentences, before any follow-up question:

| | Scam | Unsure | No clear signs |
|---|---|---|---|
| **15 scam** | 11 | 4 | 0 |
| **15 legitimate** | 1 | 4 | 10 |

## Limitations

- The dataset is small, and its page does not say whether the calls are real recordings.
- The Saudi test sentences were written for this project alongside the rules, so that test is not independent.
- A normal call that mentions a money transfer can be flagged by mistake.

## Run it

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Privacy

The app does not save what users type. Do not enter real codes or account numbers.
