import json
import os
from datetime import datetime

DATA_DIR = "data"
MENU_FILE = os.path.join(DATA_DIR, "menu.json")
ORDERS_FILE = os.path.join(DATA_DIR, "orders.json")

def ensure_data_files():
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
    if not os.path.exists(MENU_FILE):
        with open(MENU_FILE, "w", encoding="utf-8") as f:
            json.dump({}, f)
    if not os.path.exists(ORDERS_FILE):
        with open(ORDERS_FILE, "w", encoding="utf-8") as f:
            json.dump([], f)

def load_menu():
    ensure_data_files()
    with open(MENU_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_menu(menu):
    with open(MENU_FILE, "w", encoding="utf-8") as f:
        json.dump(menu, f, indent=4)

def load_orders():
    ensure_data_files()
    with open(ORDERS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_orders(orders):
    with open(ORDERS_FILE, "w", encoding="utf-8") as f:
        json.dump(orders, f, indent=4)

def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")

def pause():
    input("\nPress Enter to continue...")

def print_header(title):
    print("=" * 50)
    print(title.center(50))
    print("=" * 50)

def show_menu(menu):
    print_header("CAFE MENU")
    if not menu:
        print("No items in menu yet.")
        return
    print(f"{'ID':<5} {'Name':<20} {'Category':<15} {'Price':>7}")
    print("-" * 50)
    for item_id, item in menu.items():
        print(f"{item_id:<5} {item['name']:<20} {item['category']:<15} ₹{item['price']:>5.2f}")

def add_menu_item(menu):
    clear_screen()
    print_header("ADD MENU ITEM")
    item_id = input("Enter new item ID (e.g. C101): ").strip()
    if item_id in menu:
        print("❌ Item ID already exists!")
        return
    name = input("Enter item name: ").strip()
    category = input("Enter category (Coffee, Snack, Drink, etc.): ").strip()
    try:
        price = float(input("Enter price: "))
    except ValueError:
        print("❌ Invalid price!")
        return
    menu[item_id] = {
        "name": name,
        "category": category,
        "price": price
    }
    save_menu(menu)
    print("✅ Item added successfully!")

def update_menu_item(menu):
    clear_screen()
    print_header("UPDATE MENU ITEM")
    item_id = input("Enter item ID to update: ").strip()
    if item_id not in menu:
        print("❌ Item not found!")
        return
    item = menu[item_id]
    print(f"Current name: {item['name']}")
    new_name = input("Enter new name (leave blank to keep same): ").strip()
    if new_name:
        item['name'] = new_name
    print(f"Current category: {item['category']}")
    new_cat = input("Enter new category (leave blank to keep same): ").strip()
    if new_cat:
        item['category'] = new_cat
    print(f"Current price: {item['price']}")
    new_price = input("Enter new price (leave blank to keep same): ").strip()
    if new_price:
        try:
            item['price'] = float(new_price)
        except ValueError:
            print("❌ Invalid price! Keeping old price.")
    menu[item_id] = item
    save_menu(menu)
    print("✅ Item updated successfully!")

def delete_menu_item(menu):
    clear_screen()
    print_header("DELETE MENU ITEM")
    item_id = input("Enter item ID to delete: ").strip()
    if item_id not in menu:
        print("❌ Item not found!")
        return
    confirm = input(f"Are you sure you want to delete {menu[item_id]['name']}? (y/n): ").lower()
    if confirm == "y":
        del menu[item_id]
        save_menu(menu)
        print("✅ Item deleted.")
    else:
        print("❌ Deletion cancelled.")

def take_order(menu, orders):
    clear_screen()
    print_header("TAKE NEW ORDER")
    if not menu:
        print("No items in menu. Add items first.")
        return
    customer_name = input("Customer name: ").strip()
    table_no = input("Table no (or 'T' for take away): ").strip()
    order_items = []
    while True:
        show_menu(menu)
        item_id = input("\nEnter item ID to add (or 'done' to finish): ").strip()
        if item_id.lower() == "done":
            break
        if item_id not in menu:
            print("❌ Invalid item ID!")
            continue
        try:
            qty = int(input("Quantity: "))
        except ValueError:
            print("❌ Invalid quantity!")
            continue
        if qty <= 0:
            print("❌ Quantity must be positive!")
            continue
        order_items.append({
            "item_id": item_id,
            "name": menu[item_id]['name'],
            "price": menu[item_id]['price'],
            "qty": qty
        })
    if not order_items:
        print("No items selected. Cancelling order.")
        return
    subtotal = sum(it['price'] * it['qty'] for it in order_items)
    gst_rate = 0.05
    gst_amount = subtotal * gst_rate
    total = subtotal + gst_amount
    order_id = f"ORD{len(orders)+1:04d}"
    order = {
        "order_id": order_id,
        "customer_name": customer_name,
        "table_no": table_no,
        "items": order_items,
        "subtotal": round(subtotal, 2),
        "gst": round(gst_amount, 2),
        "total": round(total, 2),
        "datetime": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    orders.append(order)
    save_orders(orders)
    print_bill(order)

def print_bill(order):
    clear_screen()
    print_header("CUSTOMER BILL")
    print(f"Order ID   : {order['order_id']}")
    print(f"Customer   : {order['customer_name']}")
    print(f"Table / Type: {order['table_no']}")
    print(f"Date & Time: {order['datetime']}")
    print("-"*50)
    print(f"{'Item':<20} {'Qty':>3} {'Price':>8} {'Total':>8}")
    print("-"*50)
    for it in order['items']:
        line_total = it['price'] * it['qty']
        print(f"{it['name']:<20} {it['qty']:>3} ₹{it['price']:>7.2f} ₹{line_total:>7.2f}")
    print("-"*50)
    print(f"{'Sub-total':<20} {'':>3} {'':>8} ₹{order['subtotal']:>7.2f}")
    print(f"{'GST (5%)':<20} {'':>3} {'':>8} ₹{order['gst']:>7.2f}")
    print(f"{'Grand Total':<20} {'':>3} {'':>8} ₹{order['total']:>7.2f}")
    print("-"*50)
    print("Thank you! Visit again ☕")
    pause()

def view_orders(orders):
    clear_screen()
    print_header("ALL ORDERS")
    if not orders:
        print("No orders yet.")
        pause()
        return
    for order in orders:
        print(f"{order['order_id']} | {order['datetime']} | {order['customer_name']} | ₹{order['total']}")
    pause()

def sales_report(orders):
    clear_screen()
    print_header("SALES REPORT")
    if not orders:
        print("No sales yet.")
        pause()
        return
    total_orders = len(orders)
    total_revenue = sum(o['total'] for o in orders)
    print(f"Total Orders : {total_orders}")
    print(f"Total Revenue: ₹{total_revenue:.2f}")
    pause()

def admin_menu():
    menu = load_menu()
    orders = load_orders()
    while True:
        clear_screen()
        print_header("CAFE MANAGEMENT SYSTEM - ADMIN")
        print("1. View Menu")
        print("2. Add Menu Item")
        print("3. Update Menu Item")
        print("4. Delete Menu Item")
        print("5. Take New Order")
        print("6. View All Orders")
        print("7. Sales Report")
        print("8. Exit")
        choice = input("\nEnter choice: ").strip()
        if choice == "1":
            clear_screen()
            show_menu(menu)
            pause()
        elif choice == "2":
            add_menu_item(menu)
            pause()
        elif choice == "3":
            update_menu_item(menu)
            pause()
        elif choice == "4":
            delete_menu_item(menu)
            pause()
        elif choice == "5":
            take_order(menu, orders)
        elif choice == "6":
            view_orders(orders)
        elif choice == "7":
            sales_report(orders)
        elif choice == "8":
            print("Exiting...")
            break
        else:
            print("Invalid choice!")
            pause()

def login():
    clear_screen()
    print_header("LOGIN")
    username = input("Username: ").strip()
    password = input("Password: ").strip()
    # Simple hardcoded auth for demo
    if username == "admin" and password == "admin123":
        print("✅ Login successful!")
        pause()
        admin_menu()
    else:
        print("❌ Invalid credentials!")
        pause()

def main():
    ensure_data_files()
    while True:
        clear_screen()
        print_header("WELCOME TO PYTHON CAFE ☕")
        print("1. Admin Login")
        print("2. Exit")
        choice = input("\nEnter choice: ").strip()
        if choice == "1":
            login()
        elif choice == "2":
            print("Goodbye!")
            break
        else:
            print("Invalid choice!")
            pause()

if __name__ == "__main__":
    main()
