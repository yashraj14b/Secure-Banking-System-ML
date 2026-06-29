import streamlit as st
import sqlite3
import pickle
import pandas as pd
import time

def check_url(url):
    if not url.startswith("https://"):
        return "Suspicious"
    suspicious_words = ["login", "verify", "secure", "bank"]
    if any(word in url.lower() for word in suspicious_words) and ".xyz" in url:
        return "Suspicious"
    if len(url) > 50:
        return "Suspicious"
    return "Safe"

st.set_page_config(page_title="Banking System", layout="centered")

st.markdown("""
<style>
.stApp {
    background: linear-gradient(to right, #0f2027, #203a43, #2c5364);
}
.stButton>button {
    width: 100%;
    border-radius: 10px;
    height: 3em;
    background-color: #00c6ff;
    color: white;
    font-size: 16px;
}
h1, h2, h3 {
    color: white;
}
</style>
""", unsafe_allow_html=True)

st.markdown("<h1 style='text-align: center; color: #4CAF50;'>🏦  Banking System</h1>", unsafe_allow_html=True)

if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.username = ""

model = pickle.load(open("model.pkl", "rb"))
feature_names = pickle.load(open("features.pkl", "rb"))

def get_connection():
    return sqlite3.connect("database.db")

def create_tables():
    conn = get_connection()
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, password TEXT, balance REAL)")
    c.execute("CREATE TABLE IF NOT EXISTS transactions (username TEXT, type TEXT, amount REAL, time TEXT)")
    conn.commit()
    conn.close()

create_tables()

def create_user(username, password):
    conn = get_connection()
    c = conn.cursor()
    c.execute("INSERT INTO users VALUES (?, ?, ?)", (username, password, 0))
    conn.commit()
    conn.close()

def login_user(username, password):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
    data = c.fetchone()
    conn.close()
    return data

def get_balance(username):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT balance FROM users WHERE username=?", (username,))
    data = c.fetchone()
    conn.close()
    return data[0] if data else 0

def update_balance(username, amount):
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE users SET balance=? WHERE username=?", (amount, username))
    conn.commit()
    conn.close()

def add_transaction(username, t_type, amount):
    conn = get_connection()
    c = conn.cursor()
    c.execute("INSERT INTO transactions VALUES (?, ?, ?, datetime('now'))",
              (username, t_type, amount))
    conn.commit()
    conn.close()

def get_transactions(username):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM transactions WHERE username=?", (username,))
    data = c.fetchall()
    conn.close()
    return data

menu = ["Login", "Register"]
choice = st.sidebar.selectbox("Menu", menu)

if choice == "Register":
    user = st.text_input("Username")
    pwd = st.text_input("Password", type='password')
    if st.button("Register"):
        create_user(user, pwd)
        st.success("Account Created Successfully!")

elif choice == "Login":

    if not st.session_state.logged_in:

        user = st.text_input("Username")
        pwd = st.text_input("Password", type='password')

        if st.button("Login"):
            result = login_user(user, pwd)
            if result:
                st.session_state.logged_in = True
                st.session_state.username = user
                st.success(f"Welcome {user}")
                st.rerun()
            else:
                st.error("Invalid Username or Password")

    else:
        user = st.session_state.username
        st.success(f"Welcome {user}")

        balance = get_balance(user)
        st.markdown(f"<h3>💰 Balance: ₹{balance}</h3>", unsafe_allow_html=True)

        if st.button("Logout"):
            st.session_state.logged_in = False
            st.rerun()

        action = st.selectbox(
            "Select Operation",
            ["Deposit", "Withdraw", "Check Balance"]
        )

        if action == "Deposit":

            col1, col2 = st.columns(2)

            with col1:
                amount = st.number_input("Amount", min_value=1.0)
                step = st.number_input("Step", min_value=1)

            with col2:
                transaction_type = st.selectbox(
                    "Transaction Type",
                    ["PAYMENT", "TRANSFER", "CASH_OUT", "DEBIT"]
                )

            col3, col4 = st.columns(2)

            with col3:
                oldbalanceOrg = st.number_input("Sender Old Balance", min_value=0.0)
                newbalanceOrig = st.number_input("Sender New Balance", min_value=0.0)

            with col4:
                oldbalanceDest = st.number_input("Receiver Old Balance", min_value=0.0)
                newbalanceDest = st.number_input("Receiver New Balance", min_value=0.0)

            url = st.text_input("Enter Website URL")

            if st.button("Process Transaction"):

                url_status = check_url(url)

                if url_status == "Suspicious":
                    st.error("Suspicious Website! Transaction Blocked")

                else:
                    input_dict = {
                        'step': step,
                        'amount': amount,
                        'oldbalanceOrg': oldbalanceOrg,
                        'newbalanceOrig': newbalanceOrig,
                        'oldbalanceDest': oldbalanceDest,
                        'newbalanceDest': newbalanceDest,
                        'type_CASH_OUT': 1 if transaction_type == "CASH_OUT" else 0,
                        'type_DEBIT': 1 if transaction_type == "DEBIT" else 0,
                        'type_PAYMENT': 1 if transaction_type == "PAYMENT" else 0,
                        'type_TRANSFER': 1 if transaction_type == "TRANSFER" else 0
                    }

                    input_df = pd.DataFrame([input_dict])
                    input_df = input_df.reindex(columns=feature_names, fill_value=0)

                    prediction = model.predict(input_df)

                    if prediction[0] == 1:
                        st.error("Fraud Detected! Transaction Blocked")
                    else:
                        balance = get_balance(user) + amount
                        time.sleep(0.1)
                        update_balance(user, balance)
                        add_transaction(user, "Deposit", amount)
                        st.success("Transaction Successful")

        elif action == "Withdraw":

            amount = st.number_input("Enter Amount", min_value=1.0)

            if st.button("Withdraw"):
                balance = get_balance(user)

                if amount <= balance:
                    update_balance(user, balance - amount)
                    add_transaction(user, "Withdraw", amount)
                    st.success("Withdraw Successful")
                else:
                    st.error("Insufficient Balance")

        elif action == "Check Balance":
            balance = get_balance(user)
            st.info(f"Balance: ₹{balance}")

        if st.button("Show Transactions"):
            data = get_transactions(user)
            if data:
                df = pd.DataFrame(data, columns=["User", "Type", "Amount", "Time"])
                st.dataframe(df)

        if st.button("Show Graph"):
            data = get_transactions(user)
            if data:
                df = pd.DataFrame(data, columns=["User", "Type", "Amount", "Time"])
                summary = df.groupby("Type")["Amount"].sum()
                st.bar_chart(summary)