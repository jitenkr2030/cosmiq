import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.cluster import KMeans
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, mean_squared_error
from typing import Dict, List, Any, Optional, Tuple
import json

from app.core.logger import logger
from app.services.feature_extractor import FeatureExtractor


class AstroMLEngine:
    """Machine Learning engine for astrological predictions and analysis"""
    
    def __init__(self):
        self.feature_extractor = FeatureExtractor()
        self.models = {}
        self.loaded = False
    
    def load_models(self, model_dir: str = "ml/models"):
        """Load pre-trained ML models"""
        try:
            # Load prediction models
            self.models['career_predictor'] = joblib.load(f"{model_dir}/career_predictor.pkl")
            self.models['relationship_predictor'] = joblib.load(f"{model_dir}/relationship_predictor.pkl")
            self.models['health_predictor'] = joblib.load(f"{model_dir}/health_predictor.pkl")
            self.models['spiritual_predictor'] = joblib.load(f"{model_dir}/spiritual_predictor.pkl")
            
            # Load clustering model
            self.models['chart_clusters'] = joblib.load(f"{model_dir}/clustering_model.pkl")
            
            # Load vectorizer
            self.models['vectorizer'] = joblib.load(f"{model_dir}/vectorizer.pkl")
            
            self.loaded = True
            logger.info("ML models loaded successfully")
            
        except Exception as e:
            logger.error(f"Error loading ML models: {str(e)}")
            raise
    
    def predict_life_area(
        self,
        chart_data: Dict[str, Any],
        life_area: str,
        time_frame: str = "month"
    ) -> Dict[str, Any]:
        """
        Predict outcomes for a specific life area
        
        Args:
            chart_data: Chart data dictionary
            life_area: Area of life (career, relationships, health, spiritual)
            time_frame: Time frame for prediction
            
        Returns:
            Prediction results
        """
        try:
            if not self.loaded:
                self.load_models()
            
            # Extract features
            features = self.feature_extractor.extract_features(chart_data)
            feature_vector = self.feature_extractor.transform_features(features)
            
            # Get appropriate model
            model_key = f"{life_area}_predictor"
            if model_key not in self.models:
                raise ValueError(f"No model available for life area: {life_area}")
            
            model = self.models[model_key]
            
            # Make prediction
            if isinstance(model, RandomForestClassifier):
                # Classification prediction
                prediction = model.predict([feature_vector])[0]
                probabilities = model.predict_proba([feature_vector])[0]
                
                result = {
                    'prediction': prediction,
                    'confidence': float(max(probabilities)),
                    'probabilities': {
                        str(i): float(prob) for i, prob in enumerate(probabilities)
                    }
                }
            else:
                # Regression prediction
                prediction = model.predict([feature_vector])[0]
                result = {
                    'prediction': float(prediction),
                    'confidence': 0.8  # Default confidence for regression
                }
            
            # Add interpretation
            result['interpretation'] = self._interpret_prediction(life_area, result['prediction'])
            
            logger.info(f"Prediction made for {life_area}")
            return result
            
        except Exception as e:
            logger.error(f"Error making prediction: {str(e)}")
            raise
    
    def cluster_charts(self, charts_data: List[Dict[str, Any]], n_clusters: int = 5) -> Dict[str, Any]:
        """
        Cluster charts into groups based on similarity
        
        Args:
            charts_data: List of chart data dictionaries
            n_clusters: Number of clusters to create
            
        Returns:
            Clustering results
        """
        try:
            if not self.loaded:
                self.load_models()
            
            # Extract features for all charts
            feature_vectors = []
            for chart_data in charts_data:
                features = self.feature_extractor.extract_features(chart_data)
                feature_vector = self.feature_extractor.transform_features(features)
                feature_vectors.append(feature_vector)
            
            # Perform clustering
            kmeans = self.models['chart_clusters']
            if kmeans.n_clusters != n_clusters:
                # Refit with new number of clusters
                kmeans = KMeans(n_clusters=n_clusters, random_state=42)
                kmeans.fit(feature_vectors)
            
            cluster_labels = kmeans.predict(feature_vectors)
            
            # Analyze clusters
            cluster_analysis = self._analyze_clusters(charts_data, cluster_labels)
            
            result = {
                'cluster_labels': cluster_labels.tolist(),
                'cluster_centers': kmeans.cluster_centers_.tolist(),
                'cluster_analysis': cluster_analysis,
                'n_clusters': n_clusters
            }
            
            logger.info(f"Clustering completed for {len(charts_data)} charts")
            return result
            
        except Exception as e:
            logger.error(f"Error clustering charts: {str(e)}")
            raise
    
    def find_similar_charts(
        self,
        target_chart: Dict[str, Any],
        chart_database: List[Dict[str, Any]],
        n_similar: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Find charts similar to a target chart
        
        Args:
            target_chart: Target chart data
            chart_database: Database of charts to search
            n_similar: Number of similar charts to return
            
        Returns:
            List of similar charts with similarity scores
        """
        try:
            if not self.loaded:
                self.load_models()
            
            # Extract features for target chart
            target_features = self.feature_extractor.extract_features(target_chart)
            target_vector = self.feature_extractor.transform_features(target_features)
            
            # Extract features for database charts
            database_vectors = []
            for chart_data in chart_database:
                features = self.feature_extractor.extract_features(chart_data)
                feature_vector = self.feature_extractor.transform_features(features)
                database_vectors.append(feature_vector)
            
            # Calculate similarities
            similarities = []
            for i, db_vector in enumerate(database_vectors):
                similarity = self._calculate_cosine_similarity(target_vector, db_vector)
                similarities.append({
                    'chart_index': i,
                    'similarity_score': similarity,
                    'chart_data': chart_database[i]
                })
            
            # Sort by similarity and return top N
            similarities.sort(key=lambda x: x['similarity_score'], reverse=True)
            
            logger.info(f"Found {n_similar} similar charts")
            return similarities[:n_similar]
            
        except Exception as e:
            logger.error(f"Error finding similar charts: {str(e)}")
            raise
    
    def _interpret_prediction(self, life_area: str, prediction: Any) -> str:
        """Interpret prediction result"""
        interpretations = {
            'career': {
                0: "Period of career stability and growth. Good time for professional development.",
                1: "Career changes and new opportunities. Be open to new directions.",
                2: "Challenges in career path. Focus on problem-solving and adaptation."
            },
            'relationships': {
                0: "Harmonious relationships. Good time for deepening connections.",
                1: "Relationship transitions and new beginnings.",
                2: "Relationship challenges requiring communication and understanding."
            },
            'health': {
                0: "Good health and vitality. Maintain healthy routines.",
                1: "Need for health awareness and preventive care.",
                2: "Health challenges requiring attention and self-care."
            },
            'spiritual': {
                0: "Spiritual growth and insight. Deepen spiritual practices.",
                1: "Spiritual exploration and new perspectives.",
                2: "Spiritual questioning and transformation."
            }
        }
        
        area_interpretations = interpretations.get(life_area, {})
        return area_interpretations.get(prediction, "General prediction interpretation.")
    
    def _analyze_clusters(self, charts_data: List[Dict[str, Any]], cluster_labels: List[int]) -> Dict[str, Any]:
        """Analyze characteristics of each cluster"""
        cluster_analysis = {}
        
        for cluster_id in set(cluster_labels):
            cluster_charts = [charts_data[i] for i, label in enumerate(cluster_labels) if label == cluster_id]
            
            # Analyze common patterns
            common_elements = self._find_common_patterns(cluster_charts)
            
            cluster_analysis[f'cluster_{cluster_id}'] = {
                'size': len(cluster_charts),
                'common_patterns': common_elements,
                'characteristics': self._describe_cluster_characteristics(common_elements)
            }
        
        return cluster_analysis
    
    def _find_common_patterns(self, charts_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Find common patterns among a group of charts"""
        patterns = {}
        
        # Analyze planetary positions
        planet_positions = {}
        for chart_data in charts_data:
            for planet_name, planet_data in chart_data['planets'].items():
                sign = self._get_sign_from_longitude(planet_data['longitude'])
                if planet_name not in planet_positions:
                    planet_positions[planet_name] = {}
                planet_positions[planet_name][sign] = planet_positions[planet_name].get(sign, 0) + 1
        
        # Find most common signs for each planet
        for planet_name, sign_counts in planet_positions.items():
            most_common_sign = max(sign_counts.items(), key=lambda x: x[1])[0]
            patterns[f'{planet_name}_common_sign'] = most_common_sign
        
        # Analyze aspects
        aspect_counts = {}
        for chart_data in charts_data:
            for aspect in chart_data['aspects']:
                aspect_type = aspect['type']
                aspect_counts[aspect_type] = aspect_counts.get(aspect_type, 0) + 1
        
        # Find most common aspects
        if aspect_counts:
            most_common_aspect = max(aspect_counts.items(), key=lambda x: x[1])[0]
            patterns['common_aspect'] = most_common_aspect
        
        return patterns
    
    def _describe_cluster_characteristics(self, patterns: Dict[str, Any]) -> List[str]:
        """Describe cluster characteristics based on patterns"""
        characteristics = []
        
        # Describe planetary patterns
        for planet_name, common_sign in patterns.items():
            if planet_name.endswith('_common_sign'):
                planet = planet_name.replace('_common_sign', '')
                characteristics.append(f"Strong {planet} in {common_sign}")
        
        # Describe aspect patterns
        if 'common_aspect' in patterns:
            characteristics.append(f"Emphasis on {patterns['common_aspect']} aspects")
        
        return characteristics
    
    def _calculate_cosine_similarity(self, vector1: np.ndarray, vector2: np.ndarray) -> float:
        """Calculate cosine similarity between two vectors"""
        dot_product = np.dot(vector1, vector2)
        norm1 = np.linalg.norm(vector1)
        norm2 = np.linalg.norm(vector2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)
    
    def _get_sign_from_longitude(self, longitude: float) -> str:
        """Get zodiac sign from longitude"""
        signs = [
            'Aries', 'Taurus', 'Gemini', 'Cancer',
            'Leo', 'Virgo', 'Libra', 'Scorpio',
            'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces'
        ]
        index = int(longitude / 30) % 12
        return signs[index]