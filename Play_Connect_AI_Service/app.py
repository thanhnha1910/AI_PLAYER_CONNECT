from flask import Flask, request, jsonify
from flask_cors import CORS
import logging
from modules.chatbot.model_handler import ChatbotModelHandler
from modules.recommendation.engine import RecommendationEngine

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Khởi tạo Flask App
app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Configuration
BACKEND_BASE_URL = "http://localhost:1444/api"

# Initialize services
print("Initializing PlayerConnect AI Services...")

# Initialize Chatbot
chatbot_handler = ChatbotModelHandler()
if not chatbot_handler.load_model_data():
    print("Warning: Chatbot service failed to initialize. Chatbot endpoints will not work.")
    chatbot_handler = None

# Initialize Recommendation Engine
recommendation_engine = RecommendationEngine()
print("Recommendation service initialized successfully!")



print("PlayerConnect AI Services ready!")

# ==================== CHATBOT ENDPOINTS ====================

@app.route('/predict', methods=['POST'])
def predict():
    """
    API endpoint để dự đoán intent và trích xuất entities
    
    
    
    Returns:
    {
        "intent": "availability_inquiry",
        "entities": {
            "field_type": "5 người",
            "location": "quận 12",
            "time": "tối mai"
        },
        "confidence": "0.95"
    }
    """
    try:
        logger.debug("[PREDICT] === REQUEST START ===")
        
        if chatbot_handler is None:
            logger.warning("[PREDICT] Chatbot service is not available")
            return jsonify({
                'error': 'Chatbot service is not available'
            }), 503
        
        # Lấy data từ request
        data = request.get_json()
        logger.debug(f"[PREDICT] Request payload: {data}")
        
        if not data or 'message' not in data:
            logger.warning("[PREDICT] Missing message in request body")
            return jsonify({
                'error': 'Missing message in request body'
            }), 400
        
        message = data['message']
        context = data.get('context', None)
        
        logger.debug(f"[PREDICT] Processing message: {message}")
        logger.debug(f"[PREDICT] Context: {context}")
        
        # Xử lý message với chatbot handler
        result = chatbot_handler.process_message(message, context)
        
        logger.debug(f"[PREDICT] Chatbot result: {result}")
        logger.info(f"[PREDICT] Successfully processed message with intent: {result.get('intent', 'unknown')}")
        logger.debug("[PREDICT] === REQUEST END ===")
        
        return jsonify(result)
        
    except ValueError as e:
        logger.error(f"[PREDICT] ValueError: {str(e)}")
        logger.debug("[PREDICT] === REQUEST END (ERROR) ===")
        return jsonify({
            'error': str(e)
        }), 400
    except Exception as e:
        logger.error(f"[PREDICT] Error: {str(e)}")
        logger.debug("[PREDICT] === REQUEST END (ERROR) ===")
        return jsonify({
            'error': f'Internal server error: {str(e)}'
        }), 500

# ==================== RECOMMENDATION ENDPOINTS ====================

