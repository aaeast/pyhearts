import pytest

from pyhearts import BasicBotPlayer, Card, Move, Trick


@pytest.mark.parametrize(
    "environment",
    [
        {
            "moves": [
                Move(BasicBotPlayer("Test1"), Card(suit="Spades", value="2")),
                Move(BasicBotPlayer("Test2"), Card(suit="Spades", value="3")),
                Move(BasicBotPlayer("Test3"), Card(suit="Spades", value="Queen")),
                Move(BasicBotPlayer("Test4"), Card(suit="Hearts", value="10")),
            ],
            "trickTaker": 2,
        },
    ],
)
def test_trick_taking(environment):
    moves = environment["moves"]

    trick = Trick()
    trick.moves = moves

    winning_move = trick.trickTaker()
    expected_move = moves[environment["trickTaker"]]

    assert winning_move.player == expected_move.player
    assert winning_move.card == expected_move.card
