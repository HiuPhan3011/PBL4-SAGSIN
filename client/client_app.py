import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import time
import random
import requests
from datetime import datetime
import json

class SAGSINClientApp:
    def __init__(self, root):
        self.root = root
        self.root.title("📡 SAGSIN Network Client - Node Management")
        self.root.geometry("1200x800")
        self.root.configure(bg='#1e1e1e')
        
        # Client state
        # QUAN TRỌNG: Thay đổi URL này nếu chạy trên máy khác
        self.server_url = "http://localhost:5000"
        self.is_connected = False
        self.nodes = []
        self.simulation_active = False
        self.simulation_thread = None
        
        # Performance metrics
        self.performance_data = {
            'messages_sent': 0,
            'connections_established': 0,
            'data_transferred': 0
        }
        
        self.setup_gui()
        self.test_connection()
    
    def setup_gui(self):
        # Main frame
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Header
        header_frame = tk.Frame(main_frame, bg='#1e1e1e')
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        title_label = tk.Label(header_frame, 
                              text="📡 SAGSIN NETWORK CLIENT - Intelligent Node Management",
                              font=('Arial', 16, 'bold'),
                              fg='#00ff88', bg='#1e1e1e')
        title_label.pack(side=tk.LEFT)
        
        self.connection_var = tk.StringVar(value="🔴 DISCONNECTED")
        connection_label = tk.Label(header_frame, textvariable=self.connection_var,
                                   font=('Arial', 12, 'bold'), fg='#ff4444', bg='#1e1e1e')
        connection_label.pack(side=tk.RIGHT)
        
        # Control panel
        control_frame = ttk.LabelFrame(main_frame, text="Node Management Controls", padding=10)
        control_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Control buttons grid
        control_grid = tk.Frame(control_frame, bg='#1e1e1e')
        control_grid.pack(fill=tk.X)
        
        # Đã cập nhật các nút theo yêu cầu
        buttons = [
            ("🔄 REFRESH NODES", self.refresh_data, "#00aa44"),
            ("🛰️ START SIMULATION", self.start_simulation, "#ff6b00"),
            ("⏸️ PAUSE SIMULATION", self.pause_simulation, "#ffaa00"),
            ("🛑 STOP SIMULATION", self.stop_simulation, "#ff4444"),
            ("📊 NODE STATISTICS", self.show_statistics, "#00a8ff"),
            ("🧹 RESET NETWORK", self.reset_network, "#9c88ff")
        ]
        
        for i, (text, command, color) in enumerate(buttons):
            btn = tk.Button(control_grid, text=text, command=command,
                          bg=color, fg='white', font=('Arial', 9, 'bold'),
                          height=2, width=18)
            btn.grid(row=i//3, column=i%3, padx=5, pady=5, sticky='ew')
        
        # Configure grid weights
        for i in range(3):
            control_grid.columnconfigure(i, weight=1)
        
        # Stats overview
        stats_frame = ttk.LabelFrame(main_frame, text="Real-time Node Statistics", padding=10)
        stats_frame.pack(fill=tk.X, pady=(0, 10))
        
        stats_grid = tk.Frame(stats_frame, bg='#1e1e1e')
        stats_grid.pack(fill=tk.X)
        
        self.stats_vars = {
            'total_nodes': tk.StringVar(value="📊 Total Nodes: 0"),
            'active_nodes': tk.StringVar(value="🟢 Active Nodes: 0"),
            'messages': tk.StringVar(value="📨 Messages Sent: 0"),
            'data': tk.StringVar(value="💾 Data Transferred: 0 MB"),
            'connections': tk.StringVar(value="🔗 Connections: 0"),
            'health': tk.StringVar(value="💚 Network Health: Good")
        }
        
        for i, (key, var) in enumerate(self.stats_vars.items()):
            label = tk.Label(stats_grid, textvariable=var, font=('Arial', 10, 'bold'),
                            fg='#00ff88', bg='#1e1e1e')
            label.grid(row=i//3, column=i%3, sticky='w', padx=20, pady=5)
        
        # Main content area
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left panel - Node management
        left_panel = ttk.Frame(content_frame)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # Node list frame
        nodes_frame = ttk.LabelFrame(left_panel, text="Managed Network Nodes", padding=10)
        nodes_frame.pack(fill=tk.BOTH, expand=True)
        
        # Node treeview
        columns = ('ID', 'Type', 'Status', 'Location', 'Resources', 'Last Update')
        self.nodes_tree = ttk.Treeview(nodes_frame, columns=columns, show='headings', height=15)
        
        column_widths = {'ID': 80, 'Type': 100, 'Status': 100, 'Location': 120, 'Resources': 150, 'Last Update': 120}
        for col in columns:
            self.nodes_tree.heading(col, text=col)
            self.nodes_tree.column(col, width=column_widths[col])
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(nodes_frame, orient=tk.VERTICAL, command=self.nodes_tree.yview)
        h_scrollbar = ttk.Scrollbar(nodes_frame, orient=tk.HORIZONTAL, command=self.nodes_tree.xview)
        self.nodes_tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        self.nodes_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Right panel - Logs and details
        right_panel = ttk.Frame(content_frame, width=400)
        right_panel.pack(side=tk.RIGHT, fill=tk.Y)
        right_panel.pack_propagate(False)
        
        # Node details frame
        details_frame = ttk.LabelFrame(right_panel, text="Selected Node Details", padding=10)
        details_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.details_text = scrolledtext.ScrolledText(details_frame, height=12, width=45,
                                                     bg='#2d2d2d', fg='#ffffff',
                                                     font=('Consolas', 9))
        self.details_text.pack(fill=tk.BOTH, expand=True)
        self.details_text.insert(tk.END, "Select a node to view details...\n")
        self.details_text.config(state=tk.DISABLED)
        
        # Bind node selection
        self.nodes_tree.bind('<<TreeviewSelect>>', self.on_node_select)
        
        # Activity log frame
        log_frame = ttk.LabelFrame(right_panel, text="Activity Log", padding=10)
        log_frame.pack(fill=tk.BOTH, expand=True)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=15,
                                                 bg='#2d2d2d', fg='#ffffff',
                                                 font=('Consolas', 9))
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # Start background updates
        self.start_background_updates()
    
    def test_connection(self):
        """Kiểm tra kết nối đến server"""
        def check_connection():
            try:
                response = requests.get(f"{self.server_url}/api/nodes", timeout=5)
                if response.status_code == 200:
                    self.is_connected = True
                    self.connection_var.set("🟢 CONNECTED")
                    self.log_message("✅ Connected to SAGSIN server")
                else:
                    self.is_connected = False
                    self.connection_var.set("🔴 DISCONNECTED")
            except requests.exceptions.RequestException:
                self.is_connected = False
                self.connection_var.set("🔴 DISCONNECTED")
            
            self.root.after(5000, self.test_connection)  # Check again after 5 seconds
        
        # Chỉ chạy log "Connected" một lần
        if not self.is_connected:
            threading.Thread(target=check_connection, daemon=True).start()
        else:
            self.root.after(5000, self.test_connection)
    
    def start_simulation(self):
        """Bắt đầu mô phỏng hoạt động mạng"""
        if not self.is_connected:
            messagebox.showwarning("Connection Error", "Not connected to server!")
            return
        
        if not self.nodes:
            messagebox.showwarning("No Nodes", "No nodes loaded to simulate. Please 'Refresh Nodes' first.")
            return

        if self.simulation_active:
            messagebox.showinfo("Simulation", "Simulation is already running!")
            return
        
        self.simulation_active = True
        self.log_message("🎬 Starting network activity simulation...")
        
        self.simulation_thread = threading.Thread(target=self.run_simulation, daemon=True)
        self.simulation_thread.start()
        
        messagebox.showinfo("Simulation Started", 
                          "Network simulation started!\n\n"
                          "• Nodes will establish connections\n"
                          "• Data will be transmitted\n"
                          "• Network metrics will be updated")
    
    def pause_simulation(self):
        """Tạm dừng mô phỏng"""
        if self.simulation_active:
            self.simulation_active = False
            self.log_message("⏸️ Simulation paused")
            messagebox.showinfo("Simulation", "Simulation paused")
        else:
            messagebox.showinfo("Simulation", "No active simulation to pause")
    
    def stop_simulation(self):
        """Dừng mô phỏng"""
        self.simulation_active = False
        self.log_message("🛑 Simulation stopped")
        messagebox.showinfo("Simulation", "Simulation stopped")
    
    def run_simulation(self):
        """Chạy mô phỏng hoạt động mạng (dựa trên các node đã tải)"""
        iteration = 0
        while self.simulation_active and self.is_connected:
            try:
                iteration += 1
                self.log_message(f"🔄 Simulation iteration {iteration}")
                
                # Mô phỏng hoạt động cho từng node
                active_nodes = [n for n in self.nodes if n.get('status') == 'active']
                if not active_nodes:
                    self.log_message("⚠️ No active nodes to simulate.")
                    time.sleep(5)
                    continue

                for node in active_nodes:
                    if not self.simulation_active:
                        break
                    
                    # Tạo kết nối ngẫu nhiên
                    num_connections = random.randint(1, 3)
                    for _ in range(num_connections):
                        target_node = random.choice(active_nodes)
                        if target_node['node_id'] != node['node_id']:
                            # Tạo link data
                            link_data = {
                                'from_node': node['node_id'],
                                'to_node': target_node['node_id'],
                                'current_delay': random.uniform(5, 60),
                                'available_bandwidth': random.uniform(10, node.get('resources', {}).get('max_bandwidth', 50)),
                                'packet_loss': random.uniform(0.1, 2.0)
                            }
                            
                            try:
                                # Gửi cập nhật link lên server
                                response = requests.post(f"{self.server_url}/api/update-link", 
                                                       json=link_data, timeout=2)
                                if response.status_code == 200:
                                    self.performance_data['connections_established'] += 1
                                    self.performance_data['messages_sent'] += 1
                                    self.performance_data['data_transferred'] += random.randint(1, 10)
                            except requests.exceptions.RequestException:
                                pass # Bỏ qua lỗi timeout/connection khi mô phỏng
                
                # Cập nhật statistics
                self.update_performance_stats()
                
                time.sleep(random.uniform(3, 6))
                
            except Exception as e:
                self.log_message(f"⚠️ Simulation error: {e}")
                time.sleep(5)
    
    def refresh_data(self):
        """Làm mới dữ liệu từ server (chức năng của nút REFRESH NODES)"""
        if not self.is_connected:
            self.log_message("⚠️ Cannot refresh: Not connected to server")
            return
        
        self.log_message("🔄 Fetching node data from server...")
        
        def fetch_data():
            try:
                response = requests.get(f"{self.server_url}/api/nodes", timeout=5)
                if response.status_code == 200:
                    self.nodes = response.json()
                    # Cập nhật GUI trên main thread
                    self.root.after(0, self.update_node_tree)
                    self.log_message(f"📊 Node data refreshed. Found {len(self.nodes)} nodes.")
                else:
                    self.log_message(f"❌ Server error: {response.status_code}")
            except Exception as e:
                self.log_message(f"❌ Error refreshing data: {e}")
        
        threading.Thread(target=fetch_data, daemon=True).start()

    def reset_network(self):
        """Gửi yêu cầu reset network đến server (chức năng nút RESET NETWORK)"""
        if not self.is_connected:
            messagebox.showwarning("Connection Error", "Not connected to server!")
            return

        if messagebox.askyesno("Confirm Reset", 
                              "Are you sure you want to delete ALL nodes and links from the database?"):
            try:
                self.log_message("🧹 Sending network reset request...")
                response = requests.post(f"{self.server_url}/api/reset", timeout=5)
                if response.status_code == 200:
                    self.log_message("✅ Network reset successfully.")
                    self.nodes = [] # Xóa node list cục bộ
                    self.update_node_tree()
                    messagebox.showinfo("Reset Complete", "Network has been reset.")
                else:
                    self.log_message(f"❌ Reset failed. Server status: {response.status_code}")
                    messagebox.showerror("Reset Error", f"Failed to reset network. Server status: {response.status_code}")
            except Exception as e:
                self.log_message(f"❌ Reset error: {e}")
                messagebox.showerror("Reset Error", f"Error: {str(e)}")
    
    def update_node_tree(self):
        """Cập nhật treeview nodes"""
        self.nodes_tree.delete(*self.nodes_tree.get_children())
        
        for node in self.nodes:
            pos = node.get('position', {})
            location = f"({pos.get('x', 0)},{pos.get('y', 0)})"
            
            resources = node.get('resources', {})
            resource_str = f"BW:{resources.get('max_bandwidth', 0)}MB"
            
            last_update_timestamp = node.get('timestamp')
            if last_update_timestamp:
                try:
                    last_update = datetime.fromtimestamp(last_update_timestamp).strftime("%H:%M:%S")
                except:
                    last_update = "N/A"
            else:
                last_update = datetime.now().strftime("%H:%M:%S")

            status_raw = str(node.get('status')).lower()
            if status_raw == 'active':
                status = "🟢 Active"
            elif status_raw == 'idle':
                status = "🟡 Idle"
            else:
                status = f"⚪ {node.get('status','unknown')}"
            
            self.nodes_tree.insert('', tk.END, values=(
                node['node_id'],
                node['node_type'],
                status,
                location,
                resource_str,
                last_update
            ))
    
    def update_performance_stats(self):
        """Cập nhật performance statistics"""
        total_nodes = len(self.nodes)
        active_nodes = len([n for n in self.nodes if n.get('status') == 'active'])
        
        self.stats_vars['total_nodes'].set(f"📊 Total Nodes: {total_nodes}")
        self.stats_vars['active_nodes'].set(f"🟢 Active Nodes: {active_nodes}")
        self.stats_vars['messages'].set(f"📨 Messages Sent: {self.performance_data['messages_sent']}")
        self.stats_vars['data'].set(f"💾 Data Transferred: {self.performance_data['data_transferred']} MB")
        self.stats_vars['connections'].set(f"🔗 Connections: {self.performance_data['connections_established']}")
        
        # Network health based on active nodes
        health_ratio = active_nodes / total_nodes if total_nodes > 0 else 0
        if health_ratio > 0.8:
            self.stats_vars['health'].set("💚 Network Health: Excellent")
        elif health_ratio > 0.6:
            self.stats_vars['health'].set("💛 Network Health: Good")
        else:
            self.stats_vars['health'].set("🔴 Network Health: Poor")
    
    def on_node_select(self, event):
        """Xử lý khi chọn node"""
        selection = self.nodes_tree.selection()
        if not selection:
            return
        
        item = selection[0]
        node_id = self.nodes_tree.item(item, 'values')[0]
        
        # Tìm node tương ứng
        node = next((n for n in self.nodes if n['node_id'] == node_id), None)
        if node:
            self.show_node_details(node)
    
    def show_node_details(self, node):
        """Hiển thị chi tiết node"""
        self.details_text.config(state=tk.NORMAL)
        self.details_text.delete(1.0, tk.END)
        
        details = f"""🔍 NODE DETAILS: {node['node_id']}

📋 Basic Information:
├─ Type: {node['node_type']}
├─ Status: {node.get('status', 'unknown')}
└─ ID: {node['node_id']}

📍 Position (DB):
├─ X (Lon): {node.get('position', {}).get('x', 0)}
├─ Y (Lat): {node.get('position', {}).get('y', 0)}
└─ Z (Alt): {node.get('position', {}).get('z', 0)}

💾 Resources:
├─ Max Bandwidth: {node.get('resources', {}).get('max_bandwidth', 0)} Mbps
├─ Energy: {node.get('resources', {}).get('energy', 0)}%
└─ Memory: {node.get('resources', {}).get('memory', 0)} MB

📊 Performance:
├─ Messages Sent: {random.randint(100, 1000)}
├─ Data Transferred: {random.randint(50, 500)} MB
└─ Uptime: {random.randint(1, 24)} hours

🛠️ Configuration:
├─ Protocol: TCP/IP
├─ Security: AES-256
└─ Priority: {random.choice(['High', 'Medium', 'Low'])}
"""
        
        self.details_text.insert(tk.END, details)
        self.details_text.config(state=tk.DISABLED)
    
    def show_statistics(self):
        """Hiển thị thống kê chi tiết"""
        stats_window = tk.Toplevel(self.root)
        stats_window.title("📈 Detailed Network Statistics")
        stats_window.geometry("600x400")
        stats_window.configure(bg='#1e1e1e')
        
        stats_text = scrolledtext.ScrolledText(stats_window, bg='#2d2d2d', fg='white',
                                              font=('Consolas', 10))
        stats_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        stats_content = f"""📊 SAGSIN NETWORK STATISTICS
Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

🌐 NETWORK OVERVIEW:
├─ Total Nodes: {len(self.nodes)}
├─ Active Nodes: {len([n for n in self.nodes if n.get('status') == 'active'])}
├─ Satellite Nodes: {len([n for n in self.nodes if n['node_type'] == 'SATELLITE'])}
├─ UAV Nodes: {len([n for n in self.nodes if n['node_type'] == 'UAV'])}
├─ Ground Stations: {len([n for n in self.nodes if n['node_type'] == 'GROUND'])}
└─ Sea Nodes: {len([n for n in self.nodes if n['node_type'] == 'SEA'])}

📈 PERFORMANCE METRICS:
├─ Messages Sent: {self.performance_data['messages_sent']}
├─ Connections Established: {self.performance_data['connections_established']}
├─ Data Transferred: {self.performance_data['data_transferred']} MB
├─ Average Bandwidth: {sum(n.get('resources', {}).get('max_bandwidth', 0) for n in self.nodes) / len(self.nodes) if self.nodes else 0:.1f} Mbps
└─ Network Health: {self.stats_vars['health'].get()}

🔧 SYSTEM STATUS:
├─ Server Connection: {'Connected' if self.is_connected else 'Disconnected'}
├─ Simulation: {'Running' if self.simulation_active else 'Stopped'}
├─ Last Update: {datetime.now().strftime("%H:%M:%S")}
"""
        
        stats_text.insert(tk.END, stats_content)
        stats_text.config(state=tk.DISABLED)
    
    def log_message(self, message):
        """Ghi log message"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        
        # Đảm bảo cập nhật GUI từ main thread
        def write_log():
            self.log_text.insert(tk.END, log_entry)
            self.log_text.see(tk.END)
        
        try:
            # Nếu đang ở main thread
            self.root.after(0, write_log)
        except:
            # Nếu main thread đã tắt
            pass
    
    def start_background_updates(self):
        """Bắt đầu cập nhật background"""
        def update_loop():
            while True:
                if self.is_connected and not self.simulation_active:
                    # Tự động refresh data nếu simulation không chạy
                    self.refresh_data()
                
                # Cập nhật stats bất kể simulation
                self.root.after(0, self.update_performance_stats)
                
                time.sleep(10)  # Update every 10 seconds
        
        threading.Thread(target=update_loop, daemon=True).start()

def main():
    root = tk.Tk()
    app = SAGSINClientApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()