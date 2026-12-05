"""Provide file load and save functionality for PBN, RBN and lin formats."""

__all__ = [
    "create_pbn_board",
    "load_lin",
    "load_pbn",
    "load_rbn",
    "parse_lin",
    "parse_pbn",
    "pbn_as_text",
    "save_pbn",
    "save_rbn",
]

from bridgeobjects._create_pbn_string import create_pbn_board, create_pbn_event_list
from bridgeobjects._create_rbn_string import create_rbn_list
from bridgeobjects._parse_lin_string import parse_lin
from bridgeobjects._parse_pbn_string import parse_pbn
from bridgeobjects._parse_rbn_string import parse_rbn
from bridgeobjects.event import Event


def load_pbn(path: str) -> list[Event]:
    """Return a list of events from a  pbn file."""
    file_text = _get_file_text(path)
    return parse_pbn(file_text) if file_text else []


def save_pbn(events: list[Event], path: str, append: bool = False) -> bool:
    """Save a list of events in pbn format."""
    output = create_pbn_event_list(events, path)
    # for line in output:
    #     print(type(line), line)
    # output = "\n".join(output)
    return bool(_write_file(output, path, append)) if output else False


def pbn_as_text(events: list[Event]) -> list[str]:
    """Return an event in pbn format as a \n  delimited string."""
    return create_pbn_event_list(events)


def load_rbn(path: str) -> list[Event]:
    """Load a rbn file to a list of events."""
    file_text = _get_file_text(path)
    return parse_rbn(file_text) if file_text else []


def save_rbn(events: list[Event], path: str, append: bool = False) -> bool:
    """Save a list of events in rbn format."""
    output = "\n".join(create_rbn_list(events))
    return bool(_write_file(output, path, append)) if output else False


def load_lin(path: str) -> list[Event]:
    """Load a lin file to a list of events."""
    file_text = _get_file_text(path)
    return parse_lin(file_text) if file_text else []


def _get_file_text(path: str) -> list[str]:
    """Return the file text lines as a list."""
    file_text = []
    try:
        with open(path, "r") as pbn_file:
            raw_text = pbn_file.read()
            raw_text = raw_text.replace(chr(13), "")
            raw_text = raw_text.replace("\r", "")
            file_text = raw_text.split("\n")
    except FileNotFoundError as error:
        raise FileNotFoundError(f"{path} is not a file") from error
    return file_text


def _write_file(output: list[str], path: str, append: bool) -> bool:
    """Write the list 'output' to a text file defined by path."""
    if not path.is_file():
        with open(path, "w") as f_clear_pbn_file:
            f_clear_pbn_file.write("")
    try:
        mode = "a" if append else "w"
        with open(path, mode) as f_pbn_file:
            f_pbn_file.write(output)
        return True
    except FileNotFoundError as error:
        error_text = f"invalid file path: {path}. File not written"
        raise FileNotFoundError(error_text) from error
    return False
