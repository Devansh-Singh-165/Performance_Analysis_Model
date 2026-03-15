# Student Performance Prediction Web App

A Machine Learning web application built with Flask that predicts a student's performance based on their study habits and other academic metrics. It provides user authentication, allows users to choose between different ML models for predictions, and tracks their entire prediction history.

## 🚀 Key Features
- **User Authentication:** Secure registration and login functionality using Flask-Login and Flask-Bcrypt.
- **Machine Learning Predictions:** Users can choose which model to use directly from the dashboard to predict student performance.
- **Prediction History:** Keeps track of past predictions per user on a dedicated history page and profile section.
- **Dynamic Training:** The application automatically trains the models in-memory on startup for up-to-date performance.

## 🧠 Machine Learning Models
We utilized the following Scikit-Learn models for classification:
1. **Decision Tree Classifier:** A tree-structured model to predict the performance label based on input features (`dt_model`).
2. **Random Forest Classifier:** An ensemble learning method using 100 estimators to improve accuracy and control over-fitting (`rf_model`).

## 📊 Dataset
- **File:** `demodataset.csv`
- **Features Used:**
  - `Study_Hours`: Number of hours spent studying.
  - `Sleep_Hours`: Number of hours slept.
  - `Attendance`: Student's attendance percentage.
  - `Phone_Usage_Hours`: Number of hours spent on the phone.
  - `CGPA(Till Sem)`: Cumulative Grade Point Average up to the current semester.
- **Target:** `Performance_Label` (encoded using `LabelEncoder`).

## 🗄️ Database
- **Engine:** SQLite (`ml_tracker.db`)
- **ORM:** Flask-SQLAlchemy
- **Tables:**
  - `User`: Stores user details (`id`, `name`, `email`, `password_hash`, `created_at`).
  - `History`: Relational table to keep track of predictions (`user_id`, `study_hours`, `sleep_hours`, `attendance`, `phone_usage`, `cgpa`, `model_used`, `predicted_result`, `timestamp`).

## 🛠️ Tech Stack
- **Backend:** Python, Flask, Flask-SQLAlchemy, Flask-Login, Flask-Bcrypt, Werkzeug
- **Frontend:** HTML, Jinja2 Templates (Dashboard, Login, Register, Profile, History)
- **Machine Learning & Data Processing:** Scikit-Learn, Pandas, NumPy

## ⚙️ Steps to Clone and Run Locally

Follow these steps to set up the project on your local machine:

### 1. Clone the repository
```bash
# If you haven't yet, clone the project from git:
git clone <repository-url>

# Navigate into the project directory
cd ML
```

### 2. Create and Activate a Virtual Environment
It is highly recommended to use a virtual environment to manage dependencies.

**For Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**For macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Requirements
Install all necessary Python packages via `pip`.
```bash
pip install -r requirements.txt
```

### 4. Run the Application
Start the Flask development server.
```bash
python app.py
```
*(You will see a log displaying "Training models in memory... Models trained successfully!")*

### 5. Access the Web App
Open your web browser and navigate to:
```
http://127.0.0.1:5000/
```

From here, you can register a new account, log in, and start predicting student performance!
