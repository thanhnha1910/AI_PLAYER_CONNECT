# PlayerConnect AI Services

Dịch vụ AI tích hợp cho ứng dụng PlayerConnect, bao gồm Chatbot Service và Recommendation Service trong một ứng dụng Flask duy nhất.

## Tính năng

### 🤖 Chatbot Service
- **Intent Recognition**: Nhận diện ý định của người dùng từ tin nhắn
- **Response Generation**: Tạo phản hồi phù hợp dựa trên intent được nhận diện
- **TensorFlow/Keras**: Sử dụng deep learning cho việc phân loại intent
- **NLTK**: Xử lý ngôn ngữ tự nhiên

### 🎯 Recommendation Service
- **Match Ranking**: Xếp hạng các trận đấu mở dựa trên sở thích người dùng
- **Teammate Recommendation**: Gợi ý đồng đội phù hợp
- **TF-IDF Vectorization**: Chuyển đổi tags thành vectors
- **Cosine Similarity**: Tính toán độ tương đồng giữa profiles

### 🔧 General Features
- **RESTful API**: Cung cấp API endpoints để tích hợp với backend
- **Health Check**: Endpoint kiểm tra tình trạng hoạt động của services
- **Modular Architecture**: Tổ chức code theo modules riêng biệt
- **Error Handling**: Xử lý lỗi toàn diện với logging

## Cấu trúc dự án

```
Play_Connect_AI_Service/
├── app.py                          # Flask API server chính
├── training.py                     # Script huấn luyện chatbot model
├── requirements.txt                # Dependencies
├── README.md                      # Tài liệu
├── modules/                       # Modules tổ chức code
│   ├── __init__.py
│   ├── chatbot/                   # Chatbot module
│   │   ├── __init__.py
│   │   └── model_handler.py       # Xử lý chatbot model
│   └── recommendation/            # Recommendation module
│       ├── __init__.py
│       └── engine.py              # Recommendation engine
├── data/                          # Dữ liệu chatbot
│   ├── intents.json              # Dữ liệu training
│   ├── words.pkl                 # Từ vựng đã xử lý
│   ├── classes.pkl               # Danh sách classes
│   └── models/
│       └── chatbot_model.h5      # Model đã huấn luyện
└── logs/                         # Log files
```

## Cài đặt

### Yêu cầu hệ thống
- Python 3.8+
- macOS (cho tensorflow-macos)
- pip

### 1. Kích hoạt virtual environment
```bash
source .venv/bin/activate  # macOS/Linux
# hoặc
.venv\Scripts\activate     # Windows
```

### 2. Cài đặt dependencies
```bash
pip install -r requirements.txt
```

### 3. Tải NLTK data (chỉ cần chạy một lần)

```python
import nltk
nltk.download('punkt')
nltk.download('wordnet')
```

### 4. Huấn luyện model
```bash
python training.py
```

### 5. Khởi chạy API service
```bash
python app.py
```

Server sẽ chạy tại: `http://localhost:5001`

## API Endpoints

### 🤖 Chatbot Endpoints

#### 1. Predict Intent
- **URL**: `/predict`
- **Method**: `POST`
- **Content-Type**: `application/json`

**Request Body:**
```json
{
  "message": "xin chào"
}
```

**Response:**
```json
{
  "intent": "greeting",
  "response": "Chào bạn, tôi là trợ lý ảo của PlayerConnect. Tôi có thể giúp gì cho bạn?",
  "confidence": "0.9876543"
}
```

### 🎯 Recommendation Endpoints

#### 2. Rank Matches
- **URL**: `/rank-matches`
- **Method**: `POST`
- **Content-Type**: `application/json`

**Request Body:**
```json
{
    "userTags": ["football", "beginner", "weekend"],
    "openMatches": [
        {
            "id": 1,
            "tags": ["football", "intermediate", "weekday"]
        }
    ]
}
```

**Response:**
```json
{
    "rankedMatches": [
        {
            "id": 1,
            "tags": ["football", "intermediate", "weekday"],
            "similarity": 0.75
        }
    ],
    "totalMatches": 1
}
```

#### 3. Recommend Teammates
- **URL**: `/recommend-teammates`
- **Method**: `POST`
- **Content-Type**: `application/json`

**Request Body:**
```json
{
    "userTags": ["football", "beginner", "weekend"],
    "potentialTeammates": [
        {
            "id": 1,
            "tags": ["football", "beginner", "weekend"]
        }
    ]
}
```

**Response:**
```json
{
    "recommendedTeammates": [
        {
            "id": 1,
            "tags": ["football", "beginner", "weekend"],
            "similarity": 1.0
        }
    ],
    "totalRecommendations": 1
}
```

#### 4. Test Similarity
- **URL**: `/test-similarity`
- **Method**: `POST`
- **Content-Type**: `application/json`

**Request Body:**
```json
{
    "tags1": ["football", "beginner"],
    "tags2": ["football", "intermediate"]
}
```

**Response:**
```json
{
    "tags1": ["football", "beginner"],
    "tags2": ["football", "intermediate"],
    "similarity": 0.5
}
```

### 🔧 General Endpoints

#### 5. Health Check
**GET** `/health`

**Response:**
```json
{
    "status": "healthy",
    "message": "PlayerConnect AI Services are running",
    "services": {
        "chatbot": "available",
        "recommendation": "available"
    },
    "version": "2.0.0"
}
```

#### 6. Home
**GET** `/`

