from typing import TYPE_CHECKING

from bridgeobjects._create_pbn_string import get_pbn_hands_str
from bridgeobjects._file_constants import (
    PBN_VULNERABILITY_CONVERSION,
    RBN_CREATOR_TEXT,
    RBN_VERSION_TEXT,
)
from bridgeobjects.event import Event

if TYPE_CHECKING:
    from bridgeobjects.board import Board


def create_rbn_list(events: list[Event]) -> list[str]:
    """Create a list of strings for events in rbn format."""
    output = [RBN_VERSION_TEXT, RBN_CREATOR_TEXT]
    for event in events:
        output.extend(_create_rbn_event(event))
    return output


def _create_rbn_event(event: Event) -> list[str]:
    """Return an event as string in rbn format as a list."""
    output = [f"E {event.name}", f"L {event.site}"]
    if event.date:
        event_date = event.date.strftime("%Y%m%d")
        output.append(f"D {event_date}")
    output.append(f"M {_question_from_null(event.scoring_method)}")
    for board in event.boards:
        output.extend(_create_rbn_board(board))
    return output


def _create_rbn_board(board: "Board") -> list[str]:
    """Return a board as a list of strings in pbn format."""
    output = [f"B {board.number}"]

    if names := _create_rbn_names(board):
        output.append(f"N {names}")

    # hands
    deal = get_pbn_hands_str(board, ":")
    output.append(f"H {board.dealer}:{deal}")

    # auction
    vulnerable = PBN_VULNERABILITY_CONVERSION[board.vulnerable]
    output.append(f"A {board.dealer}{vulnerable}:")

    # contract
    board_contract = _question_from_null(board.contract.name)
    board_declarer = _question_from_null(board.declarer)
    contract = f"{board_contract}:{board_declarer}"
    if contract != "?:?":
        output.append(f"C {contract}")

    # result
    result = _question_from_null(board.result)
    if result != "?":
        output.append("[R result")
    output.append("")
    return output


def _create_rbn_names(board: "Board") -> str:
    """Return the boards players in rbn format."""
    names = f"{board.north}+{board.south}:{board.west}+{board.east}"
    if names == "+:+":
        names = ""
    if names[:3] == "+:":
        names = names.replace("+:", ";")
    if names[-3:] == ":+":
        names = names.replace(":+", ";")
    return names


def _question_from_null(value: str) -> str:
    """Return a question mark if value is None or ''."""
    return value or "?"
