"""The Board class for the bridgeobjects package."""

import re
from datetime import datetime

from bridgeobjects._create_pbn_string import create_pbn_board
from bridgeobjects.auction import Auction
from bridgeobjects.card import Card
from bridgeobjects.constants import (
    CARD_NAMES,
    DENOMINATION_NAMES,
    RANKS,
    SEATS,
    SUIT_NAMES,
    SUITS,
    VULNERABLE,
)
from bridgeobjects.contract import Contract
from bridgeobjects.hand import Hand
from bridgeobjects.trick import Trick

__all__ = ["Board"]


class Board:
    """
    The board object for the bridgeobjects module.

    A board is the collection of four hands used in Playing a contract.
    It supports vulnerability.

    Parameters
    ----------
    identifier: (string) board's identifier
    hands: (dict) board's hands, a dict of Hand objects
            or
            (list) a list of hand objects.
    """

    def __init__(
        self, number: str | None = "", hands: list[Hand] | dict[str, Hand] | None = None
    ):
        # identifier/board number: a positive integer (as string) under PBN but
        # can be any character combination under RPN.

        self._hands: dict[object, Hand] = {}
        self.hand_dict: dict[object, Hand] = {}
        self._hands_by_index: dict[int, Hand] = {}
        self._hands_by_seat: dict[str, Hand] = {}
        if hands:
            self._get_hands(hands)

        self._number = self._validate_number(number) or ""
        self._dealer = ""  # must be in SEATS
        self._dealer_index = -1
        self.event = None
        self.date = datetime.now().date()
        self.north = ""
        self.south = ""
        self.west = ""
        self.east = ""
        self.result = ""
        self._declarer = ""  # must be in SEATS
        self._declarer_index = -1
        self._contract = Contract()
        self.auction = Auction()
        self.tricks: list[Trick] = []
        self.NS_tricks = 0
        self.EW_tricks = 0
        self.play_notes: dict[str, str] = {}
        self.description = ""
        self.generator = ""
        self.deal_id = ""
        self.result = ""
        self.scoring_method = ""
        self.site = ""
        self.vulnerable = ""  # must be in VULNERABLE.
        self.declarers_tricks = 0
        self.optimum_result_table = {
            seat: {denomination: 0 for denomination in DENOMINATION_NAMES}
            for seat in SEATS
        }

    def _validate_number(self, number) -> str:
        if not number:
            number = ""
        if number and not re.fullmatch(r"[+-]?\d+", str(number)):
            raise TypeError()
        return str(number)

    def _get_hands(self, hands: list[Hand]) -> None:
        """Assign the hands to dicts."""
        # If hands is a list then 0 is the North hand and proceed clockwise.
        # If hands is a dict, then determine if the keys are numeric (position)
        # or alpha (SEATS) and proceed accordingly.

        if isinstance(hands, list):
            hands = dict(enumerate(hands))
        if not isinstance(hands, dict):
            raise TypeError("Hands must be a list or a  dict")

        self._assign_hand_dicts(hands)

    def _assign_hand_dicts(self, hands) -> None:
        if len(hands) == 3:
            hands[3] = self.build_fourth_hand(hands)
        for key, hand in hands.items():
            if not isinstance(hand, Hand):
                raise TypeError("Invalid hand", hand)
            (seat, index) = self._get_seat_from_key(key)
            self._hands[seat] = hand
            self._hands[index] = hand
            self.hand_dict[seat] = hand
            self.hand_dict[index] = hand
            self.hands_by_index[index] = hand
            self.hands_by_seat[seat] = hand

    @staticmethod
    def _get_seat_from_key(key) -> tuple[str, int]:
        if key in SEATS:
            return (key, SEATS.index(key))
        elif key in range(4):
            return (SEATS[key], key)
        raise ValueError("Invalid hand key", key)

    def _get_hands_from_list(self, hands) -> None:
        for key, hand in enumerate(hands):
            if not isinstance(hand, Hand):
                raise TypeError("item must be a Hand")
            self.hand_dict[key] = hand
            self.hand_dict[SEATS[key]] = hand
            self.hands_by_index[key] = hand
            self.hands_by_seat[SEATS[key]] = hand

    def __repr__(self) -> str:
        """Return a repr string for the object."""
        if self._hands_by_index:
            return f'Board("{self._number}", {self._hands_by_index})'
        else:
            return f'Board("{self._number}")'

    def __str__(self) -> str:
        """Return a str string for the object."""
        return f'Board("{self._number}")'

    @property
    def number(self) -> str:
        return self._number

    @number.setter
    def number(self, value: str) -> str:
        if value and not re.fullmatch(r"[+-]?\d+", str(value)):
            raise TypeError()
        self._number = str(value)

    @property
    def vulnerable(self) -> str:
        """
        Return the board's vulnerable status as a string.
        Valid values are in the constant VULNERABLE:
            VULNERABLE = ['None', 'NS', 'EW', 'Both', 'All']
        """
        return self._vulnerable

    @vulnerable.setter
    def vulnerable(self, value: str):
        """Set the vulnerable property to an allowed value."""
        if value and value not in VULNERABLE:
            raise ValueError("f{value} not a valid value for vulnerable")
        if value == "All":
            value = "Both"
        self._vulnerable = value

    @property
    def declarer(self) -> str:
        """
        Return the board's declarer as a string.
        Valid values are in the constant SEATS.
        """
        return self._declarer

    @declarer.setter
    def declarer(self, value: str):
        """Set the declarer property to an allowed value."""
        assert value
        if value:
            assert value in SEATS, "invalid seat for declarer"
            declarer_index = SEATS.index(value)
            self._declarer_index = declarer_index
        self._declarer = value

    @property
    def declarer_index(self) -> int:
        """
        Return the board's declarer index as an integer.
        Valid values are in the range 0 to 3.
        """
        return self._declarer_index

    @declarer_index.setter
    def declarer_index(self, value: int):
        """Set the declarer index property to an allowed value."""
        if value in range(4):
            self._declarer_index = value
            self._declarer = SEATS[value]
        else:
            value = -1
            self._declarer = ""
        self._declarer_index = value

    @property
    def dealer(self) -> str:
        """
        Return the board's dealer as a string.
        Valid values are in the constant SEATS.
        """
        return self._dealer

    @dealer.setter
    def dealer(self, value: str):
        """Set the dealer property to an allowed value."""
        if not value:
            return
        if value not in SEATS:
            self._dealer_index = -1
            self._dealer = ""
            raise ValueError(f"Not a valid seat, {value}")
        self._dealer_index = SEATS.index(value)
        self._dealer = value

    @property
    def dealer_index(self) -> int:
        """
        Return the board's dealer index as an integer.
        Valid values are in the range 0 to 3.
        """
        return self._dealer_index

    @dealer_index.setter
    def dealer_index(self, value: int):
        """Set the dealer index property to an allowed value."""
        if value in range(4):
            self._dealer = SEATS[value]
        else:
            if value:
                self._dealer = ""
                self._dealer_index = -1
                raise ValueError("Dealer index not in 0 to 3")
        self._dealer_index = value

    @property
    def auction(self) -> Auction:
        """Return the board's auction as an auction class."""
        return self._auction

    @auction.setter
    def auction(self, value: Auction):
        """Set the auction property to an allowed value."""
        self._auction = value

    @property
    def contract(self) -> Contract:
        """Assign contract property."""
        return self._contract

    @contract.setter
    def contract(self, value: Contract):
        """Set contract property."""
        self._contract = value

    @property
    def hands(self):
        """Return hands as a dict."""
        return self._hands

    @hands.setter
    def hands(self, hands: dict[Hand] | list[Hand]):
        """Set the hand dicts."""
        if isinstance(hands, list):
            hands = dict(enumerate(hands))
        if isinstance(hands, dict):
            self._assign_hand_dicts(hands)

    @property
    def hands_by_index(self) -> dict[int, Hand]:
        """Return a dict of hands keyed by index. 0 is N, etc."""
        return self._hands_by_index

    @property
    def hands_by_seat(self) -> dict[str, Hand]:
        """Return a dict of hands keyed by seat. N, E,  etc."""
        return self._hands_by_seat

    @staticmethod
    def full_pack() -> list[Card]:
        """Return a list containing every card in the pack."""
        pack = []
        for suit in SUITS:
            pack.extend([Card(rank, suit) for rank in RANKS[1:]])
        return pack

    def build_fourth_hand(
        self,
        existing_hands: dict[object, Hand] | dict[int, Hand] | None,
    ) -> Hand:
        """Build the fourth hand based on the other three hands."""
        if not existing_hands:
            existing_hands = self.existing_hands
        used_cards = []
        missing_cards = []
        # Create a list of cards used by other three hands.
        for index, hand in existing_hands.items():
            del index
            for card in hand.cards:
                used_cards.append(card.name)
        # Build a hand from the cards not already used.
        for suit in reversed(SUIT_NAMES):
            for rank in reversed(RANKS[1:]):
                card = Card(rank, suit)
        for name in CARD_NAMES:
            if name not in used_cards:
                missing_cards.append(Card(name))
        return Hand(missing_cards)

    def board_to_pbn(self) -> list[str]:
        """Return a board as a list of strings in pbn format."""
        return create_pbn_board(self)
        output = [f'[Board "{self.deal_id}"]', f'[Dealer "{self.dealer}"]']
        if self.description:
            output.append(f'[Description "{self.description}"]')
        if self.dealer:
            output.append(f'[Deal "{self.dealer}:{self.pbn_hands()}"]')
        if self.auction:
            output.extend(self._get_pbn_auction())
        if self.contract:
            output.extend(
                (
                    f'[Declarer "{self.contract.declarer}"]',
                    f'[Contract "{self.contract.name}"]',
                )
            )
        if self.tricks:
            output.extend(self._get_pbn_tricks())
        return output

    def _get_pbn_auction(self) -> list[str]:
        """Return the auction in PBN format."""
        output = [f'[Auction "{self.dealer}"]']
        bids = self._get_bid_list()

        line = ""
        for index, bid in enumerate(bids):
            line = f"{line}{bid} "
            if not (index + 1) % 4:
                output.append(line.strip())
                line = ""
        if line:
            output.append(line.strip())
        return output

    def _get_bid_list(self) -> list[str]:
        """Return a list of bids in PBN format."""
        bids = []
        for call in self.auction.calls:
            bid = call.name
            if bid == "P":
                bid = "Pass"
            elif bid == "D":
                bid = "X"
            elif bid == "R":
                bid = "XX"
            bids.append(bid)
        return bids

    def _get_pbn_tricks(self) -> list[str]:
        """Return the played tricks in PBN format."""
        output = [f'[Play "{self.tricks[0].leader}"]']
        for trick in self.tricks:
            line = [f"{card.name[1]}{card.name[0]}" for card in trick.cards]
            output.append(" ".join(line))
        return output

    def pbn_hands(self, delimiter: str = " ") -> str:
        """Return a board's hands as a string in pbn format."""
        hands_list = []
        dealer_index = SEATS.index(self.dealer)
        for index in range(4):
            seat = (dealer_index + index) % 4
            hand = self._hands[seat]
            hand_list = []
            for suit_name in reversed(SUIT_NAMES):
                suit_cards = []
                for rank in reversed(RANKS[1:]):
                    suit_cards.extend(
                        card.rank
                        for card in hand.cards
                        if card.name == f"{rank}{suit_name}"
                    )
                hand_list.append("".join(suit_cards))
            hands_list.append(".".join(hand_list))
        return delimiter.join(hands_list)

    # @property
    # def identifier(self) -> str:
    #     """Return the board's identifier."""
    #     return self.deal_id

    # @identifier.setter
    # def identifier(self, value: str):
    #     """Set the identifier value."""
    #     if not (isinstance(value, str) or isinstance(value, int)):
    #         raise TypeError('Identifier must be a string')
    #     self._identifier = str(value)
