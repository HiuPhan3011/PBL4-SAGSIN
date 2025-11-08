import numpy as np
import pymongo
import time
from pyswarms.single import GlobalBestPSO

class PSOOptimizer:
    def __init__(self):
        self.client = pymongo.MongoClient("mongodb://localhost:27017/")
        self.db = self.client["sagsin_network"]
        
    def fitness_function(self, particles):
        """
        ✅ FIXED: Added validation to prevent division by zero and handle edge cases
        """
        fitness_values = []
        
        for particle in particles:
            total_delay = self.calculate_network_delay(particle)
            total_energy = self.calculate_energy_consumption(particle)
            
            # ✅ Prevent division by zero
            denominator = max(total_delay + 0.1 * total_energy, 1e-6)
            fitness = 1 / denominator
            
            fitness_values.append(fitness)
            
        return np.array(fitness_values)
    
    def calculate_network_delay(self, bandwidth_allocation):
        """
        Calculate total network delay based on bandwidth allocation.
        ✅ FIXED: Returns minimum delay if no links exist
        """
        links = list(self.db.links.find({}, {'_id': 0}))
        
        # ✅ Handle case when no links exist
        if not links:
            return 10.0  # Return default minimum delay
        
        total_delay = 0
        for i, link in enumerate(links):
            if i < len(bandwidth_allocation):
                # Use current_delay instead of base_delay (matching server structure)
                base_delay = link.get('current_delay', link.get('base_delay', 10))
                allocated_bw = max(0.1, bandwidth_allocation[i])
                link_delay = base_delay / allocated_bw
                total_delay += link_delay
        
        # ✅ Ensure non-zero return value        
        return max(total_delay, 0.1)
    
    def calculate_energy_consumption(self, bandwidth_allocation):
        """
        Calculate energy consumption based on bandwidth usage.
        """
        return np.sum(np.abs(bandwidth_allocation)) * 0.1
    
    def run_optimization(self):
        """
        Run PSO optimization for network resource allocation.
        ✅ FIXED: Better handling of dimensions based on actual link count
        """
        # Get actual number of links from database
        link_count = self.db.links.count_documents({})
        
        # ✅ Use actual link count or minimum dimension
        n_dimensions = max(link_count, 8)  # At least 8 dimensions
        n_particles = 15
        
        # PSO parameters
        options = {
            'c1': 0.5,  # Cognitive parameter
            'c2': 0.3,  # Social parameter
            'w': 0.9    # Inertia weight
        }
        
        # Bounds for bandwidth allocation (0 to 100 Mbps per link)
        bounds = (np.zeros(n_dimensions), np.ones(n_dimensions) * 100)
        
        # Initialize and run PSO
        optimizer = GlobalBestPSO(
            n_particles=n_particles,
            dimensions=n_dimensions,
            options=options,
            bounds=bounds
        )
        
        # Run optimization for 50 iterations
        best_cost, best_pos = optimizer.optimize(self.fitness_function, iters=50)
        
        # Save result to history
        result = {
            'best_cost': float(best_cost),
            'best_solution': best_pos.tolist(),
            'dimensions': int(n_dimensions),
            'particles': int(n_particles),
            'iterations': 50,
            'timestamp': time.time()
        }
        self.db.optimization_history.insert_one(result)
        
        return best_pos, best_cost


# ✅ Optional: Standalone test function
def test_optimizer():
    """
    Test function to verify PSO optimizer works correctly.
    """
    print("🧪 Testing PSO Optimizer...")
    
    try:
        optimizer = PSOOptimizer()
        
        # Check database connection
        node_count = optimizer.db.nodes.count_documents({})
        link_count = optimizer.db.links.count_documents({})
        print(f"✅ Database connected: {node_count} nodes, {link_count} links")
        
        # Run optimization
        print("🚀 Running PSO optimization...")
        best_pos, best_cost = optimizer.run_optimization()
        
        print(f"✅ Optimization complete!")
        print(f"   Best Cost: {best_cost:.6f}")
        print(f"   Solution dimensions: {len(best_pos)}")
        print(f"   Sample allocation: {best_pos[:5]}")
        
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")


if __name__ == "__main__":
    test_optimizer()