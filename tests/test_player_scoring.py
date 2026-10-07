import pytest

import pyhearts


@pytest.mark.parametrize(
    "tricksTaken, expected_score",
    [
        ([pyhearts.Card(suit=2, value=1), pyhearts.Card(suit=0, value=12)], 14),
        ([pyhearts.Card(suit=3, value=1), pyhearts.Card(suit=0, value=1)], 0),
    ],
)
def test_scoring(tricksTaken: list[pyhearts.Card], expected_score: int):
    players: list[pyhearts.Player] = []
    for i in range(4):
        players.append(pyhearts.Player(f"TestPlayer{i}"))

    thisRound = pyhearts.Round(players)
    player = thisRound.players[0]
    player.tricksTaken = tricksTaken
    assert player.score(thisRound) == expected_score
