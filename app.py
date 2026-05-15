from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
import pymysql
import pymysql.cursors
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "aurikaa_super_secret_key_123"

# --- 1. CONFIG & DB SETUP ---
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

def get_db_connection():
    return pymysql.connect(
        host="localhost", user="root", password="12345", 
        database="aurikaa_db", cursorclass=pymysql.cursors.DictCursor
    )

class User(UserMixin):
    def __init__(self, id_, full_name, email, password):
        self.id, self.full_name, self.email, self.password = id_, full_name, email, password

@login_manager.user_loader
def load_user(user_id):
    if user_id == "admin": return User("admin", "Admin", "admin@gmail.com", "admin123")
    conn = get_db_connection(); cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE id=%s", (user_id,))
    user = cursor.fetchone(); conn.close()
    return User(user['id'], user['full_name'], user['email'], user['password']) if user else None


def fetch_prods(filter_val, filter_col="brand"):
    conn = get_db_connection(); cursor = conn.cursor()
    query = f"SELECT * FROM products WHERE TRIM({filter_col}) LIKE %s"
    cursor.execute(query, (f"%{filter_val.strip()}%",))
    prods = cursor.fetchall(); conn.close()
    return prods

# --- 2. MAIN NAVIGATION ---
@app.route("/")
def home():
    conn = get_db_connection(); cursor = conn.cursor()
    cursor.execute("SELECT * FROM products ORDER BY id DESC LIMIT 12")
    products = cursor.fetchall(); conn.close()
    return render_template("home.html", products=products)

@app.route("/products")
def products():
    selected_brand = request.args.get('brand')
    conn = get_db_connection(); cursor = conn.cursor()
    if selected_brand:
        cursor.execute("SELECT * FROM products WHERE brand LIKE %s OR category LIKE %s", (f"%{selected_brand}%", f"%{selected_brand}%"))
    else:
        cursor.execute("SELECT * FROM products")
    all_prods = cursor.fetchall()
    cursor.execute("SELECT DISTINCT brand FROM products")
    brands_list = [row['brand'] for row in cursor.fetchall()]
    conn.close()
    return render_template("products.html", products=all_prods, brands=brands_list, selected_brand=selected_brand)

@app.route("/product")
def product(): return render_template("product.html")

# --- 3. ALL BRAND ROUTES ---
@app.route("/brand_products")
def brand_products():
    brand_name = request.args.get('brand')
    return render_template("brand_products.html", products=fetch_prods(brand_name), brand=brand_name)

@app.route("/loreal")
def loreal(): return render_template("real.html", products=fetch_prods("L'Oreal"))
@app.route("/chanel")
def chanel(): return render_template("chanel.html", products=fetch_prods("Chanel"))
@app.route("/dior")
def dior(): return render_template("dior.html", products=fetch_prods("Dior"))
@app.route("/estee")
def estee(): return render_template("estee.html", products=fetch_prods("Estee Lauder"))
@app.route("/hudabeauty")
def hudabeauty(): return render_template("hudabeauty.html", products=fetch_prods("Huda Beauty"))
@app.route("/maybeline")
def maybeline(): return render_template("maybeline.html", products=fetch_prods("Maybelline"))
@app.route("/nykaa_brand")
def nykaa_brand(): return render_template("nykaa.html", products=fetch_prods("Nykaa"))
@app.route("/sugar_brand")
def sugar_brand(): return render_template("sugar.html", products=fetch_prods("Sugar Cosmetics"))
@app.route("/real")
def real(): return render_template("real.html", products=fetch_prods("L'Oreal"))

# --- 4. CATEGORY ROUTES (MAKEUP) ---
from itertools import groupby 

