
# Harbor Bank

A simple banking app built with Python and Streamlit. Open an account, deposit and withdraw money, view your transaction history, and manage your profile, all from a clean web interface.

Accounts are stored locally in a JSON file, so there is no database to set up.

## Features

- **Open an account** with name, email, age, phone number and a 4-digit PIN (18+ only)
- **Sign in** with your account number and PIN
- **Dashboard** with a bank-card-style view of your balance and recent activity
- **Deposit and withdraw** money with a limit of ₹10,000 per transaction
- **Update your profile** (name, email, phone, PIN)
- **Close your account** after confirming with your PIN
- Input validation with clear error messages

## Getting started

### Requirements

- Python 3.9 or newer
- [Streamlit](https://my-bank-37chpjasw6fzqlbhqxjxha.streamlit.app/)

### Install and run

```bash
# 1. Clone the repository
git clone https://github.com/dwivedikanha09-alt/My-Bank
cd harbor-bank

# 2. Install Streamlit
pip install streamlit

# 3. Start the app
streamlit run app.py
```

The app opens in your browser at `http://localhost:8501`.

## Project structure

```
harbor-bank/
├── app.py            # Streamlit web app
├── main.py           # Original command-line version
├── database.json     # Account data (created automatically, not tracked by git)
├── .streamlit/       # Theme settings (created automatically)
└── .gitignore
```

`database.json` is created the first time you open an account. It is listed in `.gitignore` so personal data is never pushed to GitHub.

## How it works

Each account is saved in `database.json` with this structure:

```json
{
    "name": "Asha Sharma",
    "email": "asha@example.com",
    "age": 24,
    "phone No.": 9876543210,
    "pin": 1234,
    "Account No.": "a4B7c2D9e",
    "balance": 2500,
    "transactions": [
        {"type": "Deposit", "amount": 2500, "time": "03 Dec 2026, 10:15 PM"}
    ]
}
```

## Limitations

This is a learning project, not production banking software.

- PINs are stored as plain numbers in the JSON file. For real use, hash them with something like `bcrypt`.
- Data is stored in a local file, so it does not suit multiple users at the same time.
- There is no account lockout after wrong PIN attempts.

## Ideas for next steps

- Hash PINs
- Transfer money between accounts
- Download a statement as CSV or PDF
- Switch from JSON to SQLite

