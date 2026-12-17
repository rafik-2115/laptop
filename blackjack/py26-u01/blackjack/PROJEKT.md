# Project – Blackjack

**Individual Project Brief – Week 6 · u01**

You proposed this project yourself, so the rules below are your rules, tightened where the description had gaps. Read the brief this week; we discuss the plan on Monday, 23 November 2026 and set the deadline at that meeting.

## The Idea

You build a blackjack table that can be played and measured. One player against the dealer: place a bet, receive two cards, decide whether to hit or stand, the dealer draws to seventeen, the bets are settled and the bankroll moves. The rules that make the game interesting are the ones that cost work: an ace is worth eleven or one, a natural twenty-one pays three to two, and on the first two cards you may double your stake or split a pair into two separate hands.

The second half of the project is the same engine without a keyboard. Five hundred rounds, a fixed strategy, one CSV row per hand, and a picture that shows how the rounds ended. A game you can only play is a toy; a game you can simulate is a measurement.

## Why This Project Is Yours

You play cards, you like the arithmetic behind games of chance, and this proposal is yours — you know the rules well enough to describe them from memory. That is the best possible starting point: the program will not teach you blackjack, it will teach you how to turn a set of rules you already understand into code that never forgets a rule. When a rule is ambiguous, you will find it while writing the program, not while reading the brief.

## What You Already Have

- Lists, tuples, indexing and slicing — a hand is a list, a table of hands is a list of lists.
- `for` and `while`, conditions, comparison and logical operators.
- `%s`, `%d` and `%.2f` formatting, `len()`, and integer arithmetic.
- Files inside `with`, the `csv` module, and the PBM and PGM formats.
- Functions: `def`, parameters, `return`, and the difference between returning a value and printing it.

## The New Thing

`random` decides the deck, and a deck that is random is hard to test. Find out how to:

1. Which function shuffles a list in place, and what it returns.
2. What happens when you assign the return value of that function to a variable.
3. How to make a shuffle repeatable, so that a simulation can be run twice with the same result.
4. The difference between `random.shuffle()`, `random.choice()` and `random.sample()`.
5. Why a program that uses random numbers cannot be tested by running it once.
6. How to put the drawn card back — or why you must not, if the card leaves the deck.

**Write it down:** Create `notes.md` under `## The New Thing – random`. Write three sentences about the shuffle function you chose, one example with real cards, and the detail that surprised you. Finish with one sentence that explains how you will run the same round twice when you test.

## The Rules We Agreed

Write these down before you write code. Every line below becomes at least one condition in your program.

1. One deck of fifty-two cards. When fewer than fifteen cards remain, the deck is rebuilt and shuffled.
2. A card is worth its rank: `2` to `10` face value, `J`, `Q` and `K` are ten, an ace is eleven or one.
3. A hand is counted by adding the aces as eleven, then, while the total is above twenty-one and at least one ace is still counted as eleven, subtracting ten. This rule covers one ace and several aces.
4. The player and the dealer receive two cards each, and one dealer card stays hidden.
5. The player may hit or stand. Above twenty-one the hand loses immediately and the round ends.
6. Only on the first two cards: **double** doubles the stake, draws exactly one card and ends the turn; **split** takes two cards of the same value, turns them into two hands, and each hand receives one new card and its own stake.
7. After a split, a hand of aces receives one card and stands. A twenty-one made after a split counts as twenty-one, not as a blackjack. A hand is split at most once.
8. A blackjack is twenty-one on the first two cards, before any split. It pays three to two. If the dealer also has a blackjack, the round is a push.
9. The dealer reveals the hidden card, draws while the total is below seventeen, stands on seventeen to twenty-one and loses above twenty-one.
10. Settlement, in this order: a player hand above twenty-one loses; a dealer above twenty-one loses to every hand still standing; otherwise the higher total wins; equal totals are a push and the stake comes back.
11. Stakes are multiples of ten, so three to two always produces a whole number.

## The Plan

### Milestone 1 – The deck and the value of a card

Create `deck_lab.py`.

