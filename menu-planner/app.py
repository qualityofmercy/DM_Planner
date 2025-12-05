from flask import Flask, render_template, request, jsonify
import json
import os
from datetime import datetime, timedelta
import random
from collections import defaultdict

app = Flask(__name__)

DATA_DIR = 'data'
MEALS_FILE = os.path.join(DATA_DIR, 'meals.json')
USER_DATA_FILE = os.path.join(DATA_DIR, 'user_data.json')

# Ensure data directory exists
os.makedirs(DATA_DIR, exist_ok=True)

def load_json(filepath, default):
    if os.path.exists(filepath):
        with open(filepath, 'r') as f:
            return json.load(f)
    return default

def save_json(filepath, data):
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2)

def initialize_data():
    """Initialize with sample meals if no data exists"""
    if not os.path.exists(MEALS_FILE):
        sample_meals = {
            "breakfast": [
                {"id": 1, "name": "Oatmeal with Berries", "ingredients": ["oats", "milk", "berries", "honey"], 
                 "calories": 350, "protein": 12, "carbs": 55, "fat": 8},
                {"id": 2, "name": "Scrambled Eggs & Toast", "ingredients": ["eggs", "bread", "butter", "cheese"],
                 "calories": 400, "protein": 20, "carbs": 35, "fat": 18},
                {"id": 3, "name": "Greek Yogurt Parfait", "ingredients": ["yogurt", "granola", "berries", "honey"],
                 "calories": 320, "protein": 18, "carbs": 45, "fat": 8}
            ],
            "lunch": [
                {"id": 4, "name": "Grilled Chicken Salad", "ingredients": ["chicken", "lettuce", "tomatoes", "cucumber", "olive oil"],
                 "calories": 450, "protein": 35, "carbs": 20, "fat": 22},
                {"id": 5, "name": "Vegetable Stir Fry", "ingredients": ["rice", "broccoli", "carrots", "soy sauce", "tofu"],
                 "calories": 420, "protein": 15, "carbs": 65, "fat": 12},
                {"id": 6, "name": "Turkey Sandwich", "ingredients": ["bread", "turkey", "lettuce", "tomatoes", "mayo"],
                 "calories": 480, "protein": 28, "carbs": 45, "fat": 18}
            ],
            "dinner": [
                {"id": 7, "name": "Salmon with Quinoa", "ingredients": ["salmon", "quinoa", "asparagus", "lemon", "olive oil"],
                 "calories": 550, "protein": 40, "carbs": 45, "fat": 20},
                {"id": 8, "name": "Pasta Primavera", "ingredients": ["pasta", "zucchini", "bell peppers", "tomatoes", "parmesan"],
                 "calories": 520, "protein": 18, "carbs": 75, "fat": 15},
                {"id": 9, "name": "Beef Tacos", "ingredients": ["ground beef", "tortillas", "lettuce", "cheese", "salsa"],
                 "calories": 600, "protein": 32, "carbs": 50, "fat": 28}
            ]
        }
        save_json(MEALS_FILE, sample_meals)
    
    if not os.path.exists(USER_DATA_FILE):
        user_data = {
            "inventory": [],
            "meal_history": [],
            "preferences": {},
            "shopping_list": []
        }
        save_json(USER_DATA_FILE, user_data)

initialize_data()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/meals', methods=['GET'])
def get_meals():
    meals = load_json(MEALS_FILE, {})
    return jsonify(meals)

@app.route('/api/suggest-menu', methods=['POST'])
def suggest_menu():
    data = request.json
    date = data.get('date', datetime.now().strftime('%Y-%m-%d'))
    
    meals_db = load_json(MEALS_FILE, {})
    user_data = load_json(USER_DATA_FILE, {})
    inventory = set(user_data.get('inventory', []))
    meal_history = user_data.get('meal_history', [])
    
    # Get recently used meals to avoid repetition
    recent_meals = set()
    cutoff_date = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
    for entry in meal_history:
        if entry['date'] >= cutoff_date:
            recent_meals.add(entry['meal_id'])
    
    suggested_menu = {}
    
    for meal_type in ['breakfast', 'lunch', 'dinner']:
        available_meals = meals_db.get(meal_type, [])
        
        # Score meals based on ingredient availability and recency
        scored_meals = []
        for meal in available_meals:
            if meal['id'] in recent_meals:
                continue  # Skip recently used meals
            
            meal_ingredients = set(meal['ingredients'])
            available_count = len(meal_ingredients & inventory)
            total_count = len(meal_ingredients)
            
            # Score: prioritize meals with more available ingredients
            score = available_count / total_count if total_count > 0 else 0
            scored_meals.append((score, meal))
        
        # Sort by score and pick from top options
        scored_meals.sort(reverse=True, key=lambda x: x[0])
        top_meals = scored_meals[:3] if len(scored_meals) >= 3 else scored_meals
        
        if top_meals:
            selected = random.choice(top_meals)[1]
            suggested_menu[meal_type] = selected
        elif available_meals:
            suggested_menu[meal_type] = random.choice(available_meals)
    
    return jsonify(suggested_menu)

@app.route('/api/save-menu', methods=['POST'])
def save_menu():
    data = request.json
    date = data.get('date')
    menu = data.get('menu')
    
    user_data = load_json(USER_DATA_FILE, {})
    
    # Save to history
    for meal_type, meal in menu.items():
        user_data['meal_history'].append({
            'date': date,
            'meal_type': meal_type,
            'meal_id': meal['id'],
            'meal_name': meal['name']
        })
    
    save_json(USER_DATA_FILE, user_data)
    return jsonify({'success': True})

@app.route('/api/inventory', methods=['GET', 'POST'])
def manage_inventory():
    user_data = load_json(USER_DATA_FILE, {})
    
    if request.method == 'GET':
        return jsonify(user_data.get('inventory', []))
    
    elif request.method == 'POST':
        data = request.json
        action = data.get('action')
        
        if action == 'add':
            item = data.get('item', '').lower().strip()
            if item and item not in user_data['inventory']:
                user_data['inventory'].append(item)
        elif action == 'remove':
            item = data.get('item', '').lower().strip()
            if item in user_data['inventory']:
                user_data['inventory'].remove(item)
        elif action == 'set':
            user_data['inventory'] = data.get('items', [])
        
        save_json(USER_DATA_FILE, user_data)
        return jsonify({'success': True, 'inventory': user_data['inventory']})

@app.route('/api/shopping-list', methods=['GET', 'POST'])
def manage_shopping_list():
    user_data = load_json(USER_DATA_FILE, {})
    
    if request.method == 'GET':
        return jsonify(user_data.get('shopping_list', []))
    
    elif request.method == 'POST':
        data = request.json
        menu = data.get('menu', {})
        
        # Collect all ingredients from menu
        all_ingredients = set()
        for meal in menu.values():
            all_ingredients.update(meal.get('ingredients', []))
        
        # Remove items already in inventory
        inventory = set(user_data.get('inventory', []))
        shopping_list = list(all_ingredients - inventory)
        
        user_data['shopping_list'] = shopping_list
        save_json(USER_DATA_FILE, user_data)
        
        return jsonify({'success': True, 'shopping_list': shopping_list})

@app.route('/api/upload-image', methods=['POST'])
def upload_image():
    # Placeholder for future OCR integration
    if 'image' not in request.files:
        return jsonify({'error': 'No image provided'}), 400
    
    # For now, return a message
    return jsonify({
        'success': True,
        'message': 'Image upload received. OCR integration coming in v2!',
        'detected_items': []
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
