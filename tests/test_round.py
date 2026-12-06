from pyhearts import BasicBotPlayer, GameRules, Round


def test_round(deterministic_shuffle):
    this_round = Round(
        [
            BasicBotPlayer(name="Test1"),
            BasicBotPlayer(name="Test2"),
            BasicBotPlayer(name="Test3"),
            BasicBotPlayer(name="Test4"),
        ],
        GameRules(),
    )

    # This round causes Test1 to take every trick
    # and thus shoot the moon
    this_round.play()
    assert this_round.players[0].score() == 0
    assert this_round.players[1].score() == 26
    assert this_round.players[2].score() == 26
    assert this_round.players[3].score() == 26
