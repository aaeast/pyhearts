from __future__ import annotations

import logging

import playingcards
from playingcards import CardCollection, Deck

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)


class Card(playingcards.Card):
    def __init__(self, suit, value):
        super().__init__(suit, value)

    def pointValue(self):
        if self.suit_name == "Hearts":
            return 1
        # Queen of Spades is worth 13 points
        elif self.suit_name == "Spades" and self.value == 12:
            return 13
        else:
            return 0


# HACK: make playingcards use our custom class
playingcards.Card = Card


class GameRules:
    def __init__(
        self,
        numPlayers: int,
        numCardsInHand: int,
        twoOfClubsMustLead: bool,
        shootTheMoon: bool,
    ):
        self.numPlayers: int = numPlayers or 4
        self.numCardsInHand: int = numCardsInHand or 13
        self.twoOfClubsMustLead: bool = True
        self.shootTheMoon: bool = shootTheMoon or True


class Player:
    def __init__(self, name: str):
        self.name: str = name
        self.hand: CardCollection
        self.tricksTaken: list[Card] = []

    def score(self, thisRound):
        score = 0
        for card in self.tricksTaken:
            score += card.pointValue()

        return score

    def getOptions(self, thisRound, leadingCard) -> list[Card]:
        options: list[Card] = []
        twoOfClubs = Card(value=2, suit=1)
        if thisRound.gameRules.twoOfClubsMustLead and twoOfClubs in self.hand.cards:
            options = [twoOfClubs]
        else:
            for card in self.hand.cards:
                if leadingCard and card.suit == leadingCard.suit:
                    options.append(card)

        if len(options) == 0:
            options = self.hand.cards

        return options

    def play(self, thisRound, leadingCard: Card | None) -> Move:
        raise NotImplementedError


class Move:
    def __init__(self, player, card):
        self.player = player
        self.card = card


class BasicBotPlayer(Player):
    def __init__(self, name: str):
        super().__init__(name)

    def play(self, thisRound, leadingCard: Card | None) -> Move:
        """The most basic strategy of all: pick the first valid option."""
        return Move(self, self.getOptions(thisRound, leadingCard)[0])


class HumanPlayer(Player):
    """Humans should be able to play too, I guess."""

    def __init__(self, name: str):
        super().__init__(name)

    def play(self, thisRound, leadingCard: Card | None) -> Move:
        for card in self.getOptions(thisRound, leadingCard):
            print(f"[{self.hand.cards.index(card)}] {card.name}")

        userSelection = input("Which card? ")
        if not userSelection:
            userSelection = 0
        else:
            userSelection = int(userSelection)

        return Move(self, self.hand.cards[userSelection])


class Round:
    def __init__(self, players: list[Player]):
        self.gameRules: GameRules = GameRules(4, 13, True, True)
        self.roundNumber: int = 1
        self.players: list[Player] = players
        assert self.gameRules.numPlayers == len(players)
        self.deck: Deck = Deck()
        self.deck.shuffle()
        for player in players:
            player.hand = self.deck.draw_n(self.gameRules.numCardsInHand)

    def trick(self):
        trickTaker: Move | None = None
        allCards: list[Card] = []
        for currentPlayer in self.players:
            if not trickTaker:
                thisMove = currentPlayer.play(self, None)
                trickTaker = thisMove
            else:
                thisMove = currentPlayer.play(self, trickTaker.card)
            currentPlayer.hand.cards.remove(thisMove.card)
            allCards.append(thisMove.card)
            logger.debug(thisMove.player.name + " has " + thisMove.card.name)
            if (thisMove.card.suit == trickTaker.card.suit) and (
                thisMove.card.value > trickTaker.card.value
            ):
                trickTaker = thisMove

        trickTaker.player.tricksTaken.extend(allCards)
        logger.debug(
            trickTaker.player.name + " takes the trick with a " + trickTaker.card.name
        )


def main():
    thisRound = Round(
        [
            HumanPlayer("Meeeeee"),
            BasicBotPlayer("Bot1"),
            BasicBotPlayer("Bot2"),
            BasicBotPlayer("Bot3"),
        ]
    )
    players = thisRound.players
    for _ in range(13):
        thisRound.trick()

    for player in players:
        print(f"{player.name} scored {player.score(thisRound)}")
        if thisRound.gameRules.shootTheMoon and player.score(thisRound) == 26:
            print(f"{player.name} shot the moon!")
