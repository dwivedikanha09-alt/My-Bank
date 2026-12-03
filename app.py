import html
import json
import random
import string
from datetime import datetime
from pathlib import Path

import streamlit as st

# ----------------------------------------------------------------------------
# Config
# ----------------------------------------------------------------------------
DB_FILE = Path("database.json")
TXN_LIMIT = 10000

# Light theme config lives inside this file now: it is created automatically
# on first run (takes effect from the next restart). The CSS below already
# keeps text readable even without it.
try:
    _cfg = Path(".streamlit/config.toml")
    if not _cfg.exists():
        _cfg.parent.mkdir(exist_ok=True)
        _cfg.write_text(
            '[theme]\n'
            'base = "light"\n'
            'primaryColor = "#0F8F73"\n'
            'backgroundColor = "#F3F6F8"\n'
            'secondaryBackgroundColor = "#FFFFFF"\n'
            'textColor = "#0E2A3B"\n'
        )
except Exception:
    pass

st.set_page_config(page_title="Harbor Bank", page_icon="🏦", layout="wide")

# ----------------------------------------------------------------------------
# Styling  (deep harbor blue + sea-glass green, brass only on the card)
# ----------------------------------------------------------------------------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@500;700&family=Manrope:wght@400;500;600&display=swap');

html, body, [class*="css"], .stApp { font-family: 'Manrope', sans-serif; }
h1, h2, h3 { font-family: 'Sora', sans-serif !important; letter-spacing: -0.02em; }

