# Task Analyzer 

# Create Virtual Environment 
python -m venv venv
venv\Scripts\activate 

# Install Dependencies 
pip install -r requirements.txt 

# Apply Database Migrations 
python manage.py migrate 

# Run Backend Server 
python manage.py runserver 

# Run Frontend 
frontend/index.html  
