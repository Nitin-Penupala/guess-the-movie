#include <iostream>
#include <algorithm>
#include <cmath>
using namespace std;

inline long long fast_pow2(int exp) {
    return 1LL << exp;
}

inline long long fast_pow4(int exp) {
    return 1LL << (2 * exp);
}

void solve() {
    /*
    Highly Optimized Magical Square Splitting Problem:
    
    Optimizations:
    1. Use direct mathematical bounds to limit search space
    2. Inline functions for power calculations
    3. Early termination conditions
    4. Reduced iteration range
    
    Time Complexity: O(log k) per test case
    */
    
    int t;
    cin >> t;
    
    while (t--) {
        long long n, k;
        cin >> n >> k;
        
        // Special case: no splits allowed
        if (k == 0) {
            cout << "YES " << n << "\n";
            continue;
        }
        
        // Total squares after k splits
        long long total_squares = 1 + 3 * k;
        
        // Mathematical bound: for size_log s, we need 2^(n-s+1) - 1 squares minimum
        // This must be <= total_squares, so s >= n + 1 - log2(total_squares + 1)
        int min_feasible_size = max(0LL, n + 1 - (long long)ceil(log2(total_squares + 1)));
        
        long long best_size_log = -1;
        
        // Search from the mathematically feasible range downwards
        for (long long size_log = min(n-1, (long long)min_feasible_size + 5); size_log >= 0; size_log--) {
            long long split_levels = n - size_log;
            
            // Avoid overflow - limit to reasonable split levels
            if (split_levels > 30) continue;
            
            long long grid_dimension = fast_pow2(split_levels);
            long long min_squares_needed = 2 * grid_dimension - 1;
            
            // Quick elimination: not enough total squares
            if (min_squares_needed > total_squares) continue;
            
            // Check feasibility
            bool feasible = false;
            
            if (split_levels == 0) {
                feasible = (min_squares_needed == 1);
            } else {
                long long max_squares_per_split = fast_pow4(split_levels);
                
                if (min_squares_needed <= max_squares_per_split) {
                    // Calculate minimum splits using optimized formula
                    long long large_squares_needed = (min_squares_needed + max_squares_per_split - 1) / max_squares_per_split;
                    long long splits_per_large = (max_squares_per_split - 1) / 3;
                    long long min_splits_required = large_squares_needed * splits_per_large;
                    
                    // Account for creating multiple large squares
                    if (large_squares_needed > 1) {
                        min_splits_required += large_squares_needed - 1;
                    }
                    
                    feasible = (min_splits_required <= k);
                }
            }
            
            if (feasible) {
                best_size_log = size_log;
                break;  // Found the largest feasible size
            }
        }
        
        // Output result
        if (best_size_log != -1) {
            cout << "YES " << best_size_log << "\n";
        } else {
            cout << "NO\n";
        }
    }
}

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);
    
    solve();
    
    return 0;
}
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);
    
    solve();
    
    return 0;
}
