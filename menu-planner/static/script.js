let currentMenu = null;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    const today = new Date().toISOString().split('T')[0];
    document.getElementById('menuDate').value = today;
    loadInventory();
});

// Inventory Management
async function loadInventory() {
    try {
        const response = await fetch('/api/inventory');
        const inventory = await response.json();
        displayInventory(inventory);
    } catch (error) {
        console.error('Error loading inventory:', error);
    }
}

function displayInventory(inventory) {
    const container = document.getElementById('inventoryList');
    if (inventory.length === 0) {
        container.innerHTML = '<p style="color: #999;">No items in inventory. Add some ingredients!</p>';
        return;
    }
    
    container.innerHTML = inventory.map(item => `
        <div class="tag">
            ${item}
            <span class="remove" onclick="removeInventoryItem('${item}')">×</span>
        </div>
    `).join('');
}

async function addInventoryItem() {
    const input = document.getElementById('inventoryInput');
    const item = input.value.trim();
    
    if (!item) return;
    
    try {
        const response = await fetch('/api/inventory', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ action: 'add', item })
        });
        
        const data = await response.json();
        if (data.success) {
            displayInventory(data.inventory);
            input.value = '';
        }
    } catch (error) {
        console.error('Error adding item:', error);
    }
}

async function removeInventoryItem(item) {
    try {
        const response = await fetch('/api/inventory', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ action: 'remove', item })
        });
        
        const data = await response.json();
        if (data.success) {
            displayInventory(data.inventory);
        }
    } catch (error) {
        console.error('Error removing item:', error);
    }
}

// Menu Planning
async function suggestMenu() {
    const date = document.getElementById('menuDate').value;
    
    try {
        const response = await fetch('/api/suggest-menu', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ date })
        });
        
        currentMenu = await response.json();
        displayMenu(currentMenu);
        
        document.getElementById('saveMenuBtn').disabled = false;
        document.getElementById('shoppingBtn').disabled = false;
    } catch (error) {
        console.error('Error suggesting menu:', error);
    }
}

function displayMenu(menu) {
    ['breakfast', 'lunch', 'dinner'].forEach(mealType => {
        const container = document.getElementById(mealType);
        const meal = menu[mealType];
        
        if (meal) {
            container.innerHTML = `
                <div class="meal-details">
                    <div class="meal-name">${meal.name}</div>
                    <div class="ingredients">
                        <strong>Ingredients:</strong> ${meal.ingredients.join(', ')}
                    </div>
                    <div class="nutrition">
                        <span>🔥 ${meal.calories} cal</span>
                        <span>💪 ${meal.protein}g protein</span>
                        <span>🍞 ${meal.carbs}g carbs</span>
                        <span>🥑 ${meal.fat}g fat</span>
                    </div>
                </div>
            `;
        } else {
            container.innerHTML = '<p style="color: #999;">No suggestion available</p>';
        }
    });
}

async function saveMenu() {
    const date = document.getElementById('menuDate').value;
    
    if (!currentMenu) {
        alert('Please generate a menu first!');
        return;
    }
    
    try {
        const response = await fetch('/api/save-menu', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ date, menu: currentMenu })
        });
        
        const data = await response.json();
        if (data.success) {
            alert('Menu saved successfully! 🎉');
        }
    } catch (error) {
        console.error('Error saving menu:', error);
        alert('Failed to save menu');
    }
}

// Shopping List
async function generateShoppingList() {
    if (!currentMenu) {
        alert('Please generate a menu first!');
        return;
    }
    
    try {
        const response = await fetch('/api/shopping-list', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ menu: currentMenu })
        });
        
        const data = await response.json();
        if (data.success) {
            displayShoppingList(data.shopping_list);
            document.getElementById('shoppingSection').style.display = 'block';
        }
    } catch (error) {
        console.error('Error generating shopping list:', error);
    }
}

function displayShoppingList(items) {
    const container = document.getElementById('shoppingList');
    
    if (items.length === 0) {
        container.innerHTML = '<p style="color: #999;">All ingredients are in your inventory! 🎉</p>';
        return;
    }
    
    container.innerHTML = items.map(item => `
        <div class="shopping-item">${item}</div>
    `).join('');
}

function exportShoppingList() {
    alert('Shopping app integration coming in v2! For now, you can copy the list manually.');
}

// Image Upload (Placeholder)
function showImageUpload() {
    document.getElementById('imageModal').style.display = 'block';
}

function closeImageModal() {
    document.getElementById('imageModal').style.display = 'none';
}

async function uploadImage() {
    const fileInput = document.getElementById('imageUpload');
    const file = fileInput.files[0];
    
    if (!file) {
        alert('Please select an image');
        return;
    }
    
    const formData = new FormData();
    formData.append('image', file);
    
    try {
        const response = await fetch('/api/upload-image', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        alert(data.message);
        closeImageModal();
    } catch (error) {
        console.error('Error uploading image:', error);
        alert('Upload failed');
    }
}

// Allow Enter key to add inventory items
document.getElementById('inventoryInput')?.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        addInventoryItem();
    }
});
