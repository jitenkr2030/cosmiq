from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import json

from app.core.logger import logger
from app.services.chart_engine import ChartEngine
from app.services.feature_extractor import FeatureExtractor
from app.services.astroml_engine import AstroMLEngine


class PredictionService:
    """Service for generating astrological predictions"""
    
    def __init__(self):
        self.chart_engine = ChartEngine()
        self.feature_extractor = FeatureExtractor()
        self.ml_engine = AstroMLEngine()
    
    def generate_prediction(
        self,
        chart_data: Dict[str, Any],
        prediction_type: str,
        time_frame: str,
        focus_areas: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Generate a comprehensive prediction
        
        Args:
            chart_data: Chart data dictionary
            prediction_type: Type of prediction (general, career, relationships, health, spiritual)
            time_frame: Time frame (week, month, quarter, year)
            focus_areas: Specific areas to focus on
            
        Returns:
            Complete prediction data
        """
        try:
            prediction = {
                'type': prediction_type,
                'time_frame': time_frame,
                'focus_areas': focus_areas or [],
                'generated_at': datetime.now().isoformat(),
                'confidence_score': 0.0,
                'predictions': [],
                'transits': [],
                'recommendations': [],
                'timing': {}
            }
            
            # Calculate transits for the time frame
            start_date = datetime.now()
            end_date = self._get_end_date(start_date, time_frame)
            
            transits = self.chart_engine.calculate_transits(chart_data, start_date, end_date)
            prediction['transits'] = transits
            
            # Extract features and make ML predictions
            features = self.feature_extractor.extract_features(chart_data)
            transit_features = self.feature_extractor.extract_transit_features(chart_data, transits)
            
            # Make predictions for each focus area
            areas_to_predict = focus_areas or [prediction_type]
            for area in areas_to_predict:
                ml_prediction = self.ml_engine.predict_life_area(chart_data, area, time_frame)
                
                prediction_item = {
                    'area': area,
                    'prediction': ml_prediction['prediction'],
                    'confidence': ml_prediction['confidence'],
                    'interpretation': ml_prediction['interpretation'],
                    'key_transits': self._find_key_transits(transits, area),
                    'timing': self._predict_timing(transits, area)
                }
                
                prediction['predictions'].append(prediction_item)
            
            # Generate recommendations
            prediction['recommendations'] = self._generate_recommendations(prediction['predictions'])
            
            # Calculate overall confidence score
            prediction['confidence_score'] = self._calculate_confidence_score(prediction['predictions'])
            
            # Add timing information
            prediction['timing'] = self._analyze_timing_patterns(transits)
            
            logger.info(f"Prediction generated for {prediction_type}")
            return prediction
            
        except Exception as e:
            logger.error(f"Error generating prediction: {str(e)}")
            raise
    
    def _get_end_date(self, start_date: datetime, time_frame: str) -> datetime:
        """Calculate end date based on time frame"""
        time_frames = {
            'week': timedelta(days=7),
            'month': timedelta(days=30),
            'quarter': timedelta(days=90),
            'year': timedelta(days=365)
        }
        
        return start_date + time_frames.get(time_frame, timedelta(days=30))
    
    def _find_key_transits(self, transits: List[Dict[str, Any]], area: str) -> List[Dict[str, Any]]:
        """Find key transits relevant to a specific life area"""
        key_transits = []
        
        # Define planet-area relationships
        area_planets = {
            'career': ['saturn', 'jupiter', 'mars', 'sun'],
            'relationships': ['venus', 'moon', 'jupiter'],
            'health': ['mars', 'saturn', 'sun'],
            'spiritual': ['neptune', 'jupiter', 'pluto']
        }
        
        relevant_planets = area_planets.get(area, [])
        
        # Filter transits by relevant planets and high intensity
        for transit in transits:
            if (transit['transiting_planet'] in relevant_planets or 
                transit['natal_planet'] in relevant_planets):
                
                if transit['intensity'] >= 0.7:  # High intensity threshold
                    key_transits.append(transit)
        
        # Sort by intensity and return top 5
        key_transits.sort(key=lambda x: x['intensity'], reverse=True)
        return key_transits[:5]
    
    def _predict_timing(self, transits: List[Dict[str, Any]], area: str) -> Dict[str, Any]:
        """Predict timing for events in a specific area"""
        timing = {
            'peak_periods': [],
            'challenging_periods': [],
            'opportunity_windows': []
        }
        
        # Find key transits for this area
        key_transits = self._find_key_transits(transits, area)
        
        for transit in key_transits:
            transit_date = datetime.fromisoformat(transit['date'])
            
            if transit['intensity'] >= 0.8:
                timing['peak_periods'].append({
                    'date': transit['date'],
                    'description': f"Strong {transit['aspect']} between {transit['transiting_planet']} and {transit['natal_planet']}"
                })
            elif transit['intensity'] >= 0.6:
                timing['opportunity_windows'].append({
                    'date': transit['date'],
                    'description': f"Favorable {transit['aspect']} influence"
                })
            elif transit['aspect'] in ['opposition', 'square']:
                timing['challenging_periods'].append({
                    'date': transit['date'],
                    'description': f"Challenging {transit['aspect']} energy"
                })
        
        return timing
    
    def _generate_recommendations(self, predictions: List[Dict[str, Any]]) -> List[str]:
        """Generate recommendations based on predictions"""
        recommendations = []
        
        for prediction in predictions:
            area = prediction['area']
            confidence = prediction['confidence']
            
            if confidence >= 0.8:
                if area == 'career':
                    recommendations.append("Focus on professional development and career advancement during this period.")
                elif area == 'relationships':
                    recommendations.append("Deepen existing relationships and be open to new connections.")
                elif area == 'health':
                    recommendations.append("Maintain healthy routines and pay attention to preventive care.")
                elif area == 'spiritual':
                    recommendations.append("Engage in spiritual practices and inner reflection.")
            
            # Add specific recommendations based on key transits
            for transit in prediction['key_transits']:
                if transit['aspect'] == 'trine':
                    recommendations.append(f"Take advantage of harmonious {transit['transiting_planet']} energy.")
                elif transit['aspect'] == 'square':
                    recommendations.append(f"Navigate challenges with {transit['transiting_planet']} through conscious action.")
        
        # Remove duplicates and limit to 10 recommendations
        unique_recommendations = list(set(recommendations))
        return unique_recommendations[:10]
    
    def _calculate_confidence_score(self, predictions: List[Dict[str, Any]]) -> float:
        """Calculate overall confidence score for the prediction"""
        if not predictions:
            return 0.0
        
        # Weight by confidence and number of key transits
        total_score = 0
        total_weight = 0
        
        for prediction in predictions:
            confidence = prediction['confidence']
            transit_count = len(prediction['key_transits'])
            
            # Weight confidence by transit relevance
            weight = 1.0 + (transit_count * 0.1)
            total_score += confidence * weight
            total_weight += weight
        
        return total_score / total_weight if total_weight > 0 else 0.0
    
    def _analyze_timing_patterns(self, transits: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze overall timing patterns in transits"""
        timing = {
            'most_active_date': None,
            'least_active_date': None,
            'intensity_curve': [],
            'key_periods': []
        }
        
        if not transits:
            return timing
        
        # Group transits by date
        date_intensities = {}
        for transit in transits:
            date = transit['date']
            if date not in date_intensities:
                date_intensities[date] = []
            date_intensities[date].append(transit['intensity'])
        
        # Calculate daily intensity
        daily_intensities = {}
        for date, intensities in date_intensities.items():
            daily_intensities[date] = sum(intensities) / len(intensities)
        
        # Find most and least active dates
        if daily_intensities:
            timing['most_active_date'] = max(daily_intensities.items(), key=lambda x: x[1])[0]
            timing['least_active_date'] = min(daily_intensities.items(), key=lambda x: x[1])[0]
        
        # Create intensity curve
        sorted_dates = sorted(daily_intensities.keys())
        timing['intensity_curve'] = [
            {'date': date, 'intensity': daily_intensities[date]}
            for date in sorted_dates
        ]
        
        # Identify key periods
        high_intensity_dates = [
            date for date, intensity in daily_intensities.items()
            if intensity >= 0.7
        ]
        
        if high_intensity_dates:
            timing['key_periods'] = [
                {
                    'start_date': min(high_intensity_dates),
                    'end_date': max(high_intensity_dates),
                    'description': 'High activity period'
                }
            ]
        
        return timing