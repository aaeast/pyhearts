from collections import Counter
from pyhearts import Round, BasicBotPlayer

def test_no_duplicate_cards():
    """Checks that each card only occurs once per round."""
    thisRound = Round(
        [
            BasicBotPlayer("Bot1"),
            BasicBotPlayer("Bot2"),
            BasicBotPlayer("Bot3"),
            BasicBotPlayer("Bot4"),
        ]
    )
    seenCards: dict[str, bool] = {}
    for player in thisRound.players:
        for card in player.hand.cards:
            cardHash = f"{card.suit}-{card.value}"
            assert not cardHash in seenCards
            seenCards[cardHash] = True

    assert len(seenCards) == 52

