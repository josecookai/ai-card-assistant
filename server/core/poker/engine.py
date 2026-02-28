"""
Texas Hold'em Poker Engine
德州扑克游戏引擎
"""

from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import random


class Suit(Enum):
    SPADES = "♠"
    HEARTS = "♥"
    CLUBS = "♣"
    DIAMONDS = "♦"


@dataclass
class Card:
    rank: str  # 2-10, J, Q, K, A
    suit: Suit
    
    def __str__(self):
        return f"{self.suit.value}{self.rank}"
    
    def to_int(self) -> int:
        """Convert rank to numeric value for comparison"""
        ranks = {'2': 2, '3': 3, '4': 4, '5': 5, '6': 6, '7': 7, '8': 8, 
                 '9': 9, '10': 10, 'J': 11, 'Q': 12, 'K': 13, 'A': 14}
        return ranks.get(self.rank, 0)


class HandRank(Enum):
    HIGH_CARD = 1
    PAIR = 2
    TWO_PAIR = 3
    THREE_KIND = 4
    STRAIGHT = 5
    FLUSH = 6
    FULL_HOUSE = 7
    FOUR_KIND = 8
    STRAIGHT_FLUSH = 9
    ROYAL_FLUSH = 10


class PokerEngine:
    """Texas Hold'em poker engine with odds calculation"""
    
    SUITS = [Suit.SPADES, Suit.HEARTS, Suit.CLUBS, Suit.DIAMONDS]
    RANKS = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']
    
    def __init__(self):
        self.deck = [Card(r, s) for s in self.SUITS for r in self.RANKS]
    
    def analyze(self, hand: List[Dict], table: Optional[List] = None, context: Optional[Dict] = None) -> Dict:
        """
        Analyze poker hand and calculate odds
        
        Args:
            hand: Hole cards [{rank, suit}, ...]
            table: Community cards on table
            context: Game context (pot, bet to call, etc.)
        
        Returns:
            Recommendation with equity calculation
        """
        hole = [Card(c['rank'], Suit(c['suit'])) for c in hand]
        board = [Card(c['rank'], Suit(c['suit'])) for c in (table or [])]
        
        # Calculate current hand strength
        current_strength = self.evaluate_hand(hole, board)
        
        # Calculate equity (win probability)
        equity = self.calculate_equity(hole, board)
        
        # Calculate pot odds
        pot_size = context.get('pot', 0) if context else 0
        to_call = context.get('to_call', 0) if context else 0
        pot_odds = self.calculate_pot_odds(pot_size, to_call)
        
        # Determine recommended action
        action, confidence = self._get_recommendation(
            equity, pot_odds, current_strength, context
        )
        
        return {
            "recommendation": action,
            "confidence": confidence,
            "alternatives": self._get_alternatives(action),
            "reasoning": f"""
🎴 Your Hand: {self._format_cards(hole)}
🃏 Board: {self._format_cards(board) if board else "(Pre-flop)"}

📊 Current Strength:
{current_strength['hand_rank'].name.replace('_', ' ')}
Best 5-card: {self._format_cards(current_strength['best_hand'])}

🎯 Equity Analysis:
- Win probability: {equity['win']:.1%}
- Tie probability: {equity['tie']:.1%}
- Total equity: {equity['total']:.1%}

💰 Pot Odds:
- Pot: ${pot_size}
- To call: ${to_call}
- Pot odds: {pot_odds:.1%}
- Required equity: {pot_odds:.1%}

📈 Recommendation:
{self._format_recommendation(action, equity, pot_odds)}

💡 Strategy Notes:
{self._get_strategy_notes(current_strength, equity, context)}
            """.strip()
        }
    
    def evaluate_hand(self, hole: List[Card], board: List[Card]) -> Dict:
        """Evaluate best 5-card hand from hole and board cards"""
        all_cards = hole + board
        
        if len(all_cards) < 5:
            # Pre-flop or incomplete
            return {
                'hand_rank': HandRank.HIGH_CARD,
                'best_hand': sorted(all_cards, key=lambda c: c.to_int(), reverse=True)[:5],
                'value': 0
            }
        
        # Find best 5-card combination
        from itertools import combinations
        
        best_rank = HandRank.HIGH_CARD
        best_hand = []
        best_value = 0
        
        for combo in combinations(all_cards, 5):
            rank, value = self._rank_five_card(list(combo))
            if value > best_value:
                best_rank = rank
                best_hand = list(combo)
                best_value = value
        
        return {
            'hand_rank': best_rank,
            'best_hand': sorted(best_hand, key=lambda c: c.to_int(), reverse=True),
            'value': best_value
        }
    
    def _rank_five_card(self, cards: List[Card]) -> Tuple[HandRank, int]:
        """Rank a 5-card hand"""
        ranks = sorted([c.to_int() for c in cards], reverse=True)
        suits = [c.suit for c in cards]
        
        is_flush = len(set(suits)) == 1
        is_straight = self._is_straight(ranks)
        
        # Count ranks
        rank_counts = {}
        for r in ranks:
            rank_counts[r] = rank_counts.get(r, 0) + 1
        counts = sorted(rank_counts.values(), reverse=True)
        
        # Determine hand rank
        if is_straight and is_flush:
            if ranks == [14, 13, 12, 11, 10]:
                return HandRank.ROYAL_FLUSH, 1000000
            return HandRank.STRAIGHT_FLUSH, 900000 + max(ranks) * 100
        
        if counts == [4, 1]:
            quad_rank = [r for r, c in rank_counts.items() if c == 4][0]
            kicker = [r for r, c in rank_counts.items() if c == 1][0]
            return HandRank.FOUR_KIND, 800000 + quad_rank * 100 + kicker
        
        if counts == [3, 2]:
            trip_rank = [r for r, c in rank_counts.items() if c == 3][0]
            pair_rank = [r for r, c in rank_counts.items() if c == 2][0]
            return HandRank.FULL_HOUSE, 700000 + trip_rank * 100 + pair_rank
        
        if is_flush:
            return HandRank.FLUSH, 600000 + self._hand_value(ranks)
        
        if is_straight:
            # Ace-low straight
            if ranks == [14, 5, 4, 3, 2]:
                return HandRank.STRAIGHT, 500000 + 5
            return HandRank.STRAIGHT, 500000 + max(ranks)
        
        if counts == [3, 1, 1]:
            trip_rank = [r for r, c in rank_counts.items() if c == 3][0]
            kickers = sorted([r for r, c in rank_counts.items() if c == 1], reverse=True)
            return HandRank.THREE_KIND, 400000 + trip_rank * 10000 + kickers[0] * 100 + kickers[1]
        
        if counts == [2, 2, 1]:
            pairs = sorted([r for r, c in rank_counts.items() if c == 2], reverse=True)
            kicker = [r for r, c in rank_counts.items() if c == 1][0]
            return HandRank.TWO_PAIR, 300000 + pairs[0] * 10000 + pairs[1] * 100 + kicker
        
        if counts == [2, 1, 1, 1]:
            pair_rank = [r for r, c in rank_counts.items() if c == 2][0]
            kickers = sorted([r for r, c in rank_counts.items() if c == 1], reverse=True)
            return HandRank.PAIR, 200000 + pair_rank * 10000 + self._hand_value(kickers[:3])
        
        return HandRank.HIGH_CARD, 100000 + self._hand_value(ranks)
    
    def _is_straight(self, ranks: List[int]) -> bool:
        """Check if ranks form a straight"""
        unique = sorted(set(ranks), reverse=True)
        if len(unique) < 5:
            return False
        
        # Check normal straight
        for i in range(len(unique) - 4):
            if unique[i] - unique[i+4] == 4:
                return True
        
        # Check ace-low straight (A-5-4-3-2)
        if 14 in unique and all(r in unique for r in [5, 4, 3, 2]):
            return True
        
        return False
    
    def _hand_value(self, ranks: List[int]) -> int:
        """Calculate hand value for comparison"""
        value = 0
        for i, r in enumerate(ranks):
            value += r * (14 ** (4 - i))
        return value
    
    def calculate_equity(self, hole: List[Card], board: List[Card], 
                        num_opponents: int = 1, iterations: int = 1000) -> Dict:
        """Monte Carlo simulation for equity calculation"""
        wins = 0
        ties = 0
        
        known_cards = set((c.rank, c.suit) for c in hole + board)
        remaining_deck = [c for c in self.deck if (c.rank, c.suit) not in known_cards]
        
        for _ in range(iterations):
            # Shuffle remaining deck
            deck_copy = remaining_deck[:]
            random.shuffle(deck_copy)
            
            # Deal opponent hands
            opponents = []
            idx = 0
            for _ in range(num_opponents):
                opp_hole = deck_copy[idx:idx+2]
                opponents.append(opp_hole)
                idx += 2
            
            # Complete board if needed
            complete_board = board[:]
            while len(complete_board) < 5:
                complete_board.append(deck_copy[idx])
                idx += 1
            
            # Compare hands
            my_strength = self.evaluate_hand(hole, complete_board)['value']
            opp_strengths = [self.evaluate_hand(opp, complete_board)['value'] for opp in opponents]
            
            if my_strength > max(opp_strengths):
                wins += 1
            elif my_strength == max(opp_strengths):
                ties += 1
        
        return {
            'win': wins / iterations,
            'tie': ties / iterations,
            'total': (wins + 0.5 * ties) / iterations
        }
    
    def calculate_pot_odds(self, pot: float, to_call: float) -> float:
        """Calculate pot odds as percentage"""
        if to_call == 0:
            return 0
        return to_call / (pot + to_call)
    
    def _get_recommendation(self, equity: Dict, pot_odds: float, 
                           hand_strength: Dict, context: Optional[Dict]) -> Tuple[str, float]:
        """Determine recommended action"""
        total_equity = equity['total']
        
        # Fold if equity < pot odds
        if total_equity < pot_odds:
            return "FOLD 🚫", 0.9
        
        # Raise if strong hand and good equity
        if hand_strength['hand_rank'].value >= HandRank.THREE_KIND.value and total_equity > 0.6:
            return "RAISE 📈", 0.85
        
        # Call if marginally profitable
        if total_equity > pot_odds * 1.2:
            return "CALL ✅", 0.75
        
        # Default
        return "CHECK/CALL ⚠️", 0.6
    
    def _get_alternatives(self, action: str) -> List[str]:
        """Get alternative actions"""
        if "FOLD" in action:
            return ["CALL (if pot odds improve)", "All-in bluff (high risk)"]
        elif "RAISE" in action:
            return ["Call and see flop", "All-in for max pressure"]
        else:
            return ["Fold (if facing large bet)", "Raise (if in position)"]
    
    def _format_cards(self, cards: List[Card]) -> str:
        """Format cards for display"""
        return ' '.join(str(c) for c in cards)
    
    def _format_recommendation(self, action: str, equity: Dict, pot_odds: float) -> str:
        """Format recommendation details"""
        lines = [
            f"Action: {action}",
            f"",
            f"Decision Math:",
            f"  Your equity: {equity['total']:.1%}",
            f"  Pot odds: {pot_odds:.1%}",
        ]
        
        if equity['total'] > pot_odds:
            lines.append(f"  ✅ +EV call (edge: {(equity['total'] - pot_odds)*100:.1f}%)")
        else:
            lines.append(f"  ❌ -EV call (gap: {(pot_odds - equity['total'])*100:.1f}%)")
        
        return '\n'.join(lines)
    
    def _get_strategy_notes(self, hand_strength: Dict, equity: Dict, context: Optional[Dict]) -> str:
        """Generate strategy notes"""
        notes = []
        
        rank = hand_strength['hand_rank']
        if rank.value >= HandRank.FULL_HOUSE.value:
            notes.append("🎯 Monster hand - maximize value")
        elif rank.value >= HandRank.STRAIGHT.value:
            notes.append("🔥 Strong made hand - bet for value")
        elif rank == HandRank.PAIR:
            notes.append("⚠️ Weak pair - cautious play")
        
        if equity['win'] > 0.7:
            notes.append("💪 Heavy favorite - charge max")
        elif equity['win'] < 0.3:
            notes.append("🎲 Underdog - need improvement")
        
        return '\n'.join(notes) if notes else "Play position and reads"