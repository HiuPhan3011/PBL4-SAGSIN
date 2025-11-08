import tkinter as tk
from tkinter import ttk, scrolledtext
import threading
import time
from datetime import datetime
import pymongo
from flask import Flask, request, jsonify
from flask_socketio import SocketIO
from bson.objectid import ObjectId
import random

class SAGSINServerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🚀 SAGSIN Server - Space-Air-Ground-Sea Integrated Network")
        self.root.geometry("1100x720")
        self.root.minsize(1000, 680)
        self.root.configure(bg='#0f172a')
        self._setup_theme()
        self._center_window()
        
        # Flask server
        self.flask_app = Flask(__name__)
        self.socketio = SocketIO(self.flask_app, cors_allowed_origins="*", async_mode='threading')
        self.server_thread = None
        self.is_running = False
        
        # MongoDB
        self.client = pymongo.MongoClient("mongodb://localhost:27017/")
        self.db = self.client["sagsin_network"]
        
        self.setup_gui()
        self.setup_flask_routes()

    def _center_window(self):
        self.root.update_idletasks()
        w = self.root.winfo_width()
        h = self.root.winfo_height()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        x = int((sw - w) / 2)
        y = int((sh - h) / 3)
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def _setup_theme(self):
        style = ttk.Style()
        try:
            style.theme_use('clam')
        except Exception:
            pass

        # Palette
        bg = '#0f172a'
        card = '#111827'
        text = '#e5e7eb'
        subtle = '#94a3b8'
        green = '#10b981'
        cyan = '#06b6d4'
        indigo = '#6366f1'
        amber = '#f59e0b'
        danger = '#ef4444'

        style.configure('.', background=bg, foreground=text, font=('Segoe UI', 10))
        style.configure('Card.TFrame', background=card)
        style.configure('Header.TLabel', background=card, foreground=green, font=('Segoe UI', 18, 'bold'))
        style.configure('SubHeader.TLabel', background=card, foreground=subtle, font=('Segoe UI', 10))

        # Buttons
        style.configure('Green.TButton', background=green, foreground='white', padding=10, font=('Segoe UI', 10, 'bold'))
        style.map('Green.TButton', background=[('active', '#22c55e')])
        style.configure('Danger.TButton', background=danger, foreground='white', padding=10, font=('Segoe UI', 10, 'bold'))
        style.map('Danger.TButton', background=[('active', '#dc2626')])
        style.configure('Amber.TButton', background=amber, foreground='white', padding=10, font=('Segoe UI', 10, 'bold'))
        style.map('Amber.TButton', background=[('active', '#d97706')])

        # Status bar
        style.configure('Status.TFrame', background='#0b3d2e')
        style.configure('Status.TLabel', background='#0b3d2e', foreground='#86efac', font=('Segoe UI', 10))
        
    def setup_gui(self):
        # Root content
        outer = ttk.Frame(self.root, padding=(20, 20, 20, 12))
        outer.pack(fill=tk.BOTH, expand=True)

        # Card container
        card = ttk.Frame(outer, style='Card.TFrame', padding=(20, 16))
        card.pack(fill=tk.BOTH, expand=True)

        # Header
        header = ttk.Label(card, text='🌐 SAGSIN SERVER CONTROL PANEL', style='Header.TLabel')
        header.pack(anchor='w')
        sub = ttk.Label(card, text='Flask + Socket.IO | MongoDB-backed APIs', style='SubHeader.TLabel')
        sub.pack(anchor='w', pady=(0, 10))

        # Status indicator
        self.status_var = tk.StringVar(value="🔴 SERVER STOPPED")
        status_bar = ttk.Frame(card, style='Card.TFrame')
        status_bar.pack(fill=tk.X, pady=(0, 8))
        ttk.Label(status_bar, textvariable=self.status_var, style='SubHeader.TLabel').pack(side=tk.RIGHT)

        # Controls
        control = ttk.LabelFrame(card, text='Server Controls', padding=10)
        control.pack(fill=tk.X)
        ctr = ttk.Frame(control)
        ctr.pack(fill=tk.X)

        self.start_btn = ttk.Button(ctr, text='🚀 START SERVER', command=self.start_server, style='Green.TButton')
        self.start_btn.pack(side=tk.LEFT, padx=(0, 10))
        self.stop_btn = ttk.Button(ctr, text='🛑 STOP SERVER', command=self.stop_server, style='Danger.TButton')
        self.stop_btn.state(['disabled'])
        self.stop_btn.pack(side=tk.LEFT, padx=(0, 10))
        self.clear_btn = ttk.Button(ctr, text='🧹 CLEAR LOGS', command=self.clear_logs, style='Amber.TButton')
        self.clear_btn.pack(side=tk.LEFT)

        # Stats
        stats_frame = ttk.LabelFrame(card, text='Real-time Statistics', padding=10)
        stats_frame.pack(fill=tk.X, pady=(10, 10))
        stats_grid = ttk.Frame(stats_frame)
        stats_grid.pack(fill=tk.X)

        self.nodes_var = tk.StringVar(value='Nodes: 0')
        self.links_var = tk.StringVar(value='Links: 0')
        self.connections_var = tk.StringVar(value='Connections: 0')
        self.uptime_var = tk.StringVar(value='Uptime: 0s')

        ttk.Label(stats_grid, textvariable=self.nodes_var).grid(row=0, column=0, sticky=tk.W, padx=(0, 20))
        ttk.Label(stats_grid, textvariable=self.links_var).grid(row=0, column=1, sticky=tk.W, padx=(0, 20))
        ttk.Label(stats_grid, textvariable=self.connections_var).grid(row=0, column=2, sticky=tk.W, padx=(0, 20))
        ttk.Label(stats_grid, textvariable=self.uptime_var).grid(row=0, column=3, sticky=tk.W)

        # Logs
        log_frame = ttk.LabelFrame(card, text='Server Logs', padding=10)
        log_frame.pack(fill=tk.BOTH, expand=True)
        self.log_text = scrolledtext.ScrolledText(log_frame, height=20, width=100, bg='#0b1220', fg='#e5e7eb', font=('Consolas', 10))
        self.log_text.pack(fill=tk.BOTH, expand=True)

        # Start time
        self.start_time = None

        # Status bar bottom
        status_frame = ttk.Frame(self.root, style='Status.TFrame')
        status_frame.pack(side=tk.BOTTOM, fill=tk.X)
        ttk.Label(status_frame, text='Server ready', style='Status.TLabel', padding=(10, 4)).pack(side=tk.LEFT)

        # Begin stats updates
        self.update_stats()
        
    def _serialize_mongodb_list(self, data_list):
        """Helper to convert MongoDB ObjectId to string for JSON serialization."""
        for item in data_list:
            if '_id' in item and isinstance(item['_id'], ObjectId):
                item['_id'] = str(item['_id'])
        return data_list

    def setup_flask_routes(self):
        @self.flask_app.route('/api/nodes', methods=['GET'])
        def get_nodes():
            try:
                nodes = list(self.db.nodes.find({}))
                nodes = self._serialize_mongodb_list(nodes) 
                return jsonify(nodes)
            except Exception as e:
                self.log_message(f"❌ Error fetching nodes: {str(e)}")
                return jsonify({'error': str(e)}), 500
        
        @self.flask_app.route('/api/links', methods=['GET'])
        def get_links():
            try:
                links = list(self.db.links.find({}))
                links = self._serialize_mongodb_list(links) 
                return jsonify(links)
            except Exception as e:
                self.log_message(f"❌ Error fetching links: {str(e)}")
                return jsonify({'error': str(e)}), 500

        @self.flask_app.route('/api/start_simulation', methods=['POST'])
        def start_simulation_route():
            try:
                # Lấy tham số (hoặc dùng mặc định để tạo 15 node)
                node_count = request.json.get('node_count', 15) if request.json else 15
                link_density = request.json.get('link_density', 0.3) if request.json else 0.3
                
                # --- TẠO DỮ LIỆU MÔ PHỎNG: TẠO 15 LOẠI NODE KHÁC NHAU ---
                self.db.nodes.delete_many({})
                self.db.links.delete_many({})

                # Định nghĩa các loại node (đã sửa để khớp với dashboard)
                node_types = ['SATELLITE', 'UAV', 'GROUND', 'SEA', 'SATELLITE', 'UAV', 'GROUND']
                nodes_data = []
                
                for i in range(1, node_count + 1):
                    # Đảm bảo mỗi node có một ID duy nhất
                    node_id = f'Node-{i}'
                    
                    # Phân loại node (lặp lại sau 7 loại)
                    node_type = node_types[(i - 1) % len(node_types)]
                    
                    # Thiết lập vị trí theo loại node để mô phỏng tính chất vật lý:
                    if node_type == 'SATELLITE':
                        # Vị trí trên cao (Vệ tinh) - đã sửa để phù hợp với coordinate system
                        x = random.uniform(200, 800)
                        y = random.uniform(200, 800)
                        z = random.uniform(500, 800)
                    elif node_type == 'UAV':
                        # Vị trí tầm trung (Máy bay không người lái)
                        x = random.uniform(300, 700)
                        y = random.uniform(300, 700)
                        z = random.uniform(100, 300)
                    elif node_type == 'GROUND':
                        # Vị trí dưới đất/gần đất
                        x = random.uniform(200, 800)
                        y = random.uniform(200, 800)
                        z = random.uniform(0, 20)
                    elif node_type == 'SEA':
                        # Vị trí mặt biển (Độ cao cố định gần 0)
                        x = random.uniform(100, 900)
                        y = random.uniform(100, 900)
                        z = random.uniform(0, 10)

                    # ✅ FIXED: Cấu trúc dữ liệu đúng với nested position và resources
                    node_data = {
                        'node_id': node_id,
                        'node_type': node_type,
                        'position': {
                            'x': round(x, 2),
                            'y': round(y, 2),
                            'z': round(z, 2)
                        },
                        'status': 'active',
                        'timestamp': time.time(),
                        'resources': {
                            'max_bandwidth': round(random.uniform(10, 100), 2),
                            'energy': random.randint(50, 100),
                            'memory': random.randint(512, 2048)
                        }
                    }
                    nodes_data.append(node_data)
                
                if nodes_data:
                    self.db.nodes.insert_many(nodes_data)
                
                # --- TẠO LINK NGẪU NHIÊN (đã sửa để khớp với client) ---
                links_data = []
                node_ids = [n['node_id'] for n in nodes_data]
                if node_count >= 2:
                    for i in range(node_count):
                        for j in range(i + 1, node_count):
                            if random.random() < link_density:
                                # ✅ FIXED: Sử dụng tên field giống với client_app.py
                                link_data = {
                                    'from_node': node_ids[i],
                                    'to_node': node_ids[j],
                                    'current_delay': round(random.uniform(5, 50), 2),
                                    'available_bandwidth': round(random.uniform(50, 200), 2),
                                    'packet_loss': round(random.uniform(0.1, 2.0), 2),
                                    'status': 'connected',
                                    'timestamp': time.time()
                                }
                                links_data.append(link_data)

                if links_data:
                    self.db.links.insert_many(links_data)
                
                self.log_message(f"✨ Simulation Started: Created {len(nodes_data)} Nodes and {len(links_data)} Links.")
                
                # Tự động gửi thông báo cập nhật qua WebSocket
                self.socketio.emit('network_update', {
                    'nodes': self._serialize_mongodb_list(nodes_data), 
                    'links': self._serialize_mongodb_list(links_data)
                })

                return jsonify({
                    'status': 'success', 
                    'nodes_created': len(nodes_data), 
                    'links_created': len(links_data)
                })
            
            except Exception as e:
                self.log_message(f"❌ Simulation Error: {str(e)}")
                return jsonify({'status': 'error', 'message': str(e)}), 500
        
        @self.flask_app.route('/api/register', methods=['POST'])
        def register_node():
            data = request.json
            self.db.nodes.update_one(
                {'node_id': data['node_id']},
                {'$set': {**data, 'timestamp': time.time()}},
                upsert=True
            )
            self.log_message(f"📡 Node registered: {data['node_id']}")
            self.socketio.emit('node_update', data)
            return jsonify({'status': 'success'})
        
        @self.flask_app.route('/api/update-link', methods=['POST'])
        def update_link():
            data = request.json
            self.db.links.update_one(
                {'from_node': data['from_node'], 'to_node': data['to_node']},
                {'$set': {**data, 'timestamp': time.time()}},
                upsert=True
            )
            return jsonify({'status': 'success'})
        
        @self.flask_app.route('/api/run-pso', methods=['POST'])
        def run_pso():
            try:
                from pso_optimizer import PSOOptimizer 
                start_ts = time.time()
                optimizer = PSOOptimizer()
                best_pos, best_cost = optimizer.run_optimization()
                exec_time = time.time() - start_ts
                
                result = {
                    'status': 'success',
                    'best_cost': float(best_cost),
                    'execution_time': round(exec_time, 3),
                    'solution_size': int(len(best_pos)),
                    'timestamp': datetime.now().isoformat()
                }
                
                self.socketio.emit('pso_complete', result)
                self.log_message(f"🎯 PSO Optimization Complete - Best Cost: {best_cost:.6f}")
                return jsonify(result)
                
            except Exception as e:
                self.log_message(f"❌ PSO Error: {str(e)}")
                return jsonify({'status': 'error', 'message': str(e)}), 500

        @self.flask_app.route('/api/reset', methods=['POST'])
        def reset_network():
            """Clear current network state (nodes and links)."""
            try:
                self.db.nodes.delete_many({})
                self.db.links.delete_many({})
                self.socketio.emit('network_reset', {'timestamp': datetime.now().isoformat()})
                self.log_message("🧹 Network database reset")
                return jsonify({'status': 'success'})
            except Exception as e:
                self.log_message(f"❌ Reset Error: {str(e)}")
                return jsonify({'status': 'error', 'message': str(e)}), 500
        
        @self.socketio.on('connect')
        def handle_connect():
            self.log_message("🔌 Client connected to WebSocket")
        
        @self.socketio.on('disconnect')
        def handle_disconnect():
            self.log_message("❌ Client disconnected from WebSocket")
    
    def start_server(self):
        def run_flask():
            self.log_message("🚀 Starting SAGSIN Server on http://localhost:5000")
            self.socketio.run(self.flask_app, host='0.0.0.0', port=5000, debug=False, use_reloader=False, allow_unsafe_werkzeug=True)

        self.server_thread = threading.Thread(target=run_flask, daemon=True)
        self.server_thread.start()

        self.is_running = True
        self.start_btn.state(['disabled'])
        self.stop_btn.state(['!disabled'])
        self.status_var.set("🟢 SERVER RUNNING - Port 5000")
        
        self.start_time = time.time()
        self.log_message("✅ Server started successfully!")
        self.log_message("📡 Ready to accept client connections...")
    
    def stop_server(self):
        self.is_running = False
        self.start_btn.state(['!disabled'])
        self.stop_btn.state(['disabled'])
        self.status_var.set("🔴 SERVER STOPPED")
        
        self.log_message("🛑 Server stopped")
    
    def update_stats(self):
        if self.is_running:
            # Update node count
            node_count = self.db.nodes.count_documents({})
            self.nodes_var.set(f"Nodes: {node_count}")
            
            # Update link count
            link_count = self.db.links.count_documents({})
            self.links_var.set(f"Links: {link_count}")
            
            # Update uptime
            if self.start_time:
                uptime = int(time.time() - self.start_time)
                self.uptime_var.set(f"Uptime: {uptime}s")
        
        self.root.after(1000, self.update_stats)
    
    def log_message(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
        
        # Color coding
        if "✅" in message or "🚀" in message or "✨" in message:
            self.log_text.tag_add("success", "end-2l", "end-1l")
            self.log_text.tag_config("success", foreground="#00ff88")
        elif "❌" in message or "🛑" in message:
            self.log_text.tag_add("error", "end-2l", "end-1l")
            self.log_text.tag_config("error", foreground="#ff4444")
        elif "⚠️" in message or "🔌" in message:
            self.log_text.tag_add("warning", "end-2l", "end-1l")
            self.log_text.tag_config("warning", foreground="#ffaa00")
    
    def clear_logs(self):
        self.log_text.delete(1.0, tk.END)
        self.log_message("🧹 Logs cleared")

def main():
    root = tk.Tk()
    app = SAGSINServerApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()