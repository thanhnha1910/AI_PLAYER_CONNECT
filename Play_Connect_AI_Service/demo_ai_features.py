#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Demo AI Features - Trình diễn các tính năng AI Recommendation
Script này giúp demo và test các tính năng AI một cách trực quan
"""

import requests
import json
from datetime import datetime
import time

class AIFeatureDemo:
    def __init__(self):
        self.ai_url = "http://localhost:5002"
        
    def print_header(self, title):
        """In header đẹp"""
        print("\n" + "=" * 60)
        print(f"🎯 {title}")
        print("=" * 60)
    
    def print_user_profile(self, user_data, title):
        """In thông tin user profile"""
        print(f"\n👤 {title}")
        print(f"   User ID: {user_data['userId']}")
        print(f"   Activity Level: {user_data['activityLevel']}")
        print(f"   Explicit Tags: {', '.join(user_data['explicitTags'])}")
        print(f"   Implicit Tags: {', '.join(user_data['implicitTags'])}")
        
        if user_data['activityLevel'] < 5:
            print("   🆕 User mới - Ưu tiên explicit tags (70%)")
        else:
            print("   🏆 User có kinh nghiệm - Ưu tiên implicit tags (70%)")
    
    def demo_new_user_recommendation(self):
        """Demo gợi ý cho user mới"""
        self.print_header("DEMO: GỢI Ý ĐỒNG ĐỘI CHO USER MỚI")
        
        # User mới - ưu tiên explicit tags
        current_user = {
            "userId": 1,
            "explicitTags": ["tiền vệ", "kỹ thuật tốt", "chuyền bóng chính xác", "tầm nhìn tốt"],
            "implicitTags": ["sáng chơi", "quận 1"],
            "activityLevel": 2
        }
        
        candidates = [
            {
                "userId": 2,
                "explicitTags": ["tiền vệ", "kỹ thuật tốt", "sáng tạo", "chuyền bóng"],  # Rất phù hợp
                "implicitTags": ["chiều chơi", "quận 7"]  # Không phù hợp về thời gian/địa điểm
            },
            {
                "userId": 3,
                "explicitTags": ["tiền đạo", "tốc độ cao", "dứt điểm tốt"],  # Ít phù hợp về vị trí
                "implicitTags": ["sáng chơi", "quận 1"]  # Rất phù hợp về thời gian/địa điểm
            },
            {
                "userId": 4,
                "explicitTags": ["hậu vệ", "phòng ngự tốt", "tranh chấp"],  # Không phù hợp về vị trí
                "implicitTags": ["tối chơi", "quận 5"]  # Không phù hợp về thời gian/địa điểm
            }
        ]
        
        self.print_user_profile(current_user, "USER MỚI (NGƯỜI TẠO KÈO)")
        
        print("\n🎯 CANDIDATES (NGƯỜI CÓ THỂ THAM GIA):")
        for i, candidate in enumerate(candidates, 1):
            print(f"\n   Candidate {candidate['userId']}:")
            print(f"     Explicit: {', '.join(candidate['explicitTags'])}")
            print(f"     Implicit: {', '.join(candidate['implicitTags'])}")
            
            # Phân tích độ phù hợp
            explicit_match = len(set(current_user['explicitTags']).intersection(set(candidate['explicitTags'])))
            implicit_match = len(set(current_user['implicitTags']).intersection(set(candidate['implicitTags'])))
            
            print(f"     📊 Explicit match: {explicit_match}/4 tags")
            print(f"     📊 Implicit match: {implicit_match}/2 tags")
            
            if candidate['userId'] == 2:
                print(f"     ✅ Dự đoán: Điểm cao (explicit tags phù hợp)")
            elif candidate['userId'] == 3:
                print(f"     ⚠️ Dự đoán: Điểm trung bình (implicit phù hợp nhưng explicit không)")
            else:
                print(f"     ❌ Dự đoán: Điểm thấp (cả explicit và implicit đều không phù hợp)")
        
        # Gọi AI service
        payload = {
            "currentUser": current_user,
            "candidates": candidates
        }
        
        print("\n🤖 GỌI AI SERVICE...")
        try:
            response = requests.post(
                f"{self.ai_url}/recommend-teammates",
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                recommendations = result.get('recommendations', [])
                
                print(f"✅ Thành công! Nhận được {len(recommendations)} gợi ý")
                
                if recommendations:
                    print("\n🏆 KẾT QUẢ GỢI Ý (theo thứ tự ưu tiên):")
                    for i, rec in enumerate(recommendations, 1):
                        user_id = rec.get('userId')
                        score = rec.get('score', 0)
                        print(f"   {i}. User {user_id}: Score {score:.3f}")
                        
                        # Giải thích kết quả
                        if user_id == 2 and score > 0.4:
                            print("      ✅ Đúng dự đoán: User 2 có điểm cao nhất (explicit tags phù hợp)")
                        elif user_id == 3 and 0.2 < score <= 0.4:
                            print("      ✅ Đúng dự đoán: User 3 có điểm trung bình")
                        elif user_id == 4 and score <= 0.2:
                            print("      ✅ Đúng dự đoán: User 4 có điểm thấp")
                else:
                    print("⚠️ Không có gợi ý nào (có thể do threshold quá cao)")
                    
            else:
                print(f"❌ Lỗi: {response.status_code}")
                print(f"Response: {response.text}")
                
        except Exception as e:
            print(f"❌ Lỗi kết nối: {e}")
    
    def demo_experienced_user_ranking(self):
        """Demo xếp hạng kèo cho user có kinh nghiệm"""
        self.print_header("DEMO: XẾP HẠNG KÈO CHO USER CÓ KINH NGHIỆM")
        
        # User có kinh nghiệm - ưu tiên implicit tags
        current_user = {
            "userId": 10,
            "explicitTags": ["tiền đạo", "tốc độ"],
            "implicitTags": ["chiều chơi", "quận 3", "sân 7 người", "90 phút"],
            "activityLevel": 15
        }
        
        open_matches = [
            {
                "matchId": 1,
                "tags": ["thiếu tiền đạo", "chiều chơi", "quận 3", "sân 7 người"],  # Rất phù hợp
                "skillLevel": "intermediate",
                "location": "quận 3"
            },
            {
                "matchId": 2,
                "tags": ["thiếu tiền đạo", "tốc độ", "sáng chơi", "quận 1"],  # Phù hợp explicit, không phù hợp implicit
                "skillLevel": "advanced",
                "location": "quận 1"
            },
            {
                "matchId": 3,
                "tags": ["thiếu hậu vệ", "tối chơi", "quận 7", "sân 11 người"],  # Không phù hợp
                "skillLevel": "beginner",
                "location": "quận 7"
            }
        ]
        
        self.print_user_profile(current_user, "USER CÓ KINH NGHIỆM (NGƯỜI TÌM KÈO)")
        
        print("\n🏟️ CÁC KÈO MỞ CẦN XẾP HẠNG:")
        for match in open_matches:
            print(f"\n   Kèo {match['matchId']}:")
            print(f"     Tags: {', '.join(match['tags'])}")
            print(f"     Địa điểm: {match['location']}")
            print(f"     Skill Level: {match['skillLevel']}")
            
            # Phân tích độ phù hợp
            explicit_match = len(set(current_user['explicitTags']).intersection(set(match['tags'])))
            implicit_match = len(set(current_user['implicitTags']).intersection(set(match['tags'])))
            
            print(f"     📊 Explicit match: {explicit_match} tags")
            print(f"     📊 Implicit match: {implicit_match} tags")
            
            if match['matchId'] == 1:
                print(f"     ✅ Dự đoán: Điểm cao nhất (implicit tags rất phù hợp)")
            elif match['matchId'] == 2:
                print(f"     ⚠️ Dự đoán: Điểm trung bình (explicit phù hợp nhưng implicit không)")
            else:
                print(f"     ❌ Dự đoán: Điểm thấp (cả explicit và implicit đều không phù hợp)")
        
        # Gọi AI service
        payload = {
            "currentUser": current_user,
            "openMatches": open_matches
        }
        
        print("\n🤖 GỌI AI SERVICE...")
        try:
            response = requests.post(
                f"{self.ai_url}/rank-matches",
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                ranked_matches = result.get('rankedMatches', [])
                
                print(f"✅ Thành công! Nhận được {len(ranked_matches)} kèo được xếp hạng")
                
                if ranked_matches:
                    print("\n🏆 KẾT QUẢ XẾP HẠNG (theo độ phù hợp):")
                    for i, match in enumerate(ranked_matches, 1):
                        match_id = match.get('matchId')
                        score = match.get('score', 0)
                        print(f"   {i}. Kèo {match_id}: Score {score:.3f}")
                        
                        # Giải thích kết quả
                        if i == 1 and match_id == 1:
                            print("      ✅ Đúng dự đoán: Kèo 1 xếp hạng cao nhất (implicit tags phù hợp)")
                        elif i == 2 and match_id == 2:
                            print("      ✅ Đúng dự đoán: Kèo 2 xếp hạng thứ 2")
                        elif i == 3 and match_id == 3:
                            print("      ✅ Đúng dự đoán: Kèo 3 xếp hạng thấp nhất")
                else:
                    print("⚠️ Không có kèo nào được xếp hạng")
                    
            else:
                print(f"❌ Lỗi: {response.status_code}")
                print(f"Response: {response.text}")
                
        except Exception as e:
            print(f"❌ Lỗi kết nối: {e}")
    
    def demo_weight_comparison(self):
        """Demo so sánh trọng số giữa user mới và user cũ"""
        self.print_header("DEMO: SO SÁNH TRỌNG SỐ HYBRID MODEL")
        
        print("📊 CÁCH TÍNH TRỌNG SỐ TRONG HYBRID MODEL:")
        print("\n🆕 User mới (Activity Level < 5):")
        print("   - Explicit Weight: 0.7 (70%)")
        print("   - Implicit Weight: 0.3 (30%)")
        print("   - Lý do: User mới chưa có đủ data hành vi, nên ưu tiên sở thích được khai báo")
        
        print("\n🏆 User có kinh nghiệm (Activity Level >= 5):")
        print("   - Explicit Weight: 0.3 (30%)")
        print("   - Implicit Weight: 0.7 (70%)")
        print("   - Lý do: User cũ có nhiều data hành vi, implicit tags phản ánh chính xác sở thích thực tế")
        
        print("\n🔄 CÔNG THỨC TÍNH ĐIỂM:")
        print("   Final Score = (Explicit Score × Explicit Weight) + (Implicit Score × Implicit Weight)")
        
        print("\n📈 VÍ DỤ TÍNH TOÁN:")
        print("   Giả sử có 1 candidate với:")
        print("   - Explicit Score: 0.8 (80% tags trùng khớp)")
        print("   - Implicit Score: 0.4 (40% tags trùng khớp)")
        
        print("\n   🆕 User mới:")
        new_user_score = 0.8 * 0.7 + 0.4 * 0.3
        print(f"      Final Score = 0.8 × 0.7 + 0.4 × 0.3 = {new_user_score:.3f}")
        
        print("\n   🏆 User cũ:")
        exp_user_score = 0.8 * 0.3 + 0.4 * 0.7
        print(f"      Final Score = 0.8 × 0.3 + 0.4 × 0.7 = {exp_user_score:.3f}")
        
        print("\n💡 KẾT LUẬN:")
        if new_user_score > exp_user_score:
            print(f"   User mới sẽ có điểm cao hơn ({new_user_score:.3f} > {exp_user_score:.3f})")
            print("   vì explicit tags có trọng số cao hơn và candidate này phù hợp về explicit")
        else:
            print(f"   User cũ sẽ có điểm cao hơn ({exp_user_score:.3f} > {new_user_score:.3f})")
            print("   vì implicit tags có trọng số cao hơn")
    
    def demo_legacy_compatibility(self):
        """Demo tính tương thích với format cũ"""
        self.print_header("DEMO: TƯƠNG THÍCH VỚI FORMAT CŨ")
        
        print("🔄 HỆ THỐNG HỖ TRỢ CẢ 2 FORMAT:")
        
        print("\n📊 Format mới (Hybrid):")
        new_format = {
            "currentUser": {
                "userId": 1,
                "explicitTags": ["tiền vệ", "kỹ thuật"],
                "implicitTags": ["sáng chơi", "quận 1"],
                "activityLevel": 5
            },
            "candidates": [
                {
                    "userId": 2,
                    "explicitTags": ["tiền đạo", "tốc độ"],
                    "implicitTags": ["chiều chơi", "quận 2"]
                }
            ]
        }
        print(json.dumps(new_format, indent=2, ensure_ascii=False))
        
        print("\n📊 Format cũ (Legacy):")
        old_format = {
            "userTags": ["tiền vệ", "kỹ thuật", "sáng chơi", "quận 1"],
            "potentialTeammates": [
                {
                    "id": 2,
                    "tags": ["tiền đạo", "tốc độ", "chiều chơi", "quận 2"]
                }
            ]
        }
        print(json.dumps(old_format, indent=2, ensure_ascii=False))
        
        print("\n🔧 CÁCH HOẠT ĐỘNG:")
        print("   1. AI Service nhận request")
        print("   2. Kiểm tra format (có 'currentUser' không?)")
        print("   3. Nếu có 'currentUser' → Dùng hybrid model")
        print("   4. Nếu có 'userTags' → Dùng legacy model")
        print("   5. Trả về kết quả với cùng format response")
        
        # Test legacy format
        print("\n🧪 TEST FORMAT CŨ:")
        try:
            response = requests.post(
                f"{self.ai_url}/recommend-teammates",
                json=old_format,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 200:
                print("✅ Format cũ hoạt động bình thường")
                result = response.json()
                recommendations = result.get('recommendations', [])
                print(f"📊 Số lượng gợi ý: {len(recommendations)}")
            else:
                print(f"❌ Format cũ lỗi: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Lỗi test format cũ: {e}")
    
    def check_ai_service_status(self):
        """Kiểm tra trạng thái AI service"""
        print("🔍 KIỂM TRA TRẠNG THÁI AI SERVICE")
        print("=" * 40)
        
        try:
            response = requests.get(f"{self.ai_url}/health", timeout=5)
            if response.status_code == 200:
                data = response.json()
                print("✅ AI Service đang hoạt động")
                print(f"📊 Status: {data.get('status', 'unknown')}")
                print(f"🕐 Timestamp: {data.get('timestamp', 'unknown')}")
                return True
            else:
                print(f"❌ AI Service lỗi: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Không thể kết nối AI Service: {e}")
            print("\n🔧 HƯỚNG DẪN KHẮC PHỤC:")
            print("   1. Kiểm tra AI Service có đang chạy không:")
            print("      cd /Users/nha/Project4/AI_SERVICE/Play_Connect_AI_Service")
            print("      python3 app.py")
            print("   2. Kiểm tra port 5002 có bị chiếm không")
            print("   3. Kiểm tra firewall/network settings")
            return False
    
    def run_demo(self):
        """Chạy toàn bộ demo"""
        print("🎬 DEMO HỆ THỐNG AI RECOMMENDATION PLAY CONNECT")
        print(f"📅 Thời gian: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 70)
        
        # Kiểm tra AI service
        if not self.check_ai_service_status():
            return
        
        # Menu demo
        while True:
            print("\n" + "=" * 50)
            print("🎯 CHỌN DEMO BẠN MUỐN XEM:")
            print("=" * 50)
            print("1. 🆕 Demo User Mới - Gợi ý đồng đội")
            print("2. 🏆 Demo User Có Kinh Nghiệm - Xếp hạng kèo")
            print("3. ⚖️ Demo So sánh trọng số Hybrid Model")
            print("4. 🔄 Demo Tương thích Format Cũ")
            print("5. 🔍 Kiểm tra trạng thái AI Service")
            print("0. 🚪 Thoát")
            
            try:
                choice = input("\n👉 Nhập lựa chọn (0-5): ").strip()
                
                if choice == "1":
                    self.demo_new_user_recommendation()
                elif choice == "2":
                    self.demo_experienced_user_ranking()
                elif choice == "3":
                    self.demo_weight_comparison()
                elif choice == "4":
                    self.demo_legacy_compatibility()
                elif choice == "5":
                    self.check_ai_service_status()
                elif choice == "0":
                    print("\n👋 Cảm ơn bạn đã sử dụng demo!")
                    print("📚 Tài liệu tham khảo:")
                    print("   - TEST_GUIDE_AI_RECOMMENDATION.md")
                    print("   - test_real_scenarios.py")
                    print("   - test_integration_flow.py")
                    break
                else:
                    print("❌ Lựa chọn không hợp lệ. Vui lòng chọn từ 0-5.")
                    
                input("\n⏸️ Nhấn Enter để tiếp tục...")
                
            except KeyboardInterrupt:
                print("\n\n👋 Tạm biệt!")
                break
            except Exception as e:
                print(f"❌ Lỗi: {e}")

if __name__ == "__main__":
    demo = AIFeatureDemo()
    demo.run_demo()