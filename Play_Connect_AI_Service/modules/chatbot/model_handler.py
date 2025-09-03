import numpy as np
import tensorflow as tf
import nltk
import json
import pickle
import random
import re
from nltk.stem import WordNetLemmatizer

class ChatbotModelHandler:
    def __init__(self):
        self.lemmatizer = WordNetLemmatizer()
        self.ERROR_THRESHOLD = 0.25
        self.model = None
        self.words = None
        self.classes = None
        self.intents = None
        
    def load_model_data(self):
        """
        Load chatbot model và dữ liệu
        """
        try:
            # Load model
            self.model = tf.keras.models.load_model('data/models/chatbot_model.h5')
            print("Chatbot model loaded successfully!")
            
            # Load words và classes
            with open('data/words.pkl', 'rb') as f:
                self.words = pickle.load(f)
            
            with open('data/classes.pkl', 'rb') as f:
                self.classes = pickle.load(f)
            
            # Load intents
            with open('data/intents.json', 'r', encoding='utf-8') as f:
                self.intents = json.load(f)
            
            print("Chatbot data loaded successfully!")
            return True
            
        except Exception as e:
            print(f"Error loading chatbot data: {e}")
            return False
    
    def clean_up_sentence(self, sentence):
        """
        Xử lý câu đầu vào: tokenize và lemmatize
        """
        sentence_words = nltk.word_tokenize(sentence)
        sentence_words = [self.lemmatizer.lemmatize(word.lower()) for word in sentence_words]
        return sentence_words
    
    def bag_of_words(self, sentence):
        """
        Chuyển câu thành vector bag of words
        """
        sentence_words = self.clean_up_sentence(sentence)
        bag = [0] * len(self.words)
        
        for s in sentence_words:
            for i, word in enumerate(self.words):
                if word == s:
                    bag[i] = 1
        
        return np.array(bag)
    #Dự đoán intent từ message bằng mô hình Neural Network
    def predict_class(self, sentence):
        """
        Dự đoán class của câu đầu vào
        """
        # Tạo bag of words
        bow = self.bag_of_words(sentence)
        
        # Dự đoán với model
        res = self.model.predict(np.array([bow]))[0]
        
        # Lọc các dự đoán có xác suất thấp
        results = [[i, r] for i, r in enumerate(res) if r > self.ERROR_THRESHOLD]
        
        # Sắp xếp theo xác suất giảm dần
        results.sort(key=lambda x: x[1], reverse=True)
        
        return_list = []
        for r in results:
            return_list.append({
                'intent': self.classes[r[0]], 
                'probability': str(r[1])
            })
        
        return return_list
    
    def get_response(self, intents_list):
        """
        Lấy response dựa trên intent được dự đoán
        """
        if len(intents_list) == 0:
            # Nếu không có intent nào thỏa mãn ngưỡng, trả về fallback
            tag = 'fallback'
        else:
            tag = intents_list[0]['intent']
        
        list_of_intents = self.intents['intents']
        
        for i in list_of_intents:
            if i['tag'] == tag:
                result = random.choice(i['responses'])
                break
        
        return result, tag
    #Trích xuất entities (field_type, location) bằng regex patterns
    def extract_entities(self, message, intent_tag):
        """
        Trích xuất entities từ message dựa trên intent
        """
        entities = {}
        
        # Tìm intent trong intents.json
        intent_data = None
        for intent in self.intents['intents']:
            if intent['tag'] == intent_tag:
                intent_data = intent
                break
        
        if not intent_data or 'entities' not in intent_data:
            return entities
        
        # Định nghĩa patterns cho các entity types
        entity_patterns = {
            'field_type': [
                r'sân\s*(\d+\s*người|tennis|futsal|cầu\s*lông|bóng\s*rổ|bóng\s*đá|5\s*người|7\s*người|11\s*người)',
                r'(tennis|futsal|cầu\s*lông|bóng\s*rổ|bóng\s*đá)',
                r'(\d+)\s*người'
            ],
            'location': [
                r'(quận\s*\d+|quận\s*[a-zA-Z]+|huyện\s*[a-zA-Z\s]+|thành\s*phố\s*[a-zA-Z\s]+)',
                r'ở\s*([a-zA-Z\s]+)',
                r'tại\s*([a-zA-Z\s]+)'
            ],
            'time': [
                r'(\d{1,2}h\d{0,2}|\d{1,2}:\d{2}|\d{1,2}\s*giờ)',
                r'(sáng|chiều|tối|trưa)\s*(nay|mai|hôm\s*nay|ngày\s*mai)',
                r'(thứ\s*\d+|chủ\s*nhật|cuối\s*tuần)',
                r'(ngày\s*mai|hôm\s*nay|tuần\s*sau|tuần\s*này)',
                r'(buổi\s*sáng|buổi\s*chiều|buổi\s*tối)'
            ],
            'field_id': [
                r'sân\s*([A-Z]\d+|\d+[A-Z]|[A-Z]+\d*)',
                r'([A-Z]\d+|\d+[A-Z])'
            ],
            'payment_method': [
                r'(momo|tiền\s*mặt|chuyển\s*khoản|thẻ\s*tín\s*dụng|visa|mastercard)'
            ]
        }
        
        # Trích xuất entities dựa trên patterns
        message_lower = message.lower()
        
        for entity_type in intent_data['entities']:
            if entity_type in entity_patterns:
                for pattern in entity_patterns[entity_type]:
                    matches = re.findall(pattern, message_lower, re.IGNORECASE)
                    if matches:
                        # Lấy match đầu tiên và làm sạch
                        entity_value = matches[0].strip() if isinstance(matches[0], str) else matches[0]
                        entities[entity_type] = entity_value
                        break
        
        return entities
    
    def process_message(self, message, context=None):
        """
        Xử lý message và trả về intent + entities
        """
        if not message or message.strip() == '':
            raise ValueError('Message cannot be empty')
        
        # Dự đoán intent
        ints = self.predict_class(message)
        
        # Lấy intent với confidence cao nhất
        if len(ints) > 0:
            intent_tag = ints[0]['intent']
            confidence = ints[0]['probability']
        else:
            intent_tag = 'fallback'
            confidence = '0.0'
        
        # Trích xuất entities
        entities = self.extract_entities(message, intent_tag)
        
        # Nếu có context, merge entities từ context
        if context and 'entities' in context:
            for key, value in context['entities'].items():
                if key not in entities and value:  # Chỉ merge nếu entity chưa có và có giá trị
                    entities[key] = value
        
        return {
            'intent': intent_tag,
            'entities': entities,
            'confidence': confidence
        }