import pytest

import pyhearts


@pytest.mark.parametrize(
    ("card", "expected_score"),
    [
        (pyhearts.Card(suit="Hearts", value="2"), 1),
        (pyhearts.Card(suit="Spades", value="Queen"), 13),
        (pyhearts.Card(suit="Clubs", value="Ace"), 0),
        (pyhearts.Card(suit="Diamonds", value="4"), 0),
    ],
)
def test_scoring(card, expected_score):
    assert card.point_value() == expected_score
