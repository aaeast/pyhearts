from __future__ import annotations

import logging
import random
import re
import textwrap
import uuid
from abc import ABC, abstractmethod
from collections import deque

from pydealer import Card as BaseCard
from pydealer import Deck, Stack
from rich.console import Console
from rich.logging import RichHandler
from rich.table import Table

logging.basicConfig(level=logging.INFO, handlers=[RichHandler()])
logger = logging.getLogger(__name__)
console = Console()
is_number_regex = re.compile(r"^\d+$")


class Card(BaseCard):
    """
    A card in the game. It extends pydealer.Card to also add a `point_value`
    function, which is used to calculate scores later.

    Args:
        value: The card's face value (e.g. 4 or Ace)
        suit: The card's suit (e.g. Hearts or Spades)
    """

    def point_value(self):
        if self.suit == "Hearts":
            return 1
        # Queen of Spades is worth 13 points
        elif self.suit == "Spades" and self.value == "Queen":
            return 13
        else:
            return 0


class GameRules:
    def __init__(
        self,
        number_of_players: int = 4,
        number_of_cards_per_hand: int = 13,
        two_of_clubs_must_lead: bool = True,
        shoot_the_moon: bool = True,
    ):
        self.number_of_players: int = number_of_players
        self.number_of_cards_per_hand: int = number_of_cards_per_hand
        self.shoot_the_moon: bool = shoot_the_moon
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
        self.trickFinished: bool = False

    def __lt__(self, other):
        return self.card.__lt__(other.card)

    def __gt__(self, other):
        return self.card.__gt__(other.card)

    def __repr__(self):
        return f"Move(player={self.player}, card={self.card})"

    def __str__(self):
        return f"{self.player.name} played the {self.card.name}!"


class Player(ABC):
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
            for move in self.tricksTaken:
                # HACK: We change the class of the card to our custom subclass
                move.card.__class__ = Card
                score += move.card.point_value()

        return score

    def has_two_of_clubs(self) -> bool:
        """
        Determines whether the player is holding the two of clubs.
        This is important because it determines the player at the start of a round.
        """
        two_of_clubs = Card("2", "Clubs")
        if two_of_clubs in self.hand.cards:
            logger.debug(f"{self.name} has the two of clubs!")
            return True
        else:
            logger.debug(f"{self.name} does not have the two of clubs")
            return False

    def take_trick(self, trick: Stack) -> None:
        """
        Adds a trick to the player's taken tricks.

        Args:
            trick: The cards that the player took in this trick
        """
        self.tricksTaken.insert_list(trick)

    def get_options(self, leading_suit: str | None) -> list[Card]:
        """
        Get the player's valid choices from their hand.

        Args:
            leading_suit: The suit that leads the current trick, if there is one
        Returns:
            A list of valid cards.
        """
        options: list[Card] = []
        two_of_clubs = Card("2", "Clubs")
        for card in self.hand:
            if card == two_of_clubs:
                options = [two_of_clubs]
                break
            if leading_suit and card.suit == leading_suit:
                options.append(card)

        if len(options) == 0:
            options = self.hand

        logger.debug(f"{self.name}: options are {options}")
        return options

    @abstractmethod
    def play(self, leading_suit: str | None) -> Move:
        """
        Ask the player to play a card.

        For humans, this should prompt them for an input.
        For bots, they should autonomously pick an input.

        Args:
            leading_suit: The card that is leading the trick, if there is one
        Returns:
            The player's card selection as a Move object
        """
        raise NotImplementedError


class BasicBotPlayer(Player):
    def __init__(self, name: str):
        super().__init__(name)

    def play(self, leading_suit: str | None) -> Move:
        """The most basic strategy of all: pick the first valid option."""
        card = self.get_options(leading_suit)[0]
        logger.debug(f"{self.name}: picking {card.name}")
        return Move(self, card)


class ChaosBotPlayer(Player):
    def __init__(self, name: str):
        super().__init__(name)

    def play(self, leading_suit: str | None) -> Move:
        """Pick a random card, every time."""
        card = random.choice(list(self.get_options(leading_suit)))
        logger.debug(f"{self.name}: picking {card.name}")
        return Move(self, card)


