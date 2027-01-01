# Liberty Bell Slot Machine Simulator

A Python-based simulation of Charles Fey’s late-1890s Liberty Bell machine, one of the earliest automatic-payout, three-reel slot machines.

This project recreates the machine’s reels, symbols, winning combinations, and payout calculations for educational and historical purposes. It does not accept real money or provide gambling services.

## Features

- Three-reel Liberty Bell slot-machine simulation
- Historical symbols and reel distributions
- Automatic payout calculation
- Win statistics and expected-return analysis
- Command-line gameplay
- Probability and payout analysis

## Getting Started

The simulator requires **Python 3.12+** and has **zero runtime dependencies**. Development tooling (`pytest` and `ruff`) is managed with [`uv`](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/deechster/slot-game.git
cd slot-game
uv sync
```

### Usage

```bash
# Interactive walk-up play (20 nickels starting stake, 1 nickel per spin)
uv run liberty-bell

# Exact mathematical analysis across all 1,000 reel combinations
uv run liberty-bell --analyze

# Reproducible Monte Carlo simulation
uv run liberty-bell --simulate 10000 --seed 42

# View all options (including --stake, --no-delay, and --plain)
uv run liberty-bell --help
```

You can also run it as a module with `uv run python -m liberty_bell`.

### Development Checks

```bash
uv run pytest -v
uv run ruff check .
uv run ruff format --check .
```

## Charles Fey

Charles August Fey was a German-American engineer and inventor who, along with his business partners, began making slot machines in San Francisco, California, in 1894.

By 1899, Fey had improved upon a design created by one of his partners. He added a coin acceptor and an automatic payout mechanism, eliminating the need for an attendant to accept bets and distribute tickets or tokens for winning combinations.

The machine could now be operated on a bar top or stand and automatically dispense coins or tokens.

## The 1899 Liberty Bell Slot Machine

Although it was not the first machine of its type, the Liberty Bell significantly influenced the fledgling slot-machine industry. With its spinning reels, symbolic combinations, coin acceptor, lever, and automatic payout system, it united the features that people would later recognize as the first “one-armed bandits.”

## How It Works

### Walk-Up Play

Imagine that you have traveled back to the dawn of the twentieth century and walked into a saloon, social club, or corner pharmacy. On the counter sits a strange new machine: a cabinet with shiny metal feet and a card on the front explaining how to play.

You have some change in your pocket, including several nickels. You read the instructions, take a nickel from your pocket, and drop it into the coin slot. You pull the lever toward you with a ticking clunk, and the three reels begin spinning as the symbols flash by.

The first reel stops with a thunk on the Liberty Bell while the other two continue spinning, building anticipation. The second reel stops on another Liberty Bell. Now only the final reel continues to spin until—thunk—it stops on a third Liberty Bell.

A bell sounds, and 20 nickels clatter into the tray at the bottom of the cabinet. You have won the largest jackpot on your first spin. It is your lucky day! Care to bet another nickel on another spin?

### The Symbols

The 1899 Liberty Bell slot machine used the following symbols:

- **Liberty Bell** — The highest-value symbol and namesake of the machine.
- **Heart** — The next-highest-value symbol, taken from playing cards.
- **Diamond** — Another playing-card symbol and the third-highest-value symbol.
- **Spade** — The lowest-value playing-card symbol.
- **Horseshoe** — The lowest-value symbol that pays on its own.
- **Star** — A symbol that increases the payout for combinations involving horseshoes.

### The Reels

The 1899 Liberty Bell slot machine was designed with three spinning wheels, which are called reels in the slot-machine industry.

Each reel has 10 positions, called stops. Each stop has an equal chance of appearing. This produces:

$$
10 \times 10 \times 10 = 1{,}000
$$

possible stop combinations.

If the digits 0 through 9 were placed on each reel, spinning the machine would produce a result from 000 through 999.

To create the game, the symbols must be distributed across the stops. The following table shows how the 1899 Liberty Bell slot machine distributed its symbols across the three reels.

| Symbol | Reel 1 | Reel 2 | Reel 3 |
| :--- | :---: | :---: | :---: |
| Bell | 1 | 1 | 2 |
| Heart | 1 | 1 | 1 |
| Diamond | 1 | 1 | 3 |
| Spade | 2 | 2 | 2 |
| Horseshoe | 5 | 5 | 0 |
| Star | 0 | 0 | 2 |
| **Total** | **10** | **10** | **10** |

This table reveals several interesting features:

- Horseshoes appear only on the first two reels.
- Stars appear only on the third reel.
- The third reel contains two Liberty Bells.

### The Payout Rules

Like every game, a slot machine needs rules to determine whether you win and how much you win. Each spin costs 1 nickel (5¢). In modern gaming terminology, these are the winning combinations and payouts for this version of the 1899 Liberty Bell slot machine.

| Combination | Payout (Nickels) |
| :--- | :---: |
| 3 Liberty Bells | 20 |
| 3 Hearts | 16 |
| 3 Diamonds | 12 |
| 3 Spades | 8 |
| 2 Horseshoes (Reels 1 & 2) + 1 Star | 4 |
| 2 Horseshoes (Reels 1 & 2) + Any Other Symbol | 2 |

## Psychology and the Odds

The Liberty Bell’s reel layout produced a combination of frequent small wins, rare large wins, and apparent near misses.

The machine needed to pay out frequently enough to maintain players’ interest while retaining enough of the inserted money to provide a profit for the operator. The payout schedule and symbol distribution accomplished this by creating many small payouts while making the largest prizes relatively rare.

Let us examine the results over 1,000 pulls of the lever (at 1 nickel, or 5¢, per pull):

| Combination | Payout (Nickels) | Hits / 1,000 Pulls | Total Value (Nickels) | Total Value (Cents) |
| :--- | :---: | :---: | :---: | :---: |
| 3 Bells | 20 | 2 | 40 | 200 |
| 3 Hearts | 16 | 1 | 16 | 80 |
| 3 Diamonds | 12 | 3 | 36 | 180 |
| 3 Spades | 8 | 8 | 64 | 320 |
| 2 Horseshoes (Reels 1 & 2) + 1 Star | 4 | 50 | 200 | 1,000 |
| 2 Horseshoes (Reels 1 & 2) + Any Other Symbol | 2 | 200 | 400 | 2,000 |
| **Total** |  | **264** | **756** | **3,780** |

Across 1,000 pulls, the player can expect to receive one of the listed payouts approximately 264 times. Over 10 pulls, the expected number of winning spins is 2.64, although the actual results of any individual session may vary.

The high occurrence of horseshoes on the first two reels—five out of the ten stops on each reel—creates frequent combinations in which the player may appear to be close to a winning result. When a horseshoe appears on one of the first two reels but not the other, or when the final reel stops on a non-winning symbol, the result can feel like a near miss.

The three-Bell jackpot is twice as likely to occur as three Hearts under this reel layout: two combinations per 1,000 spins compared with one. However, the three-Bell payout is 20 nickels, compared with 16 nickels for three Hearts.

Each spin costs five cents (1 nickel). Over 1,000 spins, the player wagers 5,000 cents and receives an expected payout of 3,780 cents. The machine therefore returns:

$$
\frac{3{,}780}{5{,}000} = 75.6\%
$$

This is the return-to-player, or RTP, rate. The corresponding house edge is:

$$
100 - 75.6 = 24.4\%
$$

In other words, the machine retains an expected 1,220 cents for every 5,000 cents wagered over a sufficiently large number of plays.

So, if you won a Liberty Bell jackpot on your very first spin, as our walk-up player did, your best bet would be to put your winnings in your pocket and walk out the door knowing that you had beaten the odds. Or would you feel lucky enough to try for another Liberty Bell jackpot before putting all your winnings back into the machine?

## The Why

This project began as an effort to find a simple project for learning the Python programming language.

Dating myself, I remember typing a slot-machine program from a book or magazine listing into Microsoft BASIC, running on my family’s secondhand Kaypro II CP/M microcomputer sometime in the mid-1980s.

To make the project more interesting—and because of the vast amount of information available on the Internet—I fell down the rabbit hole of researching slot machines. I wanted to create a realistic game and simulation of one of the earliest one-armed bandits I could find. That research led me to the Wikipedia entry on the Liberty Bell slot machine, designed by Charles Fey.

Drawing on that and other websites, I eventually found enough information to begin the project.

By the time I had learned everything I needed to know about the 1899 Liberty Bell slot machine, however, my learning mission had changed. I had already learned Python through other means. My new goal was to learn how to set up and use local large language models on my barely capable system: a nine-year-old eighth-generation Intel Core i5-8400 with 32 GB of system RAM and a lowly AMD RX 580 with 8 GB of GDDR5 VRAM.

It worked but just barely.

Again, more time passed. I made several drafts of the Liberty Bell slot machine in local LLM chat without a harness and got frustrated with local AI and the tiny models available for a lowly 8 GB of VRAM. (My day job truly spoiled me.) I shopped around, watched as the RAM shortage made both the new and used GPU markets go crazy, and decided that for learning LLM tools it was cheaper to subscribe than to buy a new or used GPU—or even a new PC.

The code in this repository was generated with the assistance of local large language models and is now reviewed, modified, and improved by me, Google Antigravity, and a drive-by contributor. (Thanks, Higit!)

## Credits

I would like to recognize the research and contributions of others that helped provide the information required for this project.

- Wikipedia — General information:  
  https://en.wikipedia.org/wiki/Liberty_Bell_(game)

- Peter Mander — Information about the reel symbol layout:  
  https://carnotcycle.wordpress.com/2025/04/01/the-psychology-of-liberty-bell/
