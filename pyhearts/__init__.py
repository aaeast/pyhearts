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
    """
    A card in the game. It extends pydealer.Card to also add a `pointValue`
    attribute, which is used to calculate scores later.

    Args:
        value: The card's face value (e.g. 4 or Ace)
        suit: The card's suit (e.g. Hearts or Spades)
    """

    def __init__(self, value: str = None, suit: str = None):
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
        numPlayers: int = 4,
        numCardsInHand: int = 13,
        twoOfClubsMustLead: bool = True,
        shootTheMoon: bool = True,
    ):
        self.numPlayers: int = numPlayers
        self.numCardsInHand: int = numCardsInHand
        self.twoOfClubsMustLead: bool = twoOfClubsMustLead
        self.shootTheMoon: bool = shootTheMoon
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
    """
    A base class for all players (bots and humans alike).

    Make subclasses in order to specify how the player works!

    Attributes:
        name: The player's name, arbitrarily chosen by the player
        hand: The player's remaining cards
        tricksTaken: A Stack containing the tricks the player took
        uuid: A unique string identifying this instance of the Player class
    """

    def __init__(self, name: str):
        self.name: str = name
        self.hand: Stack = Stack()
        self.tricksTaken: Stack = Stack()
        self.uuid: str = str(uuid.uuid4())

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

    def score(self) -> int:
        """
        Dynamically calculate the player's score based on
        the sum of the penalty cards in tricks they have taken.
        """
        score = 0
        if self.tricksTaken:
            for card in self.tricksTaken:
                card = Card(card.value, card.suit)
                score += card.pointValue

        return score

    def hasTwoOfClubs(self) -> bool:
        """
        Determines whether the player is holding the two of clubs.
        This is important because it determines the player at the start of a round.
        """
        twoOfClubs = Card("2", "Clubs")
        if twoOfClubs in self.hand.cards:
            logger.debug(f"{self.name} has the two of clubs!")
            return True
        else:
            logger.debug(f"{self.name} does not have the two of clubs")
            return False

    def takeTrick(self, trick: Stack) -> None:
        """
        Adds a trick to the player's taken tricks.

        Args:
            trick: The cards that the player took in this trick
        """
        self.tricksTaken.insert_list(trick)

    def getOptions(self, thisRound: Round, leadingCard: Card | None) -> list[Card]:
        """
        Get the player's valid choices from their hand.

        Args:
            thisRound: The current round (see the Round class)
            leadingCard: The card that lead the current trick, if there is one
        Returns:
            A list of valid cards.
        """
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
        """
        Ask the player to play a card.

        For humans, this should prompt them for an input.
        For bots, they should autonomously pick an input.

        Args:
            thisRound: The current round (see the Round class)
            leadingCard: The card that is leading the trick, if there is one
        Returns:
            The player's card selection as a Move object
        """
        raise NotImplementedError


class Move:
    """
    A representation of a player's move, storing the player and the move.

    Attributes:
        player: The player that "did" the move.
        card: The card that the player chose.
    """

    def __init__(self, player, card):
        self.player: Player = player
        self.card: Card = card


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
    """
    A representation of a round in the game.

    (Hint: call the `play` method!)

    Attributes:
        gameRules: This round's rules (see class GameRules)
        roundNumber: A running total of how many rounds have occured
        players: A deque of the Players in the game.
        deck: All (undealt) cards in the game.
        heartsBroken: Whether hearts are allowed to lead a trick, determined by what cards have been played in this round.
    """

    def __init__(self, players: list[Player], gameRules: GameRules = GameRules()):
        self.gameRules: GameRules = gameRules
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
        """
        A method that runs one "trick" in the game,
        adjusting the game's state where needed.

        Args:
            trickTaker: The Move that took the previous trick, if there was one
        Returns:
            The Move that took this trick
        """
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
        """
        Runs the game with the state contained in the class,
        playing the game for the set amount of tricks.

        Returns:
            The players that won the game.
        """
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
    """
    The main logic for implementing an interactive game of Hearts.
    """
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
