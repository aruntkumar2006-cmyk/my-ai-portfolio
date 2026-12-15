# E-commerce Order Delay Explainer

**Arun Kumar T** · Mini-project AI-18

**Live app:** _add your Streamlit link here_

## Problem
Operations staff need to find delayed orders and send customers clear, safe status updates. This app finds delays with pandas and uses Groq to draft the messages.

## Dataset
`data/orders.csv`: 150 synthetic orders created by `make_data.py`, with fictional courier names and no personal data.

Columns: `order_id`, `city`, `courier`, `order_date`, `promised_date`, `delivered_date` (blank if not delivered), `delay_reason`.

## Architecture
```mermaid
flowchart TD
    A[orders.csv] --> B[pandas: validate and calculate delays]
    B --> C[Streamlit dashboard and reduction tips]
    B --> D[Groq: classify, summarise, draft messages]
    D --> E{Message safety check}
    E -- rejected: retry --> D
    E -- passed --> F[Review and export CSV]
    E -- 3 failures: safe template --> F
```

| File | Purpose |
|---|---|
| `app.py` | Streamlit screens and CSV export |
| `logic.py` | Validation, delay maths, safety checks, reduction tips |
| `ai.py` | Groq calls and retries |
| `prompts/` | All prompts |

## Delay rules
- Delay days = delivered date minus promised date, never below 0
- Undelivered orders count up to the selected date
- Delay rate = delayed orders / all valid orders in the group
- Average delay days uses delayed orders only

## AI workflow and prompts
| Step | Prompt | Data sent to Groq |
|---|---|---|
| Classify reasons as JSON | `prompts/classify.txt` | Delay notes of delayed orders |
| Customer message | `prompts/message.txt` | Status and reason bucket |
| Courier and city summary | `prompts/summary.txt` | Aggregated statistics |

Each message is checked for dates, timeframes, courier names, blame phrases, copied notes, a missing apology and the 60-word limit. All calculations are done by pandas, never by the LLM.

**Model:** `openai/gpt-oss-20b`

## Run locally
```
pip install -r requirements.txt
cp .env.example .env
streamlit run app.py
```
Add your `GROQ_API_KEY` to `.env` before running. On Windows, use `copy` instead of `cp`. On Streamlit Community Cloud, add the key under Secrets.

## Test results
- Offline tests (`python test_offline.py`): 14/14 passed
- Sample data as of 7 Dec 2026: 150 orders, 47 delayed, 31.3% delay rate, 15.1 days average delay
- Live AI tests: pending (see `test-log.md`)

## Improvement and re-test
One prompt change: `message_v2.txt` adds a list of forbidden words. Re-test results: pending.

## Responsible AI
- Synthetic data only, with no customer names or addresses
- Internal notes and courier names are not sent to the message prompt
- Apologetic tone, with no invented dates or compensation
- Staff should review messages before sending, since code checks cannot catch every wording

## System design prompt used
```text
Act as my system design mentor.
My name: Arun Kumar T. Skill level: beginner.
Time available: 20 minutes.
I've attached my project brief: AI-18 E-commerce Order Delay Explainer.

Do these in order:
1. Summarise the project goal, users, inputs, outputs and mandatory
   rules as a checklist.
2. Flag anything unclear. Don't invent requirements.
3. Design the system and explain it simply:
   a. Overall architecture and data flow, step by step (input to output)
   b. Components and what each one does
   c. Tools and libraries, with one line on why each is used
   d. Where AI/LLM is used and where it must NOT be used
      (counts, totals and averages stay in code)
   e. Data structures: the key columns and what is stored where
   f. Error handling: bad file, API failure, empty or invalid AI output
   g. Security: API keys, personal data, what is sent to the LLM
4. Draw an architecture diagram.
5. Show the trade-offs of my customized choices below and recommend
   one for each.
6. Finish with a build order I can follow, with time per step.

Follow the brief's tech stack and rules exactly. Never invent features.

My choices:
- Dataset source: synthetic, generated for me; CSV upload in the app
- Dataset size and columns: 150 rows; order_id, city, courier, order_date,
  promised_date, delivered_date, delay_reason
- LLM provider and model: Groq, openai/gpt-oss-20b
- Task split: LLM classifies, writes messages and summarises;
  pandas does all calculations
- Classification method: LLM returns a fixed bucket per note as JSON
- Result split format: per courier and per city
- Frontend and tools: Streamlit, pandas, python-dotenv
- Privacy step: send only status and bucket to the message prompt
- Deployment: Streamlit Community Cloud, key in app Secrets
- Constraints: 3 hours, free tier limits, no paid services
- Anything else: offline tests and a first-attempt prompt test
```
