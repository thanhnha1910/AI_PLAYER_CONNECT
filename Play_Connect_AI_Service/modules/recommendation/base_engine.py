import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from typing import List
import logging

logger = logging.getLogger(__name__)

class BaseRecommendationEngine:
    """
    Base class for recommendation engines containing common functionality
    """
    
    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            stop_words=None,  # Don't remove stop words for sports tags
            max_features=1000,
            ngram_range=(1, 2),
            min_df=1,  # Include all terms, even if they appear only once
            lowercase=True
        )
        logger.info("BaseRecommendationEngine initialized")
    
    def vectorize_tags(self, tags_list: List[List[str]]) -> np.ndarray:
        """
        Convert list of tag lists to TF-IDF vectors
        """
        # Convert tags to text documents
        documents = [' '.join(tags) if tags else '' for tags in tags_list]
        
        if not any(documents):  # All empty documents
            return np.array([])
        
        try:
            vectors = self.vectorizer.fit_transform(documents)
            return vectors.toarray()
        except Exception as e:
            logger.error(f"Error vectorizing tags: {e}")
            return np.array([])
    
    def calculate_similarity(self, user_vector: np.ndarray, candidate_vectors: np.ndarray) -> List[float]:
        """
        Calculate cosine similarity between user and candidates
        """
        if user_vector.size == 0 or candidate_vectors.size == 0:
            return [0.0] * len(candidate_vectors)
        
        try:
            similarities = cosine_similarity([user_vector], candidate_vectors)[0]
            return similarities.tolist()
        except Exception as e:
            logger.error(f"Error calculating similarity: {e}")
            return [0.0] * len(candidate_vectors)