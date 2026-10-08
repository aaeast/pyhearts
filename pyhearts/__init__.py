from __future__ import annotations

import logging
import random
import textwrap

from playingcards import Card as BaseCard

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Card(BaseCard):
    def __init__(self, suit=None, value=None):
        super().__init__(suit=suit or 0, value=value or 1)

    def pointValue(self):
        if self.suit_name == "Hearts":
            return 1
        # Queen of Spades is worth 13 points
        elif self.suit_name == "Spades" and self.value == 12:
            return 13
        else:
            return 0


# HACK: make playingcards use our custom class
import playingcards

playingcards.Card = Card

from playingcards import CardCollection, Deck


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
        self.instructions: str = textwrap.dedent("""
            Hearts is a trick-taking card game:
            the game is divided into tricks,
            where each player lays down a card and
            the player with the highest card 
            of the leading suit takes the trick.

            Each player must play a card matching the
            leading suit, unless they have no matching card.

            The Two of Clubs is the first card played.

            Each Heart card is worth 1 point.
            The Queen of Spades is worth 13 points.
            Points are bad!

            The player with the lowest amount of points wins!
        """)


class Player:
    def __init__(self, name: str):
        self.name: str = name
        self.hand: CardCollection
        self.tricksTaken: list[Card] = []

    def score(self, thisRound):
        score = 0
        for card in self.tricksTaken:
            card = Card(suit=card.suit, value=card.value)
            score += card.pointValue()

        return score

    def getOptions(self, thisRound, leadingCard) -> list[Card]:
        options: list[Card] = []
        twoOfClubs = Card(value=2, suit=1)
        for card in self.hand.cards:
            if thisRound.gameRules.twoOfClubsMustLead and (
                card.suit == 1 and card.value == 2
            ):
                options = [twoOfClubs]
                break
            if leadingCard and card.suit == leadingCard.suit:
                options.append(card)

        if len(options) == 0:
            options = self.hand.cards

        logger.debug(f"{self.name}: options are {options!s}")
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
        card = self.getOptions(thisRound, leadingCard)[0]
        logger.debug(f"{self.name}: picking {card.name}")
        return Move(self, card)


class ChaosBotPlayer(Player):
    def __init__(self, name: str):
        super().__init__(name)

    def play(self, thisRound, leadingCard: Card | None) -> Move:
        """Pick a random card, every time."""
        card = random.choice(self.getOptions(thisRound, leadingCard))
        logger.debug(f"{self.name}: picking {card.name}")
        return Move(self, card)


class HumanPlayer(Player):
    """Humans should be able to play too, I guess."""

    def __init__(self, name: str):
        super().__init__(name)

    def play(self, thisRound, leadingCard: Card | None) -> Move:
        print(f"{self.name}, your turn!")
        options = self.getOptions(thisRound, leadingCard)
        for position, card in enumerate(options):
            print(f"[{position}] {card.name}")

        userSelection: str = input("Your selection (default 0): ")
        assert userSelection.isdigit() or userSelection == ""
        if not userSelection:
            userSelection = 0
        else:
            userSelection = int(userSelection)

        return Move(self, options[userSelection])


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

        assert len(self.deck.cards) == 0

        self.heartsBroken: bool = False

    def _trick(self, trickTaker: Move | None) -> Move:
        allCards: list[Card] = []
        for currentPlayer in self.players:
            if not trickTaker:
                thisMove = currentPlayer.play(self, None)
                trickTaker = thisMove
            else:
                thisMove = currentPlayer.play(self, trickTaker.card)
            currentPlayer.hand.cards.remove(thisMove.card)
            allCards.append(thisMove.card)
            logger.info(thisMove.player.name + " plays the " + thisMove.card.name)
            if (thisMove.card.suit == trickTaker.card.suit) and (
                thisMove.card.value > trickTaker.card.value
            ):
                trickTaker = thisMove

        trickTaker.player.tricksTaken.extend(allCards)
        logger.info(
            trickTaker.player.name + " takes the trick with a " + trickTaker.card.name
        )
        return trickTaker

    def play(self) -> list[Player]:
        twoOfClubs = Card(value=2, suit=1)
        trickTaker: Move | None = None
        for player in self.players:
            if twoOfClubs in player.hand.cards:
                trickTaker = Move(player, twoOfClubs)

        for _ in range(self.gameRules.numCardsInHand):
            trickTaker = self._trick(trickTaker)

        self.players.sort(key=lambda x: x.score(self), reverse=True)
        self.round = +1
        return self.players


def main():
    thisRound = Round(
        [
            HumanPlayer("Human"),
            BasicBotPlayer("Bot1"),
            BasicBotPlayer("Bot2"),
            ChaosBotPlayer("Bot3"),
        ]
    )
    print(thisRound.gameRules.instructions)
    leaderboard = thisRound.play()

    for player in leaderboard:
        print(f"{player.name} scored {player.score(thisRound)}")
        if thisRound.gameRules.shootTheMoon and player.score(thisRound) == 26:
            print(f"{player.name} shot the moon!")
