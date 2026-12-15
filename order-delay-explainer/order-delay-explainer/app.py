"""E-commerce Order Delay Explainer (Streamlit + Groq + pandas)."""

import hashlib
import io
import os
from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st
try:
    from dotenv import load_dotenv
except ImportError:
    def load_dotenv(*args, **kwargs):
        return False
import ai
from logic import (
    add_delays,
    delay_stats,
    load_orders,
    reason_actions,
    reduction_tips,
)

# --------------------------------------------------
# Configuration
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

# Load environment variables from project folder
load_dotenv(BASE_DIR / ".env")

SAMPLE = BASE_DIR / "data" / "orders.csv"


# --------------------------------------------------
# API Key
# --------------------------------------------------

def get_api_key():
    """Get Groq API key from Streamlit secrets or .env."""

    try:
        if "GROQ_API_KEY" in st.secrets:
            return st.secrets["GROQ_API_KEY"]
    except Exception:
        pass

    return os.getenv("GROQ_API_KEY")


def ai_error(error):
    st.error(
        f"AI request failed: {type(error).__name__}. "
        "Check your Groq API key, model name, internet connection "
        "and API rate limits."
    )


# --------------------------------------------------
# Streamlit Page
# --------------------------------------------------

st.set_page_config(
    page_title="Order Delay Explainer",
    page_icon="📦",
    layout="wide"
)

st.title("📦 E-commerce Order Delay Explainer")

st.caption(
    "Upload orders, identify delivery delays, "
    "and generate customer messages using AI."
)


# --------------------------------------------------
# Upload Dataset
# --------------------------------------------------

st.header("Upload Order Dataset")

upload = st.file_uploader(
    "Upload orders CSV",
    type=["csv"]
)

use_sample = st.checkbox(
    "Use the sample data",
    value=False
)

as_of = st.date_input(
    "Count undelivered orders as of",
    value=date.today()
)

# Read uploaded or sample file
if upload is not None:

    raw = upload.getvalue()

elif use_sample:

    if not SAMPLE.exists():

        st.error(
            f"Sample dataset not found: {SAMPLE}"
        )

        st.info(
            "Please create a data folder and place orders.csv inside it."
        )

        st.stop()

    try:
        raw = SAMPLE.read_bytes()

    except OSError as error:

        st.error(f"Unable to read sample dataset: {error}")
        st.stop()

else:

    st.info(
        "Please upload a CSV file or select "
        "'Use the sample data' to continue."
    )

    st.stop()


# --------------------------------------------------
# Load and Validate Dataset
# --------------------------------------------------

try:

    valid, rejected = load_orders(
        io.BytesIO(raw)
    )

except (ValueError, OSError, pd.errors.ParserError) as error:

    st.error(f"Dataset loading failed: {error}")
    st.stop()

if valid.empty:

    st.error(
        "No valid orders found in the uploaded dataset. "
        "Please check your CSV file."
    )

    st.stop()


# --------------------------------------------------
# Clear Old Results When Data Changes
# --------------------------------------------------

signature = (
    hashlib.sha256(raw).hexdigest()
    + str(as_of)
)

if st.session_state.get("signature") != signature:

    for key in ["summary", "buckets", "failed"]:
        st.session_state.pop(key, None)

    st.session_state["signature"] = signature
    st.session_state["messages"] = {}


# --------------------------------------------------
# Calculate Delivery Delays
# --------------------------------------------------

try:

    orders = add_delays(valid, as_of)

except Exception as error:

    st.error(f"Unable to calculate delivery delays: {error}")
    st.stop()


delayed = orders[
    orders["is_delayed"]
].sort_values(
    "delay_days",
    ascending=False
)


# --------------------------------------------------
# Dataset Information
# --------------------------------------------------

if not rejected.empty:

    st.warning(
        f"{len(rejected)} row(s) were skipped "
        "because of data problems."
    )

    with st.expander("Show skipped rows"):
        st.dataframe(rejected)

with st.expander("Preview order data"):

    st.dataframe(
        orders,
    )


# --------------------------------------------------
# Dashboard
# --------------------------------------------------

st.header("📊 Delay Dashboard")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Total Orders",
    len(orders)
)

c2.metric(
    "Delayed Orders",
    len(delayed)
)

delay_rate = (
    len(delayed) / len(orders) * 100
    if len(orders) > 0
    else 0
)

c3.metric(
    "Delay Rate",
    f"{delay_rate:.1f}%"
)

avg_delay = (
    delayed["delay_days"].mean()
    if not delayed.empty
    else 0
)

c4.metric(
    "Average Delay",
    f"{avg_delay:.1f} days"
)


# --------------------------------------------------
# Courier and City Statistics
# --------------------------------------------------

courier_stats = delay_stats(
    orders,
    "courier"
)

city_stats = delay_stats(
    orders,
    "city"
)

left, right = st.columns(2)

with left:

    st.subheader("Courier Performance")

    st.bar_chart(
        courier_stats.set_index("courier")["delay_rate_pct"],
        y_label="Delay Rate (%)"
    )

    st.dataframe(
        courier_stats,
        hide_index=True,
    )


with right:

    st.subheader("City Performance")

    st.bar_chart(
        city_stats.set_index("city")["delay_rate_pct"],
        y_label="Delay Rate (%)"
    )

    st.dataframe(
        city_stats,
        hide_index=True,
    )


# --------------------------------------------------
# Delay Reduction Recommendations
# --------------------------------------------------

