import pystray
import os
from PIL import Image, ImageDraw
import threading
import tkinter as tk
from tkinter import messagebox
import time

class SystemTrayApp:
    def __init__(self, agent, input_monitor, ambient_monitor, llm_wrapper):
        self.agent = agent
        self.input_monitor = input_monitor
        self.ambient_monitor = ambient_monitor
        self.llm_wrapper = llm_wrapper
        self.icon = None
        self.running = False
        
        # Create a simple icon
        self.image = self._create_image()

    def _create_image(self):
        # Generate a simple colored square icon
        width = 64
        height = 64
        color1 = "blue"
        color2 = "white"
        image = Image.new('RGB', (width, height), color1)
        dc = ImageDraw.Draw(image)
        dc.rectangle((width // 2, 0, width, height // 2), fill=color2)
        dc.rectangle((0, height // 2, width // 2, height), fill=color2)
        return image

    def start(self):
        self.running = True
        menu = (pystray.MenuItem('Quit', self.stop),)
        self.icon = pystray.Icon("MicroBreak", self.image, "Micro-Break AI", menu)
        
        # Run icon in separate thread so it doesn't block main loop if we were running one there
        # But pystray.run() is blocking. So we usually run the logic in a separate thread.
        # Here, main.py drives the logic, so we run the icon in a thread? 
        # Actually pystray needs to run on the main thread on some OSs. 
        # Let's assume we run pystray.run() here and the logic runs in a background thread.
        threading.Thread(target=self.icon.run, daemon=True).start()

    def stop(self, icon=None, item=None):
        self.running = False
        if self.icon:
            self.icon.stop()
        # Also stop monitors
        self.input_monitor.stop()
        self.ambient_monitor.stop()
        os._exit(0) # Force exit

    def show_notification(self, action, summary):
        # Use tkinter for a custom popup that allows feedback
        # We need to run this in the main thread or a thread that handles GUI
        threading.Thread(target=self._show_popup, args=(action, summary)).start()

    def _show_popup(self, action, summary):
        root = tk.Tk()
        root.withdraw() # Hide main window
        root.attributes("-topmost", True)
        
        # Custom dialog
        dialog = tk.Toplevel(root)
        dialog.title("Micro-Break Recommendation")
        dialog.geometry("400x250")
        
        tk.Label(dialog, text=f"Suggestion: {action}", font=("Arial", 14, "bold")).pack(pady=10)
        tk.Label(dialog, text=f"Context: {summary}", wraplength=350).pack(pady=5)
        tk.Label(dialog, text="Was this helpful?").pack(pady=10)
        
        def on_helpful():
            self.agent.update(1.0, self._get_current_features()) # Positive reward
            dialog.destroy()
            root.destroy()
            
        def on_dismiss():
            self.agent.update(-1.0, self._get_current_features()) # Negative reward
            dialog.destroy()
            root.destroy()

        tk.Button(dialog, text="Yes, Helpful", command=on_helpful, bg="green", fg="white").pack(side=tk.LEFT, padx=20, pady=20)
        tk.Button(dialog, text="No / Dismiss", command=on_dismiss, bg="red", fg="white").pack(side=tk.RIGHT, padx=20, pady=20)
        
        # Auto-close after 30s if no response?
        # root.after(30000, root.destroy)
        root.mainloop()

    def _get_current_features(self):
        # Helper to get current state for RL update
        # In a real app, we'd pass this in or store it.
        # For now, just placeholder or re-fetch (which might be slightly off-sync but okay)
        return [0.5, 50, -40, 30] # Placeholder
