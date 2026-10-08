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
    ],
)
def test_scoring(environment):
    players: list[pyhearts.Player] = []
    for i in range(4):
        players.append(pyhearts.Player(f"TestPlayer{i}"))

    thisRound = pyhearts.Round(players)
    player = thisRound.players[0]
    player.tricksTaken = player.tricksTaken.add(environment["cards"])
    assert player.score(thisRound) == environment["pointValue"]
