from flask import Flask, render_template, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os
from models import db, Product, Location, ProductMovement
from forms import ProductForm, LocationForm, MovementForm

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///inventory.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY','devsecret')
db.init_app(app)

@app.before_first_request
def create_tables():
    db.create_all()

# Products
@app.route('/products')
def products():
    prods = Product.query.all()
    return render_template('products.html', products=prods)

@app.route('/product/add', methods=['GET','POST'])
def add_product():
    form = ProductForm()
    if form.validate_on_submit():
        p = Product(product_id=form.product_id.data, name=form.name.data)
        db.session.add(p); db.session.commit()
        flash('Product added.')
        return redirect(url_for('products'))
    return render_template('product_form.html', form=form, action='Add')

@app.route('/product/edit/<string:pid>', methods=['GET','POST'])
def edit_product(pid):
    p = Product.query.get_or_404(pid)
    form = ProductForm(obj=p)
    if form.validate_on_submit():
        p.name = form.name.data
        db.session.commit()
        flash('Product updated.')
        return redirect(url_for('products'))
    return render_template('product_form.html', form=form, action='Edit')

# Locations
@app.route('/locations')
def locations():
    locs = Location.query.all()
    return render_template('locations.html', locations=locs)

@app.route('/location/add', methods=['GET','POST'])
def add_location():
    form = LocationForm()
    if form.validate_on_submit():
        l = Location(location_id=form.location_id.data, name=form.name.data)
        db.session.add(l); db.session.commit()
        flash('Location added.')
        return redirect(url_for('locations'))
    return render_template('location_form.html', form=form, action='Add')

@app.route('/location/edit/<string:lid>', methods=['GET','POST'])
def edit_location(lid):
    l = Location.query.get_or_404(lid)
    form = LocationForm(obj=l)
    if form.validate_on_submit():
        l.name = form.name.data
        db.session.commit()
        flash('Location updated.')
        return redirect(url_for('locations'))
    return render_template('location_form.html', form=form, action='Edit')

# Movements
@app.route('/movements')
def movements():
    movs = ProductMovement.query.order_by(ProductMovement.timestamp.desc()).all()
    return render_template('movements.html', movements=movs)

@app.route('/movement/add', methods=['GET','POST'])
def add_movement():
    form = MovementForm()
    form.populate_choices()
    if form.validate_on_submit():
        mv = ProductMovement(
            movement_id=form.movement_id.data,
            timestamp=form.timestamp.data or datetime.utcnow(),
            from_location=form.from_location.data or None,
            to_location=form.to_location.data or None,
            product_id=form.product_id.data,
            qty=form.qty.data
        )
        db.session.add(mv); db.session.commit()
        flash('Movement recorded.')
        return redirect(url_for('movements'))
    return render_template('movement_form.html', form=form, action='Add')

# Report: balance per product per location
@app.route('/report')
def report():
    # Raw SQL to compute balance: sum(qty where to_location) - sum(qty where from_location)
    sql = """
    SELECT p.product_id, p.name as product_name, l.location_id, l.name as location_name,
      COALESCE(SUM(CASE WHEN pm.to_location = l.location_id THEN pm.qty ELSE 0 END),0)
    - COALESCE(SUM(CASE WHEN pm.from_location = l.location_id THEN pm.qty ELSE 0 END),0) as balance
    FROM product p CROSS JOIN location l
    LEFT JOIN product_movement pm ON pm.product_id = p.product_id
    GROUP BY p.product_id, l.location_id
    HAVING balance <> 0
    ORDER BY p.product_id, l.location_id;
    """
    res = db.session.execute(sql).fetchall()
    return render_template('report.html', rows=res)

@app.route('/')
def index():
    return redirect(url_for('products'))

if __name__ == '__main__':
    app.run(debug=True)

# ------------------------
# Morse Code Converter
# ------------------------
MORSE_CODE = {
    'A': '.-', 'B': '-...', 'C': '-.-.', 'D': '-..', 'E': '.', 'F': '..-.',
    'G': '--.', 'H': '....', 'I': '..', 'J': '.---', 'K': '-.-', 'L': '.-..',
    'M': '--', 'N': '-.', 'O': '---', 'P': '.--.', 'Q': '--.-', 'R': '.-.',
    'S': '...', 'T': '-', 'U': '..-', 'V': '...-', 'W': '.--', 'X': '-..-',
    'Y': '-.--', 'Z': '--..',
    '0': '-----', '1': '.----', '2': '..---', '3': '...--', '4': '....-',
    '5': '.....', '6': '-....', '7': '--...', '8': '---..', '9': '----.',
    '.': '.-.-.-', ',': '--..--', '?': '..--..', "'": '.----.', '!': '-.-.--',
    '/': '-..-.', '(': '-.--.', ')': '-.--.-', '&': '.-...', ':': '---...',
    ';': '-.-.-.', '=': '-...-', '+': '.-.-.', '-': '-....-', '_': '..--.-',
    '"': '.-..-.', '$': '...-..-', '@': '.--.-.'
}
INV_MORSE = {v: k for k, v in MORSE_CODE.items()}

def encode_morse(text: str) -> str:
    """Encode plain text to Morse code. Words separated by ' / ' and letters by space."""
    parts = []
    for word in text.split():
        letters = []
        for ch in word:
            up = ch.upper()
            code = MORSE_CODE.get(up)
            if code:
                letters.append(code)
            else:
                # unknown characters are preserved as '#'
                letters.append('#')
        parts.append(' '.join(letters))
    return ' / '.join(parts)

def decode_morse(code: str) -> str:
    """Decode Morse code into plain text. Words separated by '/' or ' / '."""
    words = []
    for w in code.split('/'):
        w = w.strip()
        if not w:
            continue
        letters = []
        for token in w.split():
            ch = INV_MORSE.get(token)
            if ch:
                letters.append(ch)
            else:
                letters.append('?')  # unknown token
        words.append(''.join(letters))
    return ' '.join(words)

from flask import jsonify, request

@app.route('/morse', methods=['GET', 'POST'])
def morse():
    result = None
    mode = request.values.get('mode', 'encode')
    input_text = request.values.get('text', '')
    if request.method == 'POST' or ('text' in request.values):
        if mode == 'encode':
            result = encode_morse(input_text)
        else:
            result = decode_morse(input_text)
    return render_template('morse.html', result=result, input_text=input_text, mode=mode)
