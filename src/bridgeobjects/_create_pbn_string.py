"""Processes to create a pbn event."""

from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from bridgeobjects.board import Board

from bridgeobjects._file_constants import (
    PBN_CALL_CONVERSION,
    PBN_CONTENT_TEXT,
    PBN_CREATOR_TEXT,
    PBN_FORMAT_TEXT,
    PBN_VERSION_TEXT,
)
from bridgeobjects.constants import PBN_FILE_HEADER, PBN_STRING_FIELDS, SEATS
from bridgeobjects.event import Event

if TYPE_CHECKING:
    from bridgeobjects.board import Board


def create_pbn_event_list(events: list[Event], path: Path | str = "") -> list[str]:
    """Create a list of strings for events in pbn format."""
    output = []
    output = PBN_FILE_HEADER
    if path:
        if not path.is_file():
            return PBN_FILE_HEADER
        with open(path, "r") as pbn_file:
            for line in pbn_file:
                line = line.replace("\n", "")
                if len(line.strip()) > 0 and line[0] != "%":
                    output = PBN_FILE_HEADER
                    break
            contents = pbn_file.readlines()
            if len(contents) == 0:
                output = PBN_FILE_HEADER

    for event in events:
        output.extend(_create_pbn_event(event))
    return output


def _create_pbn_event(event: Event) -> str:
    """Return an event as  a list of strings in pbn format."""
    output = PBN_FILE_HEADER
    for board in event.boards:
        output.extend(_build_pbn_output(board, event.name))
    return "\n".join(output)


def PBN_FILE_HEADER() -> list[str]:
    """Create a list containing the pbn file header."""
    return [
        PBN_VERSION_TEXT,
        PBN_FORMAT_TEXT,
        PBN_CONTENT_TEXT,
        PBN_CREATOR_TEXT,
        "",
    ]


def create_pbn_board(board: "Board") -> str:
    return _build_pbn_output(board)
    # board_list = _create_pbn_board_list(board)
    # return "\n".join(board_list)


def _build_pbn_output(board: "Board", event: str = "") -> str:
    output = []
    for key, field in PBN_STRING_FIELDS.items():
        # Has to come before the hasattr check
        if key == "Event" and event:
            output.append(f'[{key} "{event}"]')
            continue
        if key == "Deal" and board.hands:
            output.append(f'[{key} "{_get_deal(board)}"]')
            continue
        if not hasattr(board, field):
            continue
        value = getattr(board, field)
        if not value:
            continue
        if key == "Contract":
            value = board.contract.name
        output.append(f'[{key} "{value}"]')

    if board.auction.calls:
        output.extend(_get_auction(board))

    if board.tricks and board.tricks[0].cards:
        output.extend(_get_play(board))
    return "\n".join(output)


def _get_auction(board: "Board") -> list[str]:
    auction = [f'[Auction "{board.dealer}"]']
    calls = []
    for call in board.auction.calls:
        call_name = call.name
        if call_name in PBN_CALL_CONVERSION:
            call_name = PBN_CALL_CONVERSION[call_name]
        calls.append(call_name)
        if len(calls) == 4:
            auction.append(" ".join(calls))
            calls = []

    auction.append(" ".join(calls))
    return auction


def _get_play(board: "Board") -> list[str]:
    play = [f'[Play "{board.declarer}"]']
    cards: list[str] = []
    for trick in board.tricks:
        for card in trick.cards:
            card_name = card.name[1] + card.name[0]
            cards.append(card_name)
        if len(cards) == 4:
            play.append(" ".join(cards))
            cards = []
    play.append(" ".join(cards))
    return play


def _get_deal(board: "Board") -> str:
    hands_str = f"{board.dealer}:{get_pbn_hands_str(board)}"
    return hands_str


def get_pbn_hands_str(board: "Board", delimiter: str = " ") -> str:
    dealer_index = SEATS.index(board.dealer)
    hands_str = ""
    for index in range(4):
        hand_index = (dealer_index + index) % 4
        hands_str += f"{board.hands[hand_index].pbn_string}{delimiter}"
    return hands_str.strip(delimiter)
