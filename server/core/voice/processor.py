"""
Voice Processor
Speech-to-text and natural language understanding
"""

from typing import Dict, Optional
import re


class VoiceProcessor:
    """Voice command processor"""
    
    def __init__(self):
        self.commands = {
            'mahjong': {
                'discard': ['打', '出', ' discard ', ' play '],
                'analyze': ['分析', '怎么看', ' analyze ', ' what should '],
                'wait': ['听', '等什么', ' waiting ', ' tenpai '],
            },
            'guandan': {
                'play': ['出', '打', ' play ', '出'],
                'pass': ['不要', '过', ' pass ', ' skip '],
                'bomb': ['炸', '炸弹', ' bomb '],
            },
            'poker': {
                'call': ['跟', 'call', '跟注'],
                'raise': ['加', 'raise', '加注', 'raise'],
                'fold': ['弃', 'fold', '弃牌'],
                'allin': ['all in', '全下', '梭哈'],
                'check': ['过', 'check', '让牌'],
            }
        }
    
    def process(self, text: str, game_type: str) -> Dict:
        """
        Process voice command
        
        Args:
            text: Transcribed text
            game_type: mahjong, guandan, or poker
        
        Returns:
            Parsed intent and response
        """
        text_lower = text.lower()
        
        # Identify intent
        intent = self._identify_intent(text_lower, game_type)
        
        # Generate response
        response = self._generate_response(intent, text, game_type)
        
        return {
            'intent': intent['action'],
            'parameters': intent.get('parameters', {}),
            'response': response,
            'action': intent.get('action_type')
        }
    
    def _identify_intent(self, text: str, game_type: str) -> Dict:
        """Identify command intent"""
        game_commands = self.commands.get(game_type, {})
        
        for action, keywords in game_commands.items():
            for keyword in keywords:
                if keyword.lower() in text:
                    return {
                        'action': action,
                        'action_type': action,
                        'parameters': self._extract_parameters(text, game_type)
                    }
        
        # Default: general query
        return {
            'action': 'query',
            'action_type': 'analyze',
            'parameters': {}
        }
    
    def _extract_parameters(self, text: str, game_type: str) -> Dict:
        """Extract parameters from text"""
        params = {}
        
        if game_type == 'mahjong':
            # Extract tile mentions
            tile_pattern = r'(\d)([mps])'
            matches = re.findall(tile_pattern, text)
            if matches:
                params['tiles'] = [{'value': int(m[0]), 'suit': m[1]} for m in matches]
        
        elif game_type == 'poker':
            # Extract bet amounts
            amount_pattern = r'(\d+)'
            numbers = re.findall(amount_pattern, text)
            if numbers:
                params['amount'] = int(numbers[0])
        
        return params
    
    def _generate_response(self, intent: Dict, text: str, game_type: str) -> str:
        """Generate voice response"""
        action = intent['action']
        
        responses = {
            'mahjong': {
                'discard': '正在分析最佳出牌...',
                'analyze': '请拍摄你的手牌，我来分析',
                'wait': '计算向听数和进张...',
                'query': '我在听，请说命令或拍摄手牌',
            },
            'guandan': {
                'play': '分析当前最优出牌...',
                'pass': '建议过牌，等待更好机会',
                'bomb': '检测到炸弹组合！',
                'query': '请说出牌或拍摄手牌',
            },
            'poker': {
                'call': '建议跟注，赔率合适',
                'raise': '可以考虑加注施压',
                'fold': '建议弃牌，牌力不足',
                'allin': 'All-in需要谨慎，请确认',
                'check': '过牌看牌，节省筹码',
                'query': '请说出你的决定',
            }
        }
        
        game_responses = responses.get(game_type, {})
        return game_responses.get(action, '收到，正在处理')