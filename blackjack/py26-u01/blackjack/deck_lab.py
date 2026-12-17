#!/usr/bin/env python3
"""Milestone 1 - The deck and the value of a card.

Builds a 52-card deck with two nested loops, prints the value of every
rank, shuffles, prints five cards, then proves repeatability with a seed
and proves all 52 cards are unique before the shuffle.

Run:  python3 deck_lab.py
"""

import random

RANKS = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]
SUITS = ["S", "H", "D", "C"]   # spades, hearts, diamonds, clubs
SEED = 42


def card_value(card):
    """Value of one card, using the rank only.  Ace = 11, J/Q/K = 10."""
    rank = card[0] if isinstance(card, (tuple, list)) else card
    if rank == "A":
        return 11
    if rank in ("J", "Q", "K"):
        return 10
    return int(rank)


def build_deck():
    """Build a 52-card deck from a list of ranks and a list of suits."""
    deck = []
    for rank in RANKS:          # outer loop: ranks
        for suit in SUITS:      # inner loop: suits
            deck.append((rank, suit))
    return deck


def card_name(card):
    return card[0] + card[1]


def main():
    # 1. Print the value of every rank from 2 to A, one line each.
    print("Value of every rank:")
    for rank in RANKS:
        print("%s -> %d" % (rank, card_value((rank, "S"))))

    deck = build_deck()

    # 2. Prove there are fifty-two unique cards before the shuffle.
    unique = len(set(deck))
    print("\nCards in deck: %d" % len(deck))
    print("Unique cards before shuffle: %d" % unique)
    assert len(deck) == 52 and unique == 52, "deck must hold 52 unique cards"

    # 3. Shuffle, print the first five cards.
    shuffled = deck[:]
    random.shuffle(shuffled)
    print("\nFirst five after shuffle (no seed): %s"
          % ", ".join(card_name(c) for c in shuffled[:5]))

    # 4. Set a seed, shuffle again, print the same five cards twice.
    for run in (1, 2):
        seeded = build_deck()
        random.seed(SEED)
        random.shuffle(seeded)
        print("Seeded run %d (seed=%d): %s"
              % (run, SEED, ", ".join(card_name(c) for c in seeded[:5])))


if __name__ == "__main__":
    main()