**Response:**
```json
{
    "message": "Welcome to PlayerConnect AI Services",
    "version": "2.0.0",
    "services": {
        "chatbot": "AI Chatbot for user interactions",
        "recommendation": "AI Recommendation engine for matches and teammates"
    },
    "endpoints": {
        "chatbot": {
            "predict": "/predict (POST)"
        },
        "recommendation": {
            "rank_matches": "/rank-matches (POST)",
            "recommend_teammates": "/recommend-teammates (POST)",
            "test_similarity": "/test-similarity (POST)"
        },
        "general": {
            "health": "/health (GET)",
            "home": "/ (GET)"
        }
    }
}
```

## Cách sử dụng với cURL

```bash
# Test predict endpoint
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"message": "giá sân bao nhiêu"}'

# Test health check
curl http://localhost:5000/health
```

## Các Intent được hỗ trợ

- **greeting**: Chào hỏi
- **goodbye**: Tạm biệt
- **thanks**: Cảm ơn
- **price_inquiry**: Hỏi về giá sân
- **location_inquiry**: Hỏi về địa chỉ
- **operating_hours**: Hỏi về giờ hoạt động
- **booking_instruction**: Hướng dẫn đặt sân
- **fallback**: Câu hỏi không được hỗ trợ

## Tùy chỉnh

### Thêm Intent mới
1. Chỉnh sửa file `intents.json`
2. Thêm intent mới với `tag`, `patterns`, và `responses`
3. Chạy lại `python training.py` để huấn luyện lại model
4. Khởi động lại service

### Điều chỉnh ngưỡng tin cậy
Trong file `app.py`, thay đổi giá trị `ERROR_THRESHOLD` (mặc định: 0.75)

## Lưu ý

- Model sử dụng mạng Neural Network với TensorFlow
- Xử lý tiếng Việt và tiếng Anh
- Hỗ trợ CORS cho việc tích hợp với frontend
- Có cơ chế fallback khi không nhận diện được intent
- Ngưỡng tin cậy 75% để đảm bảo độ chính xác

## Algorithms

### 🤖 Chatbot Algorithm
1. **Text Preprocessing**: Tokenization và lemmatization với NLTK
2. **Bag of Words**: Chuyển đổi text thành vector features
3. **Neural Network**: TensorFlow/Keras model với dense layers
4. **Intent Classification**: Dự đoán intent với confidence score
5. **Response Selection**: Chọn response ngẫu nhiên từ intent được dự đoán

### 🎯 Recommendation Algorithm
1. **Tag Vectorization**: Sử dụng TF-IDF để chuyển tags thành vectors
2. **Similarity Calculation**: Cosine similarity giữa user profile và candidates
3. **Ranking**: Sắp xếp theo similarity score (cao xuống thấp)
4. **Filtering**: Loại bỏ candidates có similarity = 0

## Tích hợp với Backend

Service này được thiết kế để tích hợp với PlayerConnect Spring Boot backend thông qua HTTP requests.

### Ví dụ tích hợp Chatbot:

```java
// Java Spring Boot example
@Service
public class ChatbotService {
    
    @Value("${ai.chatbot.url}")
    private String aiServiceUrl;
    
    public ChatbotResponse getChatbotResponse(String message) {
        RestTemplate restTemplate = new RestTemplate();
        
        ChatbotRequest request = new ChatbotRequest(message);
        ResponseEntity<ChatbotResponse> response = restTemplate.postForEntity(
            aiServiceUrl + "/predict", 
            request, 
            ChatbotResponse.class
        );
        
        return response.getBody();
    }
}
```

### Ví dụ tích hợp Recommendation:

```java
@Service
public class RecommendationService {
    
    @Value("${ai.recommendation.url}")
    private String aiServiceUrl;
    
    public List<Match> rankMatches(List<String> userTags, List<Match> openMatches) {
        RestTemplate restTemplate = new RestTemplate();
        
        RankMatchesRequest request = new RankMatchesRequest(userTags, openMatches);
        ResponseEntity<RankMatchesResponse> response = restTemplate.postForEntity(
            aiServiceUrl + "/rank-matches", 
            request, 
            RankMatchesResponse.class
        );
        
        return response.getBody().getRankedMatches();
    }
    
    public List<User> recommendTeammates(List<String> userTags, List<User> potentialTeammates) {
        RestTemplate restTemplate = new RestTemplate();
        
        RecommendTeammatesRequest request = new RecommendTeammatesRequest(userTags, potentialTeammates);
        ResponseEntity<RecommendTeammatesResponse> response = restTemplate.postForEntity(
            aiServiceUrl + "/recommend-teammates", 
            request, 
            RecommendTeammatesResponse.class
        );
        
        return response.getBody().getRecommendedTeammates();
    }
}
```

## Ghi chú phát triển

### Chatbot
- Model được huấn luyện với dữ liệu trong `data/intents.json`
- Có thể mở rộng thêm intents mới bằng cách cập nhật file JSON và huấn luyện lại
- Sử dụng `training.py` để huấn luyện lại model khi có dữ liệu mới

### Recommendation
- Algorithm hoạt động real-time, không cần training trước
- Có thể điều chỉnh threshold similarity để filter kết quả
- Hỗ trợ dynamic tags, không cần định nghĩa trước

### General
- Service chạy độc lập và có thể scale riêng biệt
- Logs được ghi để debug và monitoring
- Modular architecture giúp dễ dàng maintain và extend
- Error handling toàn diện với HTTP status codes phù hợp