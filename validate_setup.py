#!/usr/bin/env python
"""
Validation script to verify the E-Commerce AI platform setup.
Run this after setup to ensure everything is working correctly.
"""
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce_ai.settings')
django.setup()

from django.contrib.auth.models import User
from store.models import Product, Category, UserInteraction
from store.recommendation.engine import get_engine, CYTHON_AVAILABLE
import time


class Colors:
    """ANSI color codes for terminal output."""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'
    BOLD = '\033[1m'


def print_header(text):
    """Print section header."""
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{text.center(60)}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.END}\n")


def print_success(text):
    """Print success message."""
    print(f"{Colors.GREEN}✓ {text}{Colors.END}")


def print_error(text):
    """Print error message."""
    print(f"{Colors.RED}✗ {text}{Colors.END}")


def print_warning(text):
    """Print warning message."""
    print(f"{Colors.YELLOW}⚠ {text}{Colors.END}")


def print_info(text):
    """Print info message."""
    print(f"{Colors.BLUE}ℹ {text}{Colors.END}")


def check_database():
    """Check database connectivity and data."""
    print_header("DATABASE VALIDATION")
    
    try:
        # Check models
        user_count = User.objects.count()
        category_count = Category.objects.count()
        product_count = Product.objects.count()
        interaction_count = UserInteraction.objects.count()
        
        print_success(f"Database connected successfully")
        print_info(f"Users: {user_count}")
        print_info(f"Categories: {category_count}")
        print_info(f"Products: {product_count}")
        print_info(f"Interactions: {interaction_count}")
        
        if user_count == 0:
            print_warning("No users found. Run: python manage.py createsuperuser")
        
        if product_count == 0:
            print_warning("No products found. Run: python manage.py generate_sample_data")
        
        return True
    except Exception as e:
        print_error(f"Database error: {e}")
        return False


def check_cython():
    """Check Cython compilation."""
    print_header("CYTHON VALIDATION")
    
    if CYTHON_AVAILABLE:
        print_success("Cython module loaded successfully")
        
        try:
            from store.recommendation import recommendation_engine
            import numpy as np
            
            # Test cosine similarity
            vec1 = np.array([1.0, 2.0, 3.0], dtype=np.float64)
            vec2 = np.array([4.0, 5.0, 6.0], dtype=np.float64)
            
            start = time.time()
            similarity = recommendation_engine.cosine_similarity_fast(vec1, vec2)
            elapsed = (time.time() - start) * 1000
            
            print_success(f"Cosine similarity test passed: {similarity:.4f}")
            print_info(f"Execution time: {elapsed:.4f}ms")
            
            return True
        except Exception as e:
            print_error(f"Cython test failed: {e}")
            return False
    else:
        print_error("Cython module not available")
        print_info("Run: cd store/recommendation && python setup.py build_ext --inplace")
        return False


def check_recommendation_engine():
    """Check recommendation engine."""
    print_header("RECOMMENDATION ENGINE VALIDATION")
    
    try:
        engine = get_engine()
        print_success("Recommendation engine initialized")
        
        # Check if we have data
        if UserInteraction.objects.count() == 0:
            print_warning("No interactions found. Recommendations will be limited.")
            return True
        
        # Build matrix
        print_info("Building interaction matrix...")
        start = time.time()
        matrix = engine.build_interaction_matrix()
        elapsed = (time.time() - start) * 1000
        
        if matrix.size > 0:
            print_success(f"Interaction matrix built: {matrix.shape}")
            print_info(f"Build time: {elapsed:.2f}ms")
            
            # Test recommendations
            user = User.objects.first()
            if user:
                print_info(f"Testing recommendations for user: {user.username}")
                start = time.time()
                recommendations = engine.get_hybrid_recommendations(user.id, 5)
                elapsed = (time.time() - start) * 1000
                
                print_success(f"Generated {len(recommendations)} recommendations")
                print_info(f"Recommendation time: {elapsed:.2f}ms")
                
                if recommendations:
                    products = Product.objects.filter(id__in=recommendations[:3])
                    print_info("Sample recommendations:")
                    for product in products:
                        print(f"  - {product.name} (${product.price})")
        else:
            print_warning("Interaction matrix is empty")
        
        return True
    except Exception as e:
        print_error(f"Recommendation engine error: {e}")
        import traceback
        traceback.print_exc()
        return False


