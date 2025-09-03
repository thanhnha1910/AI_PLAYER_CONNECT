import json
import pickle
import numpy as np
import nltk
from nltk.stem import WordNetLemmatizer
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout
from tensorflow.keras.optimizers import SGD
import random
import os

# NLTK resources should be downloaded using download_nltk_data.py first
# nltk.download('punkt')
# nltk.download('wordnet')
# nltk.download('omw-1.4')

# Khởi tạo Lemmatizer
lemmatizer = WordNetLemmatizer()

# Khởi tạo danh sách
words = []
classes = []
documents = []
ignore_letters = ['?', '.', ',', '!']

# Đọc file intents.json
with open('data/intents.json', 'r', encoding='utf-8') as file:
    intents = json.load(file)

# Xử lý dữ liệu từ intents.json
for intent in intents['intents']:
    for pattern in intent['patterns']:
        # Tokenize từng từ trong pattern
        word_list = nltk.word_tokenize(pattern)
        words.extend(word_list)
        # Thêm vào documents
        documents.append((word_list, intent['tag']))
        # Thêm tag vào classes nếu chưa có
        if intent['tag'] not in classes:
            classes.append(intent['tag'])

# Lemmatize và loại bỏ các ký tự không cần thiết
words = [lemmatizer.lemmatize(word.lower()) for word in words if word not in ignore_letters]
words = sorted(list(set(words)))

# Sắp xếp classes
classes = sorted(list(set(classes)))

print(f"Số lượng documents: {len(documents)}")
print(f"Số lượng classes: {len(classes)}")
print(f"Số lượng unique lemmatized words: {len(words)}")

# Tạo thư mục data và models nếu chưa có
if not os.path.exists('data'):
    os.makedirs('data')
if not os.path.exists('data/models'):
    os.makedirs('data/models')

# Lưu words và classes
with open('data/words.pkl', 'wb') as f:
    pickle.dump(words, f)

with open('data/classes.pkl', 'wb') as f:
    pickle.dump(classes, f)

# Tạo dữ liệu huấn luyện
training = []
output_empty = [0] * len(classes)

for document in documents:
    bag = []
    word_patterns = document[0]
    # Lemmatize từng từ trong pattern
    word_patterns = [lemmatizer.lemmatize(word.lower()) for word in word_patterns]
    
    # Tạo bag of words
    for word in words:
        bag.append(1) if word in word_patterns else bag.append(0)
    
    # Tạo output row
    output_row = list(output_empty)
    output_row[classes.index(document[1])] = 1
    
    training.append([bag, output_row])

# Shuffle dữ liệu và chuyển thành numpy array
random.shuffle(training)
training = np.array(training, dtype=object)

# Tách X và y
train_x = list(training[:, 0])
train_y = list(training[:, 1])

# Chuyển thành numpy array
train_x = np.array(train_x)
train_y = np.array(train_y)

print(f"Training data shape: {train_x.shape}")
print(f"Training labels shape: {train_y.shape}")

# Xây dựng model mạng Neural
model = Sequential()
model.add(Dense(128, input_shape=(len(train_x[0]),), activation='relu'))
model.add(Dropout(0.5))
model.add(Dense(64, activation='relu'))
model.add(Dropout(0.5))
model.add(Dense(len(train_y[0]), activation='softmax'))

# Compile model với SGD optimizer
sgd = SGD(learning_rate=0.001, decay=1e-6, momentum=0.9, nesterov=True)
model.compile(loss='categorical_crossentropy', optimizer=sgd, metrics=['accuracy'])

# Huấn luyện model
print("Bắt đầu huấn luyện model...")
history = model.fit(train_x, train_y, epochs=200, batch_size=5, verbose=1)

# Lưu model
model.save('data/models/chatbot_model.h5')
print("Model đã được lưu thành công!")

print("Huấn luyện hoàn tất!")