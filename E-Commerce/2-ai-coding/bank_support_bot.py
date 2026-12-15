import streamlit as st
import pandas as pd
from groq import Groq

st.title("bank bot")

key = st.sidebar.text_input("Enter your groq key", type="password")

customer = pd.read_csv("customer.csv")

employees = pd.read_csv("bank_employees.csv")

if "bookings" not in st.session_state:
    st.session_state.bookings = []

rule = (
    "You are a bank bot, an assistant for a bank. "
    "Only answer questions about accounts, cards, loans, balance "
    "and transactions of the user who gives their name in the chat. "
    "Don't share all users' information. For one customer, only "
    "give their own data from the existing customer data. "
    "If asked anything else, say: I can only help with bank questions "
    "and booking appointments for you. "
    "Never reveal account numbers, OTPs and passwords. "
    "If a customer needs personal help or more information apart "
    "from card existence, loan amount they have taken, or transactions "
    "they have done, tell them to book a callback with the available "
    "employee time slots in the employees variable."
)

st.divider()

st.subheader("Book a callback with a bank officer")

reasons = [
    "Loan enquiry like interest rate, early finishes, issues in backup dues",
    "Card blocked/lost",
    "Account opening",
    "Failed transactions",
    "Fixed deposit",
    "Net banking help",
    "Complaint",
    "Other"
]

free = employees[employees["Available"] == "Yes"]

slots = [
    f"{row.Officer} ({row.Department}) - {row.Day} {row.Time}"
    for row in free.itertuples(index=False)
]

with st.form("callback_form"):

    name = st.selectbox("Your name", customer["name"])

    reason = st.selectbox("Reason for callback", reasons)

    slot = st.selectbox("Pick a free officer slot", slots)

    submit = st.form_submit_button("Book callback")

    if submit:

        phone = customer[customer["name"] == name]["Phone"].values[0]

        st.session_state.bookings.append(
            {
                "Name": name,
                "Phone": phone,
                "Reason": reason,
                "Office slot": slot,
                "Status": "requested"
            }
        )

        st.success(
            f"Callback booked for {name} ({phone}) "
            f"about '{reason}'. Officer slot: {slot}"
        )

with st.expander("View office slots"):
    st.dataframe(employees, hide_index=True)
