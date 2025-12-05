# Smart Menu Planner

Automate your daily meal planning with intelligent suggestions based on available ingredients and nutritional balance.

## Features (v1)

- 🍽️ **Complete Daily Menus**: Breakfast, lunch, and dinner suggestions
- 📦 **Inventory Management**: Track pantry and fridge items
- 🎯 **Smart Suggestions**: Meals based on available ingredients
- 🔄 **Variety Control**: Avoids repeating meals within 7 days
- 📊 **Nutritional Info**: Calories, protein, carbs, and fat for each meal
- 🛒 **Shopping Lists**: Auto-generate based on selected menu
- 💾 **Meal History**: Learns from your preferences over time

## Roadmap (v2)

- 📷 **OCR Integration**: Scan pantry/fridge images to detect ingredients
- 🤖 **Advanced ML**: Better pattern recognition for meal preferences
- 🛍️ **Shopping App Integration**: Direct export to grocery apps
- 🌍 **Cuisine Filters**: Filter by cuisine type
- 👥 **Multi-user Support**: Family meal planning
- 📱 **Mobile App**: Native mobile experience

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python app.py
```

3. Open your browser to: `http://localhost:5000`

## Usage

1. **Add Inventory**: Enter ingredients you have in your pantry/fridge
2. **Suggest Menu**: Click to get AI-powered meal suggestions for the day
3. **Save Menu**: Save your selected menu to build preference history
4. **Generate Shopping List**: See what ingredients you need to buy
5. **Repeat**: The app learns your preferences over time!

## Tech Stack

- **Backend**: Flask (Python)
- **Frontend**: Vanilla JavaScript, HTML5, CSS3
- **Data Storage**: JSON files (easy to migrate to database later)
- **Future**: Pillow for image processing, ML libraries for pattern recognition

## Project Structure

```
menu-planner/
├── app.py                 # Flask backend with all API endpoints
├── requirements.txt       # Python dependencies
├── data/
│   ├── meals.json        # Meal database with nutritional info
│   └── user_data.json    # User inventory, history, preferences
├── static/
│   ├── style.css         # Responsive styling
│   └── script.js         # Frontend logic
└── templates/
    └── index.html        # Main web interface
```

## Contributing

This is v1 with core functionality. Future enhancements welcome!
