import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from typing import Dict, List, Tuple, Any
import logging
from .base_engine import BaseRecommendationEngine

# Configure detailed logging for debugging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

class HybridScoringEngine(BaseRecommendationEngine):
    """
    Unified Hybrid Scoring Engine for all compatibility calculations
    Consolidates the logic from recommend_teammates_hybrid, rank_matches_hybrid, and rank_draft_matches_hybrid
    """
    
    def get_weights(self, activity_level) -> Dict[str, float]:
        """
        Determine weights for explicit and implicit scores based on user activity level
        
        Args:
            activity_level: Number or string representing user's activity (e.g., total bookings or 'low'/'medium'/'high')
        
        Returns:
            Dictionary with weight_A (explicit) and weight_B (implicit) weights
        """
        # Handle string activity levels
        if isinstance(activity_level, str):
            activity_level_map = {
                'low': 2,
                'medium': 5,
                'high': 10
            }
            activity_level = activity_level_map.get(activity_level.lower(), 0)
        
        # Handle None or non-numeric values
        if activity_level is None or not isinstance(activity_level, (int, float)):
            activity_level = 0
            
        if activity_level < 5:  # New user
            return {'weight_A': 0.8, 'weight_B': 0.2}  # Prioritize explicit data
        else:  # Experienced user
            return {'weight_A': 0.3, 'weight_B': 0.7}  # Prioritize implicit data
    
    def calculate_explicit_scores(self, user_tags: List[str], candidate_tags: List[List[str]]) -> List[float]:
        """
        Calculate explicit similarity scores between user and candidates
        
        Args:
            user_tags: User's explicit tags
            candidate_tags: List of candidate tag lists
            
        Returns:
            List of explicit similarity scores
        """
        logger.debug(f"[EXPLICIT_SCORES] Starting calculation")
        logger.debug(f"[EXPLICIT_SCORES] User tags: {user_tags}")
        logger.debug(f"[EXPLICIT_SCORES] Number of candidates: {len(candidate_tags)}")
        
        if not user_tags or not candidate_tags:
            logger.debug(f"[EXPLICIT_SCORES] Empty user tags or candidates, returning zeros")
            return [0.0] * len(candidate_tags)
        
        # Log all candidate tags
        for i, tags in enumerate(candidate_tags):
            logger.debug(f"[EXPLICIT_SCORES] Candidate {i} tags: {tags}")
        
        # Filter out empty tag lists
        filtered_user_tags = [tag for tag in user_tags if tag and tag.strip()]
        filtered_candidate_tags = []
        for tags in candidate_tags:
            filtered_tags = [tag for tag in tags if tag and tag.strip()]
            filtered_candidate_tags.append(filtered_tags)
        
        logger.debug(f"[EXPLICIT_SCORES] Filtered user tags: {filtered_user_tags}")
        logger.debug(f"[EXPLICIT_SCORES] Filtered candidate tags: {filtered_candidate_tags}")
        
        if not filtered_user_tags:
            logger.debug(f"[EXPLICIT_SCORES] No valid user tags after filtering, returning zeros")
            return [0.0] * len(candidate_tags)
        
        # Vectorize all tags (user + all candidates)
        all_tags = [filtered_user_tags] + filtered_candidate_tags
        logger.debug(f"[EXPLICIT_SCORES] All tags for vectorization: {all_tags}")
        
        vectors = self.vectorize_tags(all_tags)
        logger.debug(f"[EXPLICIT_SCORES] Vectors shape: {vectors.shape if vectors.size > 0 else 'empty'}")
        
        if vectors.size == 0:
            logger.debug(f"[EXPLICIT_SCORES] Empty vectors, returning zeros")
            return [0.0] * len(candidate_tags)
        
        user_vector = vectors[0]
        candidate_vectors = vectors[1:]
        
        similarities = self.calculate_similarity(user_vector, candidate_vectors)
        logger.debug(f"[EXPLICIT_SCORES] Calculated similarities: {similarities}")
        return similarities
    
    def calculate_implicit_scores(self, user_tags: List[str], candidate_tags: List[List[str]]) -> List[float]:
        """
        Calculate implicit similarity scores between user and candidates
        
        Args:
            user_tags: User's implicit tags
            candidate_tags: List of candidate tag lists
            
        Returns:
            List of implicit similarity scores
        """
        logger.debug(f"[IMPLICIT_SCORES] Starting calculation")
        logger.debug(f"[IMPLICIT_SCORES] User tags: {user_tags}")
        logger.debug(f"[IMPLICIT_SCORES] Number of candidates: {len(candidate_tags)}")
        
        if not user_tags or not candidate_tags:
            logger.debug(f"[IMPLICIT_SCORES] Empty user tags or candidates, returning zeros")
            return [0.0] * len(candidate_tags)
        
        # Log all candidate tags
        for i, tags in enumerate(candidate_tags):
            logger.debug(f"[IMPLICIT_SCORES] Candidate {i} tags: {tags}")
        
        # Filter out empty tag lists
        filtered_user_tags = [tag for tag in user_tags if tag and tag.strip()]
        filtered_candidate_tags = []
        for tags in candidate_tags:
            filtered_tags = [tag for tag in tags if tag and tag.strip()]
            filtered_candidate_tags.append(filtered_tags)
        
        logger.debug(f"[IMPLICIT_SCORES] Filtered user tags: {filtered_user_tags}")
        logger.debug(f"[IMPLICIT_SCORES] Filtered candidate tags: {filtered_candidate_tags}")
        
        if not filtered_user_tags:
            logger.debug(f"[IMPLICIT_SCORES] No valid user tags after filtering, returning zeros")
            return [0.0] * len(candidate_tags)
        
        # Vectorize and calculate similarities
        all_tags = [filtered_user_tags] + filtered_candidate_tags
        logger.debug(f"[IMPLICIT_SCORES] All tags for vectorization: {all_tags}")
        
        vectors = self.vectorize_tags(all_tags)
        logger.debug(f"[IMPLICIT_SCORES] Vectors shape: {vectors.shape if vectors.size > 0 else 'empty'}")
        
        if vectors.size == 0:
            logger.debug(f"[IMPLICIT_SCORES] Empty vectors, returning zeros")
            return [0.0] * len(candidate_tags)
        
        user_vector = vectors[0]
        candidate_vectors = vectors[1:]
        
        similarities = self.calculate_similarity(user_vector, candidate_vectors)
        logger.debug(f"[IMPLICIT_SCORES] Calculated similarities: {similarities}")
        return similarities
    
    def calculate_hybrid_score(self, explicit_score: float, implicit_score: float, 
                             weights: Dict[str, float]) -> float:
        """
        Calculate final hybrid score using the unified formula
        
        Args:
            explicit_score: Explicit similarity score
            implicit_score: Implicit similarity score
            weights: Dictionary containing weight_A and weight_B
            
        Returns:
            Final hybrid compatibility score
        """
        weight_A = weights['weight_A']
        weight_B = weights['weight_B']
        
        # Unified formula: final_score = (explicit_score * weight_A) + (implicit_score * weight_B)
        final_score = (explicit_score * weight_A) + (implicit_score * weight_B)
        return round(final_score, 3)
    
    def prepare_tags_for_context(self, item: Dict, context_type: str) -> Tuple[List[str], List[str]]:
        """
        Prepare explicit and implicit tags based on context type
        
        Args:
            item: Dictionary containing tags and metadata
            context_type: Type of context ('teammates', 'open_matches', 'draft_matches')
            
        Returns:
            Tuple of (explicit_tags, implicit_tags)
        """
        logger.debug(f"[PREPARE_TAGS] Preparing tags for context: {context_type}")
        logger.debug(f"[PREPARE_TAGS] Item data: {item}")
        
        explicit_tags = []
        implicit_tags = []
        
        if context_type == 'open_matches':
            # For open matches, use requiredTags as explicit tags
            explicit_tags = item.get('requiredTags', [])
            # Add sport type and difficulty as additional explicit context
            if item.get('sportType'):
                explicit_tags = explicit_tags + [item['sportType']]
            if item.get('difficulty'):
                explicit_tags = explicit_tags + [item['difficulty']]
            # Add location as implicit context
            if item.get('location'):
                implicit_tags = implicit_tags + [item['location']]
                
        elif context_type == 'draft_matches':
            # For draft matches, use explicitTags and implicitTags
            explicit_tags = item.get('explicitTags', [])
            implicit_tags = item.get('implicitTags', [])
            # Add sport type and difficulty as additional explicit context
            if item.get('sportType'):
                explicit_tags = explicit_tags + [item['sportType']]
            if item.get('difficulty'):
                explicit_tags = explicit_tags + [item['difficulty']]
            # Add location as implicit context
            if item.get('location'):
                implicit_tags = implicit_tags + [item['location']]
                
        else:  # teammates
            # For teammates, use explicitTags and implicitTags directly
            explicit_tags = item.get('explicitTags', [])
            implicit_tags = item.get('implicitTags', [])
        
        logger.debug(f"[PREPARE_TAGS] Raw explicit tags: {explicit_tags}")
        logger.debug(f"[PREPARE_TAGS] Raw implicit tags: {implicit_tags}")
        logger.debug(f"[PREPARE_TAGS] Final explicit tags: {explicit_tags}")
        logger.debug(f"[PREPARE_TAGS] Final implicit tags: {implicit_tags}")
        
        return explicit_tags, implicit_tags
    
    def apply_hybrid_scoring(self, current_user: Dict, candidates: List[Dict], 
                           context_type: str) -> List[Dict]:
        """
        Apply unified hybrid scoring to a list of candidates
        
        Args:
            current_user: Dictionary containing userId, explicitTags, implicitTags, activityLevel
            candidates: List of candidate dictionaries
            context_type: Type of context ('teammates', 'open_matches', 'draft_matches')
            
        Returns:
            List of candidates with hybrid compatibility scores
        """
        logger.debug(f"[HYBRID_SCORING] Starting apply_hybrid_scoring for context: {context_type}")
        logger.debug(f"[HYBRID_SCORING] Current user: {current_user}")
        logger.debug(f"[HYBRID_SCORING] Number of candidates: {len(candidates)}")
        logger.debug(f"[HYBRID_SCORING] Candidates: {candidates}")
        
        if not candidates:
            logger.debug(f"[HYBRID_SCORING] No candidates provided, returning empty list")
            return []
        
        user_explicit_tags = current_user.get('explicitTags', [])
        user_implicit_tags = current_user.get('implicitTags', [])
        activity_level = current_user.get('activityLevel', 0)
        
        # Get weights based on activity level
        weights = self.get_weights(activity_level)
        weight_A = weights['weight_A']
        weight_B = weights['weight_B']
        
        logger.info(f"Applying hybrid scoring for {len(candidates)} {context_type} with weights: explicit={weight_A}, implicit={weight_B} for activity_level={activity_level}")
        logger.debug(f"[HYBRID_SCORING] Activity level: {activity_level}")
        logger.debug(f"[HYBRID_SCORING] Weights - Explicit: {weight_A}, Implicit: {weight_B}")
        logger.debug(f"[HYBRID_SCORING] User explicit tags: {user_explicit_tags}")
        logger.debug(f"[HYBRID_SCORING] User implicit tags: {user_implicit_tags}")
        
        # Prepare tags for all candidates
        candidate_explicit_tags = []
        candidate_implicit_tags = []
        
        for candidate in candidates:
            explicit_tags, implicit_tags = self.prepare_tags_for_context(candidate, context_type)
            candidate_explicit_tags.append(explicit_tags)
            candidate_implicit_tags.append(implicit_tags)
        
        # Calculate scores
        explicit_similarities = self.calculate_explicit_scores(user_explicit_tags, candidate_explicit_tags)
        implicit_similarities = self.calculate_implicit_scores(user_implicit_tags, candidate_implicit_tags)
        
        logger.debug(f"[HYBRID_SCORING] Explicit scores: {explicit_similarities}")
        logger.debug(f"[HYBRID_SCORING] Implicit scores: {implicit_similarities}")
        
        # Apply hybrid scoring to each candidate
        for i, candidate in enumerate(candidates):
            explicit_score = explicit_similarities[i]
            implicit_score = implicit_similarities[i]
            
            # Calculate final hybrid score
            final_score = self.calculate_hybrid_score(explicit_score, implicit_score, weights)
            
            logger.debug(f"[HYBRID_SCORING] Candidate {i}: explicit={explicit_score}, implicit={implicit_score}, hybrid={final_score}")
            
            # Set scores in candidate
            candidate['compatibilityScore'] = final_score
            candidate['explicitScore'] = round(explicit_score, 3)
            candidate['implicitScore'] = round(implicit_score, 3)
            candidate['weights'] = {'explicit': weight_A, 'implicit': weight_B}
        
        # Sort by final compatibility score (descending)
        ranked_candidates = sorted(candidates, key=lambda x: x['compatibilityScore'], reverse=True)
        
        logger.info(f"Hybrid scoring completed for {len(ranked_candidates)} {context_type}")
        logger.debug(f"[HYBRID_SCORING] Final ranked candidates: {ranked_candidates}")
        return ranked_candidates
    
    def recommend_teammates_hybrid(self, current_user: Dict, candidates: List[Dict]) -> List[Dict]:
        """
        Recommend teammates using unified hybrid scoring
        """
        return self.apply_hybrid_scoring(current_user, candidates, 'teammates')
    
    def rank_matches_hybrid(self, current_user: Dict, matches: List[Dict]) -> List[Dict]:
        """
        Rank open matches using unified hybrid scoring
        """
        return self.apply_hybrid_scoring(current_user, matches, 'open_matches')
    
    def rank_draft_matches_hybrid(self, current_user: Dict, draft_matches: List[Dict]) -> List[Dict]:
        """
        Rank draft matches using unified hybrid scoring
        """
        return self.apply_hybrid_scoring(current_user, draft_matches, 'draft_matches')