import numpy as np
import json
from typing import List, Dict, Any
import logging
from .base_engine import BaseRecommendationEngine

logger = logging.getLogger(__name__)

class RecommendationEngine(BaseRecommendationEngine):
    def __init__(self):
        super().__init__()
        # Initialize hybrid engine later to avoid circular import
        self._hybrid_engine = None
        logger.info("RecommendationEngine initialized")
    
    @property
    def hybrid_engine(self):
        """Lazy initialization of hybrid engine to avoid circular import"""
        if self._hybrid_engine is None:
            from .hybrid_scoring_engine import HybridScoringEngine
            self._hybrid_engine = HybridScoringEngine()
        return self._hybrid_engine
    

    
    # vectorize_tags and calculate_similarity methods are inherited from BaseRecommendationEngine
    

    
    def recommend_teammates(self, user_tags: List[str], potential_teammates: List[Dict]) -> List[Dict]:
        """
        Recommend teammates based on user's sport profile tags
        """
        if not potential_teammates:
            return []
        
        # Extract tags from potential teammates
        teammate_tags = []
        for teammate in potential_teammates:
            # First try to get tags directly (new format from Java backend)
            tags = teammate.get('tags', [])
            
            # If no direct tags, fall back to extracting from sportProfiles (backward compatibility)
            if not tags:
                sport_profiles = teammate.get('sportProfiles', {})
                for sport, profile in sport_profiles.items():
                    if isinstance(profile, dict) and 'tags' in profile:
                        tags.extend(profile['tags'])
            
            teammate_tags.append(tags)
        
        # Vectorize tags
        all_tags = [user_tags] + teammate_tags
        vectors = self.vectorize_tags(all_tags)
        
        if vectors.size == 0:
            # Return teammates without compatibility score (let backend handle null scores)
            for teammate in potential_teammates:
                teammate['compatibilityScore'] = None
            return potential_teammates
        
        user_vector = vectors[0]
        teammate_vectors = vectors[1:]
        
        # Calculate similarities
        similarities = self.calculate_similarity(user_vector, teammate_vectors)
        
        # Add compatibility scores and sort
        for i, teammate in enumerate(potential_teammates):
            teammate['compatibilityScore'] = round(similarities[i], 3)
        
        # Sort by compatibility score (descending)
        ranked_teammates = sorted(potential_teammates, key=lambda x: x['compatibilityScore'], reverse=True)
        
        return ranked_teammates
    
    def recommend_teammates_hybrid(self, current_user: Dict, candidates: List[Dict]) -> List[Dict]:
        """
        Recommend teammates using unified hybrid scoring model
        
        Args:
            current_user: Dictionary containing userId, explicitTags, implicitTags, activityLevel
            candidates: List of candidate dictionaries with userId, explicitTags, implicitTags
        
        Returns:
            List of candidates with hybrid compatibility scores
        """
        return self.hybrid_engine.recommend_teammates_hybrid(current_user, candidates)
    
    def rank_matches_hybrid(self, current_user: Dict, matches: List[Dict]) -> List[Dict]:
        """
        Rank open matches using unified hybrid scoring model
        
        Args:
            current_user: Dictionary containing userId, explicitTags, implicitTags, activityLevel
            matches: List of match dictionaries with id, explicitTags, implicitTags, sportType, location, difficulty
        
        Returns:
            List of matches with hybrid compatibility scores
        """
        return self.hybrid_engine.rank_matches_hybrid(current_user, matches)
    
    def rank_draft_matches_hybrid(self, current_user: Dict, draft_matches: List[Dict]) -> List[Dict]:
        """
        Rank draft matches using unified hybrid scoring model
        
        Args:
            current_user: Dictionary containing userId, explicitTags, implicitTags, activityLevel
            draft_matches: List of draft match dictionaries with id, explicitTags, implicitTags, sportType, location, difficulty
        
        Returns:
            List of draft matches with hybrid compatibility scores
        """
        return self.hybrid_engine.rank_draft_matches_hybrid(current_user, draft_matches)

    def test_similarity(self, tags1: List[str], tags2: List[str]) -> float:
        """
        Test similarity between two tag lists
        """
        vectors = self.vectorize_tags([tags1, tags2])
        if vectors.size > 0:
            similarity = cosine_similarity([vectors[0]], [vectors[1]])[0][0]
        else:
            similarity = 0.0
        
        return round(similarity, 3)