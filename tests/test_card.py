import pytest

import pyhearts


@pytest.mark.parametrize(
    "card, expected_score",
    [
        (pyhearts.Card(suit=2, value=1), 1),
        (pyhearts.Card(suit=0, value=12), 13),
        (pyhearts.Card(suit=1, value=1), 0),
        (pyhearts.Card(suit=3, value=4), 0),
    ],
)
def test_scoring(card, expected_score):
    assert card.pointValue() == expected_score