1. Build the deck from a list of ranks and a list of suits with two nested loops.
2. Write a function that returns the value of one card, using the rank only.
3. Print the value of every rank from `2` to `A`, one line each.
4. Shuffle the deck, print the first five cards, then set a seed, shuffle again and print the same five cards twice.
5. Prove there are fifty-two unique cards before the shuffle.

At the end of this step the same seed produces the same five cards in two separate runs.

### Milestone 2 – The value of a hand

1. Write a function that takes a hand (a list of cards) and returns its total, following rule 3.
2. Test it on these hands and print a table: `A 10`, `A A`, `A A 9`, `A A 9 5`, `K Q 5`, `A 2 3`.
3. Confirm the answers by hand and write them next to the program output.
4. Add one function that returns whether a hand is above twenty-one.

At the end of this step you can explain why `A A` is twelve and not twenty-two, without looking at the code.

**Write it down:** Add `## Milestone 2 – the value of a hand with an ace` to `notes.md`. Explain the rule in your own words, show two of the test hands with their totals, and name the case that would break a program that adds eleven to every ace and never corrects it.

### Milestone 3 – One round

Create `blackjack.py`.

1. Ask for a stake, accept only a multiple of ten that the bankroll can cover, and subtract it from the bankroll.
2. Deal two cards to the player and two to the dealer, printing one dealer card and hiding the other.
3. Let the player hit or stand in a loop until they stand or go above twenty-one.
4. Let the dealer play by rule 9 and print the revealed hand.
5. Settle the round by rule 10 and print the result, the amount won or lost and the new bankroll.
6. Start the bankroll at five hundred and let the player play again or leave.

At the end of this step one full round works and the bankroll is correct for a win, a loss, a push and a bust.

### Milestone 4 – Double

1. Offer `double` only when the player has exactly two cards.
2. On double, take the stake again from the bankroll, draw exactly one card and end the turn.
3. Print what happened and how much is now at risk.
4. Test it on a hand of eleven and on a hand of twenty.

At the end of this step a doubled win pays twice the original stake, and a doubled loss costs twice the original stake.

**Write it down:** Add `## Milestone 4 – double before and after the card` to `notes.md`. Describe the order of the three things that happen on double, and what your program does when the bankroll cannot cover the second stake.

### Milestone 5 – Split

1. Offer `split` only on the first two cards, when both cards have the same value.
2. Turn the two cards into two hands, give each hand one new card and its own stake, and print both hands.
3. Play each hand in turn with the same hit, stand and double rules.
4. Apply rule 7: aces receive one card and stand; twenty-one after a split pays one to one, not three to two.
5. Settle each hand separately and print the total result of the round.

At the end of this step a split of two eights produces two independent hands, two stakes and two results in one round.

**Write it down:** Add `## Milestone 5 – what changes after a split` to `notes.md`. Explain in four sentences what stops being one thing and becomes a list, and why the blackjack payout no longer applies. One sentence must say what your program does when the two split hands end differently.

### Milestone 6 – Simulation and the picture

1. Add a mode question at the start: `play` or `simulate`.
2. In `simulate`, play five hundred rounds without any keyboard input, with a fixed strategy written in the code: hit while below seventeen, double on eleven, split eights and aces.
3. Use a seed so that the same seed always produces the same file.
4. Write `rounds.csv` with one row per hand: `round,hand,player_total,dealer_total,outcome,stake,delta,bankroll_before,bankroll_after`. The `stake` column is the amount actually at risk in that hand; `outcome` is one of `win`, `loss`, `bust`, `push`, `blackjack`.
5. Write `stats.txt` with the number of rounds, the number of hands, the count of every outcome, the net result, the final bankroll and the longest winning streak.
6. Write `outcomes.pbm` with one bar per outcome, eight rows tall, the longest bar at most three hundred pixels.

## Example

```text
Mode (play, simulate): play
Bankroll: 500
Stake (multiple of 10): 20
Dealer shows: 9?
You: A 7          total 18
Hit, stand, double or split? stand
Dealer: 9 7       total 16
Dealer draws: 5    total 21
Dealer 21, you 18. You lose 20.
Bankroll: 480
```

