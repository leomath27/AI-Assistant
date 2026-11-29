"""Pure command parsing for the voice assistant (no audio, network or OS access, so it is unit-testable)."""
from __future__ import annotations

from dataclasses import dataclass

_UNITS = {"zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
          "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
          "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19}
_TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80,
         "ninety": 90}
_SECONDS_PER = {"second": 1, "seconds": 1, "minute": 60, "minutes": 60, "hour": 3600, "hours": 3600}
HELP_TEXT = "Available commands are: say, go to, wikipedia, compute, log, time, date, timer, help, exit."


@dataclass(frozen=True)
class Command:
    name: str  # say | open | wikipedia | compute | log | time | date | timer | help | exit | unknown
    arg: str = ""
    seconds: int = 0  # only for timer


def parse_number(words: list[str]) -> int | None:
    """'12' -> 12, 'five' -> 5, 'twenty five' -> 25, 'forty' -> 40. None if not a number."""
    if len(words) == 1 and words[0].isdigit():
        return int(words[0])
    total, seen = 0, False
    for w in words:
        if w in _UNITS:
            total += _UNITS[w]
        elif w in _TENS:
            total += _TENS[w]
        else:
            return None
        seen = True
    return total if seen else None


def parse_duration(words: list[str]) -> int | None:
    """Total seconds for phrases like ['five', 'minutes'] or ['1', 'hour', '30', 'minutes'] (None if unclear)."""
    total, number, found = 0, [], False
    for w in words:
        if w in _SECONDS_PER:
            n = parse_number(number)
            if n is None:
                return None
            total += n * _SECONDS_PER[w]
            number, found = [], True
        elif w in ("and", "a", "an") and not number:
            if w in ("a", "an"):
                number = ["one"]
        else:
            number.append(w)
    return total if found and not number and total > 0 else None


def strip_activation(words: list[str]) -> list[str]:
    """Drop the wake word ('computer', optionally preceded by 'hey') from a spoken command."""
    out: list[str] = []
    for i, w in enumerate(words):
        if w == "computer":
            continue
        if w == "hey" and words[i + 1:i + 2] == ["computer"]:
            continue
        out.append(w)
    return out


def is_activated(words: list[str]) -> bool:
    return "computer" in words


def parse(words: list[str]) -> Command:
    """Turn the words after the activation word into a Command. Never raises on short or empty input."""
    if not words:
        return Command("unknown")
    head, rest = words[0], words[1:]
    if head == "say":
        return Command("say", "greetings" if "hello" in rest else " ".join(rest))
    if head == "go" and rest[:1] == ["to"] and len(rest) > 1:
        return Command("open", " ".join(rest[1:]))
    if head == "wikipedia" and rest:
        return Command("wikipedia", " ".join(rest))
    if head in ("compute", "computer") and rest:
        return Command("compute", " ".join(rest))
    if head == "log":
        return Command("log")
    if head == "time":
        return Command("time")
    if head == "date":
        return Command("date")
    if head == "timer":
        rest = [w for w in rest if w not in ("for", "of")]
        seconds = parse_duration(rest)
        return Command("timer", " ".join(rest), seconds) if seconds else Command("unknown", "timer")
    if head == "help":
        return Command("help")
    if head == "exit":
        return Command("exit")
    return Command("unknown")


def describe_duration(seconds: int) -> str:
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    parts = [f"{n} {unit}{'' if n == 1 else 's'}" for n, unit in ((h, "hour"), (m, "minute"), (s, "second")) if n]
    return " and ".join(parts) if len(parts) < 3 else f"{parts[0]}, {parts[1]} and {parts[2]}"
