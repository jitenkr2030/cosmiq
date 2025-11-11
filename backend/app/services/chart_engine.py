import swisseph as swe
from astropy.time import Time
from astropy.coordinates import EarthLocation, get_body
from astropy import units as u
import numpy as np
from typing import Dict, List, Any, Optional
from datetime import datetime, date, time
import json

from app.core.logger import logger


class ChartEngine:
    """Engine for calculating astrological charts using Swiss Ephemeris and Astropy"""
    
    def __init__(self):
        # Initialize Swiss Ephemeris
        swe.set_ephe_path('/usr/share/swisseph')
        
        # Planet mappings
        self.planets = {
            'sun': swe.SUN,
            'moon': swe.MOON,
            'mercury': swe.MERCURY,
            'venus': swe.VENUS,
            'mars': swe.MARS,
            'jupiter': swe.JUPITER,
            'saturn': swe.SATURN,
            'uranus': swe.URANUS,
            'neptune': swe.NEPTUNE,
            'pluto': swe.PLUTO
        }
        
        # House systems
        self.house_systems = {
            'placidus': 'P',
            'koch': 'K',
            'equal': 'A',
            'whole_sign': 'W'
        }
    
    def calculate_chart(
        self,
        birth_date: date,
        birth_place: str,
        birth_time: Optional[time] = None,
        chart_type: str = 'natal',
        house_system: str = 'placidus'
    ) -> Dict[str, Any]:
        """
        Calculate astrological chart data
        
        Args:
            birth_date: Date of birth
            birth_time: Time of birth (optional)
            birth_place: Place of birth (city, country)
            chart_type: Type of chart (natal, transit, etc.)
            house_system: House system to use
            
        Returns:
            Dictionary containing calculated chart data
        """
        try:
            # Parse birth datetime
            if birth_time:
                birth_datetime = datetime.combine(birth_date, birth_time)
            else:
                birth_datetime = datetime.combine(birth_date, time(12, 0))  # Noon if no time
            
            # Get coordinates for birth place
            lat, lon, altitude = self._get_coordinates(birth_place)
            
            # Calculate Julian day
            jd = swe.julday(
                birth_datetime.year,
                birth_datetime.month,
                birth_datetime.day,
                birth_datetime.hour + birth_datetime.minute / 60.0
            )
            
            # Calculate planet positions
            planet_positions = {}
            for planet_name, planet_id in self.planets.items():
                position = self._calculate_planet_position(jd, planet_id)
                planet_positions[planet_name] = position
            
            # Calculate houses
            houses = self._calculate_houses(jd, lat, lon, house_system)
            
            # Calculate aspects
            aspects = self._calculate_aspects(planet_positions)
            
            # Compile chart data
            chart_data = {
                'type': chart_type,
                'birth_datetime': birth_datetime.isoformat(),
                'birth_place': birth_place,
                'coordinates': {
                    'latitude': lat,
                    'longitude': lon,
                    'altitude': altitude
                },
                'planets': planet_positions,
                'houses': houses,
                'aspects': aspects,
                'house_system': house_system,
                'julian_day': jd
            }
            
            logger.info(f"Chart calculated successfully for {birth_place}")
            return chart_data
            
        except Exception as e:
            logger.error(f"Error calculating chart: {str(e)}")
            raise
    
    def calculate_transits(
        self,
        chart_data: Dict[str, Any],
        start_date: datetime,
        end_date: datetime
    ) -> List[Dict[str, Any]]:
        """
        Calculate transits for a given chart and date range
        
        Args:
            chart_data: Original chart data
            start_date: Start date for transit calculation
            end_date: End date for transit calculation
            
        Returns:
            List of transit events
        """
        try:
            transits = []
            natal_planets = chart_data['planets']
            
            # Generate date range
            current_date = start_date
            while current_date <= end_date:
                # Calculate current planet positions
                jd = swe.julday(
                    current_date.year,
                    current_date.month,
                    current_date.day,
                    12.0  # Noon
                )
                
                current_positions = {}
                for planet_name, planet_id in self.planets.items():
                    position = self._calculate_planet_position(jd, planet_id)
                    current_positions[planet_name] = position
                
                # Check for significant aspects to natal positions
                for transiting_planet, transiting_pos in current_positions.items():
                    for natal_planet, natal_pos in natal_planets.items():
                        aspect = self._check_aspect(
                            transiting_pos['longitude'],
                            natal_pos['longitude']
                        )
                        
                        if aspect and aspect['orb'] <= 3.0:  # 3 degree orb
                            transit = {
                                'date': current_date.isoformat(),
                                'transiting_planet': transiting_planet,
                                'natal_planet': natal_planet,
                                'aspect': aspect['type'],
                                'orb': aspect['orb'],
                                'exact_date': self._find_exact_aspect_date(
                                    transiting_planet, natal_planet, aspect['type'],
                                    current_date
                                ),
                                'intensity': self._calculate_transit_intensity(
                                    transiting_planet, aspect['type'], aspect['orb']
                                )
                            }
                            transits.append(transit)
                
                current_date += timedelta(days=1)
            
            logger.info(f"Calculated {len(transits)} transits")
            return transits
            
        except Exception as e:
            logger.error(f"Error calculating transits: {str(e)}")
            raise
    
    def _get_coordinates(self, place: str) -> tuple:
        """Get latitude, longitude, and altitude for a place"""
        # This is a simplified version - in production, use a geocoding service
        # For now, return default coordinates
        return (40.7128, -74.0060, 10)  # New York City
    
    def _calculate_planet_position(self, jd: float, planet_id: int) -> Dict[str, Any]:
        """Calculate planet position for given Julian day"""
        # Calculate position
        position = swe.calc_ut(jd, planet_id)[0]
        
        return {
            'longitude': position[0],
            'latitude': position[1],
            'distance': position[2],
            'longitude_speed': position[3],
            'latitude_speed': position[4],
            'distance_speed': position[5],
            'retrograde': position[3] < 0
        }
    
    def _calculate_houses(self, jd: float, lat: float, lon: float, house_system: str) -> Dict[str, Any]:
        """Calculate house positions"""
        houses = swe.houses(jd, lat, lon, self.house_systems[house_system])
        
        return {
            'cusps': houses[0][:12],  # First 12 house cusps
            'ascendant': houses[1][0],
            'mc': houses[1][1],
            'armc': houses[1][2],
            'vertex': houses[1][3]
        }
    
    def _calculate_aspects(self, planet_positions: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Calculate aspects between planets"""
        aspects = []
        aspect_types = {
            'conjunction': 0,
            'opposition': 180,
            'trine': 120,
            'square': 90,
            'sextile': 60
        }
        
        planets = list(planet_positions.keys())
        for i, planet1 in enumerate(planets):
            for planet2 in planets[i+1:]:
                lon1 = planet_positions[planet1]['longitude']
                lon2 = planet_positions[planet2]['longitude']
                
                aspect = self._check_aspect(lon1, lon2)
                if aspect:
                    aspects.append({
                        'planet1': planet1,
                        'planet2': planet2,
                        'type': aspect['type'],
                        'orb': aspect['orb'],
                        'exact': aspect['orb'] == 0
                    })
        
        return aspects
    
    def _check_aspect(self, lon1: float, lon2: float) -> Optional[Dict[str, Any]]:
        """Check if two planets are in aspect"""
        aspect_types = {
            'conjunction': 0,
            'opposition': 180,
            'trine': 120,
            'square': 90,
            'sextile': 60
        }
        
        # Calculate angular separation
        separation = abs(lon1 - lon2)
        if separation > 180:
            separation = 360 - separation
        
        # Check for aspects within 8 degree orb
        for aspect_type, target_angle in aspect_types.items():
            orb = abs(separation - target_angle)
            if orb <= 8.0:
                return {
                    'type': aspect_type,
                    'orb': orb
                }
        
        return None
    
    def _find_exact_aspect_date(self, planet1: str, planet2: str, aspect_type: str, start_date: datetime) -> str:
        """Find the exact date when an aspect becomes exact"""
        # Simplified version - in production, use more sophisticated calculation
        return start_date.isoformat()
    
    def _calculate_transit_intensity(self, planet: str, aspect_type: str, orb: float) -> float:
        """Calculate intensity of a transit"""
        # Base intensity based on planet and aspect type
        base_intensity = {
            'sun': 0.8,
            'moon': 0.6,
            'mercury': 0.4,
            'venus': 0.5,
            'mars': 0.7,
            'jupiter': 0.6,
            'saturn': 0.9,
            'uranus': 0.8,
            'neptune': 0.7,
            'pluto': 0.8
        }
        
        aspect_multiplier = {
            'conjunction': 1.0,
            'opposition': 0.9,
            'trine': 0.7,
            'square': 0.8,
            'sextile': 0.5
        }
        
        # Calculate intensity based on orb (closer = more intense)
        orb_factor = 1.0 - (orb / 8.0)
        
        intensity = base_intensity.get(planet, 0.5) * aspect_multiplier.get(aspect_type, 0.5) * orb_factor
        return min(1.0, max(0.0, intensity))