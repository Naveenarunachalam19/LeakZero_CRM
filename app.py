from flask import Flask, render_template, request, redirect
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///crm.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ---------------- MODELS ---------------- #

class Customer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50))
    email = db.Column(db.String(50))
    phone = db.Column(db.String(15))

class Lead(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer)
    source = db.Column(db.String(30))
    status = db.Column(db.String(20))  # New / Converted

class Sale(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer)
    amount = db.Column(db.Float)

# ---------------- ROUTES ---------------- #

@app.route('/')
def index():
    total_leads = Lead.query.count()
    converted = Lead.query.filter_by(status='Converted').count()
    rate = (converted / total_leads * 100) if total_leads else 0
    return render_template('index.html', rate=round(rate, 2))

@app.route('/customers', methods=['GET', 'POST'])
def customers():
    if request.method == 'POST':
        c = Customer(
            name=request.form['name'],
            email=request.form['email'],
            phone=request.form['phone']
        )
        db.session.add(c)
        db.session.commit()
        return redirect('/customers')

    return render_template('customers.html', customers=Customer.query.all())

@app.route('/leads', methods=['GET', 'POST'])
def leads():
    if request.method == 'POST':
        l = Lead(
            customer_id=request.form['customer_id'],
            source=request.form['source'],
            status='New'
        )
        db.session.add(l)
        db.session.commit()
        return redirect('/leads')

    return render_template('leads.html', leads=Lead.query.all())

@app.route('/convert/<int:lead_id>')
def convert_lead(lead_id):
    lead = Lead.query.get(lead_id)
    lead.status = 'Converted'
    sale = Sale(customer_id=lead.customer_id, amount=5000)
    db.session.add(sale)
    db.session.commit()
    return redirect('/leads')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