@app.route('/api/v1/rank/matches', methods=['POST'])
def rank_matches():
    """
    Rank open matches using AI hybrid scoring
    
    Expected JSON payload:
    {
        "currentUser": {
            "userId": "string",
            "explicitTags": ["tag1", "tag2"],
            "implicitTags": ["tag3", "tag4"],
            "activityLevel": 0-100
        },
        "matches": [
            {
                "id": "string",
                "explicitTags": ["tag1", "tag2"],
                "implicitTags": ["tag3", "tag4"],
                "sportType": "string",
                "location": "string",
                "difficulty": "string"
            }
        ]
    }
    """
    try:
        logger.debug("[RANK_MATCHES] === REQUEST START ===")
        data = request.get_json()
        logger.debug(f"[RANK_MATCHES] Request payload: {data}")
        
        if not data:
            logger.warning("[RANK_MATCHES] No JSON data provided")
            return jsonify({"error": "No JSON data provided"}), 400
        
        current_user = data.get('currentUser')
        matches = data.get('matches', [])
        
        logger.debug(f"[RANK_MATCHES] Current user: {current_user}")
        logger.debug(f"[RANK_MATCHES] Matches count: {len(matches)}")
        
        if not current_user:
            logger.warning("[RANK_MATCHES] currentUser is required")
            return jsonify({"error": "currentUser is required"}), 400
        
        # Validate currentUser structure
        required_user_fields = ['userId', 'explicitTags', 'implicitTags', 'activityLevel']
        for field in required_user_fields:
            if field not in current_user:
                logger.warning(f"[RANK_MATCHES] Missing field: currentUser.{field}")
                return jsonify({"error": f"currentUser.{field} is required"}), 400
        
        if not matches:
            logger.info("[RANK_MATCHES] No matches to rank, returning empty list")
            return jsonify({"rankedMatches": []}), 200
        
        logger.info(f"[RANK_MATCHES] Ranking {len(matches)} matches for user {current_user.get('userId')}")
        
        # Use recommendation engine to rank matches
        ranked_matches = recommendation_engine.rank_matches_hybrid(current_user, matches)
        
        logger.debug(f"[RANK_MATCHES] Ranked matches result: {ranked_matches}")
        logger.info(f"[RANK_MATCHES] Successfully ranked {len(ranked_matches)} matches")
        
        response = {
            "rankedMatches": ranked_matches,
            "totalMatches": len(ranked_matches),
            "status": "success"
        }
        logger.debug(f"[RANK_MATCHES] Response: {response}")
        logger.debug("[RANK_MATCHES] === REQUEST END ===")
        
        return jsonify(response), 200
        
    except Exception as e:
        logger.error(f"[RANK_MATCHES] Error: {str(e)}")
        logger.debug("[RANK_MATCHES] === REQUEST END (ERROR) ===")
        return jsonify({"error": "Internal server error", "details": str(e)}), 500

@app.route('/api/v1/rank/draft-matches', methods=['POST'])
def rank_draft_matches():
    """
    Rank draft matches using AI hybrid scoring
    
    Expected JSON payload:
    {
        "currentUser": {
            "userId": "string",
            "explicitTags": ["tag1", "tag2"],
            "implicitTags": ["tag3", "tag4"],
            "activityLevel": 0-100
        },
        "draftMatches": [
            {
                "id": "string",
                "explicitTags": ["tag1", "tag2"],
                "implicitTags": ["tag3", "tag4"],
                "sportType": "string",
                "location": "string",
                "difficulty": "string"
            }
        ]
    }
    """
    try:
        logger.debug("[RANK_DRAFT_MATCHES] === REQUEST START ===")
        data = request.get_json()
        logger.debug(f"[RANK_DRAFT_MATCHES] Request payload: {data}")
        
        if not data:
            logger.warning("[RANK_DRAFT_MATCHES] No JSON data provided")
            return jsonify({"error": "No JSON data provided"}), 400
        
        current_user = data.get('currentUser')
        draft_matches = data.get('draftMatches', [])
        
        logger.debug(f"[RANK_DRAFT_MATCHES] Current user: {current_user}")
        logger.debug(f"[RANK_DRAFT_MATCHES] Draft matches count: {len(draft_matches)}")
        
        if not current_user:
            logger.warning("[RANK_DRAFT_MATCHES] currentUser is required")
            return jsonify({"error": "currentUser is required"}), 400
        
        # Validate currentUser structure
        required_user_fields = ['userId', 'explicitTags', 'implicitTags', 'activityLevel']
        for field in required_user_fields:
            if field not in current_user:
                logger.warning(f"[RANK_DRAFT_MATCHES] Missing field: currentUser.{field}")
                return jsonify({"error": f"currentUser.{field} is required"}), 400
        
        if not draft_matches:
            logger.info("[RANK_DRAFT_MATCHES] No draft matches to rank, returning empty list")
            return jsonify({"rankedDraftMatches": []}), 200
        
        logger.info(f"[RANK_DRAFT_MATCHES] Ranking {len(draft_matches)} draft matches for user {current_user.get('userId')}")
        
        # Use recommendation engine to rank draft matches
        ranked_draft_matches = recommendation_engine.rank_draft_matches_hybrid(current_user, draft_matches)
        
        logger.debug(f"[RANK_DRAFT_MATCHES] Ranked draft matches result: {ranked_draft_matches}")
        logger.info(f"[RANK_DRAFT_MATCHES] Successfully ranked {len(ranked_draft_matches)} draft matches")
        
        response = {
            "rankedDraftMatches": ranked_draft_matches,
            "totalDraftMatches": len(ranked_draft_matches),
            "status": "success"
        }
        logger.debug(f"[RANK_DRAFT_MATCHES] Response: {response}")
        logger.debug("[RANK_DRAFT_MATCHES] === REQUEST END ===")
        
        return jsonify(response), 200
        
    except Exception as e:
        logger.error(f"[RANK_DRAFT_MATCHES] Error: {str(e)}")
        logger.debug("[RANK_DRAFT_MATCHES] === REQUEST END (ERROR) ===")
        return jsonify({"error": "Internal server error", "details": str(e)}), 500

