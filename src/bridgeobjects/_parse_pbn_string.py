"""Helper functions for parsing pbn strings."""

import re

from dateutil import parser

from bridgeobjects.auction import Auction
from bridgeobjects.board import Board
from bridgeobjects.call import Call
from bridgeobjects.card import Card
from bridgeobjects.constants import PBN_STRING_FIELDS, SEATS
from bridgeobjects.contract import Contract
from bridgeobjects.event import Event
from bridgeobjects.hand import Hand
from bridgeobjects.trick import Trick

TAG_PATTERN = re.compile(r'^\[(\w+)\s+"(.*)"\]$')

PBN_CALL_CONVERSION = {
    "P": "Pass",
    "D": "X",
    "R": "XX",
    "A": "AP",
    "Pass": "P",
    "X": "D",
    "XX": "R",
    "AP": "A",
}
HEADER_TAGS = ("Event", "Site", "Date")
BOARD_START_TAGS = (*HEADER_TAGS, "Board")
SECTION_TAGS = ("Auction", "Play", "Note", "OptimumResultTable")


def parse_pbn(pbn_strs: str) -> list[Event]:
    """Populate bridgeobjects objects from a list of pbn strings and
    return a list of events."""
    event_store = {}
    events = []
    boards = _parse_pbn_list(pbn_strs)
    for board in boards:
        board = _create_board_from_pbn(board)
        if board.event not in event_store:
            event = Event(board.event)
            event_store[board.event] = event
            events.append(event)
        event.boards.append(board)
        event.site = board.site
        if board.date:
            event.date = board.date
    return events


def _parse_pbn_list(pbn_strs: list[str]) -> list[dict]:
    """Parse a list of pbn string into a list of board dictionaries."""
    boards: list[dict] = []
    current_board: dict = {}
    current_section = None

    for pbn_str in pbn_strs:
        line = pbn_str.strip()
        if not line or line.startswith("%"):
            continue

        match = TAG_PATTERN.match(line)
        if match:
            tag, value = match.groups()
            if tag in BOARD_START_TAGS and "Board" in current_board:
                boards.append(current_board)
                current_board = _next_board(current_board, tag)
            current_board[tag] = value
            current_section = tag if tag in SECTION_TAGS else None
        elif current_section:
            key = f"{current_section}_data"
            current_board.setdefault(key, []).append(line)

    if current_board:
        boards.append(current_board)
    return boards


def _next_board(previous: dict, start_tag: str) -> dict:
    """Return the starting dict for a new board.

    If the board begins at its own Event/Site/Date tags, start afresh.
    If it begins at Board, the headers were given once, so carry them over.
    """
    if start_tag != "Board":
        return {}
    return {tag: previous[tag] for tag in HEADER_TAGS if tag in previous}


def _create_board_from_pbn(data: dict) -> Board:
    board = Board()
    board.contract = Contract()
    for key, value in data.items():
        if value == "?":
            continue

        if key == "Deal":
            board.hands = _get_hands(value)

        elif key == "Contract":
            contract = value
            board.contract = Contract(contract)

        elif key == "Auction" and value:
            board.auction = _get_auction(data.get("Auction_data", []))
            board.auction.first_caller = board.declarer

        elif key == "Play" and value:
            board.tricks = _get_play(
                data.get("Play_data", []),
                board.contract.trump_suit,
                board.declarer,
            )

        elif key in PBN_STRING_FIELDS and value:
            if key == "Date":
                value = parser.parse(value, dayfirst=True).date()
            setattr(board, PBN_STRING_FIELDS[key], value)
    return board


def _get_hands(deal_str: str) -> dict[object, Hand]:
    """Return a list of hands from a pbn deal string."""
    hands: dict[object, Hand] = {}
    if not deal_str:
        return hands

    raw_hands = deal_str[2:].split(" ")
    first_seat = SEATS.index(deal_str[0])
    for index, card_list in enumerate(raw_hands):
        seat_index = (first_seat + index) % 4
        seat_name = SEATS[seat_index]
        hand = Hand(card_list)
        hands[seat_index] = hand
        hands[seat_name] = hand
    return hands


def _get_auction(auction_data: list[str]) -> Auction:
    """Return a list of auction strings from a pbn auction string."""
    auction = Auction()
    for line in auction_data:
        calls = line.split(" ")
        for call in calls:
            if call == "A":
                all_pass = [Call("P") for _ in range(4)]
                auction.calls.extend(all_pass)
                break
            if call in PBN_CALL_CONVERSION:
                call = PBN_CALL_CONVERSION[call]
            auction.calls.append(Call(call))
    return auction


def _get_play(
    play_data: list[str], trump_suit: str = "", declarer: str = ""
) -> list[Trick]:
    """Return a list of play strings from a pbn play string."""
    if not declarer:
        return []
    tricks = []
    next_trick_leader = SEATS[(SEATS.index(declarer) + 1) % 4]
    for line in play_data:
        trick = _get_trick(line, next_trick_leader, trump_suit)
        if len(trick.cards) == 4:
            next_trick_leader = trick.winner

        tricks.append(trick)
    return tricks


def _get_trick(line: str, next_trick_leader: str, trump_suit: str) -> Trick:
    cards = line.split(" ")
    trick = Trick()
    trick.leader = next_trick_leader
    for card in cards:
        trick.cards.append(Card(card))
    if len(trick.cards) == 4:
        trick.complete(trump_suit)
    return trick
