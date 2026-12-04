from pyhearts import BasicBotPlayer, GameRules, HumanPlayer, Round


def test_humanplayer_input(monkeypatch, deterministic_shuffle):
    monkeypatch.setattr("builtins.input", lambda _: "0")

    thisRound = Round(
        [
            HumanPlayer(name="Test1"),
            HumanPlayer(name="Test2"),
            HumanPlayer(name="Test3"),
            HumanPlayer(name="Test4"),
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


def test_humanplayer_input_validation(monkeypatch, deterministic_shuffle):
    inputs = ["cat", "print('hello')", "67", "thirteen"] + (["0"] * 13)
    monkeypatch.setattr("builtins.input", lambda _: inputs.pop(0))

    thisRound = Round(
        [
            HumanPlayer(name="Test1"),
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
    assert len(inputs) == 0
