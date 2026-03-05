# Rule-Based Chatbot (Engineering Project)

This project is a **rule-based** chatbot (no ML). It works by matching your message to **regular-expression patterns** grouped into **intents**, then returning a response.

## What you should understand (the core mechanism)

When you type a message:

1. **Normalize input**: trim spaces.
2. **Try every intent**:
   - Each intent has multiple regex `patterns`.
   - For a given intent, the bot counts how many patterns match your message.
   - It computes a score:  
     \[
     \text{score(intent)} = \frac{\#\text{patterns matched}}{\#\text{patterns in intent}}
     \]
3. **Pick the best intent**: the highest score wins.
4. **Threshold**: if the best score is below `min_confidence`, the bot uses the fallback response.
5. **Slots (captured data)**:
   - If a regex has a *named group* like `(?P<topic>...)`, the bot captures it as a **slot**.
   - Slots are stored in short-term “memory” and can be reused in later replies.
6. **Response formatting**:
   - The chosen response can include placeholders like `{topic}`.
   - The bot fills these placeholders from captured slots/memory.

Key files:

- `rules.json`: intents (patterns + responses) and settings
- `chatbot.py`: the matching + scoring engine
- `main.py`: command-line chat loop

## Run it

In this folder:

```bash
python main.py
```

Try:

- `hi`
- `my topic is solar panel`
- `ohms law`
- `bye`

## Customize it for your engineering topic (recommended workflow)

Open `rules.json` and add an intent:

1. Pick a clear `name` (e.g. `bernoulli_equation`, `beam_bending`, `fourier_transform`).
2. Add 3–8 `patterns` that match how humans really ask it.
3. Add 2–5 `responses` (keep them short and correct).
4. If you want to capture values, use named groups:
   - Example: `(?P<diameter>[0-9]+(?:\\.[0-9]+)?)`
5. If you want the bot to end on this intent, set `"end_conversation": true`.

## Prove you understand (mini exercises)

Do these without copying new code:

1. **Change scoring**: In `chatbot.py`, change the score to reward longer matches.  
   Hint: add the length of each regex match and divide by message length.
2. **Add a new intent**: Add an intent for a concept in your project and show that it triggers reliably.
3. **Add a slot**: Capture a parameter (e.g., `topic`, `material`, `rpm`) and reuse it in a later response.
4. **Add synonyms**: Make one intent match at least 10 variations of the same meaning.
5. **Explain fallback**: Trigger fallback on purpose and explain why the score didn’t reach `min_confidence`.

## Notes for your project report

- This bot is **deterministic** (same rules → same intent scoring).
- Strengths: easy to explain, fast, transparent.
- Limitations: brittle to phrasing; rule maintenance grows as coverage grows.

