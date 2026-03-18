from flask import Flask, render_template, request, redirect, url_for, flash
import pandas as pd
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import numpy as np
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from flask_bcrypt import Bcrypt
from datetime import datetime
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_super_secret_key_here' # In production, use os.environ.get()
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///ml_tracker.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'info'

# --- Database Models ---
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(60), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    records = db.relationship('History', backref='student', lazy=True)

class History(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    study_hours = db.Column(db.Float, nullable=False)
    sleep_hours = db.Column(db.Float, nullable=False)
    attendance = db.Column(db.Float, nullable=False)
    phone_usage = db.Column(db.Float, nullable=False)
    cgpa = db.Column(db.Float, nullable=False)
    model_used = db.Column(db.String(50), nullable=False)
    predicted_result = db.Column(db.String(50), nullable=False)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Dynamically train models on startup instead of using .pkl files
print("Training models in memory...")
df = pd.read_csv('demodataset.csv')
X = df[['Study_Hours', 'Sleep_Hours', 'Attendance', 'Phone_Usage_Hours', 'CGPA(Till Sem)']]
y = df['Performance_Label']

le = LabelEncoder()
y_encoded = le.fit_transform(y)

# Train Decision Tree
dt_model = DecisionTreeClassifier(random_state=42)
dt_model.fit(X, y_encoded)

# Train Random Forest
rf_model = RandomForestClassifier(n_estimators=100, random_state=42)
rf_model.fit(X, y_encoded)
print("Models trained successfully!")

with app.app_context():
    db.create_all()

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        
        user_exists = User.query.filter_by(email=email).first()
        if user_exists:
            flash('Email already registered.', 'danger')
            return redirect(url_for('register'))
            
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        user = User(name=name, email=email, password_hash=hashed_password)
        db.session.add(user)
        db.session.commit()
        flash('Your account has been created! You can now log in.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        if user and bcrypt.check_password_hash(user.password_hash, password):
            login_user(user, remember=True)
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('home'))
        else:
            flash('Login Unsuccessful. Please check email and password', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/')
@login_required
def home():
    return render_template('dashboard.html', 
                           study_hours='', 
                           sleep_hours='', 
                           attendance='', 
                           phone_usage='', 
                           cgpa='', 
                           model_choice='decision_tree')

@app.route('/predict', methods=['POST'])
@login_required
def predict():
    if request.method == 'POST':
        study_hours = float(request.form['study_hours'])
        sleep_hours = float(request.form['sleep_hours'])
        attendance = float(request.form['attendance'])
        phone_usage = float(request.form['phone_usage'])
        cgpa = float(request.form['cgpa'])
        model_choice = request.form['model_choice']

        features = np.array([[study_hours, sleep_hours, attendance, phone_usage, cgpa]])

        if model_choice == 'decision_tree':
            prediction = dt_model.predict(features)
        else:
            prediction = rf_model.predict(features)

        result_label = le.inverse_transform(prediction)[0]

        # Save to Database
        record = History(
            user_id=current_user.id,
            study_hours=study_hours,
            sleep_hours=sleep_hours,
            attendance=attendance,
            phone_usage=phone_usage,
            cgpa=cgpa,
            model_used=model_choice,
            predicted_result=result_label
        )
        db.session.add(record)
        db.session.commit()

        return render_template('dashboard.html', 
                               prediction_text=f'Predicted Performance: {result_label}', 
                               result_class=result_label.lower(),
                               study_hours=study_hours,
                               sleep_hours=sleep_hours,
                               attendance=attendance,
                               phone_usage=phone_usage,
                               cgpa=cgpa,
                               model_choice=model_choice)

@app.route('/history')
@login_required
def history():
    user_records = History.query.filter_by(user_id=current_user.id).order_by(History.timestamp.desc()).all()
    return render_template('history.html', records=user_records)

@app.route('/profile')
@login_required
def profile():
    latest_record = History.query.filter_by(user_id=current_user.id).order_by(History.timestamp.desc()).first()
    total_predictions = History.query.filter_by(user_id=current_user.id).count()
    return render_template('profile.html', user=current_user, latest=latest_record, total=total_predictions)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