def validate_recommendation_request(data):
    """
    Enhanced validation for hybrid scoring recommendation request data
    """
    if not data:
        return False, "No data provided in request"
    
    if not isinstance(data, dict):
        return False, "Request data must be a JSON object"
    
    # Check for new hybrid format first
    if 'currentUser' in data and 'candidates' in data:
        return validate_hybrid_format(data)
    
    # Fall back to legacy format validation for backward compatibility
    return validate_legacy_format(data)

def validate_hybrid_format(data):
    """
    Validate the new hybrid scoring format
    """
    current_user = data.get('currentUser')
    candidates = data.get('candidates')
    
    # Validate currentUser
    if not current_user or not isinstance(current_user, dict):
        return False, "currentUser must be a valid object"
    
    if 'userId' not in current_user:
        return False, "currentUser missing required 'userId' field"
    
    if 'explicitTags' not in current_user:
        return False, "currentUser missing required 'explicitTags' field"
    
    if 'implicitTags' not in current_user:
        return False, "currentUser missing required 'implicitTags' field"
    
    if 'activityLevel' not in current_user:
        return False, "currentUser missing required 'activityLevel' field"
    
    if not isinstance(current_user['explicitTags'], list):
        return False, "currentUser.explicitTags must be a list"
    
    if not isinstance(current_user['implicitTags'], list):
        return False, "currentUser.implicitTags must be a list"
    
    # Allow activityLevel to be either string or number for flexibility
    activity_level = current_user['activityLevel']
    if not isinstance(activity_level, (int, float, str)):
        return False, "currentUser.activityLevel must be a number or string"
    
    # If it's a string, validate it's one of the expected values
    if isinstance(activity_level, str) and activity_level not in ['low', 'medium', 'high']:
        return False, "currentUser.activityLevel must be 'low', 'medium', 'high', or a number"
    
    # Validate candidates
    if not isinstance(candidates, list):
        return False, "candidates must be a list"
    
    if len(candidates) == 0:
        return False, "candidates cannot be empty - no candidates available"
    
    for i, candidate in enumerate(candidates):
        if not isinstance(candidate, dict):
            return False, f"candidates[{i}] must be an object"
        
        if 'userId' not in candidate:
            return False, f"candidates[{i}] missing required 'userId' field"
        
        if 'explicitTags' not in candidate:
            return False, f"candidates[{i}] missing required 'explicitTags' field"
        
        if 'implicitTags' not in candidate:
            return False, f"candidates[{i}] missing required 'implicitTags' field"
        
        if not isinstance(candidate['explicitTags'], list):
            return False, f"candidates[{i}].explicitTags must be a list"
        
        if not isinstance(candidate['implicitTags'], list):
            return False, f"candidates[{i}].implicitTags must be a list"
    
    return True, "Hybrid format validation passed"

