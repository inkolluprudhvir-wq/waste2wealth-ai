from flask import Flask, render_template, request, redirect, url_for, jsonify, flash
import sqlite3, os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'waste2wealth.db')
app = Flask(__name__)
app.secret_key = 'change-this-secret-key'

WASTE_GUIDE = {
    'Plastic': {'action':'Sort by resin type and send clean material to a registered recycler.', 'route':'Recycle / upcycle', 'rate':18, 'impact':1.8, 'confidence':'High'},
    'Paper': {'action':'Keep dry and uncontaminated; send for paper pulping or reuse as packaging.', 'route':'Reuse / recycle', 'rate':8, 'impact':1.2, 'confidence':'High'},
    'Metal': {'action':'Separate ferrous and non-ferrous metals; send to an authorized scrap recycler.', 'route':'Recycle', 'rate':32, 'impact':2.5, 'confidence':'High'},
    'Organic': {'action':'Convert food and garden waste into compost or biogas; avoid mixing with plastics.', 'route':'Compost / biogas', 'rate':3, 'impact':0.9, 'confidence':'High'},
    'Glass': {'action':'Separate by colour where possible and route to a glass recycler or reuse centre.', 'route':'Reuse / recycle', 'rate':2, 'impact':0.7, 'confidence':'Medium'},
    'E-waste': {'action':'Do not dismantle or mix with general waste. Hand over to an authorized e-waste collection centre.', 'route':'Authorized recovery', 'rate':45, 'impact':3.0, 'confidence':'Medium'},
    'Textile': {'action':'Check for repair, resale, donation, fibre recovery or upcycling before disposal.', 'route':'Reuse / upcycle', 'rate':10, 'impact':1.0, 'confidence':'Medium'},
}

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as conn:
        conn.execute('''CREATE TABLE IF NOT EXISTS waste_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            waste_type TEXT NOT NULL,
            quantity REAL NOT NULL,
            condition TEXT NOT NULL,
            source TEXT NOT NULL,
            location TEXT,
            notes TEXT,
            created_at TEXT NOT NULL
        )''')
        count = conn.execute('SELECT COUNT(*) FROM waste_records').fetchone()[0]
        if count == 0:
            demo = [
                ('Plastic', 24, 'Clean', 'College', 'Vijayawada', 'PET bottles collected after an event'),
                ('Organic', 38, 'Mixed', 'Market', 'Vijayawada', 'Fruit and vegetable scraps'),
                ('Paper', 16, 'Clean', 'Office', 'Guntur', 'Cardboard and paper'),
                ('Metal', 7, 'Clean', 'Workshop', 'Guntur', 'Aluminium and steel scrap'),
            ]
            for row in demo:
                conn.execute('INSERT INTO waste_records (waste_type,quantity,condition,source,location,notes,created_at) VALUES (?,?,?,?,?,?,?)', (*row, datetime.now().isoformat(timespec='minutes')))

@app.route('/')
def index():
    with db() as conn:
        records = conn.execute('SELECT * FROM waste_records ORDER BY id DESC LIMIT 8').fetchall()
        totals = conn.execute('SELECT COUNT(*) AS records, COALESCE(SUM(quantity),0) AS kg FROM waste_records').fetchone()
        by_type = conn.execute('SELECT waste_type, SUM(quantity) AS kg FROM waste_records GROUP BY waste_type ORDER BY kg DESC').fetchall()
    estimated_value = sum(float(r['kg']) * WASTE_GUIDE.get(r['waste_type'], {}).get('rate', 0) for r in by_type)
    impact = sum(float(r['kg']) * WASTE_GUIDE.get(r['waste_type'], {}).get('impact', 0) for r in by_type)
    return render_template('index.html', records=records, totals=totals, by_type=by_type,
                           estimated_value=estimated_value, impact=impact, guide=WASTE_GUIDE)

