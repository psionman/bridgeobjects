"""Helper functions for parsing pbn strings."""

import re
from dataclasses import dataclass
from datetime import date, datetime

from ._file_constants import PBN_CALL_CONVERSION
from .auction import Auction
from .board import Board
from .call import Call
from .constants import CALLS, SEATS, VULNERABLE
from .contract import Contract
from .event import Event
from .hand import Hand

TODAY = datetime.now().strftime("%Y%m%D")


def parse_pbn(file_lines: list[str]) -> list[Event]:
    """Populate bridgeobjects objects from a pbn file."""
    return PbnFile(file_lines).events


@dataclass
class PbnBoard:
    def __init__(self) -> None:
        self.event: str = ""
        self.event_name: str = ""
        self.site: str = ""
        self.date: str = ""
        self.board: str = ""
        self.west: str = ""
        self.north: str = ""
        self.east: str = ""
        self.south: str = ""
        self.dealer: str = ""
        self.vulnerable: str = ""
        self.deal: str = ""
        self.scoring: str = ""
        self.declarer: str = ""
        self.contract: str = ""
        self.result: str = ""

        self.tag: str = ""
        self.number: str = ""
        self.deal_id: str = ""
        self.description: str = ""
        self.french_mp: str = ""
        self.generator: str = ""
        self.hidden: str = ""
        self.room: str = ""
        self.termination: str = ""
        self.score: str = ""
        self.event_date: str = ""

        self.auction: list = []
        self.auction_notes: list = []
        self.play: list = []
        self.play_notes: list = []


