import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from mpl_toolkits.mplot3d import Axes3D
import matplotlib.animation as animation
import numpy as np
import requests
import threading
import time
from datetime import datetime
try:
    from config import SERVER_URL
except Exception:
    SERVER_URL = None

class SAGSIN3DDashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("🛰️ SAGSIN 3D NETWORK DASHBOARD - Satellite Visualization")
        self.root.geometry("1600x1000")
        self.root.configure(bg='#0a0a2a')
        
        # Network data
        self.nodes = []
        self.links = []
        self.performance_history = []
        self.animation_running = True
        
        # Server connection
        self.server_url = SERVER_URL() if callable(SERVER_URL) else "http://localhost:5000"
        self.connected = False
        self.selected_node_id = None
        self.show_idle_only = tk.BooleanVar(value=False)
        
        # ✅ IMPROVED: Earth và visualization parameters
        self.earth_radius = 6.0  # Giảm xuống để dễ nhìn
        self.visualization_scale = 100.0  # Scale để convert DB coords [0-1000] về [-1, 1]
        
        # Altitude scaling cho từng loại node
        self.altitude_scales = {
            'SATELLITE': 4.0,   # Satellite cao nhất
            'UAV': 1.5,         # UAV tầm trung
            'GROUND': 0.0,      # Ground ở mặt đất
            'SEA': 0.0          # Sea ở mặt biển
        }
        
        self.setup_gui()
        self.start_data_updates()
        
    def setup_gui(self):
        # Main frame
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Header with space theme
        header_frame = tk.Frame(main_frame, bg='#0a0a2a')
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        title_label = tk.Label(header_frame, 
                              text="🌐 SAGSIN 3D NETWORK VISUALIZATION - Space-Air-Ground-Sea Integrated System",
                              font=('Arial', 20, 'bold'),
                              fg='#00ffff', bg='#0a0a2a')
        title_label.pack(side=tk.LEFT)
        
        self.connection_var = tk.StringVar(value="🔴 OFFLINE")
        connection_label = tk.Label(header_frame, textvariable=self.connection_var,
                                   font=('Arial', 12, 'bold'), fg='#ff4444', bg='#0a0a2a')
        connection_label.pack(side=tk.RIGHT)
        
        # Main content area
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left panel - 3D Visualization
        left_panel = ttk.Frame(content_frame)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # 3D Visualization frame
        viz_frame = ttk.LabelFrame(left_panel, text="3D Satellite Network Visualization", padding=10)
        viz_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create 3D figure
        self.fig = plt.Figure(figsize=(10, 8), facecolor='#0a0a2a')
        self.ax = self.fig.add_subplot(111, projection='3d')
        self.ax.set_facecolor('#0a0a2a')
        
        # ✅ IMPROVED: Góc nhìn camera tốt hơn
        self.ax.view_init(elev=25, azim=45)
        
        self.canvas = FigureCanvasTkAgg(self.fig, viz_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Right panel - Controls and info
        right_panel = ttk.Frame(content_frame, width=400)
        right_panel.pack(side=tk.RIGHT, fill=tk.Y)
        right_panel.pack_propagate(False)
        
        # Network stats
        stats_frame = ttk.LabelFrame(right_panel, text="🌐 Network Statistics", padding=10)
        stats_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.stats_vars = {
            'nodes': tk.StringVar(value="🛰️ Satellites: 0"),
            'uavs': tk.StringVar(value="✈️ UAVs: 0"),
            'ground': tk.StringVar(value="🏠 Ground Stations: 0"),
            'sea': tk.StringVar(value="🚢 Sea Nodes: 0"),
            'links': tk.StringVar(value="🔗 Active Links: 0"),
            'delay': tk.StringVar(value="⏱️ Avg Delay: 0ms")
        }
        
        for var in self.stats_vars.values():
            label = tk.Label(stats_frame, textvariable=var, font=('Arial', 10, 'bold'),
                            fg='#00ff88', bg='#0a0a2a', anchor='w')
            label.pack(fill=tk.X, pady=2)
        
        # PSO Control
        pso_frame = ttk.LabelFrame(right_panel, text="🚀 PSO Optimization", padding=10)
        pso_frame.pack(fill=tk.X, pady=(0, 10))
        
        pso_desc = tk.Label(pso_frame, 
                           text="Particle Swarm Optimization for intelligent resource allocation across space, air, ground, and sea networks",
                           wraplength=350, justify=tk.LEFT, bg='#0a0a2a', fg='#cccccc',
                           font=('Arial', 9))
        pso_desc.pack(fill=tk.X, pady=(0, 10))
        
        self.run_pso_btn = tk.Button(pso_frame, text="🎯 RUN PSO OPTIMIZATION", 
                                    command=self.run_pso_optimization,
                                    bg='#ff6b00', fg='white', font=('Arial', 11, 'bold'),
                                    height=2, width=25)
        self.run_pso_btn.pack(fill=tk.X, pady=(0, 5))
        
        self.reset_btn = tk.Button(pso_frame, text="🔄 RESET NETWORK", 
                                  command=self.reset_network,
                                  bg='#00a8ff', fg='white', font=('Arial', 10, 'bold'))
        self.reset_btn.pack(fill=tk.X)
        
        # Performance metrics
        perf_frame = ttk.LabelFrame(right_panel, text="📊 Performance Metrics", padding=10)
        perf_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.throughput_var = tk.StringVar(value="📈 Throughput: 0 Mbps")
        self.latency_var = tk.StringVar(value="⏰ Latency: 0 ms")
        self.health_var = tk.StringVar(value="💚 Network Health: Excellent")
        
        metrics = [self.throughput_var, self.latency_var, self.health_var]
        colors = ['#00ff88', '#ffaa00', '#00a8ff']
        
        for var, color in zip(metrics, colors):
            label = tk.Label(perf_frame, textvariable=var, font=('Arial', 10, 'bold'),
                            fg=color, bg='#0a0a2a', anchor='w')
            label.pack(fill=tk.X, pady=3)
        
        # Node list
        nodes_frame = ttk.LabelFrame(right_panel, text="📡 Active Nodes", padding=10)
        nodes_frame.pack(fill=tk.BOTH, expand=True)

        # Idle filter toggle
        filter_row = ttk.Frame(nodes_frame)
        filter_row.pack(fill=tk.X, pady=(0,6))
        ttk.Checkbutton(filter_row, text="Show only Idle/Non-Active", variable=self.show_idle_only,
                        command=self.update_node_tree).pack(side=tk.LEFT)
        
        # Treeview for nodes
        columns = ('Node', 'Type', 'Status', 'Position')
        self.nodes_tree = ttk.Treeview(nodes_frame, columns=columns, show='headings', height=12)
        
        for col in columns:
            self.nodes_tree.heading(col, text=col)
            self.nodes_tree.column(col, width=80)
        
        scrollbar = ttk.Scrollbar(nodes_frame, orient=tk.VERTICAL, command=self.nodes_tree.yview)
        self.nodes_tree.configure(yscrollcommand=scrollbar.set)
        
        self.nodes_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Node detail panel
        details = ttk.LabelFrame(right_panel, text="🔎 Node Details", padding=10)
        details.pack(fill=tk.X, pady=(8,0))
        self.detail_var = tk.StringVar(value="Select a node to view details")
        ttk.Label(details, textvariable=self.detail_var, justify='left', wraplength=360).pack(fill=tk.X)

        # Bind selection
        self.nodes_tree.bind('<<TreeviewSelect>>', self.on_node_select)
        
        # Start 3D animation
        self.ani = animation.FuncAnimation(self.fig, self.update_3d_visualization, 
                                          interval=50, cache_frame_data=False)
        
    def create_earth(self):
        """Tạo Trái Đất 3D"""
        u = np.linspace(0, 2 * np.pi, 40)
        v = np.linspace(0, np.pi, 40)
        
        x = self.earth_radius * np.outer(np.cos(u), np.sin(v))
        y = self.earth_radius * np.outer(np.sin(u), np.sin(v))
        z = self.earth_radius * np.outer(np.ones(np.size(u)), np.cos(v))
        
        return x, y, z
    
    def update_3d_visualization(self, frame):
        """✅ IMPROVED: Cập nhật visualization 3D với trục cố định"""
        self.ax.clear()
        self.ax.set_facecolor('#0a0a2a')
        
        # Vẽ Trái Đất (xoay)
        earth_x, earth_y, earth_z = self.create_earth()
        
        # Tính toán góc xoay cho Trái Đất
        phase = (time.time() * 0.05) % (2 * np.pi)  # Xoay chậm hơn
        rot_x = earth_x * np.cos(phase) - earth_y * np.sin(phase)
        rot_y = earth_x * np.sin(phase) + earth_y * np.cos(phase)
        
        # Vẽ bề mặt Trái Đất đã xoay
        self.ax.plot_surface(rot_x, rot_y, earth_z, color='#2e86ab', alpha=0.5, 
                            rcount=25, ccount=25, linewidth=0, antialiased=True)
        
        # Vẽ quỹ đạo mẫu (tĩnh - không xoay)
        self.draw_orbit_rings()
        
        if not self.nodes:
            self.show_demo_network()
        else:
            self.plot_actual_network()
        
        # ✅ FIXED: Trục tọa độ CỐ ĐỊNH - không xoay theo camera
        self.ax.set_xlabel('X (East-West)', color='white', labelpad=10, fontsize=9)
        self.ax.set_ylabel('Y (North-South)', color='white', labelpad=10, fontsize=9)
        self.ax.set_zlabel('Z (Altitude)', color='white', labelpad=10, fontsize=9)
        
        # Giới hạn trục để giữ tỷ lệ
        limit = self.earth_radius * 2.0
        self.ax.set_xlim([-limit, limit])
        self.ax.set_ylim([-limit, limit])
        self.ax.set_zlim([-limit, limit])
        
        # ✅ IMPROVED: Styling trục
        self.ax.tick_params(colors='white', labelsize=7, pad=2)
        self.ax.xaxis.pane.fill = False
        self.ax.yaxis.pane.fill = False
        self.ax.zaxis.pane.fill = False
        self.ax.xaxis.pane.set_edgecolor('#1a1a3a')
        self.ax.yaxis.pane.set_edgecolor('#1a1a3a')
        self.ax.zaxis.pane.set_edgecolor('#1a1a3a')
        self.ax.grid(True, alpha=0.15, color='white', linewidth=0.5)
        
        # ✅ IMPROVED: Title rõ ràng hơn
        self.ax.set_title('SAGSIN 3D Network - Real-time Visualization\n(Earth Rotates | Axes Fixed)', 
                         color='white', fontsize=11, pad=15, fontweight='bold')
        
        # ✅ FIXED: Giữ góc nhìn camera cố định
        self.ax.view_init(elev=25, azim=45)
        
        self.canvas.draw()
    
    def draw_orbit_rings(self):
        """✅ NEW: Vẽ các vòng quỹ đạo tham chiếu"""
        theta = np.linspace(0, 2 * np.pi, 100)
        
        # Quỹ đạo UAV (thấp)
        uav_radius = self.earth_radius + 1.5
        x_uav = uav_radius * np.cos(theta)
        y_uav = uav_radius * np.sin(theta)
        z_uav = np.zeros_like(theta)
        self.ax.plot(x_uav, y_uav, z_uav, '--', color='#ff9800', alpha=0.3, linewidth=1, label='UAV Orbit')
        
        # Quỹ đạo Satellite (cao)
        sat_radius = self.earth_radius + 4.0
        x_sat = sat_radius * np.cos(theta)
        y_sat = sat_radius * np.sin(theta)
        z_sat = np.zeros_like(theta)
        self.ax.plot(x_sat, y_sat, z_sat, '--', color='#ff0000', alpha=0.3, linewidth=1, label='Satellite Orbit')
    
    def show_demo_network(self):
        """✅ IMPROVED: Demo network với tọa độ chuẩn"""
        # Demo satellites
        demo_sat = {'node_type': 'SATELLITE', 'position': {'x': 600, 'y': 500, 'z': 700}}
        x, y, z = self.get_node_position(demo_sat)
        self.ax.scatter(x, y, z, c='red', s=120, marker='^', label='Satellite', edgecolors='white', linewidths=1.5)
        self.ax.plot([x, 0], [y, 0], [z, 0], color='#ff0000', alpha=0.2, linestyle=':', linewidth=1)

        # Demo UAVs
        demo_uav = {'node_type': 'UAV', 'position': {'x': 300, 'y': 700, 'z': 200}}
        x, y, z = self.get_node_position(demo_uav)
        self.ax.scatter(x, y, z, c='orange', s=100, marker='D', label='UAV', edgecolors='white', linewidths=1.5)
        self.ax.plot([x, 0], [y, 0], [z, 0], color='#ff9800', alpha=0.2, linestyle=':', linewidth=1)

        # Demo ground stations
        demo_gnd = {'node_type': 'GROUND', 'position': {'x': 400, 'y': 400, 'z': 10}}
        x, y, z = self.get_node_position(demo_gnd)
        self.ax.scatter(x, y, z, c='green', s=80, marker='s', label='Ground', edgecolors='white', linewidths=1.5)
        
        # Demo sea nodes
        demo_sea = {'node_type': 'SEA', 'position': {'x': 800, 'y': 300, 'z': 5}}
        x, y, z = self.get_node_position(demo_sea)
        self.ax.scatter(x, y, z, c='blue', s=80, marker='o', label='Sea', edgecolors='white', linewidths=1.5)
        
        # Legend
        self.ax.legend(loc='upper left', fontsize=8, facecolor='#0a0a2a', 
                      edgecolor='white', labelcolor='white', framealpha=0.8)
    
    def plot_actual_network(self):
        """✅ IMPROVED: Vẽ network thực tế với styling tốt hơn"""
        node_colors = {'SATELLITE': '#ff0000', 'UAV': '#ff9800', 'GROUND': '#00ff00', 'SEA': '#0099ff'}
        node_markers = {'SATELLITE': '^', 'UAV': 'D', 'GROUND': 's', 'SEA': 'o'}
        node_sizes = {'SATELLITE': 120, 'UAV': 100, 'GROUND': 80, 'SEA': 80}
        
        node_positions = {}
        plotted_types = set()

        # Vẽ nodes
        for node in self.nodes:
            node_type = node['node_type']
            x, y, z = self.get_node_position(node)
            node_positions[node['node_id']] = (x, y, z)
            
            color = node_colors.get(node_type, 'gray')
            marker = node_markers.get(node_type, 'o')
            size = node_sizes.get(node_type, 50)
            
            # Highlight selected node
            if self.selected_node_id == node.get('node_id'):
                size = size * 1.8
                self.ax.scatter(x, y, z, c='yellow', s=size*1.5, marker='*', 
                              edgecolors='white', linewidths=2.5, zorder=100)
            
            # Plot node với label (chỉ một lần cho mỗi type)
            label = node_type if node_type not in plotted_types else None
            if label:
                plotted_types.add(node_type)
            
            self.ax.scatter(x, y, z, c=color, s=size, marker=marker, 
                          edgecolors='white', linewidths=1.5, alpha=0.9, label=label)
            
            # Vẽ đường giống xuống tâm (chỉ cho node trên không)
            if node_type in ['SATELLITE', 'UAV']:
                self.ax.plot([x, 0], [y, 0], [z, 0], color=color, alpha=0.15, 
                           linestyle=':', linewidth=1)
        
        # Vẽ links
        for link in self.links:
            from_pos = node_positions.get(link['from_node'])
            to_pos = node_positions.get(link['to_node'])
            
            if from_pos and to_pos:
                delay = link.get('current_delay', 10)
                
                # Color based on delay
                if delay < 20:
                    color, alpha = '#00ff00', 0.6
                elif delay < 40:
                    color, alpha = '#ffaa00', 0.5
                else:
                    color, alpha = '#ff0000', 0.4
                
                self.ax.plot([from_pos[0], to_pos[0]], 
                            [from_pos[1], to_pos[1]], 
                            [from_pos[2], to_pos[2]], 
                            color=color, alpha=alpha, linewidth=1.8)
        
        # Legend
        if plotted_types:
            self.ax.legend(loc='upper left', fontsize=8, facecolor='#0a0a2a', 
                          edgecolor='white', labelcolor='white', framealpha=0.8)
    
    def get_node_position(self, node):
        """
        ✅ IMPROVED: Chuyển đổi vị trí DB sang tọa độ 3D với scale chuẩn
        
        Coordinate system:
        - DB: x,y,z in [0, 1000] 
        - Output: Spherical coordinates on/around Earth
        """
        pos = node.get('position', {})
        node_type = node.get('node_type', 'GROUND')
        
        # ✅ Chuẩn hóa tọa độ DB [0-1000] về [-1, 1]
        x_norm = (pos.get('x', 500) - 500.0) / 500.0  # [-1, 1]
        y_norm = (pos.get('y', 500) - 500.0) / 500.0  # [-1, 1]
        z_db = pos.get('z', 0)
        
        # ✅ Chuyển sang góc cầu
        # Longitude: [-π, π]
        lon = x_norm * np.pi
        # Latitude: [-π/2, π/2]
        lat = y_norm * (np.pi / 2.0)
        
        # ✅ Tính bán kính dựa trên loại node
        altitude_offset = self.altitude_scales.get(node_type, 0.0)
        
        # Cho SATELLITE và UAV, z_db ảnh hưởng đến độ cao
        if node_type in ['SATELLITE', 'UAV']:
            altitude_offset += (z_db / 1000.0) * 2.0  # Thêm biến thiên dựa trên z
        
        r = self.earth_radius + altitude_offset
        
        # ✅ Chuyển đổi tọa độ cầu sang Descartes
        x = r * np.cos(lat) * np.cos(lon)
        y = r * np.cos(lat) * np.sin(lon)
        z = r * np.sin(lat)
        
        return (x, y, z)

    def on_node_select(self, event):
        sel = self.nodes_tree.selection()
        if not sel:
            self.selected_node_id = None
            self.detail_var.set("Select a node to view details")
            return
            
        node_id = self.nodes_tree.item(sel[0], 'values')[0]
        self.selected_node_id = node_id
        node = next((n for n in self.nodes if n.get('node_id') == node_id), None)
        
        if node:
            pos_db = node.get('position', {})
            x, y, z = self.get_node_position(node)
            
            # Tính toán bán kính và độ cao thực
            r = np.sqrt(x**2 + y**2 + z**2)
            altitude = max(0.0, r - self.earth_radius)
            
            # Tính lat/lon for display
            lat_deg = np.arcsin(z / r) * 180 / np.pi if r > 0 else 0
            lon_deg = np.arctan2(y, x) * 180 / np.pi
            
            info = (
                f"Node: {node.get('node_id')}\n"
                f"Type: {node.get('node_type')}\n"
                f"Status: {node.get('status','unknown')}\n\n"
                f"Position (DB):\n"
                f"  x={pos_db.get('x',0):.1f}, y={pos_db.get('y',0):.1f}, z={pos_db.get('z',0):.1f}\n\n"
                f"Position (3D World):\n"
                f"  X={x:.2f}, Y={y:.2f}, Z={z:.2f}\n\n"
                f"Geographic:\n"
                f"  Lat={lat_deg:.2f}°, Lon={lon_deg:.2f}°\n"
                f"  Altitude={altitude:.2f} units"
            )
            self.detail_var.set(info)
    
    def start_data_updates(self):
        def update_loop():
            while True:
                try:
                    self.fetch_network_data()
                    self.connected = True
                    self.root.after(0, lambda: self.connection_var.set("🟢 CONNECTED"))
                except requests.exceptions.RequestException:
                    self.connected = False
                    self.root.after(0, lambda: self.connection_var.set("🔴 OFFLINE"))
                except Exception:
                    break
                
                time.sleep(3)
        
        thread = threading.Thread(target=update_loop, daemon=True)
        thread.start()
    
    def fetch_network_data(self):
        nodes_response = requests.get(f"{self.server_url}/api/nodes", timeout=5)
        links_response = requests.get(f"{self.server_url}/api/links", timeout=5)
        
        if nodes_response.status_code == 200 and links_response.status_code == 200:
            self.nodes = nodes_response.json()
            self.links = links_response.json()
            
            self.root.after(0, self.update_statistics)
            self.root.after(0, self.update_node_tree)
            
        else:
            nodes_response.raise_for_status()
            links_response.raise_for_status()
    
    def update_statistics(self):
        """Cập nhật thống kê mạng"""
        stats = {
            'SATELLITE': 0, 'UAV': 0, 'GROUND': 0, 'SEA': 0
        }
        
        for node in self.nodes:
            node_type = node.get('node_type', 'UNKNOWN')
            if node_type in stats:
                stats[node_type] += 1
        
        self.stats_vars['nodes'].set(f"🛰️ Satellites: {stats['SATELLITE']}")
        self.stats_vars['uavs'].set(f"✈️ UAVs: {stats['UAV']}")
        self.stats_vars['ground'].set(f"🏠 Ground Stations: {stats['GROUND']}")
        self.stats_vars['sea'].set(f"🚢 Sea Nodes: {stats['SEA']}")
        self.stats_vars['links'].set(f"🔗 Active Links: {len(self.links)}")
        
        # Tính metrics
        if self.links:
            avg_delay = np.mean([link.get('current_delay', 0) for link in self.links])
            avg_bandwidth = np.mean([link.get('available_bandwidth', 0) for link in self.links])
            
            self.stats_vars['delay'].set(f"⏱️ Avg Delay: {avg_delay:.1f}ms")
            self.throughput_var.set(f"📈 Throughput: {avg_bandwidth:.0f} Mbps")
            self.latency_var.set(f"⏰ Latency: {avg_delay:.1f} ms")
            
            if avg_delay < 20:
                self.health_var.set("💚 Network Health: Excellent")
            elif avg_delay < 40:
                self.health_var.set("💛 Network Health: Good")
            else:
                self.health_var.set("🔴 Network Health: Poor")
    
    def update_node_tree(self):
        self.nodes_tree.delete(*self.nodes_tree.get_children())
        
        display_nodes = self.nodes
        
        if self.show_idle_only.get():
            display_nodes = [n for n in self.nodes if str(n.get('status','')).lower() != 'active']

        for node in display_nodes:
            pos = node.get('position', {})
            position_str = f"({pos.get('x', 0):.0f}, {pos.get('y', 0):.0f})"
            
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
                position_str
            ))
    
    def run_pso_optimization(self):
        def run_optimization():
            try:
                response = requests.post(f"{self.server_url}/api/run-pso", timeout=30)
                if response.status_code == 200:
                    result = response.json()
                    self.root.after(0, lambda: self.show_pso_result(result))
                else:
                    self.root.after(0, lambda: messagebox.showerror("PSO Error", f"Failed to run PSO. Server status: {response.status_code}"))
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("PSO Error", f"Error: {str(e)}"))
        
        if not self.connected:
            messagebox.showwarning("Connection Error", "Not connected to server!")
            return
        
        threading.Thread(target=run_optimization, daemon=True).start()
        messagebox.showinfo("PSO Started", 
                          "🚀 PSO Optimization Started!\n\n"
                          "This may take 10-30 seconds...")
    
    def show_pso_result(self, result):
        messagebox.showinfo("PSO Complete", 
                          f"🎯 OPTIMIZATION SUCCESSFUL!\n\n"
                          f"Best Cost (Inverse Fitness): {result.get('best_cost', 0):.6f}\n"
                          f"Execution Time: {result.get('execution_time', 0)}s\n\n"
                          f"✅ Network performance improved!")
    
    def reset_network(self):
        if not self.connected:
            messagebox.showwarning("Connection Error", "Not connected to server!")
            return
            
        if not messagebox.askyesno("Confirm Reset", 
                                  "Are you sure you want to delete ALL nodes and links from the database?"):
            return
            
        try:
            response = requests.post(f"{self.server_url}/api/reset", timeout=5)
            if response.status_code == 200:
                self.nodes.clear()
                self.links.clear()
                self.update_node_tree()
                self.update_statistics()
                messagebox.showinfo("Reset Complete", "Network has been reset successfully!")
            else:
                messagebox.showerror("Reset Error", f"Failed to reset network. Server status: {response.status_code}")
        except Exception as e:
            messagebox.showerror("Reset Error", f"Error: {str(e)}")

def main():
    root = tk.Tk()
    app = SAGSIN3DDashboard(root)
    root.mainloop()

if __name__ == "__main__":
    main()