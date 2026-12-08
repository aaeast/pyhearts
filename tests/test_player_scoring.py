import pytest

from pyhearts import BasicBotPlayer, Card, GameRules, Move, Round


@pytest.mark.parametrize(
    "environment",
    [
        {
            "cards": [
                Card(suit="Hearts", value="2"),
                Card(suit="Spades", value="Queen"),
            ],
            "pointValue": 14,
        },
        {
            "cards": [
                Card(suit="Diamonds", value="2"),
                Card(suit="Clubs", value="7"),
            ],
            "pointValue": 0,
        },
        {
            "cards": [
                # all penalty cards
                Card(suit="Hearts", value="2"),
                Card(suit="Hearts", value="3"),
                Card(suit="Hearts", value="4"),
                Card(suit="Hearts", value="5"),
                Card(suit="Hearts", value="6"),
                Card(suit="Hearts", value="7"),
                Card(suit="Hearts", value="8"),
                Card(suit="Hearts", value="9"),
                Card(suit="Hearts", value="10"),
                Card(suit="Hearts", value="Jack"),
                Card(suit="Hearts", value="Queen"),
                Card(suit="Hearts", value="King"),
                Card(suit="Hearts", value="Ace"),
                Card(suit="Spades", value="Queen"),
            ],
            "pointValue": 26,
        },
    ],
)
def test_scoring(environment):
    players = [BasicBotPlayer(f"TestPlayer{i}") for i in range(4)]

    this_round = Round(players, GameRules())
    player = this_round.players[0]

    for card in environment["cards"]:
        player.take_trick([Move(player, card)])

    assert player.score() == environment["pointValue"]
