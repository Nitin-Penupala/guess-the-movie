def solve():
    """
    Magical Square Splitting Problem:
    
    Given a square of size 2^n × 2^n, we can perform exactly k splitting operations.
    Each operation splits a square into 4 equal squares of half the side length.
    We need to check if we can create a diagonal path from bottom-left to top-right
    consisting of squares of the same size.
    
    Goal: Find the log2 of the largest possible side length for such a path.
    """
    t = int(input())
    
    for _ in range(t):
        n, k = map(int, input().split())
        
        # Special case: no splits allowed
        if k == 0:
            print(f"YES {n}")
            continue
        
        found_solution = False
        best_size_log = -1
        
        # Try each possible square size from largest to smallest
        # size_log represents log2 of the side length we want to achieve
        for size_log in range(n - 1, -1, -1):
            
            # Calculate grid dimensions
            grid_dimension = 1 << (n - size_log)  # 2^(n - size_log)
            
            # Minimum squares needed for a diagonal path
            min_squares_for_path = 2 * grid_dimension - 1
            
            # Number of splitting levels required
            split_levels = n - size_log
            
            # Avoid overflow for very large numbers
            if split_levels > 30:
                continue
            
            # Maximum small squares obtainable from one fully split large square
            max_squares_per_split = 1 << (2 * split_levels)  # 4^split_levels
            
            # Check if we can create enough squares
            if min_squares_for_path <= max_squares_per_split:
                
                # Calculate minimum splits required
                if split_levels == 0:
                    min_splits_required = 0
                else:
                    # Number of large squares we need to fully split
                    large_squares_needed = (min_squares_for_path + max_squares_per_split - 1) // max_squares_per_split
                    
                    # Splits needed per large square
                    splits_per_large = (max_squares_per_split - 1) // 3
                    min_splits_required = large_squares_needed * splits_per_large
                    
                    # Additional splits to create multiple large squares if needed
                    if large_squares_needed > 1:
                        min_splits_required += large_squares_needed - 1
                
                # Verify constraints
                total_squares_after_k_splits = 1 + 3 * k
                
                if (min_splits_required <= k and 
                    min_squares_for_path <= total_squares_after_k_splits):
                    found_solution = True
                    best_size_log = size_log
                    break
        
        # Output result
        if found_solution:
            print(f"YES {best_size_log}")
        else:
            print("NO")

# Run the solution
solve()