@app.route("/makeup")
def makeup():
    all_makeup = [] 
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        makeup_subs = ('lipstick', 'foundation', 'eyecare', 'blush', 'mascara', 'compact', 'Eyeshadow', 'nailpolish')
        
        query = "SELECT * FROM products WHERE subcategory IN %s"
        cursor.execute(query, (makeup_subs,))
        all_makeup = cursor.fetchall()
        
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

    category_info = [
        {'id': 'Lipstick', 'name': 'Lipsticks', 'emoji': '💄'},
        {'id': 'eyecare', 'name': 'Kajal & Eyeliner', 'emoji': '👁️'},
        {'id': 'Foundation', 'name': 'Foundations', 'emoji': '🧴'},
        {'id': 'Blush', 'name': 'Blush', 'emoji': '😊'},
        {'id': 'Mascara', 'name': 'Mascara', 'emoji': '✨'},
        {'id': 'compact', 'name': 'Compact Powder', 'emoji': '🎨'}
    ]

    return render_template("products.html", 
                           products=all_makeup, 
                           category_info=category_info, 
                           title="Makeup Collection",
                           is_makeup_page=True)

@app.route("/lipstick")
def lipstick(): return render_template("products.html", products=fetch_prods("Lipstick", "category"))

@app.route("/foundation")
def foundation(): return render_template("products.html", products=fetch_prods("Foundation", "category"))

@app.route("/mascara")
def mascara(): return render_template("products.html", products=fetch_prods("Mascara", "category"))

@app.route("/eyeliner")
def eyeliner(): return render_template("products.html", products=fetch_prods("Eyeliner", "category"))

@app.route("/blush")
def blush(): return render_template("products.html", products=fetch_prods("Blush", "category"))

@app.route("/compact")
def compact(): return render_template("products.html", products=fetch_prods("Compact", "category"))

@app.route("/faceprimer")
def faceprimer(): return render_template("products.html", products=fetch_prods("Face Primer", "category"))

@app.route("/nailpolish")
def nailpolish(): return render_template("products.html", products=fetch_prods("Nail Polish", "category"))

# --- CATEGORY ROUTES (SKINCARE) ---
@app.route("/skin")
def skincare():
    conn = get_db_connection(); cursor = conn.cursor()
    
    skin_subs = ['serum', 'cleanser', 'moisturizer', 'sunscreen', 'nightcream', 'face wash', 'faceprimer']
    
    query = "SELECT * FROM products WHERE LOWER(subcategory) IN %s"
    cursor.execute(query, (tuple(skin_subs),)) 
    products = cursor.fetchall(); conn.close()
    
    category_info = [
        {'id': 'faceprimer', 'name': 'Face Primer', 'emoji': '✨'}, 
        {'id': 'serum', 'name': 'Serums', 'emoji': '💧'},
        {'id': 'moisturizer', 'name': 'Moisturizer', 'emoji': '🧴'},
        {'id': 'sunscreen', 'name': 'Sunscreen', 'emoji': '☀️'},
        {'id': 'cleanser', 'name': 'Cleansers', 'emoji': '🧼'}
    ]
    return render_template("products.html", products=products, category_info=category_info, title="Skin Care")
    
# --- FRAGRANCES ---
@app.route("/fragrances")
def fragrances():
    conn = get_db_connection(); cursor = conn.cursor()
    
    frag_subs = ('Perfumes', 'luxury', 'everyday', 'minis', 'giftsets', 'bodymist')
    
    query = "SELECT * FROM products WHERE subcategory IN %s"
    cursor.execute(query, (frag_subs,))
    products = cursor.fetchall(); conn.close()
    
    category_info = [
        {'id': 'Perfumes', 'name': 'Premium Perfumes', 'emoji': '✨'},
        {'id': 'luxury', 'name': 'Luxury Collection', 'emoji': '👑'},
        {'id': 'everyday', 'name': 'Daily Wear', 'emoji': '🌸'},
        {'id': 'bodymist', 'name': 'Body Mist', 'emoji': '🌸'},
        {'id': 'minis', 'name': 'Travel Minis', 'emoji': '🎒'},
        {'id': 'giftsets', 'name': 'Gift Sets', 'emoji': '🎁'}
    ]
    
    return render_template("products.html", 
                           products=products, 
                           category_info=category_info, 
                           title="Fragrances")

