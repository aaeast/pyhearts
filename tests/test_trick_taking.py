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
        {
            "moves": [
                Move(BasicBotPlayer("Test1"), Card(suit="Spades", value="Queen")),
                Move(BasicBotPlayer("Test2"), Card(suit="Hearts", value="King")),
                Move(BasicBotPlayer("Test3"), Card(suit="Clubs", value="King")),
                Move(BasicBotPlayer("Test4"), Card(suit="Diamonds", value="King")),
            ],
            "trickTaker": 0,
        },
    ],
)
def test_trick_taking(environment):
    moves = environment["moves"]

    trick = Trick()
    for move in moves:
        move.player.hand.cards = [move.card]
        trick.move(move)

    winning_move = trick.trick_taker()
    expected_move = moves[environment["trickTaker"]]

    assert winning_move.player == expected_move.player
    assert winning_move.card == expected_move.card
