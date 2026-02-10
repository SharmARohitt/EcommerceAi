"""
Unit tests for E-Commerce AI platform.
"""
from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from store.models import (
    Category, Product, Cart, CartItem, Order, OrderItem,
    UserInteraction, Review
)
from store.recommendation.engine import RecommendationEngine
import numpy as np


class ModelTests(TestCase):
    """Test models."""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.category = Category.objects.create(
            name='Electronics',
            description='Electronic devices'
        )
        self.product = Product.objects.create(
            name='Test Laptop',
            description='A test laptop',
            price=999.99,
            category=self.category,
            stock=10
        )
    
    def test_product_creation(self):
        """Test product is created with slug."""
        self.assertEqual(self.product.slug, 'test-laptop')
        self.assertTrue(self.product.in_stock)
    
    def test_cart_creation(self):
        """Test cart is created for user."""
        cart = Cart.objects.create(user=self.user)
        self.assertEqual(cart.total_items, 0)
        self.assertEqual(cart.total_price, 0)
    
    def test_cart_item_addition(self):
        """Test adding items to cart."""
        cart = Cart.objects.create(user=self.user)
        cart_item = CartItem.objects.create(
            cart=cart,
            product=self.product,
            quantity=2
        )
        self.assertEqual(cart.total_items, 2)
        self.assertEqual(float(cart.total_price), 1999.98)
    
    def test_review_updates_product_rating(self):
        """Test review updates product rating."""
        Review.objects.create(
            user=self.user,
            product=self.product,
            rating=5,
            comment='Great product!'
        )
        self.product.refresh_from_db()
        self.assertEqual(float(self.product.average_rating), 5.0)
        self.assertEqual(self.product.total_reviews, 1)


class ViewTests(TestCase):
    """Test views."""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.category = Category.objects.create(
            name='Electronics',
            description='Electronic devices'
        )
        self.product = Product.objects.create(
            name='Test Laptop',
            description='A test laptop',
            price=999.99,
            category=self.category,
            stock=10
        )
    
    def test_home_view(self):
        """Test home page loads."""
        response = self.client.get(reverse('store:home'))
        self.assertEqual(response.status_code, 200)
    
    def test_product_list_view(self):
        """Test product list page loads."""
        response = self.client.get(reverse('store:product_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Laptop')
    
    def test_product_detail_view(self):
        """Test product detail page loads."""
        response = self.client.get(
            reverse('store:product_detail', kwargs={'slug': self.product.slug})
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Laptop')
    
    def test_cart_view_requires_login(self):
        """Test cart view requires authentication."""
        response = self.client.get(reverse('store:cart'))
        self.assertEqual(response.status_code, 302)  # Redirect to login
    
    def test_add_to_cart(self):
        """Test adding product to cart."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.post(
            reverse('store:add_to_cart', kwargs={'product_id': self.product.id})
        )
        self.assertEqual(response.status_code, 200)
        
        cart = Cart.objects.get(user=self.user)
        self.assertEqual(cart.total_items, 1)


class RecommendationEngineTests(TestCase):
    """Test recommendation engine."""
    
    def setUp(self):
        self.engine = RecommendationEngine()
        
        # Create test data
        self.users = [
            User.objects.create_user(username=f'user{i}', password='pass')
            for i in range(5)
        ]
        
        self.category = Category.objects.create(name='Test Category')
        
        self.products = [
            Product.objects.create(
                name=f'Product {i}',
                description=f'Description {i}',
                price=100.0 * i,
                category=self.category,
                stock=10
            )
            for i in range(10)
        ]
        
        # Create interactions
        for user in self.users[:3]:
            for product in self.products[:5]:
                UserInteraction.objects.create(
                    user=user,
                    product=product,
                    interaction_type='like'
                )
    
    def test_build_interaction_matrix(self):
        """Test interaction matrix building."""
        matrix = self.engine.build_interaction_matrix()
        self.assertIsNotNone(matrix)
        # Matrix should only include users and products with interactions
        self.assertGreater(matrix.shape[0], 0)  # At least some users
        self.assertGreater(matrix.shape[1], 0)  # At least some products
        self.assertLessEqual(matrix.shape[0], len(self.users))  # At most all users
        self.assertLessEqual(matrix.shape[1], len(self.products))  # At most all products
    
    def test_collaborative_recommendations(self):
        """Test collaborative filtering recommendations."""
        self.engine.build_interaction_matrix()
        recommendations = self.engine.get_collaborative_recommendations(
            self.users[0].id,
            n_recommendations=5
        )
        self.assertIsInstance(recommendations, list)
    
    def test_content_based_recommendations(self):
        """Test content-based recommendations."""
        recommendations = self.engine.get_content_based_recommendations(
            self.users[0].id,
            n_recommendations=5
        )
        self.assertIsInstance(recommendations, list)
    
    def test_hybrid_recommendations(self):
        """Test hybrid recommendations."""
        recommendations = self.engine.get_hybrid_recommendations(
            self.users[0].id,
            n_recommendations=5
        )
        self.assertIsInstance(recommendations, list)
        self.assertLessEqual(len(recommendations), 5)


class CythonTests(TestCase):
    """Test Cython optimization."""
    
    def test_cython_import(self):
        """Test Cython module can be imported."""
        try:
            from store.recommendation import recommendation_engine
            self.assertTrue(True)
        except ImportError:
            self.skipTest("Cython module not compiled")
    
    def test_cosine_similarity(self):
        """Test Cython cosine similarity."""
        try:
            from store.recommendation import recommendation_engine
            
            vec1 = np.array([1.0, 2.0, 3.0], dtype=np.float64)
            vec2 = np.array([4.0, 5.0, 6.0], dtype=np.float64)
            
            similarity = recommendation_engine.cosine_similarity_fast(vec1, vec2)
            
            # Expected: 0.9746 (approximately)
            self.assertGreater(similarity, 0.9)
            self.assertLess(similarity, 1.0)
        except ImportError:
            self.skipTest("Cython module not compiled")


class IntegrationTests(TestCase):
    """Integration tests for full workflows."""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.category = Category.objects.create(name='Electronics')
        self.product = Product.objects.create(
            name='Test Product',
            description='Test description',
            price=99.99,
            category=self.category,
            stock=10
        )
    
    def test_full_purchase_flow(self):
        """Test complete purchase workflow."""
        # Login
        self.client.login(username='testuser', password='testpass123')
        
        # Add to cart
        response = self.client.post(
            reverse('store:add_to_cart', kwargs={'product_id': self.product.id})
        )
        self.assertEqual(response.status_code, 200)
        
        # View cart
        response = self.client.get(reverse('store:cart'))
        self.assertEqual(response.status_code, 200)
        
        # Checkout
        response = self.client.post(reverse('store:checkout'))
        self.assertEqual(response.status_code, 302)  # Redirect to order detail
        
        # Verify order created
        order = Order.objects.filter(user=self.user).first()
        self.assertIsNotNone(order)
        self.assertEqual(order.items.count(), 1)
        self.assertEqual(float(order.total_amount), 99.99)
        
        # Verify cart cleared
        cart = Cart.objects.get(user=self.user)
        self.assertEqual(cart.items.count(), 0)
