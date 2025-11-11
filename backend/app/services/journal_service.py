from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import json
import re

from app.core.logger import logger
from app.services.chart_engine import ChartEngine


class JournalService:
    """Service for analyzing journal entries with astrological context"""
    
    def __init__(self):
        self.chart_engine = ChartEngine()
    
    def analyze_entry(
        self,
        entry: Any,
        chart_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Analyze a journal entry for patterns and insights
        
        Args:
            entry: Journal entry object
            chart_context: User's astrological chart data
            
        Returns:
            Analysis results
        """
        try:
            analysis = {
                'themes': [],
                'emotions': [],
                'patterns': [],
                'astrological_correlations': [],
                'insights': [],
                'recommendations': [],
                'mood_trend': 'stable',
                'energy_level': 'moderate'
            }
            
            # Extract themes from content
            analysis['themes'] = self._extract_themes(entry.content)
            
            # Analyze emotions
            analysis['emotions'] = self._analyze_emotions(entry.content, entry.mood)
            
            # Identify patterns
            analysis['patterns'] = self._identify_patterns(entry.content)
            
            # Correlate with astrology if chart available
            if chart_context:
                analysis['astrological_correlations'] = self._correlate_with_astrology(
                    entry.content, chart_context, entry.entry_date
                )
            
            # Generate insights
            analysis['insights'] = self._generate_insights(analysis)
            
            # Generate recommendations
            analysis['recommendations'] = self._generate_recommendations(analysis)
            
            # Analyze mood trend
            analysis['mood_trend'] = self._analyze_mood_trend(entry.mood)
            
            # Assess energy level
            analysis['energy_level'] = self._assess_energy_level(entry.content)
            
            logger.info("Journal entry analyzed successfully")
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing journal entry: {str(e)}")
            raise
    
    def analyze_multiple_entries(
        self,
        entries: List[Any],
        chart_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Analyze multiple journal entries for patterns and trends
        
        Args:
            entries: List of journal entry objects
            chart_context: User's astrological chart data
            
        Returns:
            Comprehensive analysis results
        """
        try:
            analysis = {
                'overall_themes': [],
                'emotional_trends': {},
                'recurring_patterns': [],
                'growth_areas': [],
                'astrological_influences': [],
                'progress_insights': [],
                'recommendations': []
            }
            
            # Analyze each entry
            entry_analyses = []
            for entry in entries:
                entry_analysis = self.analyze_entry(entry, chart_context)
                entry_analyses.append(entry_analysis)
            
            # Aggregate themes
            analysis['overall_themes'] = self._aggregate_themes(entry_analyses)
            
            # Analyze emotional trends
            analysis['emotional_trends'] = self._analyze_emotional_trends(entries, entry_analyses)
            
            # Identify recurring patterns
            analysis['recurring_patterns'] = self._identify_recurring_patterns(entry_analyses)
            
            # Identify growth areas
            analysis['growth_areas'] = self._identify_growth_areas(entry_analyses)
            
            # Analyze astrological influences
            if chart_context:
                analysis['astrological_influences'] = self._analyze_astrological_influences(
                    entries, chart_context
                )
            
            # Generate progress insights
            analysis['progress_insights'] = self._generate_progress_insights(entry_analyses)
            
            # Generate comprehensive recommendations
            analysis['recommendations'] = self._generate_comprehensive_recommendations(analysis)
            
            logger.info(f"Analyzed {len(entries)} journal entries")
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing multiple journal entries: {str(e)}")
            raise
    
    def _extract_themes(self, content: str) -> List[str]:
        """Extract themes from journal content"""
        themes = []
        content_lower = content.lower()
        
        # Theme keywords
        theme_keywords = {
            'relationships': ['relationship', 'love', 'partner', 'friend', 'family', 'connection'],
            'career': ['work', 'career', 'job', 'professional', 'business', 'success'],
            'health': ['health', 'body', 'wellness', 'energy', 'exercise', 'diet'],
            'spiritual': ['spiritual', 'meditation', 'prayer', 'soul', 'purpose', 'meaning'],
            'personal_growth': ['growth', 'learning', 'development', 'improvement', 'progress'],
            'emotions': ['feeling', 'emotion', 'mood', 'happy', 'sad', 'angry', 'anxious'],
            'creativity': ['creative', 'art', 'write', 'express', 'imagine', 'inspire'],
            'finance': ['money', 'finance', 'income', 'expense', 'save', 'invest'],
            'challenges': ['challenge', 'difficult', 'problem', 'obstacle', 'struggle'],
            'gratitude': ['grateful', 'thankful', 'blessed', 'appreciate', 'gratitude']
        }
        
        for theme, keywords in theme_keywords.items():
            if any(keyword in content_lower for keyword in keywords):
                themes.append(theme)
        
        return themes
    
    def _analyze_emotions(self, content: str, mood: Optional[str] = None) -> List[str]:
        """Analyze emotions in journal content"""
        emotions = []
        content_lower = content.lower()
        
        # Emotion keywords
        emotion_keywords = {
            'joy': ['happy', 'joy', 'excited', 'delighted', 'cheerful', 'pleased'],
            'sadness': ['sad', 'unhappy', 'depressed', 'down', 'blue', 'melancholy'],
            'anger': ['angry', 'mad', 'frustrated', 'irritated', 'annoyed'],
            'anxiety': ['anxious', 'worried', 'nervous', 'stressed', 'fearful'],
            'gratitude': ['grateful', 'thankful', 'appreciative', 'blessed'],
            'hope': ['hopeful', 'optimistic', 'confident', 'positive'],
            'confusion': ['confused', 'uncertain', 'unsure', 'doubtful'],
            'peace': ['peaceful', 'calm', 'relaxed', 'serene', 'content']
        }
        
        for emotion, keywords in emotion_keywords.items():
            if any(keyword in content_lower for keyword in keywords):
                emotions.append(emotion)
        
        # Add explicit mood if provided
        if mood and mood not in emotions:
            emotions.append(mood)
        
        return emotions
    
    def _identify_patterns(self, content: str) -> List[str]:
        """Identify patterns in journal content"""
        patterns = []
        
        # Look for repetitive phrases or structures
        sentences = content.split('.')
        sentence_lengths = [len(s.split()) for s in sentences if s.strip()]
        
        # Analyze sentence patterns
        if sentence_lengths:
            avg_length = sum(sentence_lengths) / len(sentence_lengths)
            if avg_length > 20:
                patterns.append('complex_thought_patterns')
            elif avg_length < 10:
                patterns.append('concise_expression')
        
        # Look for question patterns
        questions = [s for s in sentences if '?' in s]
        if len(questions) > len(sentences) * 0.2:  # More than 20% questions
            patterns.append('reflective_questioning')
        
        # Look for exclamation patterns
        exclamations = [s for s in sentences if '!' in s]
        if len(exclamations) > len(sentences) * 0.1:  # More than 10% exclamations
            patterns.append('expressive_emotion')
        
        # Look for time references
        time_words = ['today', 'yesterday', 'tomorrow', 'last week', 'next week', 'always', 'never']
        time_references = sum(1 for word in time_words if word in content.lower())
        if time_references > 3:
            patterns.append('time_oriented')
        
        return patterns
    
    def _correlate_with_astrology(
        self,
        content: str,
        chart_context: Dict[str, Any],
        entry_date: datetime
    ) -> List[Dict[str, Any]]:
        """Correlate journal content with astrological factors"""
        correlations = []
        
        try:
            # Get current transits
            start_date = entry_date - timedelta(days=1)
            end_date = entry_date + timedelta(days=1)
            transits = self.chart_engine.calculate_transits(chart_context, start_date, end_date)
            
            # Analyze content for planetary themes
            content_lower = content.lower()
            
            # Planetary themes in content
            planetary_themes = {
                'sun': ['confidence', 'identity', 'self', 'ego', 'vitality', 'creativity'],
                'moon': ['emotions', 'feelings', 'intuition', 'nurturing', 'home', 'family'],
                'mercury': ['communication', 'thinking', 'learning', 'writing', 'ideas'],
                'venus': ['love', 'relationships', 'beauty', 'harmony', 'values'],
                'mars': ['action', 'energy', 'assertion', 'conflict', 'courage'],
                'jupiter': ['growth', 'expansion', 'opportunity', 'wisdom', 'abundance'],
                'saturn': ['discipline', 'structure', 'limitation', 'responsibility', 'time'],
                'uranus': ['change', 'innovation', 'freedom', 'surprise', 'unconventional'],
                'neptune': ['spirituality', 'dreams', 'intuition', 'compassion', 'illusion'],
                'pluto': ['transformation', 'power', 'depth', 'rebirth', 'intensity']
            }
            
            # Check for correlations with transits
            for transit in transits:
                if transit['intensity'] >= 0.6:  # Significant transits
                    planet = transit['transiting_planet']
                    themes = planetary_themes.get(planet, [])
                    
                    # Check if content contains related themes
                    matching_themes = [theme for theme in themes if theme in content_lower]
                    
                    if matching_themes:
                        correlations.append({
                            'planet': planet,
                            'aspect': transit['aspect'],
                            'intensity': transit['intensity'],
                            'matching_themes': matching_themes,
                            'correlation_strength': len(matching_themes) / len(themes)
                        })
            
            # Sort by correlation strength
            correlations.sort(key=lambda x: x['correlation_strength'], reverse=True)
            
        except Exception as e:
            logger.error(f"Error correlating with astrology: {str(e)}")
        
        return correlations
    
    def _generate_insights(self, analysis: Dict[str, Any]) -> List[str]:
        """Generate insights from analysis"""
        insights = []
        
        # Theme-based insights
        if 'relationships' in analysis['themes']:
            insights.append("Strong focus on relationships suggests this is an area of current importance.")
        
        if 'personal_growth' in analysis['themes']:
            insights.append("Emphasis on personal growth indicates a period of self-development.")
        
        # Emotion-based insights
        if 'anxiety' in analysis['emotions']:
            insights.append("Presence of anxiety suggests areas needing attention and care.")
        
        if 'gratitude' in analysis['emotions']:
            insights.append("Gratitude expression indicates positive mindset and appreciation.")
        
        # Pattern-based insights
        if 'reflective_questioning' in analysis['patterns']:
            insights.append("Reflective questioning shows deep engagement with personal journey.")
        
        if 'time_oriented' in analysis['patterns']:
            insights.append("Time orientation suggests temporal awareness and planning mindset.")
        
        # Astrological insights
        if analysis['astrological_correlations']:
            top_correlation = analysis['astrological_correlations'][0]
            insights.append(f"Strong correlation with {top_correlation['planet']} energy suggests astrological influence on current experiences.")
        
        return insights
    
    def _generate_recommendations(self, analysis: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on analysis"""
        recommendations = []
        
        # Theme-based recommendations
        if 'relationships' in analysis['themes']:
            recommendations.append("Consider dedicating quality time to nurture important relationships.")
        
        if 'health' in analysis['themes']:
            recommendations.append("Focus on maintaining healthy routines and self-care practices.")
        
        if 'spiritual' in analysis['themes']:
            recommendations.append("Explore spiritual practices that resonate with your current journey.")
        
        # Emotion-based recommendations
        if 'anxiety' in analysis['emotions']:
            recommendations.append("Practice mindfulness and stress-reduction techniques.")
        
        if 'sadness' in analysis['emotions']:
            recommendations.append("Allow yourself to feel and process emotions, seek support if needed.")
        
        # Pattern-based recommendations
        if 'complex_thought_patterns' in analysis['patterns']:
            recommendations.append("Consider simplifying thoughts through meditation or journaling.")
        
        if 'time_oriented' in analysis['patterns']:
            recommendations.append("Balance temporal awareness with present-moment focus.")
        
        return recommendations[:5]  # Return top 5 recommendations
    
    def _analyze_mood_trend(self, mood: Optional[str]) -> str:
        """Analyze mood trend (simplified for single entry)"""
        positive_moods = ['happy', 'joyful', 'excited', 'grateful', 'peaceful']
        negative_moods = ['sad', 'angry', 'anxious', 'frustrated', 'depressed']
        
        if mood in positive_moods:
            return 'positive'
        elif mood in negative_moods:
            return 'negative'
        else:
            return 'neutral'
    
    def _assess_energy_level(self, content: str) -> str:
        """Assess energy level from content"""
        content_lower = content.lower()
        
        high_energy_words = ['energetic', 'excited', 'motivated', 'active', 'dynamic']
        low_energy_words = ['tired', 'exhausted', 'fatigued', 'lethargic', 'drained']
        
        high_count = sum(1 for word in high_energy_words if word in content_lower)
        low_count = sum(1 for word in low_energy_words if word in content_lower)
        
        if high_count > low_count:
            return 'high'
        elif low_count > high_count:
            return 'low'
        else:
            return 'moderate'
    
    def _aggregate_themes(self, entry_analyses: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Aggregate themes from multiple entries"""
        theme_counts = {}
        
        for analysis in entry_analyses:
            for theme in analysis['themes']:
                theme_counts[theme] = theme_counts.get(theme, 0) + 1
        
        # Convert to sorted list
        aggregated_themes = [
            {'theme': theme, 'count': count, 'frequency': count / len(entry_analyses)}
            for theme, count in theme_counts.items()
        ]
        
        # Sort by frequency
        aggregated_themes.sort(key=lambda x: x['frequency'], reverse=True)
        
        return aggregated_themes
    
    def _analyze_emotional_trends(
        self,
        entries: List[Any],
        entry_analyses: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Analyze emotional trends across multiple entries"""
        trends = {
            'emotion_frequency': {},
            'mood_progression': [],
            'emotional_patterns': []
        }
        
        # Count emotion frequency
        emotion_counts = {}
        for analysis in entry_analyses:
            for emotion in analysis['emotions']:
                emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
        
        trends['emotion_frequency'] = emotion_counts
        
        # Analyze mood progression
        for i, (entry, analysis) in enumerate(zip(entries, entry_analyses)):
            trends['mood_progression'].append({
                'date': entry.entry_date.isoformat(),
                'mood': entry.mood,
                'energy_level': analysis['energy_level']
            })
        
        # Identify emotional patterns
        if len(entry_analyses) >= 3:
            # Look for cycles or trends
            recent_moods = [analysis['mood_trend'] for analysis in entry_analyses[-3:]]
            if all(mood == recent_moods[0] for mood in recent_moods):
                trends['emotional_patterns'].append(f"Consistent {recent_moods[0]} mood pattern")
        
        return trends
    
    def _identify_recurring_patterns(self, entry_analyses: List[Dict[str, Any]]) -> List[str]:
        """Identify recurring patterns across entries"""
        pattern_counts = {}
        
        for analysis in entry_analyses:
            for pattern in analysis['patterns']:
                pattern_counts[pattern] = pattern_counts.get(pattern, 0) + 1
        
        # Find patterns that appear in multiple entries
        recurring_patterns = [
            pattern for pattern, count in pattern_counts.items()
            if count >= 2  # Appears in at least 2 entries
        ]
        
        return recurring_patterns
    
    def _identify_growth_areas(self, entry_analyses: List[Dict[str, Any]]) -> List[str]:
        """Identify areas for growth based on analysis"""
        growth_areas = []
        
        # Look for recurring themes that suggest growth opportunities
        all_themes = []
        for analysis in entry_analyses:
            all_themes.extend(analysis['themes'])
        
        theme_counts = {}
        for theme in all_themes:
            theme_counts[theme] = theme_counts.get(theme, 0) + 1
        
        # High-frequency themes suggest growth areas
        for theme, count in theme_counts.items():
            if count >= len(entry_analyses) * 0.5:  # Appears in at least 50% of entries
                growth_areas.append(f"{theme.replace('_', ' ').title()} development")
        
        return growth_areas
    
    def _analyze_astrological_influences(
        self,
        entries: List[Any],
        chart_context: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Analyze astrological influences across multiple entries"""
        influences = []
        
        try:
            # Get date range
            start_date = min(entry.entry_date for entry in entries)
            end_date = max(entry.entry_date for entry in entries)
            
            # Get transits for the period
            transits = self.chart_engine.calculate_transits(chart_context, start_date, end_date)
            
            # Group transits by planet
            planet_transits = {}
            for transit in transits:
                planet = transit['transiting_planet']
                if planet not in planet_transits:
                    planet_transits[planet] = []
                planet_transits[planet].append(transit)
            
            # Analyze influence of each planet
            for planet, planet_transit_list in planet_transits.items():
                if len(planet_transit_list) >= 3:  # Significant influence
                    avg_intensity = sum(t['intensity'] for t in planet_transit_list) / len(planet_transit_list)
                    
                    influences.append({
                        'planet': planet,
                        'transit_count': len(planet_transit_list),
                        'average_intensity': avg_intensity,
                        'influence_period': {
                            'start': start_date.isoformat(),
                            'end': end_date.isoformat()
                        }
                    })
            
            # Sort by influence strength
            influences.sort(key=lambda x: x['average_intensity'] * x['transit_count'], reverse=True)
            
        except Exception as e:
            logger.error(f"Error analyzing astrological influences: {str(e)}")
        
        return influences
    
    def _generate_progress_insights(self, entry_analyses: List[Dict[str, Any]]) -> List[str]:
        """Generate insights about progress over time"""
        insights = []
        
        if len(entry_analyses) < 2:
            return insights
        
        # Compare recent entries with older ones
        recent_analyses = entry_analyses[-3:]  # Last 3 entries
        older_analyses = entry_analyses[:-3]  # All but last 3
        
        if older_analyses:
            # Compare themes
            recent_themes = set()
            older_themes = set()
            
            for analysis in recent_analyses:
                recent_themes.update(analysis['themes'])
            
            for analysis in older_analyses:
                older_themes.update(analysis['themes'])
            
            new_themes = recent_themes - older_themes
            if new_themes:
                insights.append(f"New focus areas emerging: {', '.join(new_themes)}")
            
            # Compare emotional patterns
            recent_emotions = []
            older_emotions = []
            
            for analysis in recent_analyses:
                recent_emotions.extend(analysis['emotions'])
            
            for analysis in older_analyses:
                older_emotions.extend(analysis['emotions'])
            
            # Look for emotional shifts
            if 'anxiety' in older_emotions and 'anxiety' not in recent_emotions:
                insights.append("Reduced anxiety in recent entries suggests improved emotional state.")
            
            if 'gratitude' in recent_emotions and 'gratitude' not in older_emotions:
                insights.append("Increased gratitude expression shows positive emotional development.")
        
        return insights
    
    def _generate_comprehensive_recommendations(self, analysis: Dict[str, Any]) -> List[str]:
        """Generate comprehensive recommendations based on full analysis"""
        recommendations = []
        
        # Recommendations based on overall themes
        if analysis['overall_themes']:
            top_theme = analysis['overall_themes'][0]['theme']
            if top_theme == 'relationships':
                recommendations.append("Focus on building and maintaining meaningful connections.")
            elif top_theme == 'career':
                recommendations.append("Continue professional development and career advancement efforts.")
            elif top_theme == 'personal_growth':
                recommendations.append("Maintain commitment to personal growth and self-improvement.")
        
        # Recommendations based on emotional trends
        if 'anxiety' in analysis['emotional_trends'].get('emotion_frequency', {}):
            recommendations.append("Implement stress-management techniques and seek support when needed.")
        
        # Recommendations based on growth areas
        for growth_area in analysis['growth_areas']:
            recommendations.append(f"Prioritize {growth_area.lower()} in your personal development plan.")
        
        # Recommendations based on astrological influences
        if analysis['astrological_influences']:
            top_influence = analysis['astrological_influences'][0]
            planet = top_influence['planet']
            recommendations.append(f"Work with {planet} energy through appropriate activities and mindfulness.")
        
        return recommendations[:5]  # Return top 5 recommendations