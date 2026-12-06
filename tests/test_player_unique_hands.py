from pyhearts import BasicBotPlayer, GameRules, Round


def test_no_duplicate_cards():
    """Checks that each card only occurs once per round."""
    this_round = Round(
        [
            BasicBotPlayer("Bot1"),
            BasicBotPlayer("Bot2"),
            BasicBotPlayer("Bot3"),
            BasicBotPlayer("Bot4"),
        ],
        GameRules(),
    )
    seen_cards: dict[str, bool] = {}
    for player in this_round.players:
        for card in player.hand.cards:
            card_hash = f"{card.suit}-{card.value}"
            assert not card_hash in seen_cards
            seen_cards[card_hash] = True

    assert len(seen_cards) == 52
