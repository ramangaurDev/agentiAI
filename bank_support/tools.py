"""
Tools available to the agents.

Demonstrates tool integration — the agents can autonomously decide to invoke
these tools when they determine additional data is needed to answer a query.
"""

from langchain_core.tools import tool


# ── Simulated account database ──────────────────────────────────────────────
_MOCK_ACCOUNTS = {
    "ACC-1001": {
        "name": "Alice Johnson",
        "balance": 5_230.45,
        "status": "active",
        "plan": "premium",
        "last_transaction": "2026-03-01 — $120.00 at Amazon",
    },
    "ACC-1002": {
        "name": "Bob Smith",
        "balance": 870.10,
        "status": "active",
        "plan": "basic",
        "last_transaction": "2026-02-28 — $45.50 at Starbucks",
    },
    "ACC-1003": {
        "name": "Carol Lee",
        "balance": 0.00,
        "status": "frozen",
        "plan": "basic",
        "last_transaction": "2026-01-15 — $999.99 at Electronics Hub",
    },
}


@tool
def lookup_account(account_id: str) -> str:
    """Look up a customer's bank account details by account ID.

    Use this tool when a customer provides their account number and you need
    to retrieve balance, account status, plan type, or last transaction.
    Account IDs follow the pattern ACC-XXXX.

    Args:
        account_id: The customer account identifier (e.g. ACC-1001).
    """
    account_id = account_id.strip().upper()
    account = _MOCK_ACCOUNTS.get(account_id)
    if account is None:
        return (
            f"No account found for ID '{account_id}'. "
            "Please verify the account number and try again."
        )
    return (
        f"Account: {account_id}\n"
        f"  Name            : {account['name']}\n"
        f"  Balance          : ${account['balance']:,.2f}\n"
        f"  Status           : {account['status']}\n"
        f"  Plan             : {account['plan']}\n"
        f"  Last Transaction : {account['last_transaction']}"
    )


@tool
def check_system_status(service_name: str) -> str:
    """Check the operational status of a bank service or system.

    Use this tool when a customer reports issues with a specific banking
    service and you need to verify whether that service is currently
    operational.

    Args:
        service_name: Name of the service to check (e.g. 'mobile_app',
                      'online_banking', 'atm_network', 'card_payments').
    """
    # Simulated system status
    statuses = {
        "mobile_app": "Operational — no known issues.",
        "online_banking": "Operational — no known issues.",
        "atm_network": "Degraded — some ATMs in the downtown area are offline for maintenance until March 6.",
        "card_payments": "Operational — no known issues.",
    }
    service_name = service_name.strip().lower().replace(" ", "_")
    status = statuses.get(service_name)
    if status is None:
        available = ", ".join(statuses.keys())
        return (
            f"Unknown service '{service_name}'. "
            f"Available services to check: {available}"
        )
    return f"Service '{service_name}': {status}"


# Collect all tools that agents may use
ALL_TOOLS = [lookup_account, check_system_status]
