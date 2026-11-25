from pyhearts import BasicBotPlayer, GameRules, Round


def test_no_duplicate_cards():
    """Checks that each card only occurs once per round."""
    thisRound = Round(
        [
            BasicBotPlayer("Bot1"),
            BasicBotPlayer("Bot2"),
            BasicBotPlayer("Bot3"),
            BasicBotPlayer("Bot4"),
        ],
        GameRules(),
    )
    seenCards: dict[str, bool] = {}
    for player in thisRound.players:
        for card in player.hand.cards:
            cardHash = f"{card.suit}-{card.value}"
            assert not cardHash in seenCards
            seenCards[cardHash] = True

    assert len(seenCards) == 52