@app.route('/add', methods=['POST'])
def add_record():
    waste_type = request.form.get('waste_type', '')
    try:
        quantity = float(request.form.get('quantity', '0'))
    except ValueError:
        quantity = 0
    condition = request.form.get('condition', 'Clean')
    source = request.form.get('source', 'Other')
    location = request.form.get('location', '').strip()
    notes = request.form.get('notes', '').strip()
    if waste_type not in WASTE_GUIDE or quantity <= 0:
        flash('Please select a waste type and enter a quantity greater than zero.', 'error')
        return redirect(url_for('index'))
    with db() as conn:
        conn.execute('INSERT INTO waste_records (waste_type,quantity,condition,source,location,notes,created_at) VALUES (?,?,?,?,?,?,?)',
                     (waste_type, quantity, condition, source, location, notes, datetime.now().isoformat(timespec='minutes')))
    flash('Waste record added. Your circularity recommendation is ready.', 'success')
    return redirect(url_for('index'))

@app.route('/recommend', methods=['POST'])
def recommend():
    data = request.get_json(silent=True) or {}
    waste_type = data.get('waste_type')
    condition = data.get('condition', 'Clean')
    try:
        quantity = float(data.get('quantity') or 0)
    except (TypeError, ValueError):
        quantity = 0
    if waste_type not in WASTE_GUIDE or quantity <= 0:
        return jsonify({'error':'Choose a waste type and enter a valid quantity.'}), 400
    if condition not in ('Clean', 'Dirty', 'Mixed'):
        return jsonify({'error':'Choose Clean, Dirty or Mixed condition.'}), 400

    item = WASTE_GUIDE[waste_type]
    route, action, confidence = item['route'], item['action'], item['confidence']
    value_factor = {'Clean': 1.0, 'Dirty': 0.65, 'Mixed': 0.45}[condition]
    impact_factor = {'Clean': 1.0, 'Dirty': 0.70, 'Mixed': 0.50}[condition]

    if waste_type == 'E-waste':
        route = 'Authorized recovery'
        action = 'Keep items intact. Do not dismantle or mix with general waste; hand them to an authorized e-waste collection centre.'
        if condition != 'Clean':
            action += ' Keep the batch separate and ask the authorized centre how to handle contaminated items.'
            confidence = 'Medium'
    elif waste_type == 'Organic':
        if condition == 'Clean':
            route, action = 'Compost / biogas', 'Keep food and garden waste separate from plastics; send it for composting or biogas processing.'
        elif condition == 'Dirty':
            route, action = 'Screen, then compost / biogas', 'Remove non-organic contaminants first. Use only suitable organic material for composting or biogas.'
        else:
            route, action = 'Segregate, then compost / biogas', 'Separate organic matter from plastics, glass and other contaminants before composting or biogas processing.'
            confidence = 'Medium'
    elif condition == 'Dirty':
        route = 'Clean / prepare, then ' + item['route'].lower()
        action = 'Keep this batch separate. Clean or prepare the material where safe and practical, then ' + item['action'][0].lower() + item['action'][1:]
        confidence = 'Medium'
    elif condition == 'Mixed':
        route = 'Segregate, then ' + item['route'].lower()
        action = 'Separate this mixed batch by material/resin type first. Remove contaminants where safe, then ' + item['action'][0].lower() + item['action'][1:]
        confidence = 'Medium'

    base_value = quantity * item['rate']
    return jsonify({
        'route': route, 'action': action,
        'estimated_value': round(base_value * value_factor, 2),
        'impact_score': round(quantity * item['impact'] * impact_factor, 1),
        'confidence': confidence, 'condition': condition,
        'basis': f'Illustrative rule-based estimate for {quantity:g} kg of {waste_type.lower()} waste in {condition.lower()} condition. Condition adjustment: {value_factor:.0%} of clean-material indicative value. Verify rates with local authorized recyclers.'
    })

@app.route('/delete/<int:record_id>', methods=['POST'])
def delete_record(record_id):
    with db() as conn:
        conn.execute('DELETE FROM waste_records WHERE id = ?', (record_id,))
    flash('Record deleted.', 'success')
    return redirect(url_for('index'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
