import pytest

from commands import (Command, describe_duration, is_activated, parse, parse_duration, parse_number,
                      strip_activation)


@pytest.mark.parametrize("words,n", [(["12"], 12), (["five"], 5), (["twenty", "five"], 25), (["forty"], 40),
                                     (["nineteen"], 19), ([], None), (["banana"], None)])
def test_parse_number(words, n):
    assert parse_number(words) == n


@pytest.mark.parametrize("text,seconds", [
    ("five minutes", 300), ("10 seconds", 10), ("1 hour", 3600), ("an hour", 3600), ("a minute", 60),
    ("1 hour and 30 minutes", 5400), ("two hours thirty minutes", 9000), ("twenty five seconds", 25),
])
def test_parse_duration(text, seconds):
    assert parse_duration(text.split()) == seconds


@pytest.mark.parametrize("text", ["", "minutes", "soon", "five", "five apples", "0 seconds"])
def test_unclear_durations_are_rejected(text):
    assert parse_duration(text.split()) is None


def test_timer_command():
    assert parse("timer for five minutes".split()) == Command("timer", "five minutes", 300)
    assert parse("timer".split()).name == "unknown"
    assert parse("timer for later".split()).name == "unknown"


def test_existing_commands_still_parse():
    assert parse("say hello".split()) == Command("say", "greetings")
    assert parse("say good night everyone".split()) == Command("say", "good night everyone")
    assert parse("go to youtube.com".split()) == Command("open", "youtube.com")
    assert parse("wikipedia alan turing".split()) == Command("wikipedia", "alan turing")
    assert parse("compute two plus two".split()) == Command("compute", "two plus two")
    assert [parse([w]).name for w in ("log", "time", "date", "help", "exit")] == ["log", "time", "date", "help", "exit"]


@pytest.mark.parametrize("text", ["", "go", "go to", "wikipedia", "compute", "dance"])
def test_short_or_unknown_input_never_raises(text):
    assert parse(text.split()).name == "unknown"  # the old code raised IndexError on these


def test_strip_activation():
    assert strip_activation("hey computer say hi".split()) == ["say", "hi"]
    assert strip_activation(["computer", "time"]) == ["time"]
    assert strip_activation("hey there computer time".split()) == ["hey", "there", "time"]
    assert is_activated("hey computer time".split()) and not is_activated("time please".split())


def test_describe_duration():
    assert describe_duration(300) == "5 minutes"
    assert describe_duration(3661) == "1 hour, 1 minute and 1 second"
    assert describe_duration(60) == "1 minute"