class PbnFile:
    def __init__(self, lines: list) -> None:
        self.pbn_board = PbnBoard()
        self.events = []
        self.events_holder = {}
        self.current_event_name = ""
        self.pbn_boards = []
        self.event_number = 0
        self.string_fields = self._get_string_fields()
        self._set_state()
        # self.auction = []
        # self.play = []

        # Execute

        self._parse_file_lines(lines)
        self._build_events()

    def _get_string_fields(self) -> dict:
        return {
            "Event": "event_name",
            "Site": "site",
            "Date": "date",
            "Board": "board",
            "West": "west",
            "North": "north",
            "East": "east",
            "South": "south",
            "Dealer": "dealer",
            "Vulnerable": "vulnerable",
            "Deal": "deal",
            "Scoring": "scoring",
            "Declarer": "declarer",
            "Contract": "contract",
            "Result": "result",
            "DealId": "deal_id",
            "Description": "description",
            "EventDate": "event_date",
            "Generator": "generator",
            "Tag": "tag",
            # 'FrenchMP': 'french_mp',
            # 'Hidden': 'hidden',
            # 'Room': 'room',
            # 'Termination': 'termination',
        }

    def _set_state(self, activate: str = "") -> None:
        states = {
            "Auction": "auction_state",
            "Play": "play_state",
            "Board": "board_state",
            "Result": "result_table",
        }
        for key, state in states.items():
            setattr(self, state, False)
            if key == activate:
                setattr(self, state, True)

    def _parse_file_lines(self, lines: list) -> None:
        for line in lines:
            if not line or line.startswith("%"):  # Comments
                continue

            if line.startswith("["):
                (tag, value) = self._parse_pbn_line(line)

            self._parse_line(tag, value, line)

    def _parse_line(self, tag: str, value: str, line: str) -> None:
        if tag == "Event":
            self.pbn_board = PbnBoard()
            self.pbn_boards.append(self.pbn_board)

            self.event_name = value
            setattr(self.pbn_board, self.string_fields[tag], value)

        elif tag == "Board":
            if self.pbn_board not in self.pbn_boards:
                self.pbn_boards.append(self.pbn_board)
            self.pbn_board.number = value
            self.pbn_board.auction = []
            self.pbn_board.auction_notes = []
            self.pbn_board.play = []
            self.pbn_board.play_notes = []

        elif tag in self.string_fields:
            setattr(self.pbn_board, self.string_fields[tag], value)

        elif tag in {"Auction", "Play"}:
            self._set_state(tag)

        if self.auction_state:
            if tag != "Note":
                self.pbn_board.auction.append(line)
            else:
                self.pbn_board.auction_notes.append(value)

        if self.play_state:
            if tag != "Note":
                self.pbn_board.play.append(line)
            else:
                self.pbn_board.play_notes.append(value)

    def _build_events(self):
        for pbn_board in self.pbn_boards:
            event = self._get_event(pbn_board)
            if event not in self.events:
                self.events.append(event)

            if not pbn_board.deal_id:
                pbn_board.deal_id = f"{event.id}:{len(event.boards) + 1}"

            board = self._build_board(pbn_board)
            board.event = event
            event.site = board.site
            board.contract.declarer = board.declarer  # not used
            board.auction = self._get_auction(pbn_board)
            event.boards.append(board)

    def _get_event(self, pbn_board: PbnBoard) -> Event:
        event_name = self._get_event_name(pbn_board.event_name)

        if event_name in self.events_holder:
            return self.events_holder[event_name]

        event = Event(event_name)
        event.date = self._get_date(pbn_board)
        self.events_holder[event_name] = event
        self.events.append(event)
        return event

    def _get_event_name(self, event_name: str) -> str:
        if event_name:
            self.current_event_name = ""
            return event_name

        if self.current_event_name:
            return self.current_event_name

        self.event_number += 1
        self.current_event_name = f"{TODAY} - {self.event_number}"
        return self.current_event_name

    def _build_board(self, pbn_board: PbnBoard) -> Board:
        board = Board()

        # self._print_details()
        board.number = pbn_board.number
        board.deal_id = pbn_board.deal_id
        board.site = pbn_board.site
        board.date = self._get_date(pbn_board)
        board.west = pbn_board.west
        board.north = pbn_board.north
        board.east = pbn_board.east
        board.south = pbn_board.south
        board.dealer = pbn_board.dealer
        board.vulnerable = (
            pbn_board.vulnerable if pbn_board.vulnerable in VULNERABLE else "None"
        )
        board.hands = self._get_deal(pbn_board)
        board.scoring_method = pbn_board.scoring
        board.contract = self._contract_handler(board, pbn_board)
        board.contract.declarer = pbn_board.declarer
        board.description = pbn_board.description
        return board

    def _print_details(self) -> None:
        for tag, attr in self._get_string_fields().items():
            print(tag, getattr(self, attr))

    @staticmethod
    def _parse_pbn_line(line: str) -> tuple[str, str]:
        """Return the tag and value from a pbn text line."""
        # example pbn line: [Vulnerable "None"]
        line = line.strip()
        space_at = line.find(" ")
        tag = line[1:space_at]
        value = line[space_at + 1 :]
        value = value[:-1]
        value = value.replace('"', "")
        return (tag, value)

    def _contract_handler(self, board: Board, pbn_board: PbnBoard) -> Contract:
        value = pbn_board.contract
        contract = Contract()
        if not value or value == "?":
            return contract

        if value.endswith("XX"):
            value = value.replace("XX", "R")
        elif value.endswith("X"):
            value = value.replace("X", "D")
        contract.name = value
        return contract

    def parse_date(self, value: str) -> date:
        """Return a datetime date object from a pbn date string."""
        # example date value: 2018.02.26
        match = re.fullmatch(r"(\d{4})\.(\d{2})\.(\d{2})", value)
        if not match:
            return None
        try:
            return date(*map(int, match.groups()))
        except ValueError:
            return None

    def _get_date(self, pbn_board: PbnBoard) -> date:
        """Return the Date tag, else EventDate, else today's date."""
        return (
            self.parse_date(pbn_board.date)
            or self.parse_date(pbn_board.event_date)
            or date.today()
        )

    def _get_deal(self, pbn_board: PbnBoard) -> dict[object, Hand]:
        """Return a list of hands from a pbn deal string."""
        # example deal value:
        # N:K87.Q642.AJ6.K73 T5.85.Q752.Q6542 AQJ96.73.T843.JT 432.AKJT9.K9.A98
        hands: dict[object, Hand] = {}
        # Assign hands to board in correct seat; 0 and 'N, 1 and 'E' etc..
        raw_hands = pbn_board.deal[2:].split(" ")
        if not pbn_board.deal:
            return hands
        first_seat = SEATS.index(pbn_board.deal[0])
        for index, card_list in enumerate(raw_hands):
            seat_index = (first_seat + index) % 4
            seat_name = SEATS[seat_index]
            hand = Hand(card_list)
            hands[seat_index] = hand
            hands[seat_name] = hand
        return hands

    def _check_state(self) -> None:
        self.auction_state = False
        self.play_state = False
        self.result_table = False

    def _get_auction(self, pbn_board: PbnBoard) -> Auction:
        """Use the tag and value to update the auction attributes."""
        auction = Auction()
        if not pbn_board.auction:
            return auction

        data = []
        for line in pbn_board.auction[1:]:
            data.extend(line.split())

        for element in data:
            self._handle_auction_call(auction, element)

        for note in pbn_board.auction_notes:
            note_as_list = note.split(":")
            auction.notes[note_as_list[0]] = note_as_list[1]
        return auction

    def _handle_auction_call(self, auction: Auction, element: str) -> None:
        if element in PBN_CALL_CONVERSION:
            element = PBN_CALL_CONVERSION[element]

        if element == "-":
            pass
        elif element == "A":
            passes = [Call("P")] * 4
            auction.calls = passes
        elif element in CALLS:
            auction.calls.append(Call(element))
            auction.note_keys.append("")
        elif element.startswith("="):
            auction.note_keys.pop(-1)
            auction.note_keys.append(element.replace("=", ""))
        else:
            raise ValueError(f"invalid element in calls: {element}")
