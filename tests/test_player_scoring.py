import pytest

import pyhearts


@pytest.mark.parametrize(
    "environment",
    [
        {
            "cards": [
                pyhearts.Card(suit="Hearts", value="2"),
                pyhearts.Card(suit="Spades", value="Queen"),
            ],
            "pointValue": 14,
        },
        {
            "cards": [
                pyhearts.Card(suit="Diamonds", value="2"),
                pyhearts.Card(suit="Clubs", value="7"),
            ],
            "pointValue": 0,
        },
        {
            "cards": [
                # all penalty cards
                pyhearts.Card(suit="Hearts", value="2"),
                pyhearts.Card(suit="Hearts", value="3"),
                pyhearts.Card(suit="Hearts", value="4"),
                pyhearts.Card(suit="Hearts", value="5"),
                pyhearts.Card(suit="Hearts", value="6"),
                pyhearts.Card(suit="Hearts", value="7"),
                pyhearts.Card(suit="Hearts", value="8"),
                pyhearts.Card(suit="Hearts", value="9"),
                pyhearts.Card(suit="Hearts", value="10"),
                pyhearts.Card(suit="Hearts", value="Jack"),
                pyhearts.Card(suit="Hearts", value="Queen"),
                pyhearts.Card(suit="Hearts", value="King"),
                pyhearts.Card(suit="Hearts", value="Ace"),
                pyhearts.Card(suit="Spades", value="Queen"),
            ],
            "pointValue": 26,
        },

    ],
)
def test_scoring(environment):
    players: list[pyhearts.Player] = []
    for i in range(4):
        players.append(pyhearts.Player(f"TestPlayer{i}"))

    thisRound = pyhearts.Round(players)
    player = thisRound.players[0]
    player.takeTrick(environment["cards"])
    assert player.score() == environment["pointValue"]