# --- BATH & BODY ---
@app.route("/bathandbody")
def bathandbody():
    conn = get_db_connection(); cursor = conn.cursor()
    
    bath_subs = (
        'showergel', 'lotion', 'bodywash', 'bodymist', 
        'roll on', 'bodyscrub', 'Conditioner', 'Shampoo', 'concealer'
    )
    
    query = "SELECT * FROM products WHERE subcategory IN %s"
    cursor.execute(query, (bath_subs,))
    products = cursor.fetchall(); conn.close()
    
    category_info = [
        {'id': 'Shampoo', 'name': 'Shampoo', 'emoji': '🚿'},
        {'id': 'Conditioner', 'name': 'Conditioner', 'emoji': '🌿'},
        {'id': 'showergel', 'name': 'Shower Gel', 'emoji': '🧼'},
        {'id': 'bodywash', 'name': 'Body Wash', 'emoji': '🛁'}, # इथे 'id' बदलला
        {'id': 'bodyscrub', 'name': 'Body Scrubs', 'emoji': '🧽'},
        {'id': 'lotion', 'name': 'Body Lotion', 'emoji': '🧴'},
        {'id': 'roll on', 'name': 'Roll Ons', 'emoji': '💨'},
        {'id': 'concealer', 'name': 'Concealer', 'emoji': '✨'}
    ]
    
    return render_template("products.html", products=products, category_info=category_info, title="Bath & Body")

@app.route("/appliences")
def appliences():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    app_subs = ('hairdryer', 'styler', 'Multi Styler', 'Multi styler')
    
    query = "SELECT * FROM products WHERE subcategory IN %s"
    cursor.execute(query, (app_subs,))
    products = cursor.fetchall()
    conn.close()
    
    category_info = [
        {'id': 'hairdryer', 'name': 'Hair Dryer', 'emoji': '💨'},
        {'id': 'styler', 'name': 'Straighteners', 'emoji': '💇'},
        {'id': 'Multi Styler', 'name': 'Multi Styler', 'emoji': '✨'}
    ]
    
    return render_template("products.html", 
                           products=products, 
                           category_info=category_info, 
                           title="Appliances")
def serum(): return render_template("products.html", products=fetch_prods("Serum", "category"))


@app.route("/cleansers")
def cleansers(): return render_template("products.html", products=fetch_prods("Cleansers", "category"))

@app.route("/moisturisers")
def moisturisers(): return render_template("products.html", products=fetch_prods("Moisturisers", "category"))

@app.route("/nightcream")
def nightcream(): return render_template("products.html", products=fetch_prods("Night Cream", "category"))

@app.route("/eyecare")
def eyecare(): return render_template("products.html", products=fetch_prods("Eye Care", "category"))

@app.route("/lipcare")
def lipcare(): return render_template("products.html", products=fetch_prods("Lip Care", "category"))

# --- CATEGORY ROUTES (BATH & BODY) ---

@app.route("/showergel")
def showergel(): 
    return render_template("products.html", products=fetch_prods("Shower Gel", "category"))

@app.route("/bodyscrub")
def bodyscrub(): 
    return render_template("products.html", products=fetch_prods("Body Scrub", "category"))

@app.route("/lotion")
def lotion(): 
    return render_template("products.html", products=fetch_prods("Lotion", "category"))

@app.route("/lotions")
def lotions(): 
    return render_template("products.html", products=fetch_prods("Lotion", "category"))

@app.route("/rollon")
def rollon(): 
    return render_template("products.html", products=fetch_prods("Roll On", "category"))


# --- SPECIAL COLLECTIONS ---

@app.route("/bodymists")
def bodymists(): 
    return render_template("products.html", products=fetch_prods("Body Mists", "category"))

@app.route("/luxury")
def luxury(): 
    return render_template("products.html", products=fetch_prods("Luxury", "category"))

@app.route("/everyday")
def everyday(): 
    return render_template("products.html", products=fetch_prods("Everyday", "category"))

@app.route("/giftsets")
def giftsets(): 
    return render_template("products.html", products=fetch_prods("Gift Sets", "category"))

