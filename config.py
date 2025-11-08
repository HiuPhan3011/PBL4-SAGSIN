"""
Configuration file for SAGSIN Network System
Centralized configuration management for all components
"""

# ============================================
# SERVER CONFIGURATION
# ============================================

def SERVER_URL():
    """
    Returns the base URL for the SAGSIN Flask server.
    
    IMPORTANT: Change this if running on a different machine or network
    - For localhost: "http://localhost:5000"
    - For network access: "http://<YOUR_IP>:5000"
    - For production: "http://<DOMAIN>:5000"
    """
    return "http://localhost:5000"


# Alternative: Static configuration
SERVER_HOST = "localhost"
SERVER_PORT = 5000
SERVER_BASE_URL = f"http://{SERVER_HOST}:{SERVER_PORT}"


# ============================================
# DATABASE CONFIGURATION
# ============================================

MONGODB_URI = "mongodb://localhost:27017/"
MONGODB_DATABASE = "sagsin_network"

# Collection names
COLLECTION_NODES = "nodes"
COLLECTION_LINKS = "links"
COLLECTION_OPTIMIZATION_HISTORY = "optimization_history"


# ============================================
# NETWORK SIMULATION PARAMETERS
# ============================================

# Default node creation parameters
DEFAULT_NODE_COUNT = 15
DEFAULT_LINK_DENSITY = 0.3  # 30% probability of link creation

# Node types (matching dashboard requirements)
NODE_TYPES = {
    'SATELLITE': {
        'display_name': 'Satellite',
        'color': 'red',
        'marker': '^',
        'size': 100,
        'altitude_range': (500, 1000)
    },
    'UAV': {
        'display_name': 'UAV',
        'color': 'orange',
        'marker': 'D',
        'size': 80,
        'altitude_range': (50, 300)
    },
    'GROUND': {
        'display_name': 'Ground Station',
        'color': 'green',
        'marker': 's',
        'size': 60,
        'altitude_range': (0, 20)
    },
    'SEA': {
        'display_name': 'Sea Node',
        'color': 'blue',
        'marker': 'o',
        'size': 60,
        'altitude_range': (0, 10)
    }
}


# ============================================
# PSO OPTIMIZATION PARAMETERS
# ============================================

PSO_CONFIG = {
    'n_particles': 15,
    'n_iterations': 50,
    'cognitive_param': 0.5,   # c1
    'social_param': 0.3,      # c2
    'inertia_weight': 0.9,    # w
    'min_bandwidth': 0.1,     # Minimum bandwidth allocation (Mbps)
    'max_bandwidth': 100.0,   # Maximum bandwidth allocation (Mbps)
}


# ============================================
# 3D VISUALIZATION PARAMETERS
# ============================================

VISUALIZATION_CONFIG = {
    'earth_radius': 10.0,
    'uav_altitude_scale': 0.02,
    'satellite_altitude_scale': 0.05,
    'animation_interval': 50,      # milliseconds
    'rotation_speed': 0.1,         # Earth rotation speed
    'camera_elevation': 30,        # degrees
    'camera_azimuth': -60,         # degrees
}


# ============================================
# CLIENT SIMULATION PARAMETERS
# ============================================

CLIENT_CONFIG = {
    'simulation_interval': (3, 6),  # seconds (min, max)
    'max_connections_per_node': 3,
    'update_interval': 10,          # seconds for background updates
    'retry_interval': 5,            # seconds for connection retry
}


# ============================================
# LOGGING CONFIGURATION
# ============================================

LOGGING_CONFIG = {
    'log_format': '[%(timestamp)s] %(message)s',
    'timestamp_format': '%H:%M:%S',
    'colors': {
        'success': '#00ff88',
        'error': '#ff4444',
        'warning': '#ffaa00',
        'info': '#00a8ff',
    }
}


# ============================================
# NETWORK CONSTRAINTS
# ============================================

NETWORK_CONSTRAINTS = {
    'max_delay': 100.0,        # milliseconds
    'min_bandwidth': 10.0,     # Mbps
    'max_bandwidth': 200.0,    # Mbps
    'max_packet_loss': 5.0,    # percentage
    'position_range': {
        'x': (0, 1000),
        'y': (0, 1000),
        'z': (0, 1000),
    }
}


# ============================================
# UTILITY FUNCTIONS
# ============================================

def get_server_url():
    """Get the configured server URL"""
    return SERVER_URL()

def get_mongodb_connection_string():
    """Get MongoDB connection string"""
    return MONGODB_URI

def get_database_name():
    """Get database name"""
    return MONGODB_DATABASE

def get_pso_config():
    """Get PSO configuration dictionary"""
    return PSO_CONFIG.copy()

def get_visualization_config():
    """Get visualization configuration dictionary"""
    return VISUALIZATION_CONFIG.copy()


# ============================================
# VALIDATION
# ============================================

def validate_config():
    """
    Validate configuration parameters
    Returns: (bool, str) - (is_valid, error_message)
    """
    try:
        # Check server configuration
        if not SERVER_HOST or not SERVER_PORT:
            return False, "Server host or port not configured"
        
        # Check database configuration
        if not MONGODB_URI or not MONGODB_DATABASE:
            return False, "Database configuration incomplete"
        
        # Check PSO parameters
        if PSO_CONFIG['n_particles'] < 1 or PSO_CONFIG['n_iterations'] < 1:
            return False, "Invalid PSO parameters"
        
        return True, "Configuration valid"
    
    except Exception as e:
        return False, f"Configuration validation error: {str(e)}"


# ============================================
# CONFIGURATION INFO
# ============================================

def print_config_info():
    """Print configuration information for debugging"""
    print("=" * 60)
    print("SAGSIN SYSTEM CONFIGURATION")
    print("=" * 60)
    print(f"Server URL: {get_server_url()}")
    print(f"MongoDB URI: {MONGODB_URI}")
    print(f"Database: {MONGODB_DATABASE}")
    print(f"PSO Particles: {PSO_CONFIG['n_particles']}")
    print(f"PSO Iterations: {PSO_CONFIG['n_iterations']}")
    print(f"Default Nodes: {DEFAULT_NODE_COUNT}")
    print(f"Link Density: {DEFAULT_LINK_DENSITY}")
    print("=" * 60)
    
    # Validate configuration
    is_valid, message = validate_config()
    if is_valid:
        print(f"✅ {message}")
    else:
        print(f"❌ {message}")
    print("=" * 60)


if __name__ == "__main__":
    # Test configuration when run directly
    print_config_info()