def validate_legacy_format(data):
    """
    Validate the legacy format for backward compatibility
    """
    user_tags = data.get('userTags')
    potential_teammates = data.get('potentialTeammates')
    
    # Validate userTags
    if user_tags is None:
        return False, "userTags field is required"
    
    if not isinstance(user_tags, list):
        return False, "userTags must be a list"
    
    if len(user_tags) == 0:
        return False, "userTags cannot be empty - user profile data missing"
    
    # Validate each tag is a string
    for i, tag in enumerate(user_tags):
        if not isinstance(tag, str):
            return False, f"userTags[{i}] must be a string, got {type(tag).__name__}"
        if not tag.strip():
            return False, f"userTags[{i}] cannot be empty or whitespace"
    
    # Validate potentialTeammates
    if potential_teammates is None:
        return False, "potentialTeammates field is required"
    
    if not isinstance(potential_teammates, list):
        return False, "potentialTeammates must be a list"
    
    if len(potential_teammates) == 0:
        return False, "potentialTeammates cannot be empty - no teammates available"
    
    # Validate each teammate object
    for i, teammate in enumerate(potential_teammates):
        if not isinstance(teammate, dict):
            return False, f"potentialTeammates[{i}] must be an object, got {type(teammate).__name__}"
        
        # Check for required fields
        if 'id' not in teammate:
            return False, f"potentialTeammates[{i}] missing required 'id' field"
        
        if 'tags' not in teammate:
            return False, f"potentialTeammates[{i}] missing required 'tags' field"
        
        if not isinstance(teammate['tags'], list):
            return False, f"potentialTeammates[{i}].tags must be a list"
    
    return True, "Legacy format validation passed"