@app.route("/minis")
def minis(): 
    return render_template("products.html", products=fetch_prods("Minis", "category"))

@app.route("/hairdry")
def hairdry(): 
    return render_template("products.html", products=fetch_prods("Hair Dryer", "category"))

@app.route("/strainer")
def strainer(): 
    return render_template("products.html", products=fetch_prods("Straightener", "category"))

@app.route("/blow")
def blow(): 
    return render_template("products.html", products=fetch_prods("Blow Dryer", "category"))

@app.route("/multistyle")
def multistyle(): 
    return render_template("products.html", products=fetch_prods("Multi Styler", "category"))

# --- MISC NAVIGATION ---
@app.route("/brands")
def brands():
    popular = [{'name': "L'Oreal", 'image': 'loreal.png'}, {'name': 'Nykaa', 'image': 'nykaa.png'}, {'name': 'Sugar Cosmetics', 'image': 'sugar.png'}, {'name': 'Maybelline', 'image': 'mayeyeshadow.png'}]
    luxe = [{'name': 'Chanel', 'image': 'chanel.png'}, {'name': 'Dior', 'image': 'dior.png'}, {'name': 'Estee Lauder', 'image': 'estee.png'}, {'name': 'Huda Beauty', 'image': 'hudabeauty.png'}]
    return render_template("brands.html", popular_brands=popular, luxe_brands=luxe)


