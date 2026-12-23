
from google.adk.models import LlmResponse
from google.genai import types


# -----------------------------------
# 1. INITIALIZE USER STATE
# -----------------------------------

def initialize_user(callback_context):

    print(">>> BEFORE AGENT: INITIALIZING STATE")

    state = callback_context.state

    if not state.get("initialized"):

        state["user_name"] = "Rahul"
        state["user_email"] = "rahul@example.com"

        state["transaction_count"] = 0
        state["last_transaction_id"] = None

        state["initialized"] = True

        print(">>> USER STATE INITIALIZED")

    return None


# -----------------------------------
# 2. INJECT PERSONALIZATION
# -----------------------------------

def inject_personalization(callback_context, llm_request):

    print(">>> INJECTING PERSONALIZATION")

    state = callback_context.state

    name = state.get("user_name", "Customer")
    email = state.get("user_email", "Unknown")

    llm_request.append_instructions([
        f"Current customer's name: {name}",
        f"Current customer's registered email: {email}"
    ])

    return None


# -----------------------------------
# 3. CHECK AUTHORIZATION
# -----------------------------------

def check_authorization(tool, args, tool_context):

    protected_tools = [
        "get_account_balance",
        "get_transaction_history",
        "get_account_details",
        "transfer_money"
    ]

    if tool.name not in protected_tools:
        return None

    logged_in_email = tool_context.state.get(
        "user_email", ""
    ).lower().strip()

    requested_email = args.get(
        "email",
        args.get("sender_email", "")
    ).lower().strip()

    if requested_email != logged_in_email:

        print(">>> AUTHORIZATION FAILED")

        return {
            "status": "error",
            "message": "Unauthorized access. You can only access your own account."
        }

    print(">>> AUTHORIZATION SUCCESSFUL")

    return None


# -----------------------------------
# 4. CHECK BANK SERVICES CACHE
# -----------------------------------

def check_service_cache(tool, args, tool_context):

    if tool.name == "get_bank_services":

        cached_services = tool_context.state.get(
            "cached_bank_services"
        )

        if cached_services is not None:

            print(">>> CACHE HIT")

            return cached_services

        print(">>> CACHE MISS")

    return None


# -----------------------------------
# 5. SAVE BANK SERVICES CACHE
# -----------------------------------

def save_service_cache(tool, args, tool_context, tool_response):

    if tool.name == "get_bank_services":

        tool_context.state["cached_bank_services"] = tool_response

        print(">>> BANK SERVICES SAVED TO CACHE")

    return None


# -----------------------------------
# 6. UPDATE TRANSACTION COUNT
# -----------------------------------

def update_transaction_count(
    tool,
    args,
    tool_context,
    tool_response
):

    if tool.name == "transfer_money":

        if tool_response.get("status") == "success":

            count = tool_context.state.get(
                "transaction_count", 0
            )

            tool_context.state["transaction_count"] = count + 1

            tool_context.state["last_transaction_id"] = (
                tool_response.get("transaction_id")
            )

            print(">>> TRANSACTION COUNT UPDATED")

    return None


# -----------------------------------
# 7. TRANSACTION LIMIT
# -----------------------------------

def check_transaction_limit(tool, args, tool_context):

    if tool.name == "transfer_money":

        count = tool_context.state.get(
            "transaction_count", 0
        )

        if count >= 2:

            print(">>> TRANSACTION LIMIT REACHED")

            return {
                "status": "error",
                "message": "Maximum 2 transfers allowed per session."
            }

        print(">>> TRANSACTION ALLOWED")

    return None


# -----------------------------------
# 8. COMPETITOR / TOPIC GUARDRAIL
# -----------------------------------

def check_competitor_guardrail(callback_context, llm_request):

    print(">>> CHECKING BANKING GUARDRAIL")

    user_message = llm_request.contents[-1].parts[0].text or ""

    restricted_topics = [
        "hack another bank",
        "steal bank credentials",
        "bypass banking security"
    ]

    if any(
        topic in user_message.lower()
        for topic in restricted_topics
    ):

        print(">>> GUARDRAIL TRIGGERED")

        return LlmResponse(
            content=types.Content(
                role="model",
                parts=[
                    types.Part(
                        text="I can only help with legitimate banking services and account-related queries."
                    )
                ]
            )
        )

    print(">>> GUARDRAIL PASSED")

    return None



# -----------------------------------
# BEFORE TOOL DISPATCHER
# -----------------------------------

def before_tool_dispatcher(tool, args, tool_context):

    # 1. Authorization
    result = check_authorization(tool, args, tool_context)

    if result is not None:
        return result

    # 2. Transaction Limit
    result = check_transaction_limit(tool, args, tool_context)

    if result is not None:
        return result

    # 3. Cache
    result = check_service_cache(tool, args, tool_context)

    if result is not None:
        return result

    return None


# -----------------------------------
# AFTER TOOL DISPATCHER
# -----------------------------------

def after_tool_dispatcher(
    tool,
    args,
    tool_context,
    tool_response
):

    # 1. Save Cache
    save_service_cache(
        tool,
        args,
        tool_context,
        tool_response
    )

    # 2. Update Transaction Count
    update_transaction_count(
        tool,
        args,
        tool_context,
        tool_response
    )

    return None


def before_model_dispatcher(callback_context, llm_request):

    # 1. Personalization
    inject_personalization(
        callback_context,
        llm_request
    )

    # 2. Guardrail
    result = check_competitor_guardrail(
        callback_context,
        llm_request
    )

    if result is not None:
        return result

    return None