@app.route('/recommend-teammates', methods=['POST'])
def recommend_teammates():
    """
    Recommend teammates based on user's preferences
    Expected payload:
    {
        "userTags": ["tag1", "tag2"],
        "potentialTeammates": [...]
    }
    """
    try:
        # ===== AUDIT LOGGING: Log incoming request =====
        print("\n" + "="*80)
        print("[AI_AUDIT] TEAMMATE RECOMMENDATION REQUEST RECEIVED!")
        print(f"[AI_AUDIT] Timestamp: {__import__('datetime').datetime.now()}")
        print(f"[AI_AUDIT] Request Method: {request.method}")
        print(f"[AI_AUDIT] Request URL: {request.url}")
        print(f"[AI_AUDIT] Request Headers: {dict(request.headers)}")
        print(f"[AI_AUDIT] Content-Type: {request.content_type}")
        
        # Enhanced JSON parsing with error handling
        try:
            data = request.get_json(force=True)
        except Exception as json_error:
            print(f"[AI_AUDIT] JSON PARSING ERROR: {json_error}")
            print("="*80 + "\n")
            return jsonify({'error': f'Invalid JSON format: {str(json_error)}'}), 400
        
        print(f"[AI_AUDIT] Raw Request Data: {data}")
        print(f"[AI_AUDIT] Data Type: {type(data)}")
        
        # Enhanced validation
        is_valid, validation_message = validate_recommendation_request(data)
        if not is_valid:
            print(f"[AI_AUDIT] VALIDATION ERROR: {validation_message}")
            print("="*80 + "\n")
            return jsonify({'error': validation_message}), 400
        
        # Check if using new hybrid format or legacy format
        if 'currentUser' in data and 'candidates' in data:
            # New hybrid format
            current_user = data.get('currentUser')
            candidates = data.get('candidates')
            
            print(f"[AI_AUDIT] Using HYBRID FORMAT")
            print(f"[AI_AUDIT] Current User ID: {current_user.get('userId')}")
            print(f"[AI_AUDIT] Current User Explicit Tags: {current_user.get('explicitTags')}")
            print(f"[AI_AUDIT] Current User Implicit Tags: {current_user.get('implicitTags')}")
            print(f"[AI_AUDIT] Current User Activity Level: {current_user.get('activityLevel')}")
            print(f"[AI_AUDIT] Candidates Count: {len(candidates)}")
            
            print(f"[AI_AUDIT] Processing hybrid recommendation with activity level {current_user.get('activityLevel')} and {len(candidates)} candidates")
            
            # Recommend teammates with hybrid scoring
            print("[AI_AUDIT] Calling recommendation_engine.recommend_teammates_hybrid()...")
            
            try:
                ranked_teammates = recommendation_engine.recommend_teammates_hybrid(current_user, candidates)
            except Exception as rec_error:
                print(f"[AI_AUDIT] HYBRID RECOMMENDATION ENGINE ERROR: {rec_error}")
                print(f"[AI_AUDIT] Recommendation engine error type: {type(rec_error).__name__}")
                import traceback
                traceback.print_exc()
                
                # Return fallback response
                fallback_response = {
                    'recommendedTeammates': [],
                    'totalRecommendations': 0,
                    'fallback': True,
                    'error': 'Hybrid recommendation engine failed, returning empty results'
                }
                print(f"[AI_AUDIT] Returning fallback response: {fallback_response}")
                print("="*80 + "\n")
                return jsonify(fallback_response), 200
        else:
            # Legacy format
            user_tags = data.get('userTags', [])
            potential_teammates = data.get('potentialTeammates', [])
            
            print(f"[AI_AUDIT] Using LEGACY FORMAT")
            print(f"[AI_AUDIT] Extracted User Tags: {user_tags}")
            print(f"[AI_AUDIT] User Tags Type: {type(user_tags)}, Count: {len(user_tags)}")
            print(f"[AI_AUDIT] Potential Teammates Type: {type(potential_teammates)}, Count: {len(potential_teammates)}")
            
            print(f"[AI_AUDIT] Processing legacy recommendation with {len(user_tags)} user tags and {len(potential_teammates)} potential teammates")
            
            # Recommend teammates with legacy method
            print("[AI_AUDIT] Calling recommendation_engine.recommend_teammates()...")
            
            try:
                ranked_teammates = recommendation_engine.recommend_teammates(user_tags, potential_teammates)
            except Exception as rec_error:
                print(f"[AI_AUDIT] LEGACY RECOMMENDATION ENGINE ERROR: {rec_error}")
                print(f"[AI_AUDIT] Recommendation engine error type: {type(rec_error).__name__}")
                import traceback
                traceback.print_exc()
                
                # Return fallback response
                fallback_response = {
                    'recommendedTeammates': [],
                    'totalRecommendations': 0,
                    'fallback': True,
                    'error': 'Legacy recommendation engine failed, returning empty results'
                }
                print(f"[AI_AUDIT] Returning fallback response: {fallback_response}")
                print("="*80 + "\n")
                return jsonify(fallback_response), 200
        
        print(f"[AI_AUDIT] Recommendation engine returned {len(ranked_teammates) if ranked_teammates else 0} results")
        print(f"[AI_AUDIT] Ranked teammates type: {type(ranked_teammates)}")
        
        # Ensure ranked_teammates is a list
        if not isinstance(ranked_teammates, list):
            print(f"[AI_AUDIT] WARNING: Recommendation engine returned non-list: {type(ranked_teammates)}")
            ranked_teammates = []
        
        response_data = {
            'recommendedTeammates': ranked_teammates,
            'totalRecommendations': len(ranked_teammates)
        }
        
        print(f"[AI_AUDIT] Sending response: {response_data}")
        print("[AI_AUDIT] TEAMMATE RECOMMENDATION REQUEST COMPLETED SUCCESSFULLY!")
        print("="*80 + "\n")
        
        return jsonify(response_data)
    
    except Exception as e:
        print(f"[AI_AUDIT] EXCEPTION OCCURRED IN RECOMMEND_TEAMMATES!")
        print(f"[AI_AUDIT] Exception Type: {type(e).__name__}")
        print(f"[AI_AUDIT] Exception Message: {str(e)}")
        print(f"[AI_AUDIT] Exception Details: {repr(e)}")
        import traceback
        print(f"[AI_AUDIT] Full Traceback:")
        traceback.print_exc()
        print("="*80 + "\n")
        
        logger.error(f"Error in recommend_teammates: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/test-similarity', methods=['POST'])
def test_similarity():
    """
    Test endpoint for similarity calculation
    """
    try:
        data = request.get_json()
        tags1 = data.get('tags1', [])
        tags2 = data.get('tags2', [])
        
        similarity = recommendation_engine.test_similarity(tags1, tags2)
        
        return jsonify({
            'tags1': tags1,
            'tags2': tags2,
            'similarity': similarity
        })
    
    except Exception as e:
        logger.error(f"Error in test_similarity: {e}")
        return jsonify({'error': 'Internal server error'}), 500







# ==================== GENERAL ENDPOINTS ====================

@app.route('/health', methods=['GET'])
def health_check():
    """
    Enhanced health check endpoint with detailed service status
    """
    import datetime
    import sys
    import os
    
    try:
        # Check chatbot service
        chatbot_status = 'available' if chatbot_handler is not None else 'unavailable'
        
        # Check recommendation engine
        recommendation_status = 'available'
        recommendation_error = None
        try:
            # Test recommendation engine with minimal data
            test_result = recommendation_engine.recommend_teammates(['test'], [{'id': 1, 'tags': ['test']}])
            if test_result is None:
                recommendation_status = 'warning'
                recommendation_error = 'Engine returns None'
        except Exception as e:
            recommendation_status = 'unavailable'
            recommendation_error = str(e)
        
        # System information
        system_info = {
            'python_version': sys.version,
            'working_directory': os.getcwd(),
            'timestamp': datetime.datetime.now().isoformat()
        }
        
        # Overall status
        overall_status = 'healthy'
        if chatbot_status == 'unavailable' or recommendation_status == 'unavailable':
            overall_status = 'degraded'
        elif recommendation_status == 'warning':
            overall_status = 'warning'
        
        response = {
            'status': overall_status,
            'message': 'PlayerConnect AI Services health check',
            'services': {
                'chatbot': {
                    'status': chatbot_status,
                    'details': 'Chatbot handler initialized' if chatbot_status == 'available' else 'Chatbot handler not available'
                },
                'recommendation': {
                    'status': recommendation_status,
                    'details': 'Recommendation engine operational' if recommendation_status == 'available' else recommendation_error
                }
            },
            'system': system_info,
            'version': '2.0.0'
        }
        
        status_code = 200 if overall_status == 'healthy' else 503
        return jsonify(response), status_code
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Health check failed: {str(e)}',
            'timestamp': datetime.datetime.now().isoformat()
        }), 500

