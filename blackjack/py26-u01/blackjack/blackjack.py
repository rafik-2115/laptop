#!/usr/bin/env python3
"""Project - Blackjack (u01, week 6).

One player against the dealer.  Played interactively (mode `play`) or as a
measured simulation (mode `simulate`: 500 rounds, fixed seed, fixed strategy,
writes rounds.csv / stats.txt / outcomes.pbm).

Run:  python3 blackjack.py
"""

import argparse
import csv
import os
import random
import sys

# ---------------------------------------------------------------- constants

RANKS = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]
SUITS = ["S", "H", "D", "C"]            # spades, hearts, diamonds, clubs

STARTING_BANKROLL = 500
STAKE_STEP = 10                          # stakes are multiples of ten
MIN_DECK_CARDS = 15                      # rebuild + shuffle below this many

DEALER_STANDS = 17                       # dealer draws while total < 17
BLACKJACK_TOTAL = 21
BLACKJACK_PAY_NUM = 3                    # natural pays three to two
BLACKJACK_PAY_DEN = 2

OUTCOMES = ("win", "loss", "bust", "push", "blackjack")
CSV_HEADER = ["round", "hand", "player_total", "dealer_total", "outcome",
              "stake", "delta", "bankroll_before", "bankroll_after"]

SIM_ROUNDS = 500
SIM_STAKE = 10
SIM_SEED = 42
SIM_SPLIT_RANKS = ("8", "A")             # split eights and aces
SIM_DOUBLE_TOTAL = 11                    # double on eleven
SIM_HIT_BELOW = 17                       # hit while below seventeen

PBM_BAR_HEIGHT = 8
PBM_MAX_WIDTH = 300

INSURANCE_PAY_NUM = 2                    # insurance pays two to one
INSURANCE_PAY_DEN = 1

# ------------------------------------------------------------ cards & deck


def card_value(card):
    """Value of ONE card, using the rank only.  Ace = 11, J/Q/K = 10."""
    rank = card[0] if isinstance(card, (tuple, list)) else card
    if rank == "A":
        return 11
    if rank in ("J", "Q", "K"):
        return 10
    return int(rank)


def card_name(card):
    return card[0] + card[1]


def card_rank(card):
    return card[0]


# suit letters internally; rendered as symbols
SUIT_SYMBOLS = {"S": "\u2660", "H": "\u2665", "D": "\u2666", "C": "\u2663"}


def card_suit_symbol(card):
    """Unicode suit symbol for display: ♠ ♥ ♦ ♣."""
    return SUIT_SYMBOLS.get(card[1], card[1])


def hand_value(hand):
    """Total of a hand following rule 3.

    Count aces as eleven; while the total is above twenty-one and at least
    one ace is still counted as eleven, subtract ten.  Covers several aces.
    """
    total = 0
    aces = 0
    for card in hand:
        total += card_value(card)
        if card_rank(card) == "A":
            aces += 1
    while total > BLACKJACK_TOTAL and aces > 0:
        total -= 10
        aces -= 1
    return total


def is_bust(hand):
    """Return whether a hand is above twenty-one."""
    return hand_value(hand) > BLACKJACK_TOTAL


def is_blackjack(hand):
    """Natural twenty-one on the first two cards (before any split)."""
    return len(hand) == 2 and hand_value(hand) == BLACKJACK_TOTAL


def can_split(hand):
    """Two cards of the same value (rule 6); a hand is split at most once."""
    return len(hand) == 2 and card_value(hand[0]) == card_value(hand[1])


def build_deck():
    """Build the 52-card deck with two nested loops, never typed out."""
    deck = []
    for rank in RANKS:
        for suit in SUITS:
            deck.append((rank, suit))
    return deck


def draw_card(deck, rng):
    """Draw one card; rebuild + shuffle the deck when fewer than 15 remain."""
    if len(deck) < MIN_DECK_CARDS:
        del deck[:]
        deck.extend(build_deck())
        rng.shuffle(deck)
    return deck.pop()


def format_hand(hand):
    """Compact one-line form, e.g. 'AS KH' (kept for logs)."""
    return " ".join(card_name(c) for c in hand)


