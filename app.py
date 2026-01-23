from flask import Flask, render_template, request, jsonify
import hashlib
import time
import random
import string
from collections import defaultdict

app = Flask(__name__)

class HashAttackDemo:
    """Класс для демонстрации различных атак на хэш-функции"""
    
    def __init__(self):
        self.hash_functions = {
            'md5': hashlib.md5,
            'sha1': hashlib.sha1,
            'sha256': hashlib.sha256,
            'sha512': hashlib.sha512
        }
    
    def calculate_hash(self, message, hash_type='sha256'):
        """Вычисление хэша сообщения"""
        try:
            hash_func = self.hash_functions.get(hash_type, hashlib.sha256)
            return hash_func(message.encode('utf-8')).hexdigest()
        except Exception as e:
            print(f"Error in calculate_hash: {e}")
            return None
    
    def demonstrate_determinism(self, message, hash_type='sha256'):
        """Демонстрация детерминированности хэш-функции"""
        try:
            results = []
            for i in range(5):
                hash_value = self.calculate_hash(message, hash_type)
                results.append({
                    'iteration': i + 1,
                    'hash': hash_value
                })
            return results
        except Exception as e:
            print(f"Error in demonstrate_determinism: {e}")
            return []
    
    def demonstrate_avalanche_effect(self, message, hash_type='sha256'):
        """Демонстрация лавинного эффекта"""
        try:
            if not message:
                message = "test"
            
            original_hash = self.calculate_hash(message, hash_type)
            
            # Изменяем один символ
            if len(message) > 0:
                modified_message = message[:-1] + ('a' if message[-1] != 'a' else 'b')
            else:
                modified_message = 'a'
            
            modified_hash = self.calculate_hash(modified_message, hash_type)
            
            # Подсчет различающихся битов
            diff_bits = self.count_different_bits(original_hash, modified_hash)
            total_bits = len(original_hash) * 4  # каждый hex символ = 4 бита
            
            return {
                'original_message': message,
                'original_hash': original_hash,
                'modified_message': modified_message,
                'modified_hash': modified_hash,
                'different_bits': diff_bits,
                'total_bits': total_bits,
                'percentage': round((diff_bits / total_bits) * 100, 2)
            }
        except Exception as e:
            print(f"Error in demonstrate_avalanche_effect: {e}")
            return {
                'error': str(e)
            }
    
    def count_different_bits(self, hash1, hash2):
        """Подсчет количества различающихся битов"""
        try:
            int1 = int(hash1, 16)
            int2 = int(hash2, 16)
            xor_result = int1 ^ int2
            return bin(xor_result).count('1')
        except Exception as e:
            print(f"Error in count_different_bits: {e}")
            return 0
    
    def brute_force_preimage_attack(self, target_hash, hash_type='sha256', 
                                   max_attempts=100000, prefix_length=4):
        """
        Атака методом грубой силы на поиск прообраза
        Ищем сообщение, хэш которого начинается с заданного префикса
        """
        try:
            start_time = time.time()
            attempts = 0
            
            target_prefix = target_hash[:prefix_length].lower()
            
            print(f"Starting brute force attack. Target prefix: {target_prefix}")
            
            while attempts < max_attempts:
                # Генерируем случайное сообщение
                random_message = ''.join(random.choices(
                    string.ascii_letters + string.digits, 
                    k=random.randint(5, 15)
                ))
                
                hash_value = self.calculate_hash(random_message, hash_type)
                attempts += 1
                
                # Проверяем совпадение префикса
                if hash_value and hash_value.lower().startswith(target_prefix):
                    elapsed_time = time.time() - start_time
                    print(f"Found preimage after {attempts} attempts!")
                    return {
                        'success': True,
                        'found_message': random_message,
                        'found_hash': hash_value,
                        'target_prefix': target_prefix,
                        'attempts': attempts,
                        'time': round(elapsed_time, 4)
                    }
                
                # Прогресс каждые 10000 попыток
                if attempts % 10000 == 0:
                    print(f"Progress: {attempts} attempts...")
            
            elapsed_time = time.time() - start_time
            print(f"Preimage not found after {attempts} attempts")
            return {
                'success': False,
                'attempts': attempts,
                'time': round(elapsed_time, 4),
                'target_prefix': target_prefix
            }
        except Exception as e:
            print(f"Error in brute_force_preimage_attack: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def birthday_attack_simulation(self, hash_type='sha256', 
                                   num_messages=1000, prefix_length=4):
        """
        Симуляция атаки дней рождения
        Ищем коллизию среди случайных сообщений (по префиксу)
        """
        try:
            start_time = time.time()
            hash_table = defaultdict(list)
            
            print(f"Starting birthday attack. Messages: {num_messages}, Prefix length: {prefix_length}")
            
            for i in range(num_messages):
                # Генерируем случайное сообщение
                random_message = ''.join(random.choices(
                    string.ascii_letters + string.digits, 
                    k=random.randint(5, 15)
                ))
                
                hash_value = self.calculate_hash(random_message, hash_type)
                if not hash_value:
                    continue
                    
                hash_prefix = hash_value[:prefix_length].lower()
                
                # Проверяем, есть ли уже сообщение с таким префиксом
                if hash_table[hash_prefix]:
                    elapsed_time = time.time() - start_time
                    collision_with = hash_table[hash_prefix][0]
                    
                    print(f"Collision found after {i + 1} attempts!")
                    
                    return {
                        'success': True,
                        'message1': collision_with['message'],
                        'hash1': collision_with['hash'],
                        'message2': random_message,
                        'hash2': hash_value,
                        'collision_prefix': hash_prefix,
                        'attempts': i + 1,
                        'time': round(elapsed_time, 4),
                        'expected_attempts': round(2 ** (prefix_length * 2))
                    }
                
                hash_table[hash_prefix].append({
                    'message': random_message,
                    'hash': hash_value
                })
                
                # Прогресс каждые 100 сообщений
                if (i + 1) % 100 == 0:
                    print(f"Progress: {i + 1} messages processed...")
            
            elapsed_time = time.time() - start_time
            print(f"Collision not found after {num_messages} attempts")
            return {
                'success': False,
                'attempts': num_messages,
                'time': round(elapsed_time, 4)
            }
        except Exception as e:
            print(f"Error in birthday_attack_simulation: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def demonstrate_second_preimage_resistance(self, original_message, 
                                               hash_type='sha256', 
                                               max_attempts=100000):
        """
        Демонстрация стойкости ко второму прообразу
        Попытка найти другое сообщение с тем же хэшем
        """
        try:
            start_time = time.time()
            original_hash = self.calculate_hash(original_message, hash_type)
            attempts = 0
            
            print(f"Starting second preimage attack. Original hash: {original_hash[:16]}...")
            
            while attempts < max_attempts:
                # Генерируем случайное сообщение
                random_message = ''.join(random.choices(
                    string.ascii_letters + string.digits + ' ', 
                    k=len(original_message) if len(original_message) > 0 else 10
                ))
                
                if random_message == original_message:
                    continue
                
                hash_value = self.calculate_hash(random_message, hash_type)
                attempts += 1
                
                # Проверяем полное совпадение хэша
                if hash_value == original_hash:
                    elapsed_time = time.time() - start_time
                    print(f"Second preimage found after {attempts} attempts! (Very unlikely!)")
                    return {
                        'success': True,
                        'original_message': original_message,
                        'found_message': random_message,
                        'hash': original_hash,
                        'attempts': attempts,
                        'time': round(elapsed_time, 4)
                    }
                
                # Прогресс каждые 10000 попыток
                if attempts % 10000 == 0:
                    print(f"Progress: {attempts} attempts...")
            
            elapsed_time = time.time() - start_time
            print(f"Second preimage not found after {attempts} attempts (expected)")
            return {
                'success': False,
                'original_message': original_message,
                'original_hash': original_hash,
                'attempts': attempts,
                'time': round(elapsed_time, 4)
            }
        except Exception as e:
            print(f"Error in demonstrate_second_preimage_resistance: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def compare_hash_functions(self, message):
        """Сравнение различных хэш-функций"""
        try:
            results = []
            
            for hash_name, hash_func in self.hash_functions.items():
                start_time = time.time()
                hash_value = hash_func(message.encode('utf-8')).hexdigest()
                elapsed_time = time.time() - start_time
                
                results.append({
                    'algorithm': hash_name.upper(),
                    'hash': hash_value,
                    'length': len(hash_value) * 4,  # биты
                    'time': round(elapsed_time * 1000000, 2)  # микросекунды
                })
            
            return results
        except Exception as e:
            print(f"Error in compare_hash_functions: {e}")
            return []
    
    def demonstrate_collision_vulnerability(self, hash_type='md5'):
        """
        Демонстрация уязвимости к коллизиям (упрощенная версия)
        Для MD5 показываем известную коллизию
        """
        try:
            if hash_type == 'md5':
                # Известная коллизия для MD5 (упрощенный пример)
                msg1 = "4dc968ff0ee35c209572d4777b721587d36fa7b21bdc56b74a3dc0783e7b9518afbfa200a8284bf36e8e4b55b35f427593d849676da0d1555d8360fb5f07fea2"
                msg2 = "4dc968ff0ee35c209572d4777b721587d36fa7b21bdc56b74a3dc0783e7b9518afbfa202a8284bf36e8e4b55b35f427593d849676da0d1d55d8360fb5f07fea2"
                
                hash1 = hashlib.md5(bytes.fromhex(msg1)).hexdigest()
                hash2 = hashlib.md5(bytes.fromhex(msg2)).hexdigest()
                
                return {
                    'vulnerable': True,
                    'message1': msg1[:50] + '...',
                    'message2': msg2[:50] + '...',
                    'hash1': hash1,
                    'hash2': hash2,
                    'collision': hash1 == hash2
                }
            else:
                return {
                    'vulnerable': False,
                    'message': f'{hash_type.upper()} считается стойким к коллизиям'
                }
        except Exception as e:
            print(f"Error in demonstrate_collision_vulnerability: {e}")
            return {
                'vulnerable': False,
                'error': str(e)
            }

# Создаем экземпляр демонстратора
demo = HashAttackDemo()

@app.route('/')
def index():
    """Главная страница"""
    return render_template('index.html')

@app.route('/calculate_hash', methods=['POST'])
def calculate_hash():
    """Вычисление хэша"""
    try:
        data = request.json
        message = data.get('message', '')
        hash_type = data.get('hash_type', 'sha256')
        
        print(f"Calculating hash for message: {message[:50]}...")
        
        hash_value = demo.calculate_hash(message, hash_type)
        
        return jsonify({
            'hash': hash_value,
            'length': len(hash_value) * 4
        })
    except Exception as e:
        print(f"Error in calculate_hash endpoint: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/demonstrate_determinism', methods=['POST'])
def demonstrate_determinism():
    """Демонстрация детерминированности"""
    try:
        data = request.json
        message = data.get('message', '')
        hash_type = data.get('hash_type', 'sha256')
        
        print(f"Demonstrating determinism for: {message[:50]}...")
        
        results = demo.demonstrate_determinism(message, hash_type)
        
        return jsonify(results)
    except Exception as e:
        print(f"Error in demonstrate_determinism endpoint: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/demonstrate_avalanche', methods=['POST'])
def demonstrate_avalanche():
    """Демонстрация лавинного эффекта"""
    try:
        data = request.json
        message = data.get('message', '')
        hash_type = data.get('hash_type', 'sha256')
        
        print(f"Demonstrating avalanche effect for: {message[:50]}...")
        
        result = demo.demonstrate_avalanche_effect(message, hash_type)
        
        return jsonify(result)
    except Exception as e:
        print(f"Error in demonstrate_avalanche endpoint: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/brute_force_attack', methods=['POST'])
def brute_force_attack():
    """Атака грубой силой на прообраз"""
    try:
        data = request.json
        target_hash = data.get('target_hash', '')
        hash_type = data.get('hash_type', 'sha256')
        max_attempts = int(data.get('max_attempts', 100000))
        prefix_length = int(data.get('prefix_length', 4))
        
        print(f"Starting brute force attack...")
        
        result = demo.brute_force_preimage_attack(
            target_hash, hash_type, max_attempts, prefix_length
        )
        
        return jsonify(result)
    except Exception as e:
        print(f"Error in brute_force_attack endpoint: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/birthday_attack', methods=['POST'])
def birthday_attack():
    """Атака дней рождения"""
    try:
        data = request.json
        hash_type = data.get('hash_type', 'sha256')
        num_messages = int(data.get('num_messages', 1000))
        prefix_length = int(data.get('prefix_length', 4))
        
        print(f"Starting birthday attack...")
        
        result = demo.birthday_attack_simulation(
            hash_type, num_messages, prefix_length
        )
        
        return jsonify(result)
    except Exception as e:
        print(f"Error in birthday_attack endpoint: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/second_preimage_attack', methods=['POST'])
def second_preimage_attack():
    """Атака на второй прообраз"""
    try:
        data = request.json
        message = data.get('message', '')
        hash_type = data.get('hash_type', 'sha256')
        max_attempts = int(data.get('max_attempts', 100000))
        
        print(f"Starting second preimage attack...")
        
        result = demo.demonstrate_second_preimage_resistance(
            message, hash_type, max_attempts
        )
        
        return jsonify(result)
    except Exception as e:
        print(f"Error in second_preimage_attack endpoint: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/compare_functions', methods=['POST'])
def compare_functions():
    """Сравнение хэш-функций"""
    try:
        data = request.json
        message = data.get('message', '')
        
        print(f"Comparing hash functions for: {message[:50]}...")
        
        results = demo.compare_hash_functions(message)
        
        return jsonify(results)
    except Exception as e:
        print(f"Error in compare_functions endpoint: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/collision_vulnerability', methods=['POST'])
def collision_vulnerability():
    """Демонстрация уязвимости к коллизиям"""
    try:
        data = request.json
        hash_type = data.get('hash_type', 'md5')
        
        print(f"Checking collision vulnerability for: {hash_type}")
        
        result = demo.demonstrate_collision_vulnerability(hash_type)
        
        return jsonify(result)
    except Exception as e:
        print(f"Error in collision_vulnerability endpoint: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("Starting Flask application...")
    print("Open http://localhost:5000 in your browser")
    app.run(debug=True, host='0.0.0.0', port=5000)