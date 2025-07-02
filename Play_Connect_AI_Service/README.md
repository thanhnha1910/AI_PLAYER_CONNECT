# PlayerConnect AI Chatbot Service

Một microservice AI độc lập được xây dựng bằng Python, TensorFlow và Flask để nhận diện ý định (intent) trong câu nói của người dùng và cung cấp phản hồi thông minh.

## Cấu trúc dự án

```
Play_Connect_AI_Service/
├── intents.json          # Dữ liệu huấn luyện (patterns và responses)
├── training.py           # Script huấn luyện model
├── app.py               # Flask API service
├── requirements.txt     # Dependencies
├── README.md           # Hướng dẫn sử dụng
├── models/             # Thư mục chứa model đã huấn luyện (tự động tạo)
├── words.pkl           # Từ điển từ vựng (tự động tạo)
└── classes.pkl         # Danh sách các intent classes (tự động tạo)
```

## Cài đặt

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

### 3. Huấn luyện model
```bash
python training.py
```

### 4. Khởi chạy API service
```bash
python app.py
```

Server sẽ chạy tại: `http://localhost:5001`

## API Endpoints

### 1. Predict Intent
**POST** `/predict`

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

### 2. Health Check
**GET** `/health`

**Response:**
```json
{
  "status": "healthy",
  "message": "AI Chatbot Service is running"
}
```

### 3. Home
**GET** `/`

**Response:**
```json
{
  "message": "Welcome to PlayerConnect AI Chatbot Service",
  "version": "1.0.0",
  "endpoints": {
    "predict": "/predict (POST)",
    "health": "/health (GET)"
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

## Tích hợp với Backend Java

Service này có thể được gọi từ backend Java thông qua HTTP requests:

```java
// Ví dụ với Spring Boot
@Autowired
private RestTemplate restTemplate;

public ChatbotResponse getChatbotResponse(String message) {
    String url = "http://localhost:5000/predict";
    Map<String, String> request = Map.of("message", message);
    
    return restTemplate.postForObject(url, request, ChatbotResponse.class);
}
```