# --- 5. AUTH, CART & ORDERS ---
@app.route("/register", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        full_name, email, password = request.form['full_name'], request.form['email'], request.form['password']
        hashed_pw = generate_password_hash(password)
        conn = get_db_connection(); cursor = conn.cursor()
        cursor.execute("INSERT INTO users (full_name, email, password) VALUES (%s, %s, %s)", (full_name, email, hashed_pw))
        conn.commit(); conn.close()
        flash("Registration successful!"); return redirect(url_for('login'))
    return render_template("login.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get('email')
        password = request.form.get('password')

        # Admin Login
        if email == "admin@gmail.com" and password == "admin123":
            # "is_admin=True" काढून टाकले आहे कारण तुमच्या User class मध्ये ते डिफाइन केलेले नाही
            admin_user = User("admin", "Admin", "admin@gmail.com", "admin123")
            login_user(admin_user)
            session['admin'] = True
            session['user_id'] = "admin" 
            return redirect(url_for('admin_dashboard'))

        # User Login
        conn = get_db_connection()
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user['password'], password):
            user_obj = User(user['id'], user['full_name'], user['email'], user['password'])
            login_user(user_obj)
            
            # MAHATVACHA BADAL:
            session['user_id'] = user['id'] 
            
            return redirect(url_for('home'))
        
        flash("Invalid email or password", "danger")
    return render_template("login.html")

@app.route("/logout")
@login_required
def logout():
    logout_user(); session.pop('admin', None)
    return redirect(url_for('home'))

@app.route("/checkout", methods=["POST"])
@login_required
def checkout():

    session['checkout_details'] = {
        'full_name': request.form.get('full_name'),
        'mobile': request.form.get('mobile'),
        'address': request.form.get('address'),
        'city': request.form.get('city'),
        'pincode': request.form.get('pincode'),
        'state': 'Maharashtra',
        'payment_method': request.form.get('payment_method')
    }

    session.modified = True

    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    cursor.execute("""
        SELECT SUM(p.price * c.quantity) AS total
        FROM cart c
        JOIN products p ON c.product_id = p.id
        WHERE c.user_id = %s
    """, (current_user.id,))

    result = cursor.fetchone()

    total_amount = result['total'] if result['total'] else 0

    conn.close()

    # ONLINE PAYMENT
    if session['checkout_details']['payment_method'] == "Online":

        return render_template(
            "payment_page.html",
            details=session['checkout_details'],
            total=total_amount
        )

    # COD
    return redirect(url_for('confirm_order'))

@app.route('/confirm_order', methods=['GET', 'POST'])
@login_required
def confirm_order():

    user_id = current_user.id
    details = session.get('checkout_details')

    if not details:
        flash("Session expired!", "warning")
        return redirect(url_for('cart'))

    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    try:

        # Fetch cart items
        cursor.execute("""
            SELECT 
                c.*,
                p.price,
                p.name,
                p.image
            FROM cart c
            JOIN products p 
            ON c.product_id = p.id
            WHERE c.user_id = %s
        """, (user_id,))

        cart_items = cursor.fetchall()

        if not cart_items:
            flash("Cart is empty!", "warning")
            return redirect(url_for('home'))

        total_price = sum(
            item['price'] * item['quantity']
            for item in cart_items
        )

        # Insert order
        cursor.execute("""
            INSERT INTO orders (
                user_id,
                full_name,
                mobile,
                address,
                city,
                state,
                pincode,
                payment_method,
                total_amount,
                status
            )
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, (
            user_id,
            details['full_name'],
            details['mobile'],
            details['address'],
            details['city'],
            details['state'],
            details['pincode'],
            details['payment_method'],
            total_price,
            'Confirmed'
        ))

        order_id = cursor.lastrowid

        # Insert order items
        for item in cart_items:

            subtotal = item['price'] * item['quantity']

            cursor.execute("""
                INSERT INTO order_items (
                    order_id,
                    product_id,
                    quantity,
                    price,
                    subtotal
                )
                VALUES (%s,%s,%s,%s,%s)
            """, (
                order_id,
                item['product_id'],
                item['quantity'],
                item['price'],
                subtotal
            ))

            # Update stock
            cursor.execute("""
                UPDATE products
                SET quantity = quantity - %s
                WHERE id = %s
            """, (
                item['quantity'],
                item['product_id']
            ))

        # Clear cart
        cursor.execute("""
            DELETE FROM cart
            WHERE user_id = %s
        """, (user_id,))

        conn.commit()

        session.pop('checkout_details', None)

        # SUCCESS PAGE
        return render_template(
    'success.html',
    order_id=order_id,
    total_amount=total_price,
    cart_items=cart_items
)
    except Exception as e:

        conn.rollback()

        print("ORDER ERROR:", str(e))

        return f"""
        <h1>ERROR</h1>
        <p>{str(e)}</p>
        """

    finally:
        conn.close()

@app.route("/cart")
@login_required
def cart():
    conn = get_db_connection()
    # Pymysql vaprat asal tar DictCursor barobar ahe
    cursor = conn.cursor(pymysql.cursors.DictCursor) 
    
    query = """
        SELECT 
            c.id, 
            p.name, 
            p.price, 
            p.image, 
            c.quantity, 
            p.quantity AS stock  
        FROM cart c
        JOIN products p ON c.product_id = p.id
        WHERE c.user_id = %s
    """
    cursor.execute(query, (current_user.id,))
    cart_items = cursor.fetchall()
    
    grand_total = sum(item['price'] * item['quantity'] for item in cart_items)
    
    conn.close()
    return render_template("cart.html", cart_items=cart_items, grand_total=grand_total)

@app.route("/add_to_cart/<int:product_id>")
@login_required
def add_to_cart(product_id):
    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    
    cursor.execute("SELECT * FROM cart WHERE user_id = %s AND product_id = %s", (current_user.id, product_id))
    item = cursor.fetchone()
    
    if item:
        cursor.execute("UPDATE cart SET quantity = quantity + 1 WHERE id = %s", (item['id'],))
    else:
        cursor.execute("INSERT INTO cart (user_id, product_id, quantity) VALUES (%s, %s, %s)", (current_user.id, product_id, 1))
    
    conn.commit()
    conn.close()
    return redirect(url_for('cart'))

@app.route("/remove_from_cart/<int:cart_id>")
@login_required
def remove_from_cart(cart_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    # Security sathi user_id check karne garjeche ahe
    cursor.execute("DELETE FROM cart WHERE id = %s AND user_id = %s", (cart_id, current_user.id))
    conn.commit()
    conn.close()
    return redirect(url_for('cart'))

@app.route("/update_cart", methods=["POST"])
@login_required
def update_cart():
    data = request.get_json()
    cart_id = data.get('cart_id')
    new_qty = data.get('quantity')
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE cart SET quantity = %s WHERE id = %s AND user_id = %s", 
                   (new_qty, cart_id, current_user.id))
    conn.commit()
    conn.close()
    return {"status": "success"}
        
@app.route("/orders")
@login_required
def orders():
    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    
    # 1. सर्व ऑर्डर्स मिळवा
    cursor.execute("SELECT * FROM orders WHERE user_id=%s ORDER BY id DESC", (current_user.id,))
    user_orders = cursor.fetchall()
    
    # 2. प्रत्येक ऑर्डरसाठी तिचे आयटम्स मिळवा (Optional पण गरजेचं जर तुम्हाला items दाखवायचे असतील)
    for order in user_orders:
        cursor.execute("""
            SELECT p.name, oi.quantity, oi.price, (oi.quantity * oi.price) as subtotal 
            FROM order_items oi
            JOIN products p ON oi.product_id = p.id
            WHERE oi.order_id = %s
        """, (order['id'],))
        order['order_items'] = cursor.fetchall()
    
    conn.close()
    return render_template("myorders.html", orders=user_orders)

@app.route("/submit_feedback", methods=["GET", "POST"])
def submit_feedback():
    order_id = request.args.get('order_id', 'General')

    if request.method == "POST":
        name = request.form.get('name')
        email = request.form.get('email')
        message = request.form.get('message')
        o_id = request.form.get('order_id_hidden')

        final_message = f"(Order #{o_id}) - {message}"

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO feedbacks (name, email, message) VALUES (%s, %s, %s)", 
                       (name, email, final_message))
        conn.commit()
        conn.close()
        
        return "<script>alert('Thank you for your feedback!'); window.location.href='/orders';</script>"

    return render_template("feedback_form.html", order_id=order_id)

# --- 6. ADMIN SECTION ---
@app.route("/admin/dashboard")
def admin_dashboard():
    if not session.get('admin'): 
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM orders ORDER BY id DESC")
    orders = cursor.fetchall()
    
    cursor.execute("SELECT id, full_name, email FROM users")
    users_list = cursor.fetchall()  
    
    cursor.execute("SELECT * FROM feedbacks ORDER BY id DESC")
    feedbacks = cursor.fetchall()
    
    conn.close()
    
    return render_template("admin_dashboard.html", 
                           orders=orders, 
                           users=users_list,
                           feedbacks=feedbacks)



@app.route("/admin/manage_products")
@login_required
def manage_products():
    if not session.get('admin'): return redirect(url_for('login'))
    
    selected_brand = request.args.get('brand')
    selected_category = request.args.get('category')
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT DISTINCT brand FROM products")
    brands_list = [row['brand'] for row in cursor.fetchall() if row['brand']]
    
    cursor.execute("SELECT DISTINCT category FROM products")
    categories_list = [row['category'] for row in cursor.fetchall() if row['category']]
    
    query = "SELECT * FROM products WHERE 1=1"
    params = []
    
    if selected_brand:
        query += " AND brand = %s"
        params.append(selected_brand)
    
    if selected_category:
        query += " AND category = %s"
        params.append(selected_category)
        
    query += " ORDER BY id DESC"
    
    cursor.execute(query, tuple(params))
    products_data = cursor.fetchall()
    conn.close()
    
    return render_template("manage_products.html", 
                           products=products_data, 
                           brands=brands_list, 
                           categories=categories_list,
                           selected_brand=selected_brand,
                           selected_category=selected_category)

@app.route("/admin/product/update/<int:product_id>", methods=["GET", "POST"])
@login_required
def update_product(product_id):
    # Admin security check
    if not session.get('admin') and not current_user.is_admin:
        flash("Access denied!", "danger")
        return redirect(url_for('login'))

    conn = get_db_connection()
    cursor = conn.cursor()

    if request.method == "POST":
        # Form madhun data ghene
        name = request.form.get('name')
        image = request.form.get('image')
        price = request.form.get('price')
        brand = request.form.get('brand')
        category = request.form.get('category')
        subcategory = request.form.get('subcategory')
        description = request.form.get('description')

        try:
            # Database update query
            cursor.execute("""
                UPDATE products 
                SET name=%s, image=%s, price=%s, brand=%s, category=%s, subcategory=%s, description=%s 
                WHERE id=%s
            """, (name, image, price, brand, category, subcategory, description, product_id))
            
            conn.commit()
            flash("Product updated successfully!", "success")
        except Exception as e:
            conn.rollback()
            flash(f"Error updating product: {str(e)}", "danger")
        finally:
            conn.close()
        
        return redirect(url_for('manage_products'))

    # GET request: Form madhe dakhvanyasathi data ghene
    cursor.execute("SELECT * FROM products WHERE id=%s", (product_id,))
    product = cursor.fetchone()
    conn.close()

    if not product:
        flash("Product not found!", "danger")
        return redirect(url_for('manage_products'))

    return render_template("update_product.html", product=product)

@app.route("/admin/add_product", methods=["POST"])
def add_product():
    if not session.get('admin'): 
        return redirect(url_for('login'))
    
    # Form madhun data ghet ahot
    name = request.form.get('name')
    price = request.form.get('price')
    brand = request.form.get('brand')
    image = request.form.get('image')
    category = request.form.get('category')
    subcategory = request.form.get('subcategory')
    description = request.form.get('description')
    quantity = request.form.get('quantity') # <--- Qty field navin add kela

    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Query madhe 'quantity' ani tyachi value (%s) add keli ahe
    sql = """
        INSERT INTO products (name, price, brand, image, category, subcategory, description, quantity) 
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """
    cursor.execute(sql, (name, price, brand, image, category, subcategory, description, quantity))
    
    conn.commit()
    conn.close()
    flash("Product Added Successfully!", "success")
    return redirect(url_for('admin_dashboard'))

@app.route("/admin/delete_product/<int:product_id>", methods=["POST"])
@login_required
def delete_product(product_id):
    if not session.get('admin'): return redirect(url_for('login'))
    conn = get_db_connection(); cursor = conn.cursor()
    cursor.execute("DELETE FROM products WHERE id=%s", (product_id,))
    conn.commit(); conn.close()
    return redirect(url_for('manage_products'))

@app.route("/admin/view_order/<int:order_id>")
@login_required
def view_order(order_id):
    if not session.get('admin'): 
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM orders WHERE id=%s", (order_id,))
    order = cursor.fetchone()
    
    cursor.execute("""
        SELECT p.name, p.image, oi.price, oi.quantity, (oi.price * oi.quantity) as subtotal 
        FROM order_items oi 
        JOIN products p ON oi.product_id = p.id 
        WHERE oi.order_id=%s
    """, (order_id,))
    items = cursor.fetchall()
    
    conn.close()
    
    if order:
        return render_template("view_order.html", order=order, items=items)
    else:
        flash("Order not found!", "danger")
        return redirect(url_for('admin_dashboard'))
    # --- ADMIN FUNCTIONS ---

@app.route("/search")
def search():
    query = request.args.get('q', '').strip()
    
    if not query:
        return redirect(url_for('product'))
        
    conn = get_db_connection()
    try:
        cursor = conn.cursor(dictionary=True)
    except:
        cursor = conn.cursor() 
    
    search_term = f"%{query}%"
    sql = "SELECT * FROM products WHERE name LIKE %s OR brand LIKE %s"
    cursor.execute(sql, (search_term, search_term))
    
    rows = cursor.fetchall()
    results = []

    for row in rows:
        if isinstance(row, dict):
            results.append(row)
        else:
            results.append({
                'id': row[0],
                'name': row[1],
                'price': row[2],
                'image': row[3],
                'brand': row[4]
            })
    
    cursor.close()
    conn.close()
    
    return render_template("search_results.html", products=results, query=query)

if __name__ == "__main__":
    app.run(debug=True)
