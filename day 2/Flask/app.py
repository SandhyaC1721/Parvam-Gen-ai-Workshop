from flask import Flask, render_template, redirect, url_for, request
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# ---------- MODELS ----------
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50))
    password = db.Column(db.String(50))

class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    amount = db.Column(db.Float)
    category = db.Column(db.String(50))
    date = db.Column(db.String(20))
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ---------- ROUTES ----------

@app.route('/', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username'],
                                    password=request.form['password']).first()
        if user:
            login_user(user)
            return redirect('/dashboard')
    return render_template('login.html')

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        user = User(username=request.form['username'],
                    password=request.form['password'])
        db.session.add(user)
        db.session.commit()
        return redirect('/')
    return render_template('register.html')

@app.route('/dashboard')
@login_required
def dashboard():
    expenses = Expense.query.filter_by(user_id=current_user.id).all()
    total = sum(e.amount for e in expenses)
    return render_template('dashboard.html', expenses=expenses, total=total)

@app.route('/add', methods=['GET','POST'])
@login_required
def add():
    if request.method == 'POST':
        exp = Expense(
            amount=request.form['amount'],
            category=request.form['category'],
            date=request.form['date'],
            user_id=current_user.id
        )
        db.session.add(exp)
        db.session.commit()
        return redirect('/dashboard')
    return render_template('add.html')

@app.route('/edit/<int:id>', methods=['GET','POST'])
@login_required
def edit(id):
    exp = Expense.query.get(id)
    if request.method == 'POST':
        exp.amount = request.form['amount']
        exp.category = request.form['category']
        exp.date = request.form['date']
        db.session.commit()
        return redirect('/dashboard')
    return render_template('edit.html', exp=exp)

@app.route('/delete/<int:id>')
@login_required
def delete(id):
    exp = Expense.query.get(id)
    db.session.delete(exp)
    db.session.commit()
    return redirect('/dashboard')

@app.route('/logout')
def logout():
    logout_user()
    return redirect('/')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
