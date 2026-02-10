"""Celery tasks for background processing."""
from celery import shared_task
from django.core.cache import cache
import logging

logger = logging.getLogger(__name__)


@shared_task
def rebuild_recommendation_matrix():
    """
    Rebuild recommendation matrix in background.
    Called after significant interaction updates.
    """
    try:
        from .recommendation.engine import get_engine
        engine = get_engine()
        engine.build_interaction_matrix()
        logger.info("Recommendation matrix rebuilt successfully")
        return True
    except Exception as e:
        logger.error(f"Error rebuilding recommendation matrix: {e}")
        return False


@shared_task
def update_product_ratings():
    """
    Update denormalized product ratings.
    Run periodically via Celery beat.
    """
    try:
        from .models import Product
        products = Product.objects.filter(is_active=True)
        
        count = 0
        for product in products:
            product.update_rating()
            count += 1
        
        logger.info(f"Updated ratings for {count} products")
        return count
    except Exception as e:
        logger.error(f"Error updating product ratings: {e}")
        return 0


@shared_task
def clear_old_interactions(days=90):
    """
    Clear old interactions to keep database lean.
    Keep only recent interactions for recommendations.
    """
    try:
        from django.utils import timezone
        from datetime import timedelta
        from .models import UserInteraction
        
        cutoff_date = timezone.now() - timedelta(days=days)
        deleted_count, _ = UserInteraction.objects.filter(
            created_at__lt=cutoff_date,
            interaction_type='view'  # Only delete views, keep likes/purchases
        ).delete()
        
        logger.info(f"Deleted {deleted_count} old interactions")
        return deleted_count
    except Exception as e:
        logger.error(f"Error clearing old interactions: {e}")
        return 0