class HumanPlayer(Player):
    """Humans should be able to play too, I guess."""

    def __init__(self, name: str):
        super().__init__(name)

    def play(self, leading_suit: Card | None) -> Move:
        print(f"{self.name}, your turn!")
        options = self.get_options(leading_suit)
        for position, card in enumerate(options):
            print(f"[{position}] {card.name}")

        user_selection: None | int = None
        while type(user_selection) != int:
            user_input: str | int = input("Your selection (default 0): ")
            if user_input == "":
                user_selection = 0
            elif is_number_regex.search(user_input):
                user_input = int(user_input)
                # Check that the index exists
                if len(options) > user_input:
                    user_selection = user_input

        return Move(self, options[user_selection])


class Trick:
    def __init__(self):
        self.leading_suit: str | None = None
        self.moves: list[Move] = []
        self.hearts_broken: bool = False

    def move(self, this_move):
        logger.info(str(this_move))
        self.moves.append(this_move)
        if not self.leading_suit:
            self.leading_suit = this_move.card.suit
        this_move.player.hand.cards.remove(this_move.card)

    def play(self, players: list[Player]) -> None:
        for player in players:
            self.move(player.play(self.leading_suit))

        self.trick_taker().player.take_trick(self.moves)

        # Put the trick-taker at the front, otherwise preserving the order of play
        players.rotate(players.index(self.trick_taker().player))
        self.trickFinished = True

    def trick_taker(self) -> Move:
        cards_of_leading_suit = [
            m for m in self.moves if m.card.suit == self.leading_suit
        ]
        return max(list(cards_of_leading_suit))


class Round:
    """
    A representation of a round in the game.

    (Hint: call the `play` method!)

    Attributes:
        game_rules: This round's rules (see class GameRules)
        round_number: A running total of how many rounds have occured
        players: A deque of the Players in the game.
        deck: All (undealt) cards in the game.
        hearts_broken: Whether hearts are allowed to lead a trick, determined by what cards have been played in this round.
    """

    def __init__(self, players: list[Player], game_rules: GameRules):
        self.game_rules: GameRules = game_rules
        self.round_number: int = 1
        self.players: deque[Player] = deque(players)
        assert self.game_rules.number_of_players == len(players)
        self.deck: Deck = Deck()
        self.deck.shuffle()
        for player in self.players:
            player.hand.add(self.deck.deal(self.game_rules.number_of_cards_per_hand))
            player.hand.sort()

        for player in self.players:
            if player.has_two_of_clubs():
                self.players.rotate(-self.players.index(player))
                logger.debug(f"Player order is: {self.players}")
                break

        assert len(self.deck.cards) == 0

        self.hearts_broken: bool = False

    def _trick(self) -> None:
        """
        A method that runs one "trick" in the game,
        adjusting the game's state where needed.
        """
        trick = Trick()
        trick.play(self.players)
        if trick.hearts_broken:
            self.hearts_broken = True

        logger.info(
            f"{trick.trick_taker().player.name} takes the trick with the {trick.trick_taker().card.name}!"
        )
        print()

    def play(self) -> list[Player]:
        """
        Runs the game with the state contained in the class,
        playing the game for the set amount of tricks.

        Returns:
            The players that won the game.
        """
        for _ in range(self.game_rules.number_of_cards_per_hand):
            self._trick()

        players_list = list(self.players)
        players_list.sort(reverse=True)
        moon_shooter: Player | None = None
        for player in players_list:
            if player.score() == 26:
                moon_shooter = player
                break

        if moon_shooter:
            penalty = moon_shooter.tricksTaken
            for player in players_list:
                if player == moon_shooter:
                    player.tricksTaken = []
                else:
                    player.tricksTaken = penalty

        self.round = +1
        return players_list


def main():
    """
    The main logic for running an interactive game of Hearts.
    """
    this_round = Round(
        [
            HumanPlayer("Human"),
            BasicBotPlayer("Bot1"),
            BasicBotPlayer("Bot2"),
            ChaosBotPlayer("Bot3"),
        ],
        GameRules(),
    )
    print(this_round.game_rules.instructions)
    leaderboard = this_round.play()
    leaderboard_results = Table(title="Leaderboard")
    leaderboard_results.add_column(
        "Player", justify="right", style="magenta", no_wrap=True
    )
    leaderboard_results.add_column("Score", style="white")

    for player in leaderboard:
        leaderboard_results.add_row(player.name, str(player.score()))

    console.print(leaderboard_results)


if __name__ == "__main__":
    main()
