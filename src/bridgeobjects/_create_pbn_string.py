"""Processes to create a pbn event."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .board import Board

from ._file_constants import (
    PBN_CALL_CONVERSION,
    PBN_CONTENT_TEXT,
    PBN_CREATOR_TEXT,
    PBN_FORMAT_TEXT,
    PBN_VERSION_TEXT,
)
from .constants import RANKS, SEATS, SUIT_NAMES
from .event import Event

PBN_DATE_FORMAT = "%Y.%m.%d"


def create_pbn_event_list(events: list[Event], path: str = "") -> list[str]:
    """Create a list of strings for events in pbn format."""
    output = []
    output = _append_pbn_header()
    if path:
        if not path.is_file():
            output = _append_pbn_header()
        else:
            with open(path, "r") as pbn_file:
                for line in pbn_file:
                    line = line.replace("\n", "")
                    if len(line.replace(" ", "")) > 0 and line[1] != "%":
                        output = _append_pbn_header()
                        break
                contents = pbn_file.readlines()
                if len(contents) == 0:
                    output = _append_pbn_header()

    for event in events:
        output.extend(_create_pbn_event(event))
    return output


def _create_pbn_event(event: Event) -> list[str]:
    """Return an event as string in pbn format as a list."""
    # output = [f'[Event "{event.name}"]', f'[Site "{event.site}"]']
    # print(f"a {event=} {output}")
    # if event.date:
    #     event_date = event.date.strftime(PBN_DATE_FORMAT)
    #     output.append(f'[Date "{event_date}"]')
    # output.append('')
    output = []
    for board in event.boards:
        output.extend(_create_pbn_board_list(board, event))
    return output


def _append_pbn_header() -> list[str]:
    """Create a list containing the pbn file header."""
    return [
        PBN_VERSION_TEXT,
        PBN_FORMAT_TEXT,
        PBN_CONTENT_TEXT,
        PBN_CREATOR_TEXT,
        "",
    ]


def create_pbn_board(board: "Board") -> str:
    board_list = _create_pbn_board_list(board)
    return "\n".join(board_list)


def _create_pbn_board_list(board: "Board", event: Event = None) -> list[str]:
    """Return a board as a list of strings in pbn format."""
    mandatory_fields = {
        # Mandatory fields - in this order
        "Event": event,
        "Site": board.site,
        "Date": board.date.strftime(PBN_DATE_FORMAT),
        "Board": board.number,
        "West": board.west,
        "North": board.north,
        "East": board.east,
        "South": board.south,
        "Dealer": board.dealer,
        "Vulnerable": board.vulnerable.replace("Both", "All"),
        "Deal": f"{board.dealer}:{get_pbn_deal(board)}",
        "Scoring": "?",
        "Declarer": _question_from_null(board.contract.declarer),
        "Contract": _handle_contract(board),
        "Result": _question_from_null(board.result),
        "Auction": board.dealer,
        "Play": _create_pbn_play_section(board) if board.contract.declarer else "",
    }

    optional_fields = {
        # Optional fields - alphabetically
        "DealId": board.deal_id,
        "Description": board.description,
        # 'EventDate': board.event.date,
        # 'Generator': board.generator,
        # 'Tag': board.tag,
    }

    output = []
    for field, value in mandatory_fields.items():
        output.append(f'[{field} "{value}"]')
        if field == "Auction":
            output.append(_create_pbn_auction(board))
        if field == "Play":
            output.append(_create_pbn_play_section(board))

    output.extend(
        f'[{field} "{value}"]' for field, value in optional_fields.items() if value
    )
    output.append("")
    return output


def _handle_contract(board: "Board") -> str:
    if board.contract.declarer and board.contract.denomination:
        denomination = board.contract.denomination.name
        if result := board.optimum_result_table[board.contract.declarer][denomination]:
            board.result = result
    return _question_from_null(board.contract.call.name)


def _question_from_null(value: str) -> str:
    """Return a question mark if value is None or ''."""
    return value or "?"


def get_pbn_deal(board: "Board", delimiter: str = " ") -> str:
    """Return a board's hands as a string in pbn format."""
    hands_list = []
    if board.dealer not in SEATS:
        return []
    dealer_index = SEATS.index(board.dealer)
    for index in range(4):
        seat = (dealer_index + index) % 4
        hand = board.hands[seat]
        hand_list = []
        for suit_name in reversed(SUIT_NAMES):
            suit_cards = []
            for rank in reversed(RANKS[1:]):
                suit_cards.extend(
                    card.rank
                    for card in hand.cards
                    if card.name == "".join([rank, suit_name])
                )
            hand_list.append("".join(suit_cards))
        hands_list.append(".".join(hand_list))
    return delimiter.join(hands_list)


def _create_pbn_auction(board: "Board") -> list[str]:
    """Return an auction as a pbn list."""
    auction_list = []
    """
        See PBN Spec at https://tistis.nl/pbn/

            In import format the player in the Auction tag value need not be
            the dealer.  For example, the calls are given in a table
            of 4 columns with West in the first column.  In that case, each
            player before the dealer has a hyphen ("-") in the
            first auction line.

        In this case, the player will be the dealer
    """
    line = []
    for call in board.auction.calls:
        if call.name in PBN_CALL_CONVERSION:
            pbn_call = PBN_CALL_CONVERSION[call.name]
        else:
            pbn_call = call.name
        line.append(pbn_call)
        if len(line) == 4:
            auction_list.append(" ".join(list(line)))
            line = []
    auction_list.append(" ".join(list(line)))
    return "\n".join(auction_list)


def _create_pbn_play_section(board: "Board") -> list[str]:
    """Return board's tricks as a pbn list."""
    if not board.tricks:
        return []

    trick_list = []
    line = []
    for trick in board.tricks:
        if trick.leader:
            line = []
            for index, card in enumerate(trick.cards):
                if card:
                    line.append("".join([card.name[1], card.name[0]]))
                    if trick.note_keys[index]:
                        line.append(f"={trick.note_keys[index]}=")
                    if len(line) == 4:
                        trick_list.append(" ".join(list(line)))
                        line = []
            trick_list.append(" ".join(list(line)))
    return "\n".join(trick_list)


def _write_file(output: list[str], path: str, append: bool) -> bool:
    """Write the list 'output' to a text file defined by path."""
    if not path.is_file():
        with open(path, "w") as f_clear_pbn_file:
            f_clear_pbn_file.write("")
    try:
        mode = "a" if append else "w"
        with open(path, mode) as f_pbn_file:
            f_pbn_file.write("\n".join(output))
        return True
    except FileNotFoundError as error:
        error_text = f"invalid file path: {path}. File not written"
        raise FileNotFoundError(error_text) from error
    return False
