
from pydantic import BaseModel, Field
from langchain.tools import tool


from datetime import datetime
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")

SUPPORTED_FORMATS = [
    "%d-%b-%Y",      # 15-Jun-2026
    "%d/%m/%Y",      # 15/06/2026
    "%d-%m-%Y",      # 15-06-2026
    "%Y-%m-%d",      # 2026-06-15
    "%d %b %Y",      # 15 Jun 2026
    "%d %B %Y",      # 15 June 2026
]


def _parse_date(date_str: str) -> datetime:
    """
    Parse tender deadline using supported formats.
    """

    value = date_str.strip()

    for fmt in SUPPORTED_FORMATS:
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            continue

    raise ValueError(
        f"Unsupported date format: {date_str}"
    )



# @tool("Get Current Context", description="Get current IST date/time context.")
def get_current_context() -> dict :
    """
    Returns current IST date/time context.
    """

    now = datetime.now(IST)

    return {
        "current_date": now.strftime(
            "%Y-%m-%d"
        ),
        "current_time": now.strftime(
            "%H:%M:%S IST"
        ),
        "current_datetime": now.strftime(
            "%Y-%m-%d %H:%M:%S IST"
        ),
        "timezone": "Asia/Kolkata",
    }

class ValidateDeadlineArgs(BaseModel):
    date_str: str = Field(..., description="The tender deadline date as a string.")

# @tool("Validate Deadline", description="Validate tender deadline and determine urgency.", args_schema=ValidateDeadlineArgs)
def validate_deadline(args: ValidateDeadlineArgs) -> dict:
    """
    Validate tender deadline and determine urgency.
    """
    deadline = _parse_date(args.date_str)

    now = datetime.now(IST)

    deadline_ist = deadline.replace(
        tzinfo=IST,
        hour=23,
        minute=59,
        second=59,
    )

    remaining_seconds = (
        deadline_ist - now
    ).total_seconds()

    days_remaining = int(
        remaining_seconds // 86400
    )

    hours_remaining = int(
        (remaining_seconds % 86400) // 3600
    )

    is_active = remaining_seconds >= 0

    if not is_active:
        urgency = "expired"
    elif remaining_seconds < 72 * 3600:
        urgency = "urgent"
    elif remaining_seconds < 7 * 86400:
        urgency = "closing_soon"
    else:
        urgency = "active"

    return {
        "is_active": is_active,
        "days_remaining": max(
            days_remaining,
            0,
        ),
        "hours_remaining": max(
            hours_remaining,
            0,
        ),
        "urgency": urgency,
        "deadline": deadline.strftime(
            "%Y-%m-%d"
        ),
    }






