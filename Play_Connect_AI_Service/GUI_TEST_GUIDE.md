# 🎯 HƯỚNG DẪN TEST CHỨC NĂNG AI TRÊN GUI

## 📋 Tổng quan
Hướng dẫn này giúp bạn test các chức năng AI Recommendation trực tiếp trên giao diện người dùng (GUI) của ứng dụng Play Connect.

## 🚀 Chuẩn bị

### 1. Khởi động các service
```bash
# 1. Khởi động AI Service
cd /Users/nha/Project4/AI_SERVICE/Play_Connect_AI_Service
python3 app.py

# 2. Khởi động Backend Java (terminal mới)
cd /path/to/your/java/backend
./mvnw spring-boot:run

# 3. Khởi động Frontend (terminal mới)
cd /path/to/your/frontend
npm start
```

### 2. Kiểm tra service hoạt động
```bash
# Test AI Service
curl http://localhost:5002/health

# Test Backend
curl http://localhost:8080/api/health

# Hoặc chạy demo script
python3 demo_ai_features.py
```

## 👤 Test Case 1: USER MỚI TẠO KÈO

### Scenario: User mới tạo kèo và nhận gợi ý đồng đội

#### Bước 1: Tạo/Login user mới
1. **Đăng ký tài khoản mới** hoặc login với user có ít hoạt động
2. **Kiểm tra**: User này nên có ít hơn 5 booking trong lịch sử

#### Bước 2: Tạo kèo mới
1. **Vào trang tạo kèo** (Create Match/Booking)
2. **Điền thông tin kèo**:
   - **Sport**: Bóng đá
   - **Location**: Quận 1, TP.HCM
   - **Time**: Sáng (8:00-10:00)
   - **Skill Level**: Intermediate
   - **Tags**: Chọn các tag rõ ràng như:
     - "Thiếu tiền vệ"
     - "Kỹ thuật tốt"
     - "Chuyền bóng chính xác"
     - "Tầm nhìn tốt"

#### Bước 3: Xem gợi ý đồng đội
1. **Sau khi tạo kèo**, tìm nút "Gợi ý đồng đội" hoặc "Find Teammates"
2. **Click vào nút gợi ý**
3. **Quan sát kết quả**:
   - Hệ thống sẽ gọi API `/api/bookings/{bookingId}/recommend-teammates`
   - Backend sẽ gọi AI Service với hybrid model
   - **Kỳ vọng**: User có tags giống với explicit tags của bạn sẽ được ưu tiên

#### Bước 4: Phân tích kết quả
**✅ Kết quả mong đợi cho User mới:**
- User có cùng vị trí (tiền vệ) được xếp hạng cao
- User có kỹ năng tương tự (kỹ thuật tốt, chuyền bóng) được ưu tiên
- Thời gian/địa điểm ít quan trọng hơn (vì user mới ưu tiên explicit tags 70%)

**🔍 Cách kiểm tra:**
- Mở Developer Tools (F12)
- Vào tab Network
- Tìm request đến `/recommend-teammates`
- Xem payload và response để hiểu logic

---

## 🏆 Test Case 2: USER CÓ KINH NGHIỆM TÌM KÈO

### Scenario: User có kinh nghiệm tìm kèo phù hợp

#### Bước 1: Login user có kinh nghiệm
1. **Login với user** có nhiều booking trong lịch sử (>= 5 bookings)
2. **Hoặc tạo data test**: Tạo nhiều booking cho 1 user để tăng activity level

#### Bước 2: Tìm kèo
1. **Vào trang tìm kèo** (Find Matches/Browse Matches)
2. **Set filter** (nếu có):
   - **Location**: Quận 3, TP.HCM
   - **Time**: Chiều (14:00-16:00)
   - **Sport**: Bóng đá
   - **Skill Level**: Advanced

#### Bước 3: Xem danh sách kèo được xếp hạng
1. **Hệ thống sẽ hiển thị** danh sách kèo được AI xếp hạng
2. **Backend gọi** `/api/open-matches/ranked` với user profile
3. **AI Service** sử dụng hybrid model để xếp hạng

#### Bước 4: Phân tích kết quả
**✅ Kết quả mong đợi cho User có kinh nghiệm:**
- Kèo cùng thời gian (chiều) được xếp hạng cao
- Kèo cùng địa điểm (quận 3) được ưu tiên
- Kèo cùng loại sân (7 người/11 người) theo lịch sử
- Explicit tags (vị trí thiếu) ít quan trọng hơn (vì user cũ ưu tiên implicit tags 70%)

**🔍 Cách kiểm tra:**
- Kiểm tra thứ tự kèo trong danh sách
- Kèo phù hợp về thời gian/địa điểm nên ở đầu danh sách
- Mở Network tab để xem API call

---

## 🔄 Test Case 3: SO SÁNH USER MỚI VS USER CŨ

### Scenario: Cùng 1 tình huống, so sánh kết quả

#### Setup: Tạo cùng 1 kèo với 2 user khác nhau

