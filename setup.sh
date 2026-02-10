#!/bin/bash

# E-Commerce AI Platform Setup Script
# This script automates the setup process for development

set -e  # Exit on error

echo "=========================================="
echo "E-Commerce AI Platform Setup"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python --version 2>&1 | awk '{print $2}')
required_version="3.11"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "Error: Python $required_version or higher is required"
    echo "Current version: $python_version"
    exit 1
fi
echo "✓ Python $python_version detected"
echo ""

# Create virtual environment
echo "Creating virtual environment..."
if [ ! -d "venv" ]; then
    python -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate || source venv/Scripts/activate
echo "✓ Virtual environment activated"
echo ""

# Install dependencies
echo "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt
echo "✓ Dependencies installed"
echo ""

# Compile Cython extensions
echo "Compiling Cython extensions..."
cd store/recommendation
python setup.py build_ext --inplace
cd ../..
echo "✓ Cython extensions compiled"
echo ""

# Create necessary directories
echo "Creating directories..."
mkdir -p media/products
mkdir -p staticfiles
mkdir -p logs
echo "✓ Directories created"
echo ""

# Run migrations
echo "Running database migrations..."
python manage.py makemigrations
python manage.py migrate
echo "✓ Migrations completed"
echo ""

# Create superuser
echo "Creating superuser..."
echo "Please enter superuser credentials:"
python manage.py createsuperuser
echo "✓ Superuser created"
echo ""

# Generate sample data
echo "Generating sample data..."
python manage.py generate_sample_data --users 50 --products 100 --interactions 500
echo "✓ Sample data generated"
echo ""

# Collect static files
echo "Collecting static files..."
python manage.py collectstatic --noinput
echo "✓ Static files collected"
echo ""

# Run benchmark
echo "Running Cython benchmark..."
python manage.py benchmark_cython
echo ""

# Final message
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "To start the development server:"
echo "  python manage.py runserver"
echo ""
echo "To start Redis (if installed):"
echo "  redis-server"
echo ""
echo "To start Celery worker:"
echo "  celery -A ecommerce_ai worker -l info"
echo ""
echo "Access the application at:"
echo "  http://localhost:8000"
echo ""
echo "Admin panel:"
echo "  http://localhost:8000/admin"
echo ""
echo "=========================================="
