import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional
from sklearn.preprocessing import StandardScaler
from sklearn.feature_extraction.text import TfidfVectorizer
import json

from app.core.logger import logger


class FeatureExtractor:
    """Extract features from astrological charts for ML models"""
    
    def __init__(self):
        self.scaler = StandardScaler()
        self.vectorizer = TfidfVectorizer(max_features=100, stop_words='english')
        self.fitted = False
    
    def extract_features(self, chart_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract features from chart data
        
        Args:
            chart_data: Dictionary containing chart information
            
        Returns:
            Dictionary containing extracted features
        """
        try:
            features = {}
            
            # Extract planetary positions
            features['planetary_positions'] = self._extract_planetary_positions(chart_data['planets'])
            
            # Extract house positions
            features['house_positions'] = self._extract_house_positions(chart_data['houses'])
            
            # Extract aspects
            features['aspects'] = self._extract_aspects(chart_data['aspects'])
            
            # Extract patterns
            features['patterns'] = self._extract_patterns(chart_data)
            
            # Extract elemental distribution
            features['elements'] = self._extract_elemental_distribution(chart_data['planets'])
            
            # Extract modal distribution
            features['modalities'] = self._extract_modal_distribution(chart_data['planets'])
            
            # Extract hemisphere distribution
            features['hemispheres'] = self._extract_hemisphere_distribution(chart_data['planets'])
            
            logger.info("Features extracted successfully")
            return features
            
        except Exception as e:
            logger.error(f"Error extracting features: {str(e)}")
            raise
    
    def extract_transit_features(self, chart_data: Dict[str, Any], transits: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Extract features from transit data
        
        Args:
            chart_data: Original chart data
            transits: List of transit events
            
        Returns:
            Dictionary containing transit features
        """
        try:
            features = {}
            
            # Extract base chart features
            base_features = self.extract_features(chart_data)
            features['base_chart'] = base_features
            
            # Extract transit intensity over time
            features['transit_intensity'] = self._extract_transit_intensity(transits)
            
            # Extract transit patterns
            features['transit_patterns'] = self._extract_transit_patterns(transits)
            
            # Extract planetary emphasis
            features['planetary_emphasis'] = self._extract_planetary_emphasis(transits)
            
            # Extract aspect emphasis
            features['aspect_emphasis'] = self._extract_aspect_emphasis(transits)
            
            logger.info("Transit features extracted successfully")
            return features
            
        except Exception as e:
            logger.error(f"Error extracting transit features: {str(e)}")
            raise
    
    def fit_scaler(self, features_list: List[Dict[str, Any]]):
        """Fit the scaler on a list of features"""
        try:
            # Flatten features for scaling
            flat_features = []
            for features in features_list:
                flat_feature = self._flatten_features(features)
                flat_features.append(flat_feature)
            
            # Fit scaler
            self.scaler.fit(flat_features)
            self.fitted = True
            
            logger.info("Scaler fitted successfully")
            
        except Exception as e:
            logger.error(f"Error fitting scaler: {str(e)}")
            raise
    
    def transform_features(self, features: Dict[str, Any]) -> np.ndarray:
        """Transform features using fitted scaler"""
        try:
            if not self.fitted:
                raise ValueError("Scaler not fitted. Call fit_scaler first.")
            
            # Flatten features
            flat_features = self._flatten_features(features)
            
            # Transform
            transformed = self.scaler.transform([flat_features])
            
            return transformed[0]
            
        except Exception as e:
            logger.error(f"Error transforming features: {str(e)}")
            raise
    
    def _extract_planetary_positions(self, planets: Dict[str, Any]) -> Dict[str, float]:
        """Extract planetary position features"""
        positions = {}
        
        for planet_name, planet_data in planets.items():
            positions[f'{planet_name}_longitude'] = planet_data['longitude']
            positions[f'{planet_name}_latitude'] = planet_data['latitude']
            positions[f'{planet_name}_speed'] = planet_data['longitude_speed']
            positions[f'{planet_name}_retrograde'] = 1.0 if planet_data['retrograde'] else 0.0
        
        return positions
    
    def _extract_house_positions(self, houses: Dict[str, Any]) -> Dict[str, float]:
        """Extract house position features"""
        positions = {}
        
        # House cusps
        for i, cusp in enumerate(houses['cusps']):
            positions[f'house_{i+1}_cusp'] = cusp
        
        # Angles
        positions['ascendant'] = houses['ascendant']
        positions['midheaven'] = houses['mc']
        positions['vertex'] = houses['vertex']
        
        return positions
    
    def _extract_aspects(self, aspects: List[Dict[str, Any]]) -> Dict[str, float]:
        """Extract aspect features"""
        aspect_features = {}
        
        # Count aspects by type
        aspect_counts = {}
        for aspect in aspects:
            aspect_type = aspect['type']
            aspect_counts[aspect_type] = aspect_counts.get(aspect_type, 0) + 1
        
        # Normalize by total number of possible aspects
        total_possible = 45  # 10 planets choose 2
        for aspect_type, count in aspect_counts.items():
            aspect_features[f'aspect_{aspect_type}_count'] = count / total_possible
        
        # Calculate average orb
        if aspects:
            avg_orb = sum(aspect['orb'] for aspect in aspects) / len(aspects)
            aspect_features['average_orb'] = avg_orb
        
        return aspect_features
    
    def _extract_patterns(self, chart_data: Dict[str, Any]) -> Dict[str, float]:
        """Extract astrological patterns"""
        patterns = {}
        
        planets = chart_data['planets']
        houses = chart_data['houses']
        
        # Stellium detection (3+ planets in same sign)
        sign_counts = {}
        for planet_name, planet_data in planets.items():
            sign = self._get_sign_from_longitude(planet_data['longitude'])
            sign_counts[sign] = sign_counts.get(sign, 0) + 1
        
        patterns['has_stellium'] = 1.0 if any(count >= 3 for count in sign_counts.values()) else 0.0
        
        # T-square detection
        aspects = chart_data['aspects']
        oppositions = [a for a in aspects if a['type'] == 'opposition']
        squares = [a for a in aspects if a['type'] == 'square']
        
        patterns['has_t_square'] = 0.0
        for opp in oppositions:
            # Check if there are squares to both planets in opposition
            squares_to_p1 = [s for s in squares if s['planet1'] == opp['planet1'] or s['planet2'] == opp['planet1']]
            squares_to_p2 = [s for s in squares if s['planet1'] == opp['planet2'] or s['planet2'] == opp['planet2']]
            
            if squares_to_p1 and squares_to_p2:
                patterns['has_t_square'] = 1.0
                break
        
        # Grand trine detection
        trines = [a for a in aspects if a['type'] == 'trine']
        patterns['has_grand_trine'] = 0.0
        
        # Check for three planets in trine with each other
        for i, trine1 in enumerate(trines):
            for trine2 in trines[i+1:]:
                planets_in_trine1 = {trine1['planet1'], trine1['planet2']}
                planets_in_trine2 = {trine2['planet1'], trine2['planet2']}
                
                if len(planets_in_trine1.union(planets_in_trine2)) == 3:
                    patterns['has_grand_trine'] = 1.0
                    break
        
        return patterns
    
    def _extract_elemental_distribution(self, planets: Dict[str, Any]) -> Dict[str, float]:
        """Extract elemental distribution features"""
        elements = {'fire': 0, 'earth': 0, 'air': 0, 'water': 0}
        
        for planet_name, planet_data in planets.items():
            sign = self._get_sign_from_longitude(planet_data['longitude'])
            element = self._get_element_from_sign(sign)
            elements[element] += 1
        
        # Normalize
        total = sum(elements.values())
        for element in elements:
            elements[element] = elements[element] / total if total > 0 else 0
        
        return elements
    
    def _extract_modal_distribution(self, planets: Dict[str, Any]) -> Dict[str, float]:
        """Extract modal distribution features"""
        modalities = {'cardinal': 0, 'fixed': 0, 'mutable': 0}
        
        for planet_name, planet_data in planets.items():
            sign = self._get_sign_from_longitude(planet_data['longitude'])
            modality = self._get_modality_from_sign(sign)
            modalities[modality] += 1
        
        # Normalize
        total = sum(modalities.values())
        for modality in modalities:
            modalities[modality] = modalities[modality] / total if total > 0 else 0
        
        return modalities
    
    def _extract_hemisphere_distribution(self, planets: Dict[str, Any]) -> Dict[str, float]:
        """Extract hemisphere distribution features"""
        hemispheres = {'eastern': 0, 'western': 0, 'northern': 0, 'southern': 0}
        
        for planet_name, planet_data in planets.items():
            longitude = planet_data['longitude']
            latitude = planet_data['latitude']
            
            # Eastern/Western hemisphere
            if 0 <= longitude <= 180:
                hemispheres['eastern'] += 1
            else:
                hemispheres['western'] += 1
            
            # Northern/Southern hemisphere
            if latitude >= 0:
                hemispheres['northern'] += 1
            else:
                hemispheres['southern'] += 1
        
        # Normalize
        total = len(planets)
        for hemisphere in hemispheres:
            hemispheres[hemisphere] = hemispheres[hemisphere] / total if total > 0 else 0
        
        return hemispheres
    
    def _extract_transit_intensity(self, transits: List[Dict[str, Any]]) -> Dict[str, float]:
        """Extract transit intensity features"""
        intensity_features = {}
        
        if not transits:
            return intensity_features
        
        # Overall intensity
        intensities = [t['intensity'] for t in transits]
        intensity_features['mean_intensity'] = np.mean(intensities)
        intensity_features['max_intensity'] = np.max(intensities)
        intensity_features['intensity_std'] = np.std(intensities)
        
        # Intensity by planet
        planet_intensities = {}
        for transit in transits:
            planet = transit['transiting_planet']
            if planet not in planet_intensities:
                planet_intensities[planet] = []
            planet_intensities[planet].append(transit['intensity'])
        
        for planet, intensities in planet_intensities.items():
            intensity_features[f'{planet}_mean_intensity'] = np.mean(intensities)
        
        return intensity_features
    
    def _extract_transit_patterns(self, transits: List[Dict[str, Any]]) -> Dict[str, float]:
        """Extract transit pattern features"""
        patterns = {}
        
        if not transits:
            return patterns
        
        # Count by aspect type
        aspect_counts = {}
        for transit in transits:
            aspect_type = transit['aspect']
            aspect_counts[aspect_type] = aspect_counts.get(aspect_type, 0) + 1
        
        # Normalize
        total = len(transits)
        for aspect_type, count in aspect_counts.items():
            patterns[f'{aspect_type}_ratio'] = count / total
        
        return patterns
    
    def _extract_planetary_emphasis(self, transits: List[Dict[str, Any]]) -> Dict[str, float]:
        """Extract planetary emphasis in transits"""
        emphasis = {}
        
        if not transits:
            return emphasis
        
        # Count transits by planet
        planet_counts = {}
        for transit in transits:
            planet = transit['transiting_planet']
            planet_counts[planet] = planet_counts.get(planet, 0) + 1
        
        # Normalize
        total = len(transits)
        for planet, count in planet_counts.items():
            emphasis[f'{planet}_emphasis'] = count / total
        
        return emphasis
    
    def _extract_aspect_emphasis(self, transits: List[Dict[str, Any]]) -> Dict[str, float]:
        """Extract aspect emphasis in transits"""
        emphasis = {}
        
        if not transits:
            return emphasis
        
        # Count transits by aspect
        aspect_counts = {}
        for transit in transits:
            aspect = transit['aspect']
            aspect_counts[aspect] = aspect_counts.get(aspect, 0) + 1
        
        # Normalize
        total = len(transits)
        for aspect, count in aspect_counts.items():
            emphasis[f'{aspect}_emphasis'] = count / total
        
        return emphasis
    
    def _flatten_features(self, features: Dict[str, Any]) -> List[float]:
        """Flatten nested feature dictionary"""
        flat_features = []
        
        def flatten(d, parent_key=''):
            for k, v in d.items():
                new_key = f"{parent_key}_{k}" if parent_key else k
                if isinstance(v, dict):
                    flatten(v, new_key)
                else:
                    flat_features.append(v)
        
        flatten(features)
        return flat_features
    
    def _get_sign_from_longitude(self, longitude: float) -> str:
        """Get zodiac sign from longitude"""
        signs = [
            'Aries', 'Taurus', 'Gemini', 'Cancer',
            'Leo', 'Virgo', 'Libra', 'Scorpio',
            'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces'
        ]
        index = int(longitude / 30) % 12
        return signs[index]
    
    def _get_element_from_sign(self, sign: str) -> str:
        """Get element from zodiac sign"""
        elements = {
            'Aries': 'fire', 'Leo': 'fire', 'Sagittarius': 'fire',
            'Taurus': 'earth', 'Virgo': 'earth', 'Capricorn': 'earth',
            'Gemini': 'air', 'Libra': 'air', 'Aquarius': 'air',
            'Cancer': 'water', 'Scorpio': 'water', 'Pisces': 'water'
        }
        return elements.get(sign, 'unknown')
    
    def _get_modality_from_sign(self, sign: str) -> str:
        """Get modality from zodiac sign"""
        modalities = {
            'Aries': 'cardinal', 'Cancer': 'cardinal', 'Libra': 'cardinal', 'Capricorn': 'cardinal',
            'Taurus': 'fixed', 'Leo': 'fixed', 'Scorpio': 'fixed', 'Aquarius': 'fixed',
            'Gemini': 'mutable', 'Virgo': 'mutable', 'Sagittarius': 'mutable', 'Pisces': 'mutable'
        }
        return modalities.get(sign, 'unknown')