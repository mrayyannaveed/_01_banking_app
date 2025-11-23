import streamlit as st
import requests

FASTAPI_URL = "http://127.0.0.1:8000"

def register(name, pin):
    response = requests.post(f"{FASTAPI_URL}/register", json={"name": name, "pin": pin})
    return response

def login(name, pin):
    response = requests.post(f"{FASTAPI_URL}/login", json={"name": name, "pin": pin})
    return response

def get_balance(name):
    response = requests.get(f"{FASTAPI_URL}/balance/{name}")
    return response

def deposit(name, pin, amount):
    response = requests.post(f"{FASTAPI_URL}/deposit", json={"name": name, "pin": pin, "amount": amount})
    return response

def withdraw(name, pin, amount):
    response = requests.post(f"{FASTAPI_URL}/withdraw", json={"name": name, "pin": pin, "amount": amount})
    return response

def transfer(sender_name, sender_pin, receiver_name, amount):
    response = requests.post(f"{FASTAPI_URL}/transfer", json={"sender_name": sender_name, "sender_pin": sender_pin, "receiver_name": receiver_name, "amount": amount})
    return response

def main():
    st.title("Banking App")

    if 'user' not in st.session_state:
        st.session_state.user = None

    if st.session_state.user is None:
        st.header("Login / Register")
        login_tab, register_tab = st.tabs(["Login", "Register"])

        with login_tab:
            with st.form("login_form"):
                name = st.text_input("Name")
                pin = st.text_input("PIN", type="password")
                submitted = st.form_submit_button("Login")
                if submitted:
                    if not name or not pin:
                        st.error("Please enter both name and PIN.")
                    else:
                        response = login(name, pin)
                        if response.status_code == 200:
                            st.session_state.user = {"name": name, "pin": pin}
                            st.rerun()
                        else:
                            st.error("Invalid credentials")

        with register_tab:
            with st.form("register_form"):
                name = st.text_input("Name")
                pin = st.text_input("PIN (4 digits)", type="password", max_chars=4)
                submitted = st.form_submit_button("Register")
                if submitted:
                    if not name or not pin:
                        st.error("Please enter both name and PIN.")
                    elif len(pin) != 4 or not pin.isdigit():
                        st.error("PIN must be 4 digits.")
                    else:
                        response = register(name, pin)
                        if response.status_code == 200:
                            st.success("Registration successful! Please login.")
                        else:
                            st.error(response.json().get("detail", "Registration failed"))
    else:
        st.header(f"Welcome, {st.session_state.user['name']}!")

        st.sidebar.button("Logout", on_click=logout)

        st.subheader("Dashboard")

        st.subheader("Balance")
        if st.button("Show Balance"):
            response = get_balance(st.session_state.user['name'])
            if response.status_code == 200:
                st.write(f"Your current balance is: {response.json()['balance']} USD")
            else:
                st.error("Failed to fetch balance.")

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Deposit")
            with st.form("deposit_form"):
                amount = st.number_input("Amount (USD)", min_value=0.01, step=0.01)
                submitted = st.form_submit_button("Deposit")
                if submitted:
                    response = deposit(st.session_state.user['name'], st.session_state.user['pin'], amount)
                    if response.status_code == 200:
                        st.success(f"Successfully deposited {amount} USD.")
                    else:
                        st.error(response.json().get("detail", "Deposit failed"))

        with col2:
            st.subheader("Withdraw")
            with st.form("withdraw_form"):
                amount = st.number_input("Amount (USD)", min_value=0.01, step=0.01)
                submitted = st.form_submit_button("Withdraw")
                if submitted:
                    response = withdraw(st.session_state.user['name'], st.session_state.user['pin'], amount)
                    if response.status_code == 200:
                        st.success(f"Successfully withdrew {amount} USD.")
                    else:
                        st.error(response.json().get("detail", "Withdrawal failed"))

        st.subheader("Bank Transfer")
        with st.form("transfer_form"):
            sender_pin = st.text_input("Your PIN", type="password")
            receiver_name = st.text_input("Receiver's Name")
            amount = st.number_input("Amount (USD)", min_value=0.01, step=0.01)
            submitted = st.form_submit_button("Transfer")
            if submitted:
                response = transfer(st.session_state.user['name'], sender_pin, receiver_name, amount)
                if response.status_code == 200:
                    st.success(f"Successfully transferred {amount} USD to {receiver_name}.")
                else:
                    st.error(response.json().get("detail", "Transfer failed"))


def logout():
    st.session_state.user = None
    st.rerun()

if __name__ == "__main__":
    main()