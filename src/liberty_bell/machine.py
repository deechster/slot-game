"""Historical configuration and constants for the 1899 Liberty Bell machine."""

from enum import StrEnum


class Symbol(StrEnum):
    """Symbols appearing on Charles Fey's 1899 Liberty Bell reels."""

    BELL = "Bell"
    HEART = "Heart"
    DIAMOND = "Diamond"
    SPADE = "Spade"
    HORSESHOE = "Horseshoe"
    STAR = "Star"


type Reel = tuple[Symbol, ...]

BET_COST_NICKELS = 1
NICKEL_VALUE_CENTS = 5
DEFAULT_STARTING_NICKELS = 20

SYMBOL_DISPLAY: dict[Symbol, str] = {
    Symbol.BELL: "🔔 Bell",
    Symbol.HEART: "❤️ Heart",
    Symbol.DIAMOND: "♦️ Diamond",
    Symbol.SPADE: "♠️ Spade",
    Symbol.HORSESHOE: "🧲 Horseshoe",
    Symbol.STAR: "⭐ Star",
}

# Explicit 10-stop reel strips matching README.md and docs/design.md.
REEL_1: Reel = (
    Symbol.BELL,
    Symbol.HEART,
    Symbol.DIAMOND,
    Symbol.SPADE,
    Symbol.SPADE,
    Symbol.HORSESHOE,
    Symbol.HORSESHOE,
    Symbol.HORSESHOE,
    Symbol.HORSESHOE,
    Symbol.HORSESHOE,
)

REEL_2: Reel = (
    Symbol.BELL,
    Symbol.HEART,
    Symbol.DIAMOND,
    Symbol.SPADE,
    Symbol.SPADE,
    Symbol.HORSESHOE,
    Symbol.HORSESHOE,
    Symbol.HORSESHOE,
    Symbol.HORSESHOE,
    Symbol.HORSESHOE,
)

REEL_3: Reel = (
    Symbol.BELL,
    Symbol.BELL,
    Symbol.HEART,
    Symbol.DIAMOND,
    Symbol.DIAMOND,
    Symbol.DIAMOND,
    Symbol.SPADE,
    Symbol.SPADE,
    Symbol.STAR,
    Symbol.STAR,
)

REELS: tuple[Reel, Reel, Reel] = (REEL_1, REEL_2, REEL_3)

# Three-of-a-kind payouts in nickels.
THREE_OF_A_KIND_PAYOUTS: dict[Symbol, int] = {
    Symbol.BELL: 20,
    Symbol.HEART: 16,
    Symbol.DIAMOND: 12,
    Symbol.SPADE: 8,
}

# Two-Horseshoe payouts (Reels 1 & 2) in nickels.
TWO_HORSESHOES_STAR_PAYOUT = 4
TWO_HORSESHOES_OTHER_PAYOUT = 2
