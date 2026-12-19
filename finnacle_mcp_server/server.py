"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.

class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims. No fields: the tool takes no input."""
    pass


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get my expense claims.

    This tool takes no input. It returns a JSON list of all expense claims for the
    employee who is asking, sorted by expense_date newest first (most recent expenses first).

    Each claim has these fields:
    - claim_id: the claim's unique ID (for example "EXP-0033")
    - employee_id: the employee who made the claim (for example "E017")
    - expense_date: the date of the expense in YYYY-MM-DD format (for example "2026-12-07")
    - vendor: the vendor or merchant name (for example "The Bay Leaf")
    - category: the expense category (for example "meal", "local_conveyance", "client_entertainment")
    - amount: the amount in rupees as an integer (for example 4200 means ₹4200)
    - status: the claim status (for example "pending", "approved")
    - decided_by: who approved or rejected the claim, or null if still pending
    - submitted_on: the date the claim was submitted in YYYY-MM-DD format

    If the employee has no claims, returns an empty list [].
    """
    asker = asker_id_from(ctx)
    if asker is None:
        raise ValueError("asker_id is required")
    
    logger.info("get_my_expense_claims called by %s", asker)
    
    # Read the expense claims CSV
    project_folder = Path(__file__).parent.parent
    csv_path = project_folder / "data" / "expense_claims.csv"
    
    claims = []
    try:
        with open(csv_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Filter: only include claims for the asker
                if row["employee_id"] == asker:
                    # Transform the row
                    claim = {
                        "claim_id": row["claim_id"],
                        "employee_id": row["employee_id"],
                        "expense_date": row["expense_date"],
                        "vendor": row["vendor"],
                        "category": row["category"],
                        "amount": int(row["amount"]),  # Convert to integer
                        "status": row["status"],
                        "decided_by": row["decided_by"] if row["decided_by"] else None,  # Empty string becomes None
                        "submitted_on": row["submitted_on"],
                    }
                    claims.append(claim)
    except FileNotFoundError:
        # If the CSV doesn't exist, return empty list
        logger.warning("expense_claims.csv not found at %s", csv_path)
        return json.dumps([])
    
    # Sort by expense_date, newest first (descending)
    claims.sort(key=lambda c: c["expense_date"], reverse=True)
    
    return json.dumps(claims, ensure_ascii=False)
