# MentorMint

MentorMint is a full-stack web application built with Django that helps students connect with mentors. Users can browse mentor profiles, explore available courses, book mentoring sessions, exchange messages, and leave reviews after completing sessions.

This project was created to strengthen my full-stack development skills while learning how to build a real-world web application with authentication, database relationships, and user role management.

---

## Features

- Create an account and log in securely
- Separate roles for students and mentors
- Browse mentor profiles and available courses
- Book mentoring sessions
- Send and receive messages
- Leave reviews and ratings after sessions
- Responsive interface for desktop and mobile devices

---

## Tech Stack

**Backend**
- Python
- Django

**Frontend**
- HTML
- CSS
- JavaScript

**Database**
- MySQL

**Tools**
- Git
- GitHub
- VS Code

---

## Screenshots

### Home Page
![Home](screenshots/home.png)

### Dashboard
![Dashboard](screenshots/dashboard.png)

### Mentor Profile
![Mentor Profile](screenshots/mentor.png)

---

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/Datmfer/mentor_mintfinal.git
```

### 2. Navigate to the project

```bash
cd mentor_mintfinal
```

### 3. Create and activate a virtual environment

**Windows**

```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/macOS**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 4. Install the required packages

```bash
pip install -r requirements.txt
```

### 5. Configure the database

Create a MySQL database and update the database settings in `settings.py` with your own credentials.

### 6. Apply migrations

```bash
python manage.py migrate
```

### 7. Start the development server

```bash
python manage.py runserver
```

Open your browser and visit:

```
http://127.0.0.1:8000/
```

---

## Project Structure

```
MentorMint/
├── core/
├── mentormint/
├── scripts/
├── static/
├── templates/
├── manage.py
├── requirements.txt
└── README.md
```

---

## What I Learned

Building MentorMint helped me gain practical experience with:

- Django authentication and authorization
- Designing relational databases using Django ORM
- Building reusable templates
- Handling user roles and permissions
- Working with Git and GitHub for version control
- Organizing a full-stack Django project

---

## Future Improvements

Some features I'd like to add in the future include:

- Video meeting integration
- Email verification
- Password reset via email
- Real-time messaging
- Payment gateway integration
- REST API with Django REST Framework
- Mobile-friendly improvements

---

## Author

**Deepak Jarga Magar**

- GitHub: https://github.com/Datmfer
- LinkedIn: https://www.linkedin.com/in/deepak-jarga-magar-785072242/