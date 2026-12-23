
from google.adk.tools import ToolContext


# -----------------------------------
# MOCK DATABASE
# -----------------------------------

ACCOUNTS = {
    "rahul@example.com": {
        "account_id": "ACC101",
        "name": "Rahul",
        "balance": 50000,
        "account_type": "Savings",
        "transactions": [
            {
                "id": "TXN101",
                "type": "Credit",
                "amount": 10000,
                "description": "Salary",
                "date": "20 December 2026"
            },
            {
                "id": "TXN102",
                "type": "Debit",
                "amount": 2000,
                "description": "Shopping",
                "date": "21 December 2026"
            }
        ]
    },

    "priya@example.com": {
        "account_id": "ACC102",
        "name": "Priya",
        "balance": 35000,
        "account_type": "Savings",
        "transactions": []
    },

    "amit@example.com": {
        "account_id": "ACC103",
        "name": "Amit",
        "balance": 75000,
        "account_type": "Current",
        "transactions": []
    }
}


BANK_SERVICES = [
    "Savings Account",
    "Current Account",
    "Fixed Deposit",
    "Recurring Deposit",
    "Personal Loan",
    "Home Loan",
    "Debit Card",
    "Credit Card"
]


# -----------------------------------
# TOOL 1: CHECK ACCOUNT BALANCE
# -----------------------------------

def get_account_balance(
    email: str,
    tool_context: ToolContext
) -> dict:

    print(">>> BALANCE TOOL EXECUTED")

    email = email.lower().strip()

    account = ACCOUNTS.get(email)

    if not account:
        return {
            "status": "not_found",
            "message": "Account not found."
        }

    return {
        "status": "success",
        "account_id": account["account_id"],
        "account_holder": account["name"],
        "balance": account["balance"],
        "currency": "INR"
    }


# -----------------------------------
# TOOL 2: GET TRANSACTION HISTORY
# -----------------------------------

def get_transaction_history(
    email: str,
    tool_context: ToolContext
) -> dict:

    print(">>> TRANSACTION HISTORY TOOL EXECUTED")

    email = email.lower().strip()

    account = ACCOUNTS.get(email)

    if not account:
        return {
            "status": "not_found",
            "message": "Account not found."
        }

    return {
        "status": "success",
        "account_holder": account["name"],
        "total_transactions": len(account["transactions"]),
        "transactions": account["transactions"]
    }


# -----------------------------------
# TOOL 3: TRANSFER MONEY
# -----------------------------------

def transfer_money(
    sender_email: str,
    receiver_email: str,
    amount: int,
    tool_context: ToolContext
) -> dict:

    print(">>> TRANSFER MONEY TOOL EXECUTED")

    sender_email = sender_email.lower().strip()
    receiver_email = receiver_email.lower().strip()

    if sender_email not in ACCOUNTS:
        return {
            "status": "not_found",
            "message": "Sender account not found."
        }

    if receiver_email not in ACCOUNTS:
        return {
            "status": "not_found",
            "message": "Receiver account not found."
        }

    if sender_email == receiver_email:
        return {
            "status": "error",
            "message": "Cannot transfer money to the same account."
        }

    if amount <= 0:
        return {
            "status": "error",
            "message": "Amount must be greater than zero."
        }

    sender = ACCOUNTS[sender_email]
    receiver = ACCOUNTS[receiver_email]

    if sender["balance"] < amount:
        return {
            "status": "error",
            "message": "Insufficient account balance."
        }

    sender["balance"] -= amount
    receiver["balance"] += amount

    transaction_id = f"TXN{len(sender['transactions']) + 103}"

    sender["transactions"].append({
        "id": transaction_id,
        "type": "Debit",
        "amount": amount,
        "description": f"Transfer to {receiver['name']}",
        "date": "23 December 2026"
    })

    receiver["transactions"].append({
        "id": transaction_id,
        "type": "Credit",
        "amount": amount,
        "description": f"Transfer from {sender['name']}",
        "date": "23 December 2026"
    })

    tool_context.state["last_transaction_id"] = transaction_id

    return {
        "status": "success",
        "transaction_id": transaction_id,
        "sender": sender["name"],
        "receiver": receiver["name"],
        "amount": amount,
        "message": "Transfer completed successfully."
    }


# -----------------------------------
# TOOL 4: GET BANK SERVICES
# -----------------------------------

def get_bank_services() -> dict:

    print(">>> BANK SERVICES TOOL EXECUTED")

    return {
        "status": "success",
        "total_services": len(BANK_SERVICES),
        "services": BANK_SERVICES
    }


# -----------------------------------
# TOOL 5: GET ACCOUNT DETAILS
# -----------------------------------

def get_account_details(
    email: str,
    tool_context: ToolContext
) -> dict:

    print(">>> ACCOUNT DETAILS TOOL EXECUTED")

    email = email.lower().strip()

    account = ACCOUNTS.get(email)

    if not account:
        return {
            "status": "not_found",
            "message": "Account not found."
        }

    return {
        "status": "success",
        "account_id": account["account_id"],
        "name": account["name"],
        "account_type": account["account_type"],
        "email": email
    }
