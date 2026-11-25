import pytest
from pydealer import Stack

from pyhearts import Card, Move, Player, Round


@pytest.mark.parametrize(
    "environment",
    [
        {
            "moves": [
                Move(Player("Test1"), Card(suit="Spades", value="2")),
                Move(Player("Test2"), Card(suit="Spades", value="3")),
                Move(Player("Test2"), Card(suit="Spades", value="Queen")),
                Move(Player("Test2"), Card(suit="Hearts", value="10")),
            ],
            "trickTaker": 2,
        },
    ],
)
def test_trick_taking(environment):
    players: list[Player] = []
    for move in environment["moves"]:
        players.append(move.player)

    for move in environment["moves"]:
        move.player.hand = Stack([move.card])

    thisRound = Round(players)
    trickTaker = thisRound._trick(None)
    assert trickTaker.player == environment["moves"][environment.trickTaker]
    assert trickTaker.card == environment["moves"][environment.card]