**User A (Mới):**
- Activity level: 2 bookings
- Tạo kèo: "Thiếu tiền vệ, sáng chơi, quận 1"

**User B (Cũ):**
- Activity level: 15 bookings
- Tạo kèo: "Thiếu tiền vệ, sáng chơi, quận 1"

#### Test:
1. **Cả 2 user đều gọi gợi ý đồng đội** cho cùng 1 pool candidates
2. **So sánh kết quả**:
   - User A: Ưu tiên candidate có cùng vị trí (tiền vệ)
   - User B: Ưu tiên candidate thường chơi sáng ở quận 1

---

## 🛠️ Test Case 4: TƯƠNG THÍCH NGƯỢC

### Scenario: Đảm bảo hệ thống cũ vẫn hoạt động

#### Test với Frontend cũ (nếu có):
1. **Sử dụng version frontend** chưa update hybrid model
2. **Gọi API cũ** với format legacy
3. **Kỳ vọng**: Vẫn nhận được kết quả bình thường

#### Test với API trực tiếp:
```bash
# Test format cũ
curl -X POST http://localhost:5002/recommend-teammates \
  -H "Content-Type: application/json" \
  -d '{
    "userTags": ["tiền vệ", "kỹ thuật", "sáng chơi"],
    "potentialTeammates": [
      {
        "id": 1,
        "tags": ["tiền đạo", "tốc độ", "chiều chơi"]
      }
    ]
  }'
```

---

## 📊 MONITORING VÀ DEBUG

### 1. Log Files
```bash
# AI Service logs
tail -f /Users/nha/Project4/AI_SERVICE/Play_Connect_AI_Service/app.log

# Backend logs
tail -f /path/to/backend/logs/application.log
```

### 2. Database Queries
```sql
-- Kiểm tra activity level của user
SELECT user_id, COUNT(*) as booking_count 
FROM bookings 
WHERE user_id = ? 
GROUP BY user_id;

-- Kiểm tra tags của user
SELECT * FROM user_tags WHERE user_id = ?;

-- Kiểm tra booking history
SELECT * FROM bookings WHERE user_id = ? ORDER BY created_at DESC;
```

### 3. API Testing Tools
```bash
# Test với curl
curl -X GET http://localhost:5002/health

# Test với Postman
# Import collection từ file test_integration_flow.py

# Test với browser
# Mở http://localhost:5002/health
```

---

## ✅ CHECKLIST VALIDATION

### Functional Tests
- [ ] User mới nhận gợi ý ưu tiên explicit tags
- [ ] User cũ nhận gợi ý ưu tiên implicit tags
- [ ] Kèo được xếp hạng theo độ phù hợp
- [ ] API legacy vẫn hoạt động
- [ ] Error handling hoạt động (fallback to legacy)

### Performance Tests
- [ ] Response time < 2 seconds
- [ ] Hệ thống handle được 100+ candidates
- [ ] Memory usage ổn định
- [ ] No memory leaks

### Integration Tests
- [ ] Frontend → Backend → AI Service hoạt động
- [ ] Database queries chính xác
- [ ] Authentication/Authorization hoạt động
- [ ] Error messages hiển thị đúng

### User Experience Tests
- [ ] Gợi ý có ý nghĩa và hữu ích
- [ ] Thứ tự xếp hạng hợp lý
- [ ] Loading time chấp nhận được
- [ ] Error handling user-friendly

---

## 🚨 TROUBLESHOOTING

### Lỗi thường gặp:

**1. AI Service không phản hồi**
```bash
# Kiểm tra service
ps aux | grep python
lsof -i :5002

# Restart service
cd /Users/nha/Project4/AI_SERVICE/Play_Connect_AI_Service
python3 app.py
```

**2. Backend không gọi được AI Service**
```bash
# Kiểm tra network
telnet localhost 5002
curl http://localhost:5002/health

# Kiểm tra firewall
sudo ufw status
```

**3. Kết quả không như mong đợi**
- Kiểm tra activity level calculation
- Kiểm tra tag extraction logic
- Kiểm tra weight calculation
- Xem log files để debug

**4. Performance issues**
- Monitor CPU/Memory usage
- Check database query performance
- Optimize candidate filtering
- Consider caching strategies

---

## 📚 TÀI LIỆU THAM KHẢO

- `demo_ai_features.py` - Script demo tương tác
- `test_real_scenarios.py` - Test scenarios tự động
- `test_integration_flow.py` - Test integration flow
- `TEST_GUIDE_AI_RECOMMENDATION.md` - Hướng dẫn test chi tiết
- Backend API documentation
- AI Service API documentation

---

## 🎯 KẾT LUẬN

Sau khi hoàn thành tất cả test cases trên, bạn sẽ có thể:
1. **Xác nhận** hệ thống AI hoạt động đúng logic hybrid
2. **Đảm bảo** user experience tốt cho cả user mới và cũ
3. **Kiểm tra** tính tương thích ngược
4. **Monitor** performance và stability
5. **Debug** các issues nếu có

Chúc bạn test thành công! 🚀