```text
rounds.csv
round,hand,player_total,dealer_total,outcome,stake,delta,bankroll_before,bankroll_after
1,1,20,19,win,20,20,500,520
2,1,22,18,bust,20,-20,520,500
3,1,21,17,blackjack,20,30,500,530
4,1,19,19,push,20,0,530,530
5,1,18,22,win,20,20,530,550
5,2,17,22,win,20,20,550,570
```

```text
stats.txt
rounds: 500
hands: 512
win: 218
loss: 190
bust: 62
push: 34
blackjack: 8
net: -74
final bankroll: 426
longest winning streak: 7

Saved outcomes.pbm (300x40)
```

The numbers above come from an example run. Your seed and your strategy decide yours.

## Requirements

- One program, `blackjack.py`, started from the terminal with `python3 blackjack.py`.
- The rules are implemented as functions: one for the value of a card, one for the value of a hand, and one for the dealer turn at least. The same function is used everywhere, not copied.
- The deck is built by loops, never typed out by hand, and it is shuffled again when it runs low.
- The stake is validated: a multiple of ten, above zero, and not larger than the bankroll.
- `rounds.csv` is written with the `csv` module, one row per hand, with the header from Milestone 6.
- `delta` matches the outcome and the stake: `win` adds the stake, `bust` and `loss` subtract it, `push` changes nothing, `blackjack` adds one and a half times the stake.
- `outcomes.pbm` has a correct `P1` header, one bar per outcome and the categories are visible in `stats.txt`.

## Files

```text
blackjack/
├── deck_lab.py
├── blackjack.py
├── rounds.csv
├── outcomes.pbm
├── stats.txt
└── notes.md
```

Commit the whole directory to your repository and push it. A directory that exists only on your laptop cannot be checked.

Run `python3 check.py` in the project directory before you commit. It reads the files your program produced, not your code, and prints one line per requirement.

## How It Will Be Checked

- The deck test prints fifty-two unique cards.
- `A A` returns twelve, `A A 9` returns twenty-one and `K Q 5` returns twenty-five.
- Five hundred simulated rounds produce at least five hundred rows in `rounds.csv`, with at least one round split into two hands.
- `bankroll_after` in every row equals `bankroll_before` plus `delta`, and the first value of the next row equals the last value of the previous one.
- Every `delta` agrees with its `outcome` and `stake`.
- `stats.txt` counts and the rows of `rounds.csv` tell the same story.
- The bars in `outcomes.pbm` are proportional to the counts in `stats.txt`.
- You can explain the ace rule, the dealer rule and the order of settlement without the editor open.

**Hint:** Write the settlement as one small function that returns how much the bankroll changes, and call it from both the played game and the simulation. If the two modes compute the money in two different places, they will disagree and you will not know which one is right.

**Additional challenge:** Add a table of two to four players, one keyboard, taking turns — the version you described in your proposal. Each player needs a name, a bankroll and their own hands, so the round has to loop over players instead of over one hand. Then add insurance: when the dealer's visible card is an ace, the player may pay half the stake to insure against a dealer blackjack.

## Suggested Learning Resources

- [The `random` module – shuffling and seeds](https://docs.python.org/3/library/random.html)
- [Defining functions – arguments, return values and scope](https://docs.python.org/3/tutorial/controlflow.html#defining-functions)
- [The `csv` module – reading and writing tabular data](https://docs.python.org/3/library/csv.html)
- [Netpbm – description of the PBM format](https://netpbm.sourceforge.net/doc/pbm.html)
- [Blackjack – the rules and the dealer's play](https://en.wikipedia.org/wiki/Blackjack)

**Final goal:** By the end of this project, you should have a blackjack table with an ace rule, a dealer policy, double, split, correct settlement and a bankroll, plus a simulation that plays five hundred rounds, writes one row per hand and draws the outcomes — using functions, loops, conditions, `%` formatting and files from the first five weeks.
