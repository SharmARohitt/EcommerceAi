"""
Pure Python fallback for Cython functions.
Used when Cython module is not compiled.
"""
import numpy as np


def cosine_similarity_fast(vec1, vec2):
    """
    Pure Python cosine similarity calculation.
    
    Args:
        vec1: First vector (numpy array)
        vec2: Second vector (numpy array)
    
    Returns:
        Cosine similarity score [-1, 1]
    """
    dot_product = np.dot(vec1, vec2)
    norm1 = np.linalg.norm(vec1)
    norm2 = np.linalg.norm(vec2)
    
    if norm1 == 0 or norm2 == 0:
        return 0.0
    
    return dot_product / (norm1 * norm2)


def compute_user_similarities(interaction_matrix, target_user_idx):
    """
    Compute similarities between target user and all other users.
    
    Args:
        interaction_matrix: User-item interaction matrix (users x items)
        target_user_idx: Index of target user
    
    Returns:
        Array of similarity scores for all users
    """
    from sklearn.metrics.pairwise import cosine_similarity
    
    n_users = interaction_matrix.shape[0]
    target_vector = interaction_matrix[target_user_idx:target_user_idx+1]
    similarities = cosine_similarity(target_vector, interaction_matrix)[0]
    similarities[target_user_idx] = 0.0
    
    return similarities


def compute_item_similarities(interaction_matrix, target_item_idx):
    """
    Compute similarities between target item and all other items.
    
    Args:
        interaction_matrix: User-item interaction matrix (users x items)
        target_item_idx: Index of target item
    
    Returns:
        Array of similarity scores for all items
    """
    from sklearn.metrics.pairwise import cosine_similarity
    
    n_items = interaction_matrix.shape[1]
    # Transpose to get item vectors
    item_matrix = interaction_matrix.T
    target_vector = item_matrix[target_item_idx:target_item_idx+1]
    similarities = cosine_similarity(target_vector, item_matrix)[0]
    similarities[target_item_idx] = 0.0
    
    return similarities


def weighted_score_calculation(similarities, interaction_matrix, target_user_idx, min_similarity=0.1):
    """
    Calculate weighted scores for collaborative filtering.
    
    Args:
        similarities: User similarity scores
        interaction_matrix: User-item interaction matrix
        target_user_idx: Target user index
        min_similarity: Minimum similarity threshold
    
    Returns:
        Weighted scores for all items
    """
    n_items = interaction_matrix.shape[1]
    scores = np.zeros(n_items, dtype=np.float64)
    weight_sums = np.zeros(n_items, dtype=np.float64)
    
    for i, sim in enumerate(similarities):
        if i == target_user_idx or abs(sim) < min_similarity:
            continue
        
        for j in range(n_items):
            if interaction_matrix[i, j] > 0:
                scores[j] += sim * interaction_matrix[i, j]
                weight_sums[j] += abs(sim)
    
    # Normalize scores
    mask = weight_sums > 0
    scores[mask] /= weight_sums[mask]
    
    return scores


def get_top_k_indices(scores, k, user_interactions):
    """
    Get top-k item indices, excluding already interacted items.
    
    Args:
        scores: Item scores
        k: Number of recommendations
        user_interactions: User's interaction vector
    
    Returns:
        Array of top-k item indices
    """
    filtered_scores = scores.copy()
    
    # Zero out already interacted items
    filtered_scores[user_interactions > 0] = -1.0
    
    # Get top-k indices
    return np.argsort(filtered_scores)[::-1][:k]