def check_urls():
    """Check URL configuration."""
    print_header("URL CONFIGURATION VALIDATION")
    
    try:
        from django.urls import reverse
        
        urls_to_check = [
            ('store:home', {}),
            ('store:product_list', {}),
            ('store:login', {}),
            ('store:register', {}),
        ]
        
        for url_name, kwargs in urls_to_check:
            try:
                url = reverse(url_name, kwargs=kwargs)
                print_success(f"{url_name}: {url}")
            except Exception as e:
                print_error(f"{url_name}: {e}")
        
        return True
    except Exception as e:
        print_error(f"URL configuration error: {e}")
        return False


def check_templates():
    """Check template files."""
    print_header("TEMPLATE VALIDATION")
    
    templates = [
        'store/base.html',
        'store/home.html',
        'store/product_list.html',
        'store/product_detail.html',
        'store/cart.html',
        'store/login.html',
        'store/register.html',
    ]
    
    all_exist = True
    for template in templates:
        path = os.path.join('store', 'templates', template)
        if os.path.exists(path):
            print_success(f"{template}")
        else:
            print_error(f"{template} not found")
            all_exist = False
    
    return all_exist


def check_static_files():
    """Check static file configuration."""
    print_header("STATIC FILES VALIDATION")
    
    from django.conf import settings
    
    print_info(f"STATIC_URL: {settings.STATIC_URL}")
    print_info(f"STATIC_ROOT: {settings.STATIC_ROOT}")
    
    if os.path.exists(settings.STATIC_ROOT):
        print_success("Static root directory exists")
    else:
        print_warning("Static root not found. Run: python manage.py collectstatic")
    
    return True


def performance_benchmark():
    """Run quick performance benchmark."""
    print_header("PERFORMANCE BENCHMARK")
    
    if not CYTHON_AVAILABLE:
        print_warning("Cython not available, skipping benchmark")
        return True
    
    try:
        from store.recommendation import recommendation_engine
        import numpy as np
        
        # Create test data
        n_users = 100
        n_products = 500
        matrix = np.random.rand(n_users, n_products).astype(np.float64)
        
        print_info(f"Test matrix: {n_users} users × {n_products} products")
        
        # Benchmark similarity calculation
        print_info("Benchmarking user similarity calculation...")
        start = time.time()
        for _ in range(10):
            similarities = recommendation_engine.compute_user_similarities(matrix, 0)
        elapsed = (time.time() - start) / 10 * 1000
        
        print_success(f"Average time: {elapsed:.2f}ms")
        
        if elapsed < 50:
            print_success("Performance: EXCELLENT")
        elif elapsed < 100:
            print_success("Performance: GOOD")
        else:
            print_warning("Performance: ACCEPTABLE")
        
        return True
    except Exception as e:
        print_error(f"Benchmark error: {e}")
        return False


def main():
    """Run all validation checks."""
    print(f"\n{Colors.BOLD}E-Commerce AI Platform Validation{Colors.END}")
    print(f"{Colors.BOLD}{'='*60}{Colors.END}")
    
    results = {
        'Database': check_database(),
        'Cython': check_cython(),
        'Recommendation Engine': check_recommendation_engine(),
        'URLs': check_urls(),
        'Templates': check_templates(),
        'Static Files': check_static_files(),
        'Performance': performance_benchmark(),
    }
    
    # Summary
    print_header("VALIDATION SUMMARY")
    
    passed = sum(results.values())
    total = len(results)
    
    for check, result in results.items():
        if result:
            print_success(f"{check}")
        else:
            print_error(f"{check}")
    
    print(f"\n{Colors.BOLD}Results: {passed}/{total} checks passed{Colors.END}")
    
    if passed == total:
        print(f"\n{Colors.GREEN}{Colors.BOLD}✓ All validations passed! System is ready.{Colors.END}\n")
        return 0
    else:
        print(f"\n{Colors.YELLOW}{Colors.BOLD}⚠ Some validations failed. Please review above.{Colors.END}\n")
        return 1


if __name__ == '__main__':
    sys.exit(main())
