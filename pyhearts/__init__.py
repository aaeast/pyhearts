from __future__ import annotations

import logging
import random
import textwrap
import uuid
from collections import deque

from pydealer import Card as BaseCard
from pydealer import Deck, Stack
from rich.console import Console
from rich.logging import RichHandler
from rich.table import Table

logging.basicConfig(level=logging.INFO, handlers=[RichHandler()])
logger = logging.getLogger(__name__)
console = Console()


class Card(BaseCard):
    def __init__(self, value=None, suit=None):
        super().__init__(value, suit)
        if self.suit == "Hearts":
            self.pointValue: int = 1
        # Queen of Spades is worth 13 points
        elif self.suit == "Spades" and self.value == "Queen":
            self.pointValue: int = 13
        else:
            self.pointValue: int = 0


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
            ...unless a player gets all of the penalty cards. Then they win.
        """)


class Player:
    def __init__(self, name: str):
        self.name: str = name
        self.hand: Stack = Stack()
        self.tricksTaken: Stack = Stack()
        self.uuid = str(uuid.uuid4())

    def __hash__(self) -> int:
        return hash(self.uuid)

    def __repr__(self) -> str:
        return f"Player(name={self.name})"

    def __lt__(self, other: Player) -> bool:
        return self.score() < other.score()

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Player):
            return False
        return self.uuid == other.uuid

    def score(self):
        score = 0
        if self.tricksTaken:
            for card in self.tricksTaken:
                card = Card(card.value, card.suit)
                score += card.pointValue

        return score

    def hasTwoOfClubs(self) -> bool:
        twoOfClubs = Card("2", "Clubs")
        if twoOfClubs in self.hand.cards:
            logger.debug(f"{self.name} has the two of clubs!")
            return True
        else:
            logger.debug(f"{self.name} does not have the two of clubs")
            return False

    def takeTrick(self, trick: Stack) -> None:
        self.tricksTaken.insert_list(trick)

    def getOptions(self, thisRound: Round, leadingCard: Card | None) -> list[Card]:
        options: list[Card] = []
        twoOfClubs = Card("2", "Clubs")
        for card in self.hand:
            if thisRound.gameRules.twoOfClubsMustLead and card == twoOfClubs:
                options = [twoOfClubs]
                break
            if leadingCard and card.suit == leadingCard.suit:
                options.append(card)

        if len(options) == 0:
            options = self.hand

        logger.debug(f"{self.name}: options are {options}")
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
        card = random.choice(list(self.getOptions(thisRound, leadingCard)))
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
        self.players: deque = deque(players)
        assert self.gameRules.numPlayers == len(players)
        self.deck: Deck = Deck()
        self.deck.shuffle()
        for player in self.players:
            player.hand.add(self.deck.deal(self.gameRules.numCardsInHand))
            player.hand.sort()

        for player in self.players:
            if player.hasTwoOfClubs():
                self.players.rotate(-self.players.index(player))
                logger.debug(f"Player order is: {self.players}")
                break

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

        # Put the trick-taker at the front, otherwise preserving the order of play
        self.players.rotate(-self.players.index(trickTaker.player))

        logger.info(
            trickTaker.player.name + " takes the trick with a " + trickTaker.card.name
        )

        return trickTaker

    def play(self) -> list[Player]:
        twoOfClubs = Card("2", "Clubs")
        trickTaker: Move | None = None
        for player in self.players:
            if twoOfClubs in player.hand.cards:
                trickTaker = Move(player, twoOfClubs)

        for _ in range(self.gameRules.numCardsInHand):
            trickTaker = self._trick(trickTaker)

        playersList = list(self.players)
        playersList.sort(reverse=True)
        moonShooter: Player | None = None
        for player in playersList:
            if player.score() == 26:
                moonShooter = player
                break

        if moonShooter:
            penalty = moonShooter.tricksTaken
            for player in playersList:
                if player == moonShooter:
                    player.tricksTaken = []
                else:
                    player.tricksTaken = penalty

        self.round = +1
        return playersList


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
    leaderboardResults = Table(title="Leaderboard")
    leaderboardResults.add_column(
        "Player", justify="right", style="magenta", no_wrap=True
    )
    leaderboardResults.add_column("Score", style="white")

    for player in leaderboard:
        leaderboardResults.add_row(player.name, str(player.score()))

    console.print(leaderboardResults)
