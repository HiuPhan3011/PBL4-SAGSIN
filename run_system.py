import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import sys
import os

class SAGSINLauncher:
    def __init__(self, root):
        self.root = root
        self.root.title("🚀 SAGSIN System Launcher")
        self.root.geometry("720x560")
        self.root.minsize(680, 520)
        self.root.configure(bg='#0f172a')  # slate-900
        self._setup_theme()
        self._center_window()
        
        self.processes = []
        
        self.setup_gui()
    
    def _center_window(self):
        """Center the main window on screen."""
        self.root.update_idletasks()
        w = self.root.winfo_width()
        h = self.root.winfo_height()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        x = int((sw - w) / 2)
        y = int((sh - h) / 3)
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def _setup_theme(self):
        """Configure a modern ttk theme and component styles."""
        style = ttk.Style()
        try:
            style.theme_use('clam')
        except Exception:
            pass

        # Palette
        bg = '#0f172a'       # slate-900
        card = '#111827'     # slate-800
        text = '#e5e7eb'     # gray-200
        subtle = '#94a3b8'   # slate-400
        primary = '#10b981'  # emerald-500
        cyan = '#06b6d4'     # cyan-500
        blue = '#3b82f6'     # blue-500
        indigo = '#6366f1'   # indigo-500
        danger = '#ef4444'   # red-500
        hover = '#22c55e'    # emerald-500 brighter

        style.configure('.', background=bg, foreground=text, font=('Segoe UI', 10))
        style.configure('Card.TFrame', background=card)
        style.configure('Header.TLabel', background=card, foreground=primary, font=('Segoe UI', 20, 'bold'))
        style.configure('SubHeader.TLabel', background=card, foreground=subtle, font=('Segoe UI', 11))

        # Base button style
        style.configure('Base.TButton', padding=10, font=('Segoe UI', 11, 'bold'), foreground='white')
        style.map('Base.TButton', foreground=[('disabled', '#cbd5e1')])

        # Variant buttons with background colors
        style.configure('Cyan.TButton', background=cyan)
        style.map('Cyan.TButton', background=[('active', '#0891b2')])

        style.configure('Green.TButton', background=primary)
        style.map('Green.TButton', background=[('active', hover)])

        style.configure('Blue.TButton', background=blue)
        style.map('Blue.TButton', background=[('active', '#2563eb')])

        style.configure('Indigo.TButton', background=indigo)
        style.map('Indigo.TButton', background=[('active', '#4f46e5')])

        style.configure('Danger.TButton', background=danger)
        style.map('Danger.TButton', background=[('active', '#dc2626')])

        # Status bar
        style.configure('Status.TFrame', background='#0b3d2e')  # dark green tint
        style.configure('Status.TLabel', background='#0b3d2e', foreground='#86efac', font=('Segoe UI', 10))

    def setup_gui(self):
        # Root content frame
        outer = ttk.Frame(self.root, padding=(24, 24, 24, 16))
        outer.pack(fill=tk.BOTH, expand=True)

        # Card container for content
        card = ttk.Frame(outer, style='Card.TFrame', padding=(28, 24))
        card.place(relx=0.5, rely=0.5, anchor='center')

        # Header
        header = ttk.Label(card, text='🌐 SAGSIN SYSTEM LAUNCHER', style='Header.TLabel')
        header.pack(pady=(0, 8))

        sub = ttk.Label(card, text='Space–Air–Ground–Sea Integrated Network\nPSO Optimization Demo', style='SubHeader.TLabel', justify='center')
        sub.pack(pady=(0, 18))

        # Buttons grid
        btns = ttk.Frame(card, style='Card.TFrame')
        btns.pack()

        def add_btn(text, cmd, style_name, row):
            ttk.Button(btns, text=text, command=cmd, style=f"{style_name}.TButton")\
                .grid(row=row, column=0, padx=6, pady=6, ipadx=20, ipady=6, sticky='ew')

        add_btn('🗄️  INITIALIZE DATABASE', self.init_database, 'Cyan', 0)
        add_btn('🚀  START SERVER', self.start_server, 'Green', 1)
        add_btn('🖥️  OPEN CLIENT MANAGER', self.start_client_manager, 'Blue', 2)
        add_btn('🔷  OPEN 3D DASHBOARD', self.start_dashboard_3d, 'Indigo', 3)
        add_btn('🛑  STOP ALL SYSTEMS', self.stop_all, 'Danger', 4)

        btns.columnconfigure(0, weight=1)

        # Status bar at bottom
        self.status_var = tk.StringVar(value='Ready to launch SAGSIN system...')
        status_frame = ttk.Frame(self.root, style='Status.TFrame')
        status_frame.pack(side=tk.BOTTOM, fill=tk.X)
        ttk.Label(status_frame, textvariable=self.status_var, style='Status.TLabel', padding=(12, 6))\
            .pack(side=tk.LEFT)
    
    def _python_executable(self):
        """Resolve the Python interpreter to use (prefer workspace .venv)."""
        base_dir = os.path.dirname(os.path.abspath(__file__))
        candidates = [
            os.path.join(base_dir, '.venv', 'Scripts', 'python.exe'),
            os.path.join(base_dir, 'sagsin_env', 'Scripts', 'python.exe'),
            sys.executable,
        ]
        for exe in candidates:
            if exe and os.path.exists(exe):
                return exe
        return None

    def run_command(self, script_name, cwd):
        """Chạy script Python bằng interpreter phù hợp, trong process riêng."""
        try:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            py = self._python_executable()
            
            # Build absolute path to script: base_dir/cwd/script_name
            script_path = os.path.join(base_dir, cwd, script_name)
            workdir = os.path.join(base_dir, cwd)

            if not py or not os.path.exists(py):
                messagebox.showerror("Python Not Found", "Không tìm thấy Python trong .venv hoặc sagsin_env. Hãy cài và tạo .venv.")
                return False
            if not os.path.exists(script_path):
                messagebox.showerror("Script Not Found", f"Không tìm thấy script:\n{script_path}")
                return False

            # Update status with explicit paths for visibility
            self.status_var.set(f"Launching: {script_name} via {os.path.basename(py)}")

            # Use list args to avoid shell quoting issues; new console window is not required.
            process = subprocess.Popen([py, script_path], cwd=workdir)
            self.processes.append(process)
            return True
        except Exception as e:
            messagebox.showerror("Launch Error", f"Failed to start: {e}")
            return False
    
    def init_database(self):
        self.status_var.set("Initializing database...")
        success = self.run_command("init_database.py", "database")
        if success:
            messagebox.showinfo("Database", "Database initialized successfully!")
            self.status_var.set("Database ready!")
    
    def start_server(self):
        self.status_var.set("Starting server...")
        success = self.run_command("server_app.py", "server")
        if success:
            messagebox.showinfo("Server", "Server starting on http://localhost:5000")
            self.status_var.set("Server running on port 5000")
    
    

    def start_dashboard_3d(self):
        self.status_var.set("Opening 3D dashboard...")
        success = self.run_command("dashboard_3d.py", "dashboard")
        if success:
            messagebox.showinfo("3D Dashboard", "3D Dashboard opened!")
            self.status_var.set("3D Dashboard running")

    def start_client_manager(self):
        self.status_var.set("Opening client manager...")
        success = self.run_command("client_app.py", "client")
        if success:
            messagebox.showinfo("Client Manager", "Client Manager opened!")
            self.status_var.set("Client Manager running")
    
    def stop_all(self):
        for process in self.processes:
            try:
                process.terminate()
            except:
                pass
        
        self.processes.clear()
        self.status_var.set("All systems stopped")
        messagebox.showinfo("System", "All SAGSIN systems stopped")

def main():
    root = tk.Tk()
    app = SAGSINLauncher(root)
    root.mainloop()

if __name__ == "__main__":
    main()