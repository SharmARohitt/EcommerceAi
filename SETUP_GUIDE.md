# 🚀 E-Commerce AI Platform - Complete Setup Guide

**Welcome!** This guide will help you set up and run the E-Commerce AI Platform on your machine.

---

## 📋 Table of Contents

1. [Prerequisites](#prerequisites)
2. [Quick Start (5 Minutes)](#quick-start)
3. [Detailed Setup Instructions](#detailed-setup-instructions)
4. [Verification](#verification)
5. [Troubleshooting](#troubleshooting)
6. [Optional Enhancements](#optional-enhancements)

---

## 📦 Prerequisites

### Required Software

1. **Python 3.11 or higher**
   - Download: https://www.python.org/downloads/
   - During installation, check "Add Python to PATH"
   - Verify: `python --version`

2. **pip (Python Package Manager)**
   - Usually comes with Python
   - Verify: `pip --version`

3. **Git** (to clone the repository)
   - Download: https://git-scm.com/downloads
   - Verify: `git --version`

### System Requirements

- **OS:** Windows, macOS, or Linux
- **RAM:** 4GB minimum (8GB recommended)
- **Disk Space:** 500MB free space
- **Internet:** Required for initial setup

---

## 🚀 Quick Start (5 Minutes)

### For Windows Users

```cmd
# 1. Clone the repository
git clone <repository-url>
cd ecommerce_ai

# 2. Create virtual environment
python -m venv venv
venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Setup database
python manage.py migrate

# 5. Create admin user
python manage.py createsuperuser
# Enter username: admin
# Enter email: admin@example.com
# Enter password: admin123 (or your choice)

# 6. Generate sample data
python manage.py generate_sample_data --users 20 --products 50 --interactions 200

# 7. Run the server
python manage.py runserver

# 8. Open browser
# Visit: http://127.0.0.1:8000/
```

### For macOS/Linux Users

```bash
# 1. Clone the repository
git clone <repository-url>
cd ecommerce_ai

# 2. Create virtual environment
python3 -m venv venv
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Setup database
python manage.py migrate

# 5. Create admin user
python manage.py createsuperuser
# Enter username: admin
# Enter email: admin@example.com
# Enter password: admin123 (or your choice)

# 6. Generate sample data
python manage.py generate_sample_data --users 20 --products 50 --interactions 200

# 7. Run the server
python manage.py runserver

# 8. Open browser
# Visit: http://127.0.0.1:8000/
```

**That's it!** Your E-Commerce AI Platform should now be running! 🎉

---

## 📖 Detailed Setup Instructions

### Step 1: Clone the Repository

```bash
# Using HTTPS
git clone https://github.com/yourusername/ecommerce_ai.git

# OR using SSH
git clone git@github.com:yourusername/ecommerce_ai.git

# Navigate to project directory
cd ecommerce_ai
```

### Step 2: Create Virtual Environment

**Why?** Isolates project dependencies from your system Python.

**Windows:**
```cmd
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Verify:** Your terminal should show `(venv)` at the beginning of the line.

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

**What gets installed:**
- Django 4.2.28 (Web framework)
- NumPy (Numerical computing)
- Pandas (Data manipulation)
- Scikit-learn (Machine learning)
- Pillow (Image processing)
- Cython (Performance optimization - optional)
- Redis & Celery (Caching & background tasks - optional)

**Expected time:** 2-3 minutes

### Step 4: Create Required Directories

```bash
# Windows
mkdir static
mkdir media\products
mkdir logs

# macOS/Linux
mkdir -p static
mkdir -p media/products
mkdir -p logs
```

### Step 5: Database Setup

```bash
# Create database tables
python manage.py migrate
```

**What happens:**
- Creates SQLite database (db.sqlite3)
- Sets up all required tables
- Applies all migrations

**Expected output:** "Applying migrations... OK"

### Step 6: Create Superuser (Admin)

```bash
python manage.py createsuperuser
```

**You'll be prompted for:**
- Username: `admin` (or your choice)
- Email: `admin@example.com` (or your choice)
- Password: `admin123` (or your choice - must be strong)
- Password confirmation: (same as above)

**Note:** Remember these credentials - you'll need them to access the admin panel!

### Step 7: Generate Sample Data

```bash
python manage.py generate_sample_data --users 20 --products 50 --interactions 200
```

**What gets created:**
- 20 test users (user1, user2, ... user20)
- 50 products with auto-generated images
- 6 categories (Electronics, Clothing, Books, etc.)
- 200 user interactions (for ML recommendations)
- 50+ product reviews

**Expected time:** 30-60 seconds

**Note:** All test users have password: `password123`

### Step 8: Verify Setup (Optional but Recommended)

```bash
python validate_setup.py
```

**Expected output:**
- Database: PASS
- Recommendation Engine: PASS
- URLs: PASS
- Templates: PASS
- Static Files: PASS

### Step 9: Run the Development Server

```bash
python manage.py runserver
```

**Expected output:**
```
Starting development server at http://127.0.0.1:8000/
Quit the server with CTRL-BREAK (Windows) or CTRL-C (Mac/Linux)
```

### Step 10: Access the Application

Open your web browser and visit:

**Main Site:**
```
http://127.0.0.1:8000/
```

**Admin Panel:**
```
http://127.0.0.1:8000/admin/
Login with your superuser credentials
```

---

## ✅ Verification

### Check if Everything Works

1. **Home Page**
   - Visit: http://127.0.0.1:8000/
   - Should see: Featured products with images

2. **Product Catalog**
   - Visit: http://127.0.0.1:8000/products/
   - Should see: 50 products with colorful images

3. **Login**
   - Visit: http://127.0.0.1:8000/login/
   - Login as: user1 / password123
   - Should see: Personalized recommendations on home page

4. **Add to Cart**
   - Click any product
   - Click "Add to Cart"
   - Should see: Success message and cart badge updates

5. **Admin Panel**
   - Visit: http://127.0.0.1:8000/admin/
   - Login with your superuser credentials
   - Should see: Django admin interface

### Run Tests

```bash
python manage.py test
```

**Expected:** All tests should pass (14/14)

---

## 🔧 Troubleshooting

### Problem: "python: command not found"

**Solution:**
- Windows: Use `py` instead of `python`
- macOS/Linux: Use `python3` instead of `python`
- Or reinstall Python and check "Add to PATH"

### Problem: "pip: command not found"

**Solution:**
```bash
# Windows
python -m pip install --upgrade pip

# macOS/Linux
python3 -m pip install --upgrade pip
```

### Problem: "Permission denied" errors

**Solution:**
```bash
# macOS/Linux - add sudo
sudo python manage.py migrate

# Or change ownership
sudo chown -R $USER:$USER .
```

### Problem: Port 8000 already in use

**Solution:**
```bash
# Use a different port
python manage.py runserver 8080

# Or find and kill the process using port 8000
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# macOS/Linux
lsof -ti:8000 | xargs kill -9
```

### Problem: "ModuleNotFoundError"

**Solution:**
```bash
# Make sure virtual environment is activated
# You should see (venv) in your terminal

# Reinstall dependencies
pip install -r requirements.txt
```

### Problem: Database errors

**Solution:**
```bash
# Delete database and start fresh
# Windows
del db.sqlite3
# macOS/Linux
rm db.sqlite3

# Recreate database
python manage.py migrate
python manage.py createsuperuser
python manage.py generate_sample_data
```

### Problem: Images not loading

**Solution:**
```bash
# Make sure media directory exists
mkdir media/products

# Regenerate sample data
python manage.py generate_sample_data --users 20 --products 50
```

### Problem: "Cython module not available" warning

**Solution:**
This is **NOT an error**! The system works perfectly with pure Python fallback.

**To compile Cython (optional):**
1. Install Visual C++ Build Tools (Windows)
2. Run: `cd store/recommendation && python setup.py build_ext --inplace`

---

## 🎯 What You Should See

### Home Page
- Hero section with welcome message
- Personalized recommendations (if logged in)
- Featured products with images
- Navigation menu

### Product Catalog
- Grid of products with images
- Category filter
- Search bar
- Sorting options
- Pagination

### Product Detail
- Large product image
- Product information
- Add to cart button
- Recommended products below
- Customer reviews

### Shopping Cart
- List of items
- Quantity controls
- Remove button
- Total price
- Checkout button

### Admin Panel
- Product management
- User management
- Order management
- Category management
- Analytics

---

## 🚀 Optional Enhancements

### 1. Enable Redis Caching (Optional)

**Benefits:** Faster recommendations, better performance

**Setup:**

**Windows:**
```bash
# Download Redis for Windows
# https://github.com/microsoftarchive/redis/releases
# Install and run redis-server.exe
```

**macOS:**
```bash
brew install redis
redis-server
```

**Linux:**
```bash
sudo apt install redis-server
sudo systemctl start redis
```

**Verify:** System will automatically use Redis when available

### 2. Compile Cython (Optional)

**Benefits:** 15-20x faster recommendations (5.4s → 0.3s)

**Requirements:**
- Windows: Visual C++ Build Tools
- macOS: Xcode Command Line Tools
- Linux: gcc

**Setup:**
```bash
cd store/recommendation
python setup.py build_ext --inplace
cd ../..
```

**Verify:** Run `python manage.py benchmark_cython`

### 3. Enable Celery Background Tasks (Optional)

**Benefits:** Background processing, async tasks

**Setup:**
```bash
# Terminal 1: Run Redis
redis-server

# Terminal 2: Run Celery worker
celery -A ecommerce_ai worker -l info

# Terminal 3: Run Django server
python manage.py runserver
```

---

## 📚 Additional Resources

### Documentation Files

- **README.md** - Quick overview
- **ARCHITECTURE.md** - System architecture
- **DEPLOYMENT.md** - Production deployment
- **PERFORMANCE_ANALYSIS.md** - Performance benchmarks
- **QUICK_REFERENCE.md** - Common commands
- **ERROR_CHECK_REPORT.md** - Error analysis

### Useful Commands

```bash
# Create new superuser
python manage.py createsuperuser

# Generate more sample data
python manage.py generate_sample_data --users 50 --products 100

# Run tests
python manage.py test

# Check for issues
python manage.py check

# Collect static files (for production)
python manage.py collectstatic

# Access Django shell
python manage.py shell

# View database
python manage.py dbshell
```

### Default Credentials

**Admin:**
- URL: http://127.0.0.1:8000/admin/
- Username: admin
- Password: (what you set during createsuperuser)

**Test Users:**
- Username: user1, user2, ... user20
- Password: password123

---

## 🎓 Project Structure

```
ecommerce_ai/
├── manage.py                    # Django management script
├── requirements.txt             # Python dependencies
├── db.sqlite3                   # Database (created after migrate)
│
├── ecommerce_ai/               # Django project settings
│   ├── settings.py             # Configuration
│   ├── urls.py                 # Root URL routing
│   └── wsgi.py                 # WSGI application
│
├── store/                      # Main application
│   ├── models.py               # Database models
│   ├── views.py                # View logic
│   ├── urls.py                 # URL routing
│   ├── admin.py                # Admin configuration
│   ├── recommendation/         # ML recommendation engine
│   │   ├── engine.py          # Python layer
│   │   ├── cython_fallback.py # Pure Python fallback
│   │   └── recommendation_engine.pyx  # Cython (optional)
│   ├── templates/              # HTML templates
│   └── management/commands/    # Custom commands
│
├── media/                      # User-uploaded files
│   └── products/              # Product images
│
├── static/                     # Static files (CSS, JS)
└── logs/                       # Application logs
```

---

## 🆘 Getting Help

### If You're Stuck

1. **Check the logs:**
   - Look at terminal output
   - Check `logs/` directory

2. **Run validation:**
   ```bash
   python validate_setup.py
   ```

3. **Check documentation:**
   - Read ERROR_CHECK_REPORT.md
   - Read TROUBLESHOOTING section above

4. **Common issues:**
   - Virtual environment not activated
   - Wrong Python version
   - Missing dependencies
   - Port already in use

### Contact

- Check project documentation
- Review error messages carefully
- Search for similar issues online

---

## ✅ Success Checklist

Before you start using the platform, verify:

- [ ] Python 3.11+ installed
- [ ] Virtual environment created and activated
- [ ] All dependencies installed
- [ ] Database migrated successfully
- [ ] Superuser created
- [ ] Sample data generated
- [ ] Server running without errors
- [ ] Can access http://127.0.0.1:8000/
- [ ] Can see products with images
- [ ] Can login as test user
- [ ] Can add items to cart

---

## 🎉 You're All Set!

**Congratulations!** Your E-Commerce AI Platform is now running!

### What to Try Next

1. **Browse Products**
   - Visit: http://127.0.0.1:8000/products/

2. **Test Recommendations**
   - Login as user1
   - Like/dislike products
   - See recommendations update

3. **Make a Purchase**
   - Add items to cart
   - Go through checkout
   - View order history

4. **Explore Admin Panel**
   - Visit: http://127.0.0.1:8000/admin/
   - Manage products, users, orders

5. **Test ML Features**
   - Like products to train the model
   - See personalized recommendations
   - Watch recommendations improve

---

## 📞 Quick Reference

### Start the Server
```bash
# Activate virtual environment first!
python manage.py runserver
```

### Stop the Server
```
Press CTRL+C in the terminal
```

### Access URLs
- **Main Site:** http://127.0.0.1:8000/
- **Admin:** http://127.0.0.1:8000/admin/
- **Products:** http://127.0.0.1:8000/products/
- **Cart:** http://127.0.0.1:8000/cart/

### Test Credentials
- **Admin:** admin / (your password)
- **Users:** user1 / password123

---

**Happy coding!** 🚀

If you encounter any issues, refer to the Troubleshooting section or check the documentation files.

---

**Last Updated:** February 10, 2026  
**Version:** 1.0.0  
**Status:** Production Ready ✅
