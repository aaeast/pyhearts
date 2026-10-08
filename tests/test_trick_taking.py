import pytest
from playingcards import CardCollection

from pyhearts import BasicBotPlayer, Card, Round


@pytest.mark.parametrize(
    "round",
    [
        (
            [
                (BasicBotPlayer("Bot1"), [Card(value=1, suit=1)]),
                (BasicBotPlayer("Bot2"), None),
                (BasicBotPlayer("Bot3"), None),
                (BasicBotPlayer("Bot4"), None),
            ]
        )
    ],
)
def test_trick_taken():
    thisRound = Round()
    thisRound.players[1].hand = CardCollection(cards=[])
