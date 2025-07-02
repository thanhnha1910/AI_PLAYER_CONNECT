from flask import Flask, request, jsonify
from flask_cors import CORS
import numpy as np
import tensorflow as tf
import nltk
import json
import pickle
import random
from nltk.stem import WordNetLemmatizer

# Khởi tạo Flask App
app = Flask(__name__)
CORS(app)

# Khởi tạo Lemmatizer
lemmatizer = WordNetLemmatizer()

# Ngưỡng tin cậy
ERROR_THRESHOLD = 0.75

# Load model và dữ liệu khi server khởi động
print("Loading model và dữ liệu...")

try:
    # Load model
    model = tf.keras.models.load_model('models/chatbot_model.h5')
    print("Model loaded successfully!")
    
    # Load words và classes
    with open('words.pkl', 'rb') as f:
        words = pickle.load(f)
    
    with open('classes.pkl', 'rb') as f:
        classes = pickle.load(f)
    
    # Load intents
    with open('intents.json', 'r', encoding='utf-8') as f:
        intents = json.load(f)
    
    print("Tất cả dữ liệu đã được load thành công!")
    
except Exception as e:
    print(f"Lỗi khi load dữ liệu: {e}")
    print("Vui lòng chạy training.py trước khi khởi động server!")
    exit(1)

def clean_up_sentence(sentence):
    """
    Xử lý câu đầu vào: tokenize và lemmatize
    """
    sentence_words = nltk.word_tokenize(sentence)
    sentence_words = [lemmatizer.lemmatize(word.lower()) for word in sentence_words]
    return sentence_words

def bag_of_words(sentence):
    """
    Chuyển câu thành vector bag of words
    """
    sentence_words = clean_up_sentence(sentence)
    bag = [0] * len(words)
    
    for s in sentence_words:
        for i, word in enumerate(words):
            if word == s:
                bag[i] = 1
    
    return np.array(bag)

def predict_class(sentence):
    """
    Dự đoán class của câu đầu vào
    """
    # Tạo bag of words
    bow = bag_of_words(sentence)
    
    # Dự đoán với model
    res = model.predict(np.array([bow]))[0]
    
    # Lọc các dự đoán có xác suất thấp
    results = [[i, r] for i, r in enumerate(res) if r > ERROR_THRESHOLD]
    
    # Sắp xếp theo xác suất giảm dần
    results.sort(key=lambda x: x[1], reverse=True)
    
    return_list = []
    for r in results:
        return_list.append({
            'intent': classes[r[0]], 
            'probability': str(r[1])
        })
    
    return return_list

def get_response(intents_list, intents_json):
    """
    Lấy response dựa trên intent được dự đoán
    """
    if len(intents_list) == 0:
        # Nếu không có intent nào thỏa mãn ngưỡng, trả về fallback
        tag = 'fallback'
    else:
        tag = intents_list[0]['intent']
    
    list_of_intents = intents_json['intents']
    
    for i in list_of_intents:
        if i['tag'] == tag:
            result = random.choice(i['responses'])
            break
    
    return result, tag

@app.route('/predict', methods=['POST'])
def predict():
    """
    API endpoint để dự đoán intent và trả về response
    """
    try:
        # Lấy message từ request
        data = request.get_json()
        
        if not data or 'message' not in data:
            return jsonify({
                'error': 'Missing message in request body'
            }), 400
        
        message = data['message']
        
        if not message or message.strip() == '':
            return jsonify({
                'error': 'Message cannot be empty'
            }), 400
        
        # Dự đoán intent
        ints = predict_class(message)
        
        # Lấy response
        response, intent = get_response(ints, intents)
        
        return jsonify({
            'intent': intent,
            'response': response,
            'confidence': ints[0]['probability'] if len(ints) > 0 else '0.0'
        })
        
    except Exception as e:
        return jsonify({
            'error': f'Internal server error: {str(e)}'
        }), 500

@app.route('/health', methods=['GET'])
def health_check():
    """
    Health check endpoint
    """
    return jsonify({
        'status': 'healthy',
        'message': 'AI Chatbot Service is running'
    })

@app.route('/', methods=['GET'])
def home():
    """
    Home endpoint
    """
    return jsonify({
        'message': 'Welcome to PlayerConnect AI Chatbot Service',
        'version': '1.0.0',
        'endpoints': {
            'predict': '/predict (POST)',
            'health': '/health (GET)'
        }
    })

if __name__ == '__main__':
    print("Khởi động PlayerConnect AI Chatbot Service...")
    print("Server sẽ chạy tại: http://localhost:5001")
    print("API endpoint: http://localhost:5001/predict")
    app.run(host='0.0.0.0', port=5001, debug=True)