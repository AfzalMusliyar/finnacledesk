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


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims: no fields (the tool takes no input)."""
    pass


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


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.

    This tool takes no input. It returns the claims of the employee making the request,
    identified by the system (not by the AI model).

    Returns: A JSON list of expense claim objects, newest first by expense_date. Each claim has:
    - claim_id: string (e.g. "EXP-0033")
    - employee_id: string (e.g. "E017")
    - expense_date: string in YYYY-MM-DD format (when the expense occurred)
    - vendor: string (where the money was spent)
    - category: string (e.g. "meal", "local_conveyance", "client_entertainment")
    - amount: number (amount in rupees)
    - status: string (e.g. "approved", "pending", "rejected")
    - decided_by: string (who approved/rejected it, empty if pending)
    - submitted_on: string in YYYY-MM-DD format (when the claim was submitted)

    If the employee has no claims, returns an empty list [].
    """
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    logger.info("get_my_expense_claims called by %s", asker_id)

    if asker_id is None:
        raise ValueError("No asker_id in request meta")

    # Read the CSV file
    claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    with open(claims_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        all_claims = list(reader)

    # Filter claims for the asker
    my_claims = [claim for claim in all_claims if claim["employee_id"] == asker_id]

    # Sort by expense_date, newest first
    my_claims.sort(key=lambda c: c["expense_date"], reverse=True)

    # Build the JSON response with amount as a number
    result = []
    for claim in my_claims:
        result.append({
            "claim_id": claim["claim_id"],
            "employee_id": claim["employee_id"],
            "expense_date": claim["expense_date"],
            "vendor": claim["vendor"],
            "category": claim["category"],
            "amount": float(claim["amount"]),
            "status": claim["status"],
            "decided_by": claim["decided_by"],
            "submitted_on": claim["submitted_on"],
        })

    return json.dumps(result, ensure_ascii=False)

