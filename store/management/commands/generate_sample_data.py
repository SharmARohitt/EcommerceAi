"""
Management command to generate sample data for testing.
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from store.models import Category, Product, UserInteraction, Review, Cart
from PIL import Image, ImageDraw, ImageFont
import random
import os
from django.conf import settings


class Command(BaseCommand):
    help = 'Generate sample data for testing'
    
    def add_arguments(self, parser):
        parser.add_argument('--users', type=int, default=20, help='Number of users to create')
        parser.add_argument('--products', type=int, default=50, help='Number of products to create')
        parser.add_argument('--interactions', type=int, default=200, help='Number of interactions to create')
    
    def create_placeholder_image(self, product_name, category_name):
        """Create a simple placeholder image for a product."""
        # Create media/products directory if it doesn't exist
        products_dir = os.path.join(settings.MEDIA_ROOT, 'products')
        os.makedirs(products_dir, exist_ok=True)
        
        # Create image
        width, height = 400, 400
        
        # Category colors
        colors = {
            'Electronics': '#3498db',
            'Clothing': '#e74c3c',
            'Books': '#f39c12',
            'Home & Garden': '#27ae60',
            'Sports': '#9b59b6',
            'Toys': '#e91e63',
        }
        
        bg_color = colors.get(category_name, '#95a5a6')
        
        # Create image with solid color background
        img = Image.new('RGB', (width, height), bg_color)
        draw = ImageDraw.Draw(img)
        
        # Add text
        try:
            # Try to use a default font
            font = ImageFont.truetype("arial.ttf", 40)
            small_font = ImageFont.truetype("arial.ttf", 24)
        except:
            # Fallback to default font
            font = ImageFont.load_default()
            small_font = ImageFont.load_default()
        
        # Draw category name at top
        draw.text((20, 20), category_name, fill='white', font=small_font)
        
        # Draw product name in center (wrapped)
        words = product_name.split()
        lines = []
        current_line = []
        
        for word in words:
            current_line.append(word)
            if len(' '.join(current_line)) > 15:
                lines.append(' '.join(current_line[:-1]))
                current_line = [word]
        if current_line:
            lines.append(' '.join(current_line))
        
        # Center the text
        y_offset = (height - len(lines) * 50) // 2
        for i, line in enumerate(lines[:3]):  # Max 3 lines
            bbox = draw.textbbox((0, 0), line, font=font)
            text_width = bbox[2] - bbox[0]
            x = (width - text_width) // 2
            draw.text((x, y_offset + i * 50), line, fill='white', font=font)
        
        # Save image
        filename = f"{product_name.lower().replace(' ', '_')}.jpg"
        filepath = os.path.join(products_dir, filename)
        img.save(filepath, 'JPEG', quality=85)
        
        return f'products/{filename}'
    
    def handle(self, *args, **options):
        self.stdout.write('Generating sample data...')
        
        # Create categories
        categories_data = [
            ('Electronics', 'High-tech gadgets and devices'),
            ('Clothing', 'Fashion and apparel'),
            ('Books', 'Books and literature'),
            ('Home & Garden', 'Home improvement and gardening'),
            ('Sports', 'Sports equipment and gear'),
            ('Toys', 'Toys and games'),
        ]
        
        categories = []
        for name, desc in categories_data:
            cat, created = Category.objects.get_or_create(
                name=name,
                defaults={'description': desc}
            )
            categories.append(cat)
            if created:
                self.stdout.write(f'Created category: {name}')
        
        # Create users
        users = []
        for i in range(options['users']):
            username = f'user{i+1}'
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': f'{username}@example.com',
                    'first_name': f'User',
                    'last_name': f'{i+1}'
                }
            )
            if created:
                user.set_password('password123')
                user.save()
                Cart.objects.create(user=user)
            users.append(user)
        
        self.stdout.write(f'Created {len(users)} users')
        
        # Create products with images
        product_templates = [
            ('Laptop', 'High-performance laptop', 999.99, 'Electronics'),
            ('Smartphone', 'Latest smartphone model', 699.99, 'Electronics'),
            ('Headphones', 'Wireless noise-canceling headphones', 199.99, 'Electronics'),
            ('T-Shirt', 'Cotton t-shirt', 19.99, 'Clothing'),
            ('Jeans', 'Denim jeans', 49.99, 'Clothing'),
            ('Sneakers', 'Running sneakers', 89.99, 'Clothing'),
            ('Novel', 'Bestselling novel', 14.99, 'Books'),
            ('Cookbook', 'Gourmet cookbook', 24.99, 'Books'),
            ('Textbook', 'Educational textbook', 79.99, 'Books'),
            ('Sofa', 'Comfortable sofa', 599.99, 'Home & Garden'),
            ('Lamp', 'Modern desk lamp', 39.99, 'Home & Garden'),
            ('Plant Pot', 'Ceramic plant pot', 12.99, 'Home & Garden'),
            ('Basketball', 'Professional basketball', 29.99, 'Sports'),
            ('Yoga Mat', 'Non-slip yoga mat', 34.99, 'Sports'),
            ('Dumbbell Set', 'Adjustable dumbbell set', 149.99, 'Sports'),
            ('Board Game', 'Strategy board game', 44.99, 'Toys'),
            ('Action Figure', 'Collectible action figure', 24.99, 'Toys'),
            ('Puzzle', '1000-piece puzzle', 19.99, 'Toys'),
        ]
        
        products = []
        self.stdout.write('Creating products with images...')
        
        for i in range(options['products']):
            template = random.choice(product_templates)
            name = f'{template[0]} {i+1}'
            category = Category.objects.get(name=template[3])
            
            # Create placeholder image
            image_path = self.create_placeholder_image(name, category.name)
            
            product, created = Product.objects.get_or_create(
                name=name,
                defaults={
                    'description': f'{template[1]} - Model {i+1}',
                    'price': template[2] * random.uniform(0.8, 1.2),
                    'category': category,
                    'stock': random.randint(0, 100),
                    'is_active': True,
                    'image': image_path,
                }
            )
            products.append(product)
            
            if (i + 1) % 10 == 0:
                self.stdout.write(f'Created {i+1} products...')
        
        self.stdout.write(f'Created {len(products)} products with images')
        
        # Create interactions
        interaction_types = ['view', 'like', 'dislike', 'cart', 'purchase']
        for _ in range(options['interactions']):
            user = random.choice(users)
            product = random.choice(products)
            interaction_type = random.choice(interaction_types)
            
            UserInteraction.objects.create(
                user=user,
                product=product,
                interaction_type=interaction_type
            )
        
        self.stdout.write(f'Created {options["interactions"]} interactions')
        
        # Create reviews
        for _ in range(min(50, options['products'])):
            user = random.choice(users)
            product = random.choice(products)
            
            Review.objects.get_or_create(
                user=user,
                product=product,
                defaults={
                    'rating': random.randint(3, 5),
                    'comment': f'Great product! Highly recommended.'
                }
            )
        
        self.stdout.write(self.style.SUCCESS('Sample data generated successfully!'))
