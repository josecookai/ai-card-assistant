"""
Guandan Game Engine
掼蛋游戏引擎
"""

from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class Card:
    rank: str  # 2-10, J, Q, K, A
    suit: str  # ♠ ♥ ♣ ♦
    is_joker: bool = False
    
    def __str__(self):
        if self.is_joker:
            return "🃏" if self.rank == "Red" else "🃟"
        return f"{self.suit}{self.rank}"


class GuandanEngine:
    """Guandan (掼蛋) game logic engine"""
    
    RANK_ORDER = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']
    
    def __init__(self):
        self.current_level = '2'  # Current game level (牌级)
    
    def analyze(self, hand: List[Dict], table: Optional[List] = None, context: Optional[Dict] = None) -> Dict:
        """
        Analyze Guandan hand and provide recommendations
        
        Args:
            hand: List of cards [{rank, suit, is_joker}, ...]
            table: Cards played on table
            context: Game context (level, partner, etc.)
        
        Returns:
            Recommendation with reasoning
        """
        cards = [Card(c['rank'], c['suit'], c.get('is_joker', False)) for c in hand]
        
        # Analyze hand composition
        analysis = self._analyze_hand(cards)
        
        # Find valid plays
        valid_plays = self._find_valid_plays(cards, table)
        
        # Score each play
        scored_plays = self._score_plays(valid_plays, analysis, context)
        
        # Get best play
        best_play = max(scored_plays, key=lambda x: x['score'])
        
        return {
            "recommendation": f"Play: {self._format_play(best_play['cards'])}",
            "confidence": best_play['score'] / 100,
            "alternatives": [
                f"Play: {self._format_play(p['cards'])}" 
                for p in sorted(scored_plays, key=lambda x: x['score'], reverse=True)[:3]
            ],
            "reasoning": f"""
📊 Hand Analysis:
- Total cards: {len(cards)}
- Bombs: {len(analysis['bombs'])}
- Straights: {len(analysis['straights'])}
- Pairs/Triples: {analysis['pairs']}/{analysis['triples']}
- Jokers: {analysis['jokers']}

🎯 Recommended Play:
{self._format_play(best_play['cards'])}
Score: {best_play['score']:.1f}/100
Reason: {best_play['reason']}

💡 Strategy:
{self._get_strategy(analysis, context)}
            """.strip()
        }
    
    def _analyze_hand(self, cards: List[Card]) -> Dict:
        """Analyze hand composition"""
        analysis = {
            'bombs': self._find_bombs(cards),
            'straights': self._find_straights(cards),
            'pairs': len(self._find_groups(cards, 2)),
            'triples': len(self._find_groups(cards, 3)),
            'jokers': sum(1 for c in cards if c.is_joker),
            'by_suit': {},
            'by_rank': {}
        }
        
        # Count by suit and rank
        for c in cards:
            if not c.is_joker:
                analysis['by_suit'][c.suit] = analysis['by_suit'].get(c.suit, 0) + 1
                analysis['by_rank'][c.rank] = analysis['by_rank'].get(c.rank, 0) + 1
        
        return analysis
    
    def _find_bombs(self, cards: List[Card]) -> List[List[Card]]:
        """Find all bomb combinations (4+ of same rank)"""
        rank_groups = {}
        for c in cards:
            if not c.is_joker:
                rank_groups.setdefault(c.rank, []).append(c)
        
        bombs = []
        for rank, group in rank_groups.items():
            if len(group) >= 4:
                bombs.append(group)
        
        # Also find straight flushes (5+ consecutive same suit)
        # TODO: Implement straight flush detection
        
        return bombs
    
    def _find_straights(self, cards: List[Card]) -> List[List[Card]]:
        """Find straight combinations (5+ consecutive ranks)"""
        # Group by suit
        by_suit = {}
        for c in cards:
            if not c.is_joker:
                by_suit.setdefault(c.suit, []).append(c)
        
        straights = []
        for suit, suit_cards in by_suit.items():
            # Sort by rank
            sorted_cards = sorted(suit_cards, key=lambda c: self.RANK_ORDER.index(c.rank))
            
            # Find consecutive sequences
            current_straight = [sorted_cards[0]] if sorted_cards else []
            for i in range(1, len(sorted_cards)):
                prev_idx = self.RANK_ORDER.index(sorted_cards[i-1].rank)
                curr_idx = self.RANK_ORDER.index(sorted_cards[i].rank)
                
                if curr_idx == prev_idx + 1:
                    current_straight.append(sorted_cards[i])
                else:
                    if len(current_straight) >= 5:
                        straights.append(current_straight[:])
                    current_straight = [sorted_cards[i]]
            
            if len(current_straight) >= 5:
                straights.append(current_straight)
        
        return straights
    
    def _find_groups(self, cards: List[Card], size: int) -> List[List[Card]]:
        """Find groups of same rank"""
        rank_groups = {}
        for c in cards:
            if not c.is_joker:
                rank_groups.setdefault(c.rank, []).append(c)
        
        return [group for group in rank_groups.values() if len(group) >= size]
    
    def _find_valid_plays(self, cards: List[Card], table: Optional[List]) -> List[List[Card]]:
        """Find all valid plays given table state"""
        # Simplified: return some possible plays
        plays = []
        
        # Single cards
        for c in cards:
            plays.append([c])
        
        # Pairs
        pairs = self._find_groups(cards, 2)
        for pair in pairs:
            plays.append(pair[:2])
        
        # Triples
        triples = self._find_groups(cards, 3)
        for triple in triples:
            plays.append(triple[:3])
        
        # Bombs
        bombs = self._find_bombs(cards)
        plays.extend(bombs)
        
        return plays
    
    def _score_plays(self, plays: List[List[Card]], analysis: Dict, context: Optional[Dict]) -> List[Dict]:
        """Score each possible play"""
        scored = []
        
        for play in plays:
            score = 50  # Base score
            reason = "Standard play"
            
            # Bombs are high value but save for key moments
            if len(play) >= 4:
                score = 30
                reason = "Bomb - save for critical moments"
            
            # Straights are good for getting rid of cards
            elif len(play) >= 5:
                score = 70
                reason = "Straight - efficient card usage"
            
            # Singles at end of game
            elif len(play) == 1 and len(analysis['bombs']) == 0:
                score = 80
                reason = "Single - try to finish"
            
            # Pairs are flexible
            elif len(play) == 2:
                score = 60
                reason = "Pair - versatile play"
            
            scored.append({
                'cards': play,
                'score': score,
                'reason': reason
            })
        
        return scored
    
    def _format_play(self, cards: List[Card]) -> str:
        """Format cards for display"""
        return ' '.join(str(c) for c in cards)
    
    def _get_strategy(self, analysis: Dict, context: Optional[Dict]) -> str:
        """Generate strategic advice"""
        if analysis['bombs'] >= 2:
            return "Strong hand with multiple bombs. Play aggressively."
        elif analysis['straights']:
            return "Good straight potential. Use straights to control tempo."
        elif analysis['jokers'] >= 2:
            return "Multiple jokers provide flexibility. Save for key combinations."
        else:
            return "Average hand. Play defensively and support partner."