.stApp { background: #F3F6F8; }
#MainMenu, footer { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent; }

/* Readable text on the light page, even if the browser/Streamlit is in dark mode */
[data-testid="stMain"] h1, [data-testid="stMain"] h2, [data-testid="stMain"] h3,
[data-testid="stMain"] p, [data-testid="stMain"] label,
[data-testid="stMain"] [data-testid="stWidgetLabel"] p,
[data-testid="stMain"] [data-testid="stCaptionContainer"],
[data-testid="stMain"] [data-testid="stCheckbox"] p { color: #0E2A3B !important; }
[data-testid="stMain"] [data-testid="stCaptionContainer"] { color: #52707F !important; }

/* Light inputs */
[data-testid="stMain"] [data-baseweb="input"],
[data-testid="stMain"] [data-baseweb="base-input"] { background: #FFFFFF !important; border-radius: 10px; }
[data-testid="stMain"] [data-baseweb="input"] { border: 1px solid #C9D6DE; }
[data-testid="stMain"] input { color: #0E2A3B !important; -webkit-text-fill-color: #0E2A3B !important; background: #FFFFFF !important; }
[data-testid="stMain"] [data-baseweb="input"] button { background: #FFFFFF !important; color: #0E2A3B !important; }
[data-testid="stMain"] [data-baseweb="input"] svg { fill: #0E2A3B !important; }
[data-testid="stMain"] [data-testid="stForm"] { background: #FFFFFF; border: 1px solid #E1E8ED; border-radius: 16px; }
.panel, .panel div { color: #0E2A3B; }
.panel .t { color: #7A8E9B; }
.panel .credit { color: #0F8F73; }
.panel .debit { color: #C2413A; }

/* Sidebar */
section[data-testid="stSidebar"] { background: #0E2A3B; }
section[data-testid="stSidebar"] * { color: #D5E4EC; }
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 { color: #FFFFFF; }
section[data-testid="stSidebar"] .stButton button {
    background: transparent; border: 1px solid #3B6177; color: #D5E4EC; width: 100%;
}
section[data-testid="stSidebar"] .stButton button:hover { border-color: #5FD1B0; color: #5FD1B0; }

/* Buttons */
.stButton button[kind="primary"], .stFormSubmitButton button {
    background: #0F8F73; border: none; color: #fff; border-radius: 10px;
    padding: 0.55rem 1.4rem; font-weight: 600;
}
.stButton button[kind="primary"]:hover, .stFormSubmitButton button:hover { background: #0B7360; color: #fff; }

/* Inputs */
.stTextInput input, .stNumberInput input { border-radius: 10px; }

/* The account card — the one memorable element */
.acct-card {
    background: linear-gradient(135deg, #0E2A3B 0%, #17506B 100%);
    border-radius: 22px; padding: 28px 32px; color: #fff; max-width: 520px;
    box-shadow: 0 18px 40px -18px rgba(14,42,59,.7);
    position: relative; overflow: hidden;
}
.acct-card::after {
    content: ""; position: absolute; right: -70px; top: -70px; width: 220px; height: 220px;
    border-radius: 50%; border: 36px solid rgba(95,209,176,.16);
}
.acct-card .chip {
    width: 44px; height: 32px; border-radius: 7px; margin-bottom: 22px;
    background: linear-gradient(135deg, #E9C97A, #B98F3E);
}
.acct-card .lbl { font-size: .78rem; color: #9FC0D1; margin-bottom: 2px; }
.acct-card .num { font-family: 'Sora', sans-serif; font-size: 1.45rem; letter-spacing: .12em; margin-bottom: 22px; }
.acct-card .bal { font-family: 'Sora', sans-serif; font-size: 2.3rem; font-weight: 700; }
.acct-card .row { display: flex; justify-content: space-between; align-items: flex-end; margin-top: 8px; }

/* Plain panels */
.panel {
    background: #fff; border-radius: 16px; padding: 20px 24px; border: 1px solid #E1E8ED;
}
.txn { display: flex; justify-content: space-between; padding: 10px 0; border-bottom: 1px solid #EEF2F5; }
.txn:last-child { border-bottom: none; }
.txn .t { font-size: .8rem; color: #7A8E9B; }
.credit { color: #0F8F73; font-weight: 600; }
.debit  { color: #C2413A; font-weight: 600; }
.hero-title { font-size: 2.6rem; line-height: 1.1; margin-bottom: .4rem; color: #0E2A3B; }
.hero-sub { color: #52707F; font-size: 1.05rem; max-width: 520px; }

@media (prefers-reduced-motion: no-preference) {
    .stButton button { transition: background .15s ease; }
}
</style>
""",
    unsafe_allow_html=True,
)


# ----------------------------------------------------------------------------
# Data layer (same database.json format as your original script)
# ----------------------------------------------------------------------------
def load_data():
    try:
        if DB_FILE.exists():
            return json.loads(DB_FILE.read_text())
    except Exception as err:
        st.error(f"Could not read database.json: {err}")
    return []


def save_data(data):
    DB_FILE.write_text(json.dumps(data, indent=4))


def new_account_no():
    chars = random.choices(string.ascii_letters, k=5) + random.choices(string.digits, k=4)
    random.shuffle(chars)
    return "".join(chars)


def find_account(data, acc_no, pin):
    pin = pin.strip()
    for acc in data:
        if acc["Account No."] == acc_no.strip() and str(acc["pin"]).zfill(4) == pin:
            return acc
    return None


def log_txn(acc, kind, amount):
    acc.setdefault("transactions", []).append(
        {"type": kind, "amount": amount, "time": datetime.now().strftime("%d %b %Y, %I:%M %p")}
    )


def money(x):
    return f"₹{x:,.0f}"


# ----------------------------------------------------------------------------
# Session
# ----------------------------------------------------------------------------
if "data" not in st.session_state:
    st.session_state.data = load_data()
if "acc_no" not in st.session_state:
    st.session_state.acc_no = None

data = st.session_state.data


def current_account():
    for acc in data:
        if acc["Account No."] == st.session_state.acc_no:
            return acc
    return None


def account_card(acc):
    name = html.escape(str(acc["name"]))
    st.markdown(
        f"""
<div class="acct-card">
  <div class="chip"></div>
  <div class="lbl">Account number</div>
  <div class="num">{html.escape(acc["Account No."])}</div>
  <div class="row">
    <div>
      <div class="lbl">Available balance</div>
      <div class="bal">{money(acc["balance"])}</div>
    </div>
    <div style="text-align:right">
      <div class="lbl">Holder</div>
      <div style="font-weight:600">{name}</div>
    </div>
  </div>
</div>
""",
        unsafe_allow_html=True,
    )


# ----------------------------------------------------------------------------
# Sidebar
# ----------------------------------------------------------------------------
acc = current_account()

with st.sidebar:
    st.markdown("## 🏦 Harbor Bank")
    if acc:
        st.caption(f"Signed in as **{acc['name']}**")
        page = st.radio(
            "Menu",
            ["Dashboard", "Deposit", "Withdraw", "My profile", "Close account"],
            label_visibility="collapsed",
        )
        st.write("")
        if st.button("Sign out"):
            st.session_state.acc_no = None
            st.rerun()
    else:
        page = st.radio("Menu", ["Sign in", "Open an account"], label_visibility="collapsed")

# ----------------------------------------------------------------------------
# Pages: signed out
# ----------------------------------------------------------------------------
if not acc:
    if page == "Sign in":
        left, right = st.columns([1.2, 1], gap="large")
        with left:
            st.markdown('<div class="hero-title">Banking that stays out of your way.</div>', unsafe_allow_html=True)
            st.markdown(
                '<div class="hero-sub">Sign in to check your balance, move money and update your details. '
                "New here? Open an account from the menu.</div>",
                unsafe_allow_html=True,
            )
        with right:
            with st.form("login"):
                st.subheader("Sign in")
                acc_no = st.text_input("Account number")
                pin = st.text_input("PIN", type="password", max_chars=4)
                if st.form_submit_button("Sign in"):
                    found = find_account(data, acc_no, pin)
                    if found:
                        st.session_state.acc_no = found["Account No."]
                        st.rerun()
                    else:
                        st.error("Account number or PIN is incorrect.")

    else:  # Open an account
        st.title("Open an account")
        st.caption("Takes under a minute. You must be 18 or older.")
        with st.form("create"):
            c1, c2 = st.columns(2)
            name = c1.text_input("Full name")
            email = c2.text_input("Email")
            age = c1.number_input("Age", min_value=0, max_value=120, value=18, step=1)
            phone = c2.text_input("Phone number (10 digits)", max_chars=10)
            pin = c1.text_input("Choose a 4-digit PIN", type="password", max_chars=4)
            if st.form_submit_button("Open account"):
                if not name.strip() or not email.strip():
                    st.error("Enter your name and email.")
                elif "@" not in email:
                    st.error("Enter a valid email address.")
                elif age < 18:
                    st.error("You must be at least 18 to open an account.")
                elif not (phone.isdigit() and len(phone) == 10):
                    st.error("Phone number must be exactly 10 digits.")
                elif not (pin.isdigit() and len(pin) == 4):
                    st.error("PIN must be exactly 4 digits.")
                else:
                    record = {
                        "name": name.strip(),
                        "email": email.strip(),
                        "age": int(age),
                        "phone No.": int(phone),
                        "pin": int(pin),
                        "Account No.": new_account_no(),
                        "balance": 0,
                        "transactions": [],
                    }
                    data.append(record)
                    save_data(data)
                    st.success("Account opened. Save your account number — you need it to sign in.")
                    account_card(record)

# ----------------------------------------------------------------------------
# Pages: signed in
# ----------------------------------------------------------------------------
else:
    if page == "Dashboard":
        st.title(f"Welcome back, {acc['name'].split()[0]}")
        left, right = st.columns([1.1, 1], gap="large")
        with left:
            account_card(acc)
        with right:
            st.subheader("Recent activity")
            txns = acc.get("transactions", [])[-6:][::-1]
            if not txns:
                st.info("No transactions yet. Make a deposit to get started.")
            else:
                rows = ""
                for t in txns:
                    is_credit = t["type"] == "Deposit"
                    sign = "+" if is_credit else "−"
                    cls = "credit" if is_credit else "debit"
                    rows += (
                        f'<div class="txn"><div>{html.escape(t["type"])}'
                        f'<div class="t">{html.escape(t["time"])}</div></div>'
                        f'<div class="{cls}">{sign}{money(t["amount"])}</div></div>'
                    )
                st.markdown(f'<div class="panel">{rows}</div>', unsafe_allow_html=True)

    elif page in ("Deposit", "Withdraw"):
        is_dep = page == "Deposit"
        st.title(page)
        st.caption(f"Limit: {money(TXN_LIMIT)} per transaction. Balance: {money(acc['balance'])}")
        with st.form("txn"):
            amount = st.number_input("Amount (₹)", min_value=0, step=100, value=0)
            if st.form_submit_button("Deposit money" if is_dep else "Withdraw money"):
                if amount <= 0:
                    st.error("Enter an amount greater than 0.")
                elif amount > TXN_LIMIT:
                    st.error(f"The limit is {money(TXN_LIMIT)} per transaction.")
                elif not is_dep and amount > acc["balance"]:
                    st.error("Your balance is too low for this withdrawal.")
                else:
                    acc["balance"] += amount if is_dep else -amount
                    log_txn(acc, "Deposit" if is_dep else "Withdrawal", int(amount))
                    save_data(data)
                    st.success(f"{money(amount)} {'deposited' if is_dep else 'withdrawn'}. New balance: {money(acc['balance'])}")

    elif page == "My profile":
        st.title("My profile")
        st.caption("Account number and balance can't be changed. Leave a field blank to keep it as is.")
        details = {
            "Name": acc["name"],
            "Email": acc["email"],
            "Age": acc["age"],
            "Phone": acc["phone No."],
            "Account number": acc["Account No."],
        }
        rows = "".join(
            f'<div class="txn"><div class="t">{k}</div><div>{html.escape(str(v))}</div></div>'
            for k, v in details.items()
        )
        st.markdown(f'<div class="panel" style="max-width:520px">{rows}</div>', unsafe_allow_html=True)
        st.write("")
        with st.form("update"):
            st.subheader("Update details")
            c1, c2 = st.columns(2)
            n_name = c1.text_input("New name")
            n_email = c2.text_input("New email")
            n_phone = c1.text_input("New phone (10 digits)", max_chars=10)
            n_pin = c2.text_input("New 4-digit PIN", type="password", max_chars=4)
            if st.form_submit_button("Save changes"):
                if n_phone and not (n_phone.isdigit() and len(n_phone) == 10):
                    st.error("Phone number must be exactly 10 digits.")
                elif n_pin and not (n_pin.isdigit() and len(n_pin) == 4):
                    st.error("PIN must be exactly 4 digits.")
                elif n_email and "@" not in n_email:
                    st.error("Enter a valid email address.")
                else:
                    if n_name.strip():
                        acc["name"] = n_name.strip()
                    if n_email.strip():
                        acc["email"] = n_email.strip()
                    if n_phone:
                        acc["phone No."] = int(n_phone)
                    if n_pin:
                        acc["pin"] = int(n_pin)
                    save_data(data)
                    st.success("Details updated.")
                    st.rerun()

    elif page == "Close account":
        st.title("Close account")
        st.warning("This permanently deletes your account and its balance. It can't be undone.")
        with st.form("delete"):
            pin = st.text_input("Enter your PIN to confirm", type="password", max_chars=4)
            sure = st.checkbox("I understand and want to close my account")
            if st.form_submit_button("Close account"):
                if not sure:
                    st.error("Tick the box to confirm.")
                elif not find_account(data, acc["Account No."], pin):
                    st.error("PIN is incorrect.")
                else:
                    data.remove(acc)
                    save_data(data)
                    st.session_state.acc_no = None
                    st.rerun()
