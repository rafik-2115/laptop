# Notes – Blackjack

u01 · project week, 16–23 November 2026

Write in your own words. Two to five sentences per section are enough: the rule,
one example with real values, and the detail that surprised you. Write from
memory first, then open the documentation and correct anything wrong. A heading
with no text under it is not a note yet.

`check.py` looks for these headings, so keep them exactly as they are. Text under
a heading is yours; the heading is the part that must not change.

## The New Thing – random

The shuffle function is `random.shuffle(list)`. It shuffles the list **in place**
and returns `None`, so assigning its return value to a variable (`deck =
random.shuffle(deck)`) wipes your deck; call `random.shuffle(deck)` and keep
using `deck`. With a shuffled 52-card deck `['2S','3S',...,'AS']`, drawing five
cards might give `7H, KC, 2D, AS, 9S`; shuffling two fresh copies with the same
seed gives the identical five. `random.shuffle()` reorders one list in place,
`random.choice(seq)` picks one random element, and `random.sample(seq, k)` returns
`k` distinct elements as a new list without touching the original. The surprise
is that shuffle returns `None`, not the shuffled list. To run the same round
twice when testing, call `random.seed(N)` (or use `random.Random(N)`) with a
fixed `N` before shuffling each time, so the same seed always rebuilds the same
shuffle and the same round.

## Milestone 2 – the value of a hand with an ace

An ace counts as eleven or one. The rule for a whole hand: add every card with
each ace as eleven, then, while the total is above twenty-one and at least one
ace is still counted as eleven, subtract ten (turn that ace into one); this
repeats for several aces. `A A` is eleven + eleven = 22, then subtract ten once
to get twelve, because one ace stays eleven and one becomes one; it is not
twenty-two, because an ace can count as one. Two test hands: `A A 9` is
11+11+9 = 31, then subtract ten to twenty-one; `K Q 5` is 10+10+5 = twenty-five.
The case that breaks a program which adds eleven to every ace and never corrects
it is any hand with one or more aces where the eleven pushes the total above
twenty-one — e.g. `A A` would report twenty-two (or `A 10 K` thirty-two)
instead of twelve (or twenty-one); only the correction loop rescues it.

## Milestone 4 – double before and after the card

On **double**, three things happen in order: (1) the player takes a second
stake equal to the first from the bankroll, so twice as much is now at risk;
(2) exactly one card is drawn; (3) the turn ends — no further hitting or
standing. Settlement then uses the full (doubled) stake, so a doubled win pays
twice the original stake and a doubled loss costs twice the original stake. A
hand of eleven is a classic double (drawing a ten makes twenty-one); a hand of
twenty has little to gain and can be offered but is usually declined. `double`
is offered only on the first two cards. When the bankroll cannot cover the
second stake, the `double` option is **not offered** (and rejected if requested);
the player can only hit or stand, keeping the original stake.

## Milestone 5 – what changes after a split

When a pair of equal value is split, what stops being one thing and becomes a
list: one hand becomes two hands, each starting with one of the pair plus one
newly dealt card; one stake becomes two stakes (each hand needs its own, taken
from the bankroll); one hit/stand decision becomes a separate sequence per hand
played in turn; and one settlement becomes two separate settlements against the
dealer's single hand. The blackjack payout no longer applies because a natural
twenty-one requires two cards on the first deal before any split — a twenty-one
made on a split hand counts as ordinary twenty-one and pays one to one, not
three to two; likewise split aces receive one card and stand. The two hands are
settled separately and their results added for the round total. If the two split
hands end differently, each is paid on its own merits — e.g. one may win while
the other loses or busts, one may push while the other wins — and the round's
net result is the sum of the two independent outcomes.

## Questions I still have

- Does the dealer still draw to seventeen when every player has already busted
  or has a natural blackjack, or can that be skipped since it cannot change the
  result? (I run the dealer turn always for a recorded total.)
- Insurance pays two to one in my `play` mode; is half-stake insurance with a
  2:1 payout the intended reading, and should insurance ever appear in the
  `simulate` CSV given `check.py` requires `delta` to equal a fixed function of
  `outcome` and `stake`? (I keep insurance out of simulation.)