@app.route('/', methods=['GET'])
def home():
    """
    Home endpoint
    """
    return jsonify({
        'message': 'Welcome to PlayerConnect AI Services',
        'version': '2.0.0',
        'services': {
            'chatbot': 'AI Chatbot for user interactions',
            'recommendation': 'AI Recommendation engine for matches and teammates'
        },
        'endpoints': {
            'chatbot': {
                'predict': '/predict (POST)'
            },
            'recommendation': {
                'rank_matches': '/rank-matches (POST)',
                'rank_matches_v2': '/api/rank-matches-v2 (POST) - NEW',
                'recommend_teammates': '/recommend-teammates (POST)',
                'test_similarity': '/test-similarity (POST)',
                'compatibility_scores': '/api/v1/recommend/scores (POST)',
                'matches_ranking_hybrid': '/api/v1/recommend/matches-ranking (POST)'
            },
            'general': {
                'health': '/health (GET)',
                'home': '/ (GET)'
            }
        }
    })

if __name__ == '__main__':
    print("Khởi động PlayerConnect AI Services...")
    print("Server sẽ chạy tại: http://localhost:5002")
    print("Chatbot API endpoint: http://localhost:5002/predict")
    print("Recommendation API endpoints: http://localhost:5002/rank-matches, http://localhost:5002/recommend-teammates")
    # Disable debug mode for production performance
    app.run(host='0.0.0.0', port=5002, debug=False)