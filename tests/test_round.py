from pydealer import Stack

from pyhearts import BasicBotPlayer, GameRules, Round


def test_round(monkeypatch):
    monkeypatch.setattr(Stack, "shuffle", lambda x: x)
    thisRound = Round(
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
    thisRound.play()
    assert thisRound.players[0].score() == 0
    assert thisRound.players[1].score() == 26
    assert thisRound.players[2].score() == 26
    assert thisRound.players[3].score() == 26