reduce_box = st.container()

if not delayed.empty:

    reduce_box.header(
        "💡 How to Reduce Delivery Delays"
    )

    try:

        tips = reduction_tips(
            orders,
            courier_stats,
            city_stats
        )

        for tip in tips:
            reduce_box.markdown(f"- {tip}")

    except Exception as error:

        reduce_box.warning(
            f"Unable to generate recommendations: {error}"
        )


# --------------------------------------------------
# Stop If No Delayed Orders
# --------------------------------------------------

if delayed.empty:

    st.success(
        "No delayed orders found. "
        "All orders are within their expected delivery dates."
    )

    st.stop()


# --------------------------------------------------
# Groq API Configuration
# --------------------------------------------------

api_key = get_api_key()

if not api_key:

    st.warning(
        "GROQ_API_KEY is missing. "
        "Configure your API key in the .env file "
        "to enable AI features."
    )

    st.stop()


try:

    client = ai.make_client(api_key)

except Exception as error:

    st.error(
        f"Unable to initialize Groq client: {error}"
    )

    st.stop()


# --------------------------------------------------
# AI Insights
# --------------------------------------------------

st.header("🤖 AI Insights")

if st.button("Summarise Worst Couriers and Cities"):

    try:

        with st.spinner("Generating AI summary..."):

            st.session_state["summary"] = ai.summarise(
                client,
                courier_stats,
                city_stats
            )

    except Exception as error:

        ai_error(error)


if "summary" in st.session_state:

    st.write(
        st.session_state["summary"]
    )


# --------------------------------------------------
# Delay Reason Classification
# --------------------------------------------------

st.header("📌 Delay Reason Classification")

if st.button("Classify Delay Reasons"):

    try:

        with st.spinner("Classifying delay reasons..."):

            mapping, failed = ai.classify_reasons(
                client,
                delayed["delay_reason"]
            )

        st.session_state["buckets"] = mapping
        st.session_state["failed"] = failed
        st.session_state["messages"] = {}

    except Exception as error:

        ai_error(error)


if "buckets" not in st.session_state:

    reduce_box.caption(
        "Classify delay reasons to see recommended actions."
    )

    st.info(
        "Click 'Classify Delay Reasons' before generating customer messages."
    )

    st.stop()


mapping = st.session_state["buckets"]

if st.session_state["failed"]:

    st.warning(
        f"{st.session_state['failed']} AI classification(s) "
        "were invalid and placed in 'Other'."
    )


delayed = delayed.assign(
    reason_bucket=delayed["delay_reason"].map(mapping).fillna("Other")
)


# --------------------------------------------------
# Actions by Delay Reason
# --------------------------------------------------

reduce_box.subheader(
    "Recommended Actions by Delay Reason"
)

reduce_box.table(
    reason_actions(delayed).set_index("reason_bucket")
)


with st.expander("View Classification JSON"):

    st.json(
        {
            note: bucket
            for note, bucket in mapping.items()
            if note
        }
    )


# --------------------------------------------------
# Customer Messages
# --------------------------------------------------

st.header("✉️ Customer Messages")

messages = st.session_state["messages"]

pending = delayed[
    ~delayed["order_id"].isin(messages)
]

st.write(
    f"{len(messages)} of {len(delayed)} delayed orders "
    "have generated messages."
)


if not pending.empty:

    count = st.number_input(
        "How many messages should be generated?",
        min_value=1,
        max_value=len(pending),
        value=min(10, len(pending)),
        step=1
    )

    if st.button("Generate Customer Messages"):

        progress = st.progress(0.0)

        couriers = orders["courier"].unique().tolist()

        try:

            for n, row in enumerate(
                pending.head(int(count)).itertuples(),
                1
            ):

                messages[row.order_id] = ai.write_message(
                    client,
                    row.status,
                    row.reason_bucket,
                    couriers,
                    row.delay_reason
                )

                progress.progress(
                    n / int(count)
                )

        except Exception as error:

            ai_error(error)

        else:

            st.rerun()


# --------------------------------------------------
# Display Generated Messages
# --------------------------------------------------

if messages:

    results = delayed[
        delayed["order_id"].isin(messages)
    ][
        [
            "order_id",
            "city",
            "status",
            "delay_days",
            "reason_bucket"
        ]
    ].copy()


    for field in [
        "message",
        "source",
        "attempts",
        "rejected"
    ]:

        results[field] = results["order_id"].map(
            lambda order: messages[order][field]
        )


    st.subheader("Generated Customer Messages")

    chosen = st.selectbox(
        "Select an order to preview",
        results["order_id"]
    )


    st.info(
        messages[chosen]["message"]
    )


    st.caption(
        f"Source: {messages[chosen]['source']} | "
        f"Attempts: {messages[chosen]['attempts']}"
    )


    st.dataframe(
        results,
        hide_index=True,
    )


    # --------------------------------------------------
    # Export CSV
    # --------------------------------------------------

    export = results[
        [
            "order_id",
            "city",
            "message"
        ]
    ]

    st.download_button(
        "📥 Export Customer Messages (CSV)",
        export.to_csv(index=False),
        "delay_messages.csv",
        "text/csv"
    )


# --------------------------------------------------
# Footer
# --------------------------------------------------

st.divider()

st.caption(
    "E-commerce Order Delay Explainer | "
    "Powered by Streamlit, pandas and Groq AI"
)
