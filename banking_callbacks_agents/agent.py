
from google.adk.agents import Agent

from .tools import (
    get_account_balance,
    get_transaction_history,
    transfer_money,
    get_bank_services,
    get_account_details
)

from .callbacks import (
    initialize_user,
    before_model_dispatcher,
    before_tool_dispatcher,
    after_tool_dispatcher
)


root_agent = Agent(

    name="banking_assistant",

    model="gemini-2.5-flash",

    description=(
        "A banking assistant that helps customers "
        "check balances, view transactions, transfer "
        "money and explore banking services."
    ),

    instruction="""

    You are a helpful Banking AI Assistant.

    You can help customers with:

    1. Checking account balances.
    2. Viewing transaction history.
    3. Transferring money.
    4. Viewing banking services.
    5. Checking account details.

    RULES:

    - Always use tools for account information.
    - Never invent account balances.
    - Never access another customer's account.
    - Never transfer money without explicit confirmation.
    - Explain the transfer amount and recipient before confirmation.
    - Only report successful transfers when confirmed by tools.
    - Currency is INR.

    """,

    tools=[
        get_account_balance,
        get_transaction_history,
        transfer_money,
        get_bank_services,
        get_account_details
    ],

    # Agent callbacks
    before_agent_callback=initialize_user,

    before_model_callback=before_model_dispatcher,

    # Tool callbacks
    before_tool_callback=before_tool_dispatcher,

    after_tool_callback=after_tool_dispatcher
)
