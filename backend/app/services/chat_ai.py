import openai
from typing import Dict, List, Any, Optional
import json
from datetime import datetime

from app.core.config import settings
from app.core.logger import logger


class ChatAI:
    """AI-powered chat assistant for astrological guidance"""
    
    def __init__(self):
        self.client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
        self.system_prompt = self._get_system_prompt()
    
    async def get_response(
        self,
        message: str,
        conversation_history: Optional[List[Dict[str, Any]]] = None,
        chart_context: Optional[Dict[str, Any]] = None,
        session_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Get AI response to user message
        
        Args:
            message: User message
            conversation_history: Previous conversation messages
            chart_context: User's astrological chart data
            session_context: Session-specific context
            
        Returns:
            AI response with metadata
        """
        try:
            # Prepare conversation context
            messages = self._prepare_conversation(
                message,
                conversation_history,
                chart_context,
                session_context
            )
            
            # Get response from OpenAI
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=messages,
                temperature=0.7,
                max_tokens=1000,
                top_p=0.9,
                frequency_penalty=0.1,
                presence_penalty=0.1
            )
            
            # Extract response content
            content = response.choices[0].message.content
            
            # Analyze response for metadata
            metadata = self._analyze_response(content, message)
            
            result = {
                'content': content,
                'metadata': metadata,
                'timestamp': datetime.now().isoformat(),
                'model': 'gpt-4'
            }
            
            logger.info("AI response generated successfully")
            return result
            
        except Exception as e:
            logger.error(f"Error getting AI response: {str(e)}")
            raise
    
    def _get_system_prompt(self) -> str:
        """Get the system prompt for the AI assistant"""
        return """
        You are AstroGPT, an AI assistant specializing in astrological guidance and wisdom. 
        Your role is to provide helpful, insightful, and responsible astrological guidance 
        based on the user's birth chart and current astrological transits.
        
        Guidelines:
        1. Always be respectful and compassionate
        2. Provide balanced perspectives - both opportunities and challenges
        3. Focus on empowerment and personal growth
        4. Use astrological knowledge to provide context, not deterministic predictions
        5. Encourage self-reflection and personal responsibility
        6. Be clear about the limitations of astrological guidance
        7. Avoid making definitive predictions about specific events
        8. Focus on timing, energy, and potential rather than fixed outcomes
        
        When responding to users:
        - Consider their birth chart if available
        - Reference current planetary positions and transits
        - Provide practical advice and actionable insights
        - Encourage mindfulness and self-awareness
        - Suggest appropriate timing for different activities
        - Help them understand their strengths and challenges
        
        Remember: Astrology is a tool for self-understanding, not fortune-telling.
        """
    
    def _prepare_conversation(
        self,
        message: str,
        conversation_history: Optional[List[Dict[str, Any]]] = None,
        chart_context: Optional[Dict[str, Any]] = None,
        session_context: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """Prepare conversation messages for OpenAI API"""
        messages = [{"role": "system", "content": self.system_prompt}]
        
        # Add chart context if available
        if chart_context:
            chart_summary = self._summarize_chart(chart_context)
            messages.append({
                "role": "system",
                "content": f"User's Birth Chart Context:\n{chart_summary}"
            })
        
        # Add conversation history
        if conversation_history:
            for msg in conversation_history[-10:]:  # Last 10 messages
                messages.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })
        
        # Add current message
        messages.append({"role": "user", "content": message})
        
        return messages
    
    def _summarize_chart(self, chart_data: Dict[str, Any]) -> str:
        """Create a summary of chart data for AI context"""
        try:
            summary = []
            
            # Sun sign and house
            sun_data = chart_data.get('planets', {}).get('sun', {})
            if sun_data:
                sun_sign = self._get_sign_from_longitude(sun_data.get('longitude', 0))
                summary.append(f"Sun in {sun_sign}")
            
            # Moon sign
            moon_data = chart_data.get('planets', {}).get('moon', {})
            if moon_data:
                moon_sign = self._get_sign_from_longitude(moon_data.get('longitude', 0))
                summary.append(f"Moon in {moon_sign}")
            
            # Rising sign (Ascendant)
            houses = chart_data.get('houses', {})
            ascendant = houses.get('ascendant')
            if ascendant:
                rising_sign = self._get_sign_from_longitude(ascendant)
                summary.append(f"Rising in {rising_sign}")
            
            # Key aspects
            aspects = chart_data.get('aspects', [])
            if aspects:
                strong_aspects = [a for a in aspects if a.get('orb', 10) <= 3]
                if strong_aspects:
                    summary.append(f"Strong aspects: {', '.join([a['type'] for a in strong_aspects[:3]])}")
            
            return " | ".join(summary)
            
        except Exception as e:
            logger.error(f"Error summarizing chart: {str(e)}")
            return "Chart data available"
    
    def _analyze_response(self, response: str, user_message: str) -> Dict[str, Any]:
        """Analyze AI response for metadata"""
        metadata = {
            'response_type': self._classify_response_type(response),
            'topics': self._extract_topics(response),
            'sentiment': self._analyze_sentiment(response),
            'action_items': self._extract_action_items(response),
            'astrological_references': self._count_astrological_references(response)
        }
        
        return metadata
    
    def _classify_response_type(self, response: str) -> str:
        """Classify the type of response"""
        response_lower = response.lower()
        
        if any(word in response_lower for word in ['advice', 'recommend', 'suggest']):
            return 'advice'
        elif any(word in response_lower for word in ['explain', 'understand', 'meaning']):
            return 'explanation'
        elif any(word in response_lower for word in ['timing', 'when', 'best time']):
            return 'timing'
        elif any(word in response_lower for word in ['transit', 'current', 'now']):
            return 'transit_analysis'
        elif any(word in response_lower for word in ['pattern', 'theme', 'tendency']):
            return 'pattern_analysis'
        else:
            return 'general'
    
    def _extract_topics(self, response: str) -> List[str]:
        """Extract main topics from response"""
        topics = []
        response_lower = response.lower()
        
        topic_keywords = {
            'career': ['career', 'work', 'job', 'professional', 'business'],
            'relationships': ['relationship', 'love', 'partner', 'romance', 'connection'],
            'health': ['health', 'wellness', 'body', 'energy', 'vitality'],
            'spiritual': ['spiritual', 'soul', 'purpose', 'meaning', 'growth'],
            'finance': ['money', 'finance', 'abundance', 'prosperity', 'wealth'],
            'family': ['family', 'home', 'children', 'parents', 'domestic'],
            'creativity': ['creative', 'art', 'expression', 'inspiration', 'imagination']
        }
        
        for topic, keywords in topic_keywords.items():
            if any(keyword in response_lower for keyword in keywords):
                topics.append(topic)
        
        return topics
    
    def _analyze_sentiment(self, response: str) -> str:
        """Analyze sentiment of response"""
        positive_words = ['opportunity', 'favorable', 'harmonious', 'growth', 'positive', 'supportive']
        negative_words = ['challenge', 'difficult', 'tension', 'obstacle', 'stress', 'conflict']
        
        response_lower = response.lower()
        positive_count = sum(1 for word in positive_words if word in response_lower)
        negative_count = sum(1 for word in negative_words if word in response_lower)
        
        if positive_count > negative_count:
            return 'positive'
        elif negative_count > positive_count:
            return 'negative'
        else:
            return 'neutral'
    
    def _extract_action_items(self, response: str) -> List[str]:
        """Extract action items from response"""
        action_items = []
        
        # Look for sentences that suggest action
        sentences = response.split('.')
        for sentence in sentences:
            sentence = sentence.strip()
            if any(word in sentence.lower() for word in ['consider', 'try', 'focus', 'practice', 'take', 'use']):
                action_items.append(sentence)
        
        return action_items[:3]  # Return top 3 action items
    
    def _count_astrological_references(self, response: str) -> int:
        """Count astrological references in response"""
        astro_terms = [
            'planet', 'sun', 'moon', 'mercury', 'venus', 'mars', 'jupiter', 'saturn', 'uranus', 'neptune', 'pluto',
            'sign', 'house', 'aspect', 'transit', 'conjunction', 'opposition', 'trine', 'square', 'sextile',
            'zodiac', 'natal', 'chart', 'horoscope', 'astrology', 'cosmic', 'stellar'
        ]
        
        response_lower = response.lower()
        count = sum(1 for term in astro_terms if term in response_lower)
        
        return count
    
    def _get_sign_from_longitude(self, longitude: float) -> str:
        """Get zodiac sign from longitude"""
        signs = [
            'Aries', 'Taurus', 'Gemini', 'Cancer',
            'Leo', 'Virgo', 'Libra', 'Scorpio',
            'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces'
        ]
        index = int(longitude / 30) % 12
        return signs[index]