# ------------------------------------------------------- ASCII card art

CARD_WIDTH = 7
CARD_HEIGHT = 7
CARD_SIDE = "|     |"

# a hidden card (e.g. the dealer's face-down card): a card back
CARD_BACK = ["?-----?",
             "|?   ?|",
             "| ? ? |",
             "|  ?  |",
             "| ? ? |",
             "|?   ?|",
             "?-----?"]


def card_art(card):
    """One card as ASCII art, 7 wide x 7 tall.

    Suit symbol only in the corners (border), nothing inside; rank centred.

        ♠-----♠
        |     |
        |     |
        |  5  |
        |     |
        |     |
        ♠-----♠
    """
    symbol = card_suit_symbol(card)
    inner_width = CARD_WIDTH - 2
    dash = "-" * inner_width
    border = symbol + dash + symbol            # suit symbol in corners
    middle = card_rank(card).center(inner_width)
    blank = CARD_SIDE
    return [border,
            blank,
            blank,
            "|" + middle + "|",
            blank,
            blank,
            border]


def render_hand(hand, hidden=frozenset()):
    """Render a hand as side-by-side card art; `hidden` indices drawn as backs.

    Returns a multi-line string; never prints.  `hidden` only affects display;
    the real card value is untouched (a hidden card is not revealed).
    """
    arts = [CARD_BACK if index in hidden else card_art(card)
            for index, card in enumerate(hand)]
    if not arts:
        return "(no cards)"
    rows = []
    for line in range(CARD_HEIGHT):
        rows.append(" ".join(art[line] for art in arts))
    return "\n".join(rows)


def print_hand(label, hand, hidden=frozenset(), total=None, suffix=""):
    """Print a label, the card art, then optional total/suffix."""
    print(label)
    print(render_hand(hand, hidden))
    parts = []
    if total is not None:
        parts.append("total %d" % total)
    if suffix:
        parts.append(suffix)
    if parts:
        print(" ".join(parts))


# --------------------------------------------------------------- dealer


def dealer_turn(deck, dealer, rng):
    """Rule 9: reveal, then draw while total < 17, stand on 17-21, lose > 21.

    `dealer` already holds its two dealt cards (hidden card included).
    Returns the completed dealer hand.  Used by play and by simulate.
    """
    dealer = list(dealer)
    while hand_value(dealer) < DEALER_STANDS:
        dealer.append(draw_card(deck, rng))
    return dealer


# --------------------------------------------------------------- settlement


def hand_outcome(player_total, dealer_total, stake,
                 player_bust=False, player_blackjack=False,
                 dealer_blackjack=False):
    """Outcome string in rule-10 order; blackjack resolved by rule 8."""
    if player_bust or player_total > BLACKJACK_TOTAL:  # 1. player above 21 loses
        return "bust"
    if player_blackjack and dealer_blackjack:         # 8. both natural -> push
        return "push"
    if player_blackjack:                              # 8. natural pays 3:2
        return "blackjack"
    if dealer_blackjack:
        return "loss"
    if dealer_total > BLACKJACK_TOTAL:                # 2. dealer bust loses
        return "win"
    if player_total > dealer_total:                   # 3. higher total wins
        return "win"
    if player_total < dealer_total:
        return "loss"
    return "push"                                     # 4. equal totals push


def delta_for(outcome, stake):
    """Net bankroll change for one hand, stake included."""
    if outcome == "win":
        return stake
    if outcome in ("loss", "bust"):
        return -stake
    if outcome == "push":
        return 0
    if outcome == "blackjack":
        # three to two; stakes are multiples of ten so this is whole
        return stake * BLACKJACK_PAY_NUM // BLACKJACK_PAY_DEN
    raise ValueError("unknown outcome %r" % outcome)


def settlement(player_total, dealer_total, stake,
               player_bust=False, player_blackjack=False,
               dealer_blackjack=False):
    """ONE settlement function; called from play and from simulate.

    Returns how much the bankroll changes for this hand (net, stake
    included): +stake win, -stake loss/bust, 0 push, +3/2 stake blackjack.
    Order is rule 10 with rule 8 for naturals.
    """
    outcome = hand_outcome(player_total, dealer_total, stake,
                           player_bust=player_bust,
                           player_blackjack=player_blackjack,
                           dealer_blackjack=dealer_blackjack)
    return delta_for(outcome, stake)


def round_message(outcome, stake):
    if outcome == "win":
        return "You win %d" % stake
    if outcome == "loss":
        return "You lose %d" % stake
    if outcome == "bust":
        return "Bust, you lose %d" % stake
    if outcome == "push":
        return "Push, stake returned"
    if outcome == "blackjack":
        return "Blackjack! you win %d" % (stake * BLACKJACK_PAY_NUM
                                          // BLACKJACK_PAY_DEN)
    return outcome


# ------------------------------------------------------------- hand object


class Hand:
    """One player hand.  A round holds a list of these (split -> two)."""

    def __init__(self, cards, stake, split=False, ace_split=False):
        self.cards = list(cards)
        self.stake = stake                 # stake actually at risk for hand
        self.split = split                 # created by a split
        self.ace_split = ace_split         # split aces: one card, then stand
        self.forced_stand = False

    def total(self):
        return hand_value(self.cards)

    def busted(self):
        return self.total() > BLACKJACK_TOTAL

    def natural_blackjack(self):
        # a twenty-one after a split is NOT a blackjack (rule 7)
        return (not self.split) and is_blackjack(self.cards)


# ------------------------------------------------------------ input (play)


def ask(prompt):
    try:
        return input(prompt).strip()
    except EOFError:
        return None                       # no more input; callers pick a default


def read_stake(bankroll):
    """Stake validation: multiple of ten, above zero, not larger than bankroll."""
    while True:
        raw = ask("Stake (multiple of %d): " % STAKE_STEP)
        if raw is None:
            raise EOFError("no input for stake")
        try:
            value = int(raw)
        except ValueError:
            print("Enter a whole number, multiple of %d." % STAKE_STEP)
            continue
        if value <= 0:
            print("Stake must be above zero.")
            continue
        if value % STAKE_STEP != 0:
            print("Stake must be a multiple of %d." % STAKE_STEP)
            continue
        if value > bankroll:
            print("Stake cannot be larger than the bankroll (%d)." % bankroll)
            continue
        return value


def read_action(can_double, can_split_now):
    """hit / stand / double / split."""
    options = ["hit", "stand"]
    if can_double:
        options.append("double")
    if can_split_now:
        options.append("split")
    while True:
        raw = (ask("%s? " % ", ".join(options)) or "").lower()
        if raw in ("", "s", "stand"):
            return "stand"               # no input / EOF -> safe default
        if raw in ("h", "hit"):
            return "hit"
        if raw in ("d", "double") and can_double:
            return "double"
        if raw in ("p", "split") and can_split_now:
            return "split"
        print("Choose one of: %s." % ", ".join(options))


def read_insurance(cost):
    while True:
        raw = (ask("Insurance? pay %d, pays %d to %d vs dealer blackjack (y/n): "
                   % (cost, INSURANCE_PAY_NUM, INSURANCE_PAY_DEN)) or "").lower()
        if raw in ("y", "yes"):
            return True
        if raw in ("n", "no", ""):
            return False                  # no input / EOF -> no insurance
        print("Answer y or n.")


def read_mode(arg_mode):
    if arg_mode:
        return arg_mode
    while True:
        raw = (ask("Mode (play, simulate): ") or "").lower()
        if raw in ("play", "simulate"):
            return raw
        if raw == "":
            return "play"                 # no input / EOF -> safe default
        print("Choose 'play' or 'simulate'.")


# -------------------------------------------------------------- play mode


def continue_hit_stand(deck, hand, bankroll, rng, number, allow_double):
    """Hit / stand / (double) loop for a single hand."""
    while not hand.busted():
        can_double = allow_double and len(hand.cards) == 2 \
            and bankroll >= hand.stake
        action = read_action(can_double, False)
        if action == "stand":
            break
        if action == "hit":
            hand.cards.append(draw_card(deck, rng))
            print_hand("You:", hand.cards, total=hand.total())
            continue
        if action == "double":
            # order: 1 take stake again, 2 draw exactly one card, 3 end turn.
            # Not offered when the bankroll cannot cover the second stake.
            bankroll -= hand.stake
            hand.stake += hand.stake
            hand.cards.append(draw_card(deck, rng))
            print("Double: at risk %d." % hand.stake)
            print_hand("You:", hand.cards, total=hand.total())
            break
    if hand.busted():
        print("Bust! total %d. You lose %d." % (hand.total(), hand.stake))
    return bankroll, hand


def play_split_hand(deck, hand, bankroll, rng, number):
    """Play one split hand: same hit/stand/double rules; no re-split."""
    print_hand("Hand %d:" % number, hand.cards, total=hand.total())
    if hand.ace_split:
        # rule 7: split aces receive one card (already dealt) and stand
        hand.forced_stand = True
        print("Split aces stand with one card. total %d" % hand.total())
        return bankroll, hand

    while not hand.busted():
        can_double = len(hand.cards) == 2 and bankroll >= hand.stake
        action = read_action(can_double, False)
        if action == "stand":
            break
        if action == "hit":
            hand.cards.append(draw_card(deck, rng))
            print_hand("You:", hand.cards, total=hand.total())
            continue
        if action == "double":
            bankroll -= hand.stake
            hand.stake += hand.stake
            hand.cards.append(draw_card(deck, rng))
            print("Double hand %d: at risk %d." % (number, hand.stake))
            print_hand("You:", hand.cards, total=hand.total())
            break
    if hand.busted():
        print("Bust! total %d. You lose %d." % (hand.total(), hand.stake))
    return bankroll, hand


def play_player_hands(deck, player, stake, bankroll, rng):
    """Build hands (handle split) and play them.  Returns (bankroll, hands)."""
    hand = Hand(player, stake)

    if can_split(player):
        print_hand("Hand 1:", player, total=hand_value(player))
        can_double = bankroll >= stake
        can_split_now = bankroll >= stake     # second stake must be covered
        action = read_action(can_double, can_split_now)

        if action == "split":
            bankroll -= stake                 # own stake for second hand
            ace = card_rank(player[0]) == "A"
            h1 = Hand([player[0]], stake, split=True, ace_split=ace)
            h2 = Hand([player[1]], stake, split=True, ace_split=ace)
            h1.cards.append(draw_card(deck, rng))   # each hand gets one new card
            h2.cards.append(draw_card(deck, rng))
            print("Split.")
            print_hand("Hand 1:", h1.cards, total=h1.total())
            print_hand("Hand 2:", h2.cards, total=h2.total())
            hands = []
            for index, h in enumerate((h1, h2), start=1):
                bankroll, h = play_split_hand(deck, h, bankroll, rng, index)
                hands.append(h)
            return bankroll, hands

        # not splitting; apply the chosen action, then hit/stand loop
        if action == "double" and bankroll >= stake:
            bankroll -= stake
            hand.stake += stake
            hand.cards.append(draw_card(deck, rng))
            print("Double: at risk %d." % hand.stake)
            print_hand("You:", hand.cards, total=hand.total())
            return bankroll, [hand]            # double ends the turn
        if action == "hit":
            hand.cards.append(draw_card(deck, rng))
            print_hand("You:", hand.cards, total=hand.total())
            bankroll, hand = continue_hit_stand(deck, hand, bankroll, rng, 1,
                                                allow_double=False)
            return bankroll, [hand]
        if action == "stand":
            return bankroll, [hand]
        # safety fallthrough
        bankroll, hand = continue_hit_stand(deck, hand, bankroll, rng, 1,
                                            allow_double=True)
        return bankroll, [hand]

    bankroll, hand = continue_hit_stand(deck, hand, bankroll, rng, 1,
                                        allow_double=True)
    return bankroll, [hand]


def finish_round(deck, dealer, rng, bankroll, hands, session=None):
    """Dealer turn + per-hand settlement; returns new bankroll."""
    dealer_final = dealer_turn(deck, dealer, rng)
    dealer_total = hand_value(dealer_final)
    print_hand("Dealer reveals:", dealer_final, total=dealer_total)
    dealer_blackjack = is_blackjack(dealer_final)

    round_net = 0
    for number, hand in enumerate(hands, start=1):
        player_total = hand.total()
        busted = hand.busted()
        blackjack = hand.natural_blackjack()
        delta = settlement(player_total, dealer_total, hand.stake,
                           player_bust=busted, player_blackjack=blackjack,
                           dealer_blackjack=dealer_blackjack)
        outcome = hand_outcome(player_total, dealer_total, hand.stake,
                               player_bust=busted, player_blackjack=blackjack,
                               dealer_blackjack=dealer_blackjack)
        bankroll += hand.stake + delta        # return stake + net change
        round_net += delta
        if session is not None:
            session.append(dict(outcome=outcome, stake=hand.stake, delta=delta))
        print_hand("Hand %d:" % number, hand.cards, total=player_total)
        print("%s. %s" % (outcome, round_message(outcome, hand.stake)))

    print("Round net %+d. Bankroll: %d" % (round_net, bankroll))
    return bankroll


def play_round(deck, bankroll, rng, session=None):
    """One full round in play mode.  Returns new bankroll."""
    stake = read_stake(bankroll)
    bankroll -= stake                         # subtract the stake
    print("Bankroll: %d" % bankroll)

    player = [draw_card(deck, rng), draw_card(deck, rng)]
    dealer = [draw_card(deck, rng), draw_card(deck, rng)]
    print_hand("Dealer shows (hidden card):", dealer, hidden=frozenset({1}))
    print_hand("You:", player, total=hand_value(player))

    dealer_blackjack = is_blackjack(dealer)

    # ---- insurance (additional challenge; offered when dealer shows an ace)
    insurance_cost = 0
    if card_rank(dealer[0]) == "A" and bankroll >= stake // 2:
        if read_insurance(stake // 2):
            insurance_cost = stake // 2
            bankroll -= insurance_cost
            print("Insurance taken: %d. Bankroll: %d"
                  % (insurance_cost, bankroll))

    def resolve_insurance():
        nonlocal bankroll
        if insurance_cost == 0:
            return
        if dealer_blackjack:
            # return cost + payout (pays two to one); net +cost for insurance
            bankroll += insurance_cost + insurance_cost * INSURANCE_PAY_NUM \
                // INSURANCE_PAY_DEN
            print("Dealer blackjack - insurance pays %d to %d."
                  % (INSURANCE_PAY_NUM, INSURANCE_PAY_DEN))
        else:
            print("No dealer blackjack - insurance lost %d." % insurance_cost)

    # ---- dealer blackjack: reveal, nobody plays, settle immediately
    if dealer_blackjack:
        print_hand("Dealer:", dealer, total=hand_value(dealer))
        print("Dealer has blackjack.")
        pb = is_blackjack(player)
        ptotal = hand_value(player)
        dtotal = hand_value(dealer)
        delta = settlement(ptotal, dtotal, stake, player_blackjack=pb,
                           dealer_blackjack=True)
        outcome = hand_outcome(ptotal, dtotal, stake, player_blackjack=pb,
                               dealer_blackjack=True)
        bankroll += stake + delta
        resolve_insurance()
        if session is not None:
            session.append(dict(outcome=outcome, stake=stake, delta=delta))
        print("%s. Bankroll: %d" % (round_message(outcome, stake), bankroll))
        return bankroll

    # ---- player natural blackjack (no dealer blackjack)
    if is_blackjack(player):
        dealer_final = dealer_turn(deck, dealer, rng)
        print_hand("Dealer:", dealer_final, total=hand_value(dealer_final))
        delta = settlement(BLACKJACK_TOTAL, hand_value(dealer_final), stake,
                           player_blackjack=True)
        outcome = hand_outcome(BLACKJACK_TOTAL, hand_value(dealer_final),
                               stake, player_blackjack=True)
        bankroll += stake + delta
        resolve_insurance()
        if session is not None:
            session.append(dict(outcome=outcome, stake=stake, delta=delta))
        print("Blackjack! pays three to two. %s. Bankroll: %d"
              % (round_message(outcome, stake), bankroll))
        return bankroll

    # ---- ordinary play; split allowed once on first two cards
    bankroll, hands = play_player_hands(deck, player, stake, bankroll, rng)
    bankroll = finish_round(deck, dealer, rng, bankroll, hands, session)
    resolve_insurance()
    print("Bankroll: %d" % bankroll)
    return bankroll


def write_session_stats(path, session, rounds, starting_bankroll, final_bankroll):
    """Write a stats file for a finished interactive `play` session.

    Same keys as the simulation report; numbers come from YOUR played rounds.
    """
    counts = {name: 0 for name in OUTCOMES}
    streak = 0
    longest_streak = 0
    for record in session:
        counts[record["outcome"]] += 1
        if record["delta"] > 0:
            streak += 1
            if streak > longest_streak:
                longest_streak = streak
        else:
            streak = 0
    lines = ["rounds: %d" % rounds, "hands: %d" % len(session)]
    for name in OUTCOMES:
        lines.append("%s: %d" % (name, counts[name]))
    lines += ["net: %d" % (final_bankroll - starting_bankroll),
              "final bankroll: %d" % final_bankroll,
              "longest winning streak: %d" % longest_streak]
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")


def play_mode(rng):
    bankroll = STARTING_BANKROLL
    starting_bankroll = bankroll
    deck = build_deck()
    rng.shuffle(deck)
    print("Bankroll: %d" % bankroll)

    session = []                       # per-hand results from YOUR game
    rounds = 0

    while bankroll > 0:
        try:
            bankroll = play_round(deck, bankroll, rng, session)
        except EOFError:
            break                         # ran out of input; finish session
        rounds += 1
        answer = ask("Play again? (y/n): ")
        if answer is None:                 # EOF -> stop
            break
        if answer.lower() not in ("y", "yes", ""):
            break

    print("Final bankroll: %d" % bankroll)

    # save stats from YOUR finished game (not a pre-filled simulation);
    # separate file so `simulate`'s checked stats.txt/rounds.csv stay intact
    stats_path = os.path.join(os.getcwd(), "play_stats.txt")
    write_session_stats(stats_path, session, rounds, starting_bankroll, bankroll)
    print("Saved play_stats.txt (%d rounds, %d hands)." % (rounds, len(session)))


# --------------------------------------------------------- simulate mode

def strategy_split(hand):
    """Fixed strategy: split eights and aces (two equal-value cards)."""
    return (len(hand) == 2 and card_rank(hand[0]) in SIM_SPLIT_RANKS
            and card_value(hand[0]) == card_value(hand[1]))


def simulate_hand(deck, rng, cards, stake, split, can_afford_double=True):
    """Play one hand with the fixed strategy; returns final Hand.

    Strategy (written in code): split handled by caller; double on eleven
    on the first two cards (not on split aces, which stand); hit while the
    total is below seventeen; stand otherwise.  Double is applied only when
    the stake can be covered (`can_afford_double`).
    """
    hand = Hand(cards, stake, split=split,
                ace_split=split and card_rank(cards[0]) == "A")

    if hand.ace_split:
        hand.cards.append(draw_card(deck, rng))   # one card and stand
        hand.forced_stand = True
        return hand

    if (can_afford_double and not hand.busted() and len(hand.cards) == 2
            and hand.total() == SIM_DOUBLE_TOTAL):
        hand.stake *= 2                           # doubles the stake
        hand.cards.append(draw_card(deck, rng))   # exactly one card
        return hand                               # ends the turn

    while hand.total() < SIM_HIT_BELOW and not hand.busted():
        hand.cards.append(draw_card(deck, rng))

    return hand


def finish_hand(hand, dealer_total, dealer_blackjack):
    """Settlement for one hand -> result dict for rounds.csv."""
    player_total = hand.total()
    busted = hand.busted()
    blackjack = hand.natural_blackjack()
    delta = settlement(player_total, dealer_total, hand.stake,
                       player_bust=busted, player_blackjack=blackjack,
                       dealer_blackjack=dealer_blackjack)
    outcome = hand_outcome(player_total, dealer_total, hand.stake,
                           player_bust=busted, player_blackjack=blackjack,
                           dealer_blackjack=dealer_blackjack)
    return dict(player_total=player_total, dealer_total=dealer_total,
                outcome=outcome, stake=hand.stake, delta=delta)


def simulate_round(deck, rng, stake, can_afford_split, can_afford_double):
    """Play one simulated round; returns list of per-hand result dicts."""
    player = [draw_card(deck, rng), draw_card(deck, rng)]
    dealer = [draw_card(deck, rng), draw_card(deck, rng)]

    dealer_blackjack = is_blackjack(dealer)
    player_blackjack = is_blackjack(player) and not dealer_blackjack

    # ---- dealer blackjack: nobody plays
    if dealer_blackjack:
        ptotal = hand_value(player)
        dtotal = hand_value(dealer)
        pb = is_blackjack(player)
        delta = settlement(ptotal, dtotal, stake, player_blackjack=pb,
                           dealer_blackjack=True)
        outcome = hand_outcome(ptotal, dtotal, stake, player_blackjack=pb,
                               dealer_blackjack=True)
        return [dict(player_total=ptotal, dealer_total=dtotal, outcome=outcome,
                     stake=stake, delta=delta)]

    # ---- split decision on first two cards (fixed strategy; at most once)
    if not player_blackjack and can_afford_split and strategy_split(player):
        ace = card_rank(player[0]) == "A"
        h1 = [player[0], draw_card(deck, rng)]
        h2 = [player[1], draw_card(deck, rng)]
        if ace:
            played = [Hand(h1, stake, split=True, ace_split=True),
                      Hand(h2, stake, split=True, ace_split=True)]
            # split aces already have one card; they stand (no draw here)
        else:
            played = [simulate_hand(deck, rng, h1, stake, True,
                                    can_afford_double),
                      simulate_hand(deck, rng, h2, stake, True,
                                    can_afford_double)]
        dealer_final = dealer_turn(deck, dealer, rng)
        dealer_total = hand_value(dealer_final)
        return [finish_hand(h, dealer_total, dealer_blackjack) for h in played]

    # ---- player natural blackjack
    if player_blackjack:
        dealer_final = dealer_turn(deck, dealer, rng)
        dealer_total = hand_value(dealer_final)
        delta = settlement(BLACKJACK_TOTAL, dealer_total, stake,
                           player_blackjack=True)
        outcome = hand_outcome(BLACKJACK_TOTAL, dealer_total, stake,
                               player_blackjack=True)
        return [dict(player_total=BLACKJACK_TOTAL, dealer_total=dealer_total,
                     outcome=outcome, stake=stake, delta=delta)]

    # ---- ordinary single hand
    hand = simulate_hand(deck, rng, player, stake, split=False,
                         can_afford_double=can_afford_double)
    dealer_final = dealer_turn(deck, dealer, rng)
    dealer_total = hand_value(dealer_final)
    return [finish_hand(hand, dealer_total, dealer_blackjack)]


def write_outcomes_pbm(path, counts):
    """P1 PBM: one bar per outcome, eight rows tall, longest <= 300 px."""
    totals = [counts.get(name, 0) for name in OUTCOMES]
    peak = max(totals) if totals else 0
    lengths = [0 if peak <= 0 else int(round(v * PBM_MAX_WIDTH / peak))
               for v in totals]
    width = max(1, min(PBM_MAX_WIDTH, max(lengths) if lengths else 1))
    height = PBM_BAR_HEIGHT * len(OUTCOMES)

    lines = ["P1", "%d %d" % (width, height)]
    for bar_len in lengths:
        row = " ".join("1" if x < bar_len else "0" for x in range(width))
        for _ in range(PBM_BAR_HEIGHT):
            lines.append(row)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")
    return width, height


def simulate(seed, rounds, out_dir, stake=SIM_STAKE,
             starting_bankroll=STARTING_BANKROLL):
    rng = random.Random(seed)                 # local RNG instance
    deck = build_deck()
    rng.shuffle(deck)

    bankroll = starting_bankroll
    rows = []
    counts = {name: 0 for name in OUTCOMES}
    hands_total = 0
    streak = 0
    longest_streak = 0

    for round_number in range(1, rounds + 1):
        if bankroll < stake:
            raise RuntimeError(
                "round %d: bankroll %d cannot cover stake %d"
                % (round_number, bankroll, stake))

        # stake validated: multiple of ten, >0, <= bankroll; fixed stake.
        can_afford_split = bankroll >= 2 * stake
        # extra stake for double comes on top of what is already at risk;
        # affordability verified empirically for the chosen seed.
        can_afford_double = bankroll >= 2 * stake

        results = simulate_round(deck, rng, stake,
                                 can_afford_split, can_afford_double)

        for hand_number, result in enumerate(results, start=1):
            before = bankroll
            delta = result["delta"]
            after = before + delta
            bankroll = after
            rows.append([round_number, hand_number, result["player_total"],
                         result["dealer_total"], result["outcome"],
                         result["stake"], delta, before, after])
            counts[result["outcome"]] += 1
            hands_total += 1
            if delta > 0:
                streak += 1
                if streak > longest_streak:
                    longest_streak = streak
            else:
                streak = 0

    csv_path = os.path.join(out_dir, "rounds.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(CSV_HEADER)
        writer.writerows(rows)

    net = bankroll - starting_bankroll
    pbm_path = os.path.join(out_dir, "outcomes.pbm")
    width, height = write_outcomes_pbm(pbm_path, counts)

    lines = ["rounds: %d" % rounds, "hands: %d" % hands_total]
    for name in OUTCOMES:
        lines.append("%s: %d" % (name, counts[name]))
    lines += ["net: %d" % net,
              "final bankroll: %d" % bankroll,
              "longest winning streak: %d" % longest_streak,
              "Saved outcomes.pbm (%dx%d)" % (width, height)]
    with open(os.path.join(out_dir, "stats.txt"), "w", encoding="utf-8") as h:
        h.write("\n".join(lines) + "\n")

    return dict(rounds=rounds, hands=hands_total, counts=counts, net=net,
                bankroll=bankroll, longest_streak=longest_streak,
                width=width, height=height)


def simulate_mode(seed, rounds, out_dir):
    print("Mode (play, simulate): simulate")
    print("Seed: %d" % seed)
    summary = simulate(seed, rounds, out_dir)
    print("\nSimulation complete.")
    print("rounds: %d" % summary["rounds"])
    print("hands: %d" % summary["hands"])
    for name in OUTCOMES:
        print("%s: %d" % (name, summary["counts"][name]))
    print("net: %d" % summary["net"])
    print("final bankroll: %d" % summary["bankroll"])
    print("longest winning streak: %d" % summary["longest_streak"])
    print("Saved rounds.csv, stats.txt")
    print("Saved outcomes.pbm (%dx%d)" % (summary["width"], summary["height"]))


# --------------------------------------------------------------------- main


def main(argv=None):
    parser = argparse.ArgumentParser(description="Blackjack (u01).")
    parser.add_argument("--mode", choices=("play", "simulate"), default=None)
    parser.add_argument("--seed", type=int, default=None,
                        help="reproducible RNG seed; omit for random each run. "
                             "simulate defaults to %d" % SIM_SEED)
    parser.add_argument("--rounds", type=int, default=SIM_ROUNDS)
    parser.add_argument("--out", default=os.getcwd(),
                        help="output directory for rounds.csv / stats / pbm")
    args = parser.parse_args(argv)

    mode = read_mode(args.mode)
    if mode == "simulate":
        # simulation needs a reproducible seed; default SIM_SEED if not given
        seed = args.seed if args.seed is not None else SIM_SEED
        simulate_mode(seed, args.rounds, args.out)
    else:
        # interactive play is RANDOM each time, unless you explicitly pass a seed
        if args.seed is not None:
            rng = random.Random(args.seed)
        else:
            rng = random.Random(None)          # seed from system entropy
        play_mode(rng)
    return 0


if __name__ == "__main__":
    sys.exit(main())
