# 🚫 Spam Message Detector

Give it a **message**, and it tells you whether it looks like
**spam**, **suspicious** or **safe** — with a score out of 100 and
the exact reasons behind it.

Built by **Ali Hasnain Raza**, BS Artificial Intelligence student at
the University of Southern Punjab, Pakistan. Day 5 of my daily AI
project series.

## How it works

Honest note: this is a **transparent rule-based detector**, not a
trained machine-learning model. It looks for the signals real scams
leave behind, and each signal adds weighted points:

1. **Spam phrases** — "you have won", "claim your prize", "share
   your OTP", "account will be blocked" and similar.
2. **Links** — especially several links in one short message.
3. **Money amounts and phone-number-like strings.**
4. **Shouting** — most of the message in CAPITAL letters.
5. **Exclamation marks** — three or more is a classic pressure trick.

Score **50+ = spam**, **25–49 = suspicious**, **under 25 = safe**.
One weak signal alone never convicts a message — a friend writing
"this is urgent" stays safe, because real spam stacks signals.

It uses only the Python standard library: fast, free, no API key.

## Run it

```bash
# Built-in demo (a prize scam, a normal message, an OTP scam)
PYTHONPATH=src python -m spam_detector.cli --demo

# Check your own message
PYTHONPATH=src python -m spam_detector.cli \
    --message "Congratulations! You have won a prize, click here"

# One message per line from a file
PYTHONPATH=src python -m spam_detector.cli --file examples/messages.txt

# Machine-readable output
PYTHONPATH=src python -m spam_detector.cli --demo --json
```

Example output:

```text
Message: Congratulations! You have won Rs 500000 in our lottery.
Click here to claim your prize now!!!
🚫 Verdict: SPAM (spam score 100/100)
Why:
  - spam phrase: 'you have won' (+25)
  - spam phrase: 'claim your prize' (+25)
  - spam phrase: 'lottery' (+20)
  ...
```

## Run the tests

```bash
python -m unittest discover tests -v
```

11 tests, all passing.

## Project structure

```text
spam-message-detector/
├── requirements.txt          # no dependencies — standard library only
├── examples/messages.txt     # sample messages to try
├── src/spam_detector/
│   ├── core.py               # signals, weighted scoring, verdict
│   └── cli.py                # command-line interface
├── tests/test_core.py
└── content/content_pack.md   # voiceover script + social post drafts
```

## Limitations

- Rule-based: a cleverly written scam with none of the known phrases
  can slip through, and the phrase list needs updating as scams change.
- English phrases; Roman Urdu spam is only caught by the link,
  shouting and money signals.
- It judges the text only — it cannot check who really sent it.

## Roadmap

- [ ] Train a Naive Bayes model on labelled spam/ham examples
- [ ] Roman Urdu spam phrases
- [ ] Check a whole inbox export at once
- [ ] Simple web interface

## Connect

- GitHub: https://github.com/alihasnainraza
