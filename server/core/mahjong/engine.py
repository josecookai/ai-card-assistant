"""
Mahjong Game Engine
Handles mahjong logic: shanten calculation, waiting tiles, discard analysis
"""

from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
import random


@dataclass
class Tile:
    suit: str  # m, p, s, z (man, pin, sou, honor)
    value: int  # 1-9 for suits, 1-7 for honors
    
    def __str__(self):
        suits = {'m': '🀇', 'p': '🀙', 's': '🀐', 'z': '🀀'}
        return f"{self.value}{self.suit}"
    
    def to_akadora(self):
        """Convert to red five if applicable"""
        if self.value == 5 and self.suit in ['m', 'p', 's']:
            return Tile(self.suit, 0)  # 0 represents red five
        return self


class MahjongEngine:
    """Mahjong game logic engine"""
    
    SUITS = ['m', 'p', 's']  # Man, Pin, Sou
    HONORS = ['z']  # Honor tiles
    
    def __init__(self):
        self.tile_names = {
            'm': ['🀇', '🀈', '🀉', '🀊', '🀋', '🀌', '🀍', '🀎', '🀏'],  # Characters
            'p': ['🀙', '🀚', '🀛', '🀜', '🀝', '🀞', '🀟', '🀠', '🀡'],  # Circles
            's': ['🀐', '🀑', '🀒', '🀓', '🀔', '🀕', '🀖', '🀗', '🀘'],  # Bamboos
            'z': ['🀀', '🀁', '🀂', '🀃', '🀆', '🀅', '🀄']  # Honors (East, South, West, North, White, Green, Red)
        }
    
    def analyze(self, hand: List[Dict], table: Optional[List] = None, context: Optional[Dict] = None) -> Dict:
        """
        Analyze mahjong hand and provide recommendations
        
        Args:
            hand: List of detected tiles [{suit, value}, ...]
            table: Tiles on table (discards, melds)
            context: Game context (round, dealer, dora, etc.)
        
        Returns:
            Recommendation with reasoning
        """
        # Convert to internal format
        tiles = [Tile(t['suit'], t['value']) for t in hand]
        
        # Calculate shanten (向听数)
        shanten = self.calculate_shanten(tiles)
        
        # Find waiting tiles
        waits = self.find_waiting_tiles(tiles)
        
        # Calculate discard efficiency for each tile
        discard_scores = self.analyze_discards(tiles)
        
        # Get best discard
        best_discard = min(discard_scores, key=lambda x: x['score'])
        
        # Build recommendation
        if shanten == 0:
            status = "🎯 Tenpai (Ready hand!)"
        elif shanten == 1:
            status = "🔥 Iishanten (One away)"
        else:
            status = f"📊 {shanten} Shanten"
        
        recommendation = {
            "recommendation": f"Discard: {best_discard['tile']}",
            "confidence": 0.85,
            "alternatives": [
                f"Discard: {alt['tile']}" 
                for alt in sorted(discard_scores, key=lambda x: x['score'])[:3]
            ],
            "reasoning": f"""
{status}

Current hand analysis:
- Shanten: {shanten}
- Waiting tiles: {len(waits)} possibilities
- Best discard: {best_discard['tile']} (efficiency: {best_discard['efficiency']:.1%})

Discard analysis:
{self._format_discard_analysis(discard_scores[:5])}

Recommended strategy:
{self._get_strategy_advice(shanten, waits, context)}
            """.strip()
        }
        
        return recommendation
    
    def calculate_shanten(self, tiles: List[Tile]) -> int:
        """
        Calculate shanten (minimum tiles needed to reach tenpai)
        
        This is a simplified version. Full implementation would use:
        - Standard shanten algorithm
        - Consider all possible groupings
        - Handle special hands (chiitoitsu, kokushi)
        """
        n = len(tiles)
        if n < 13:
            return 8 - n  # Not enough tiles
        
        # Simplified: count pairs and groups
        counts = self._count_tiles(tiles)
        
        # Count pairs
        pairs = sum(1 for c in counts.values() if c >= 2)
        
        # Count potential groups (sequences or triplets)
        groups = 0
        for suit in self.SUITS:
            for val in range(1, 10):
                if counts.get(f"{val}{suit}", 0) >= 3:
                    groups += 1
                elif val <= 7:
                    # Check for sequence
                    seq = [counts.get(f"{v}{suit}", 0) for v in range(val, val + 3)]
                    if all(s > 0 for s in seq):
                        groups += 1
        
        # Shanten formula: 8 - pairs - groups (simplified)
        shanten = max(0, 8 - pairs - groups)
        
        return shanten
    
    def find_waiting_tiles(self, tiles: List[Tile]) -> List[Tile]:
        """Find tiles that would complete the hand (reach tenpai)"""
        waits = []
        
        # For each possible tile
        for suit in self.SUITS + self.HONORS:
            max_val = 7 if suit == 'z' else 9
            for val in range(1, max_val + 1):
                test_tile = Tile(suit, val)
                test_hand = tiles + [test_tile]
                
                if self.calculate_shanten(test_hand) < self.calculate_shanten(tiles):
                    waits.append(test_tile)
        
        return waits
    
    def analyze_discards(self, tiles: List[Tile]) -> List[Dict]:
        """Analyze efficiency of discarding each tile"""
        results = []
        
        for i, tile in enumerate(tiles):
            # Create hand without this tile
            remaining = tiles[:i] + tiles[i+1:]
            
            # Calculate new shanten
            new_shanten = self.calculate_shanten(remaining)
            
            # Find waits after discard
            new_waits = self.find_waiting_tiles(remaining)
            
            # Calculate efficiency score
            efficiency = len(new_waits) / 34.0  # Normalize by total unique tiles
            
            results.append({
                'tile': str(tile),
                'score': new_shanten * 10 - len(new_waits),  # Lower is better
                'shanten': new_shanten,
                'waits': len(new_waits),
                'efficiency': efficiency
            })
        
        return results
    
    def _count_tiles(self, tiles: List[Tile]) -> Dict[str, int]:
        """Count occurrences of each tile"""
        counts = {}
        for t in tiles:
            key = f"{t.value}{t.suit}"
            counts[key] = counts.get(key, 0) + 1
        return counts
    
    def _format_discard_analysis(self, discards: List[Dict]) -> str:
        """Format discard analysis for display"""
        lines = []
        for d in discards:
            lines.append(f"  {d['tile']}: shanten={d['shanten']}, waits={d['waits']}, eff={d['efficiency']:.1%}")
        return '\n'.join(lines)
    
    def _get_strategy_advice(self, shanten: int, waits: List[Tile], context: Optional[Dict]) -> str:
        """Generate strategic advice based on game state"""
        if shanten == 0:
            return "You are in tenpai! Consider declaring riichi if the waits are good."
        elif shanten == 1:
            return "One tile away from tenpai. Prioritize tiles that maximize your waiting tiles."
        elif len(waits) > 10:
            return "Good tile flow. Keep flexible shapes for maximum efficiency."
        else:
            return "Consider defensive play if opponents seem close to winning."


# Test
if __name__ == "__main__":
    engine = MahjongEngine()
    
    # Test hand: 1-2-3m, 4-5-6p, 7-8-9s, pair of White Dragons, 1m, 2m
    test_hand = [
        {'suit': 'm', 'value': 1}, {'suit': 'm', 'value': 2}, {'suit': 'm', 'value': 3},
        {'suit': 'p', 'value': 4}, {'suit': 'p', 'value': 5}, {'suit': 'p', 'value': 6},
        {'suit': 's', 'value': 7}, {'suit': 's', 'value': 8}, {'suit': 's', 'value': 9},
        {'suit': 'z', 'value': 5}, {'suit': 'z', 'value': 5},  # White Dragon pair
        {'suit': 'm', 'value': 1}, {'suit': 'm', 'value': 2}
    ]
    
    result = engine.analyze(test_hand)
    print(result['reasoning'])