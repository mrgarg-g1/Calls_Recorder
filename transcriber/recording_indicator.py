"""Visual recording indicator - shows a colored border around the screen."""
import sys
import tkinter as tk


def create_indicator():
    """Create a transparent window with a colored border."""
    root = tk.Tk()
    root.title("Recording")
    
    # Make window frameless and always on top
    root.overrideredirect(True)
    root.attributes('-topmost', True)
    root.attributes('-alpha', 0.7)  # Semi-transparent
    
    # Get screen dimensions
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    
    # Position window to cover entire screen
    root.geometry(f"{screen_width}x{screen_height}+0+0")
    
    # Create border frame with blue color
    border_thickness = 5
    border_color = "#0066FF"  # Blue
    
    # Top border
    top = tk.Frame(root, bg=border_color, height=border_thickness)
    top.pack(side=tk.TOP, fill=tk.X)
    
    # Bottom border
    bottom = tk.Frame(root, bg=border_color, height=border_thickness)
    bottom.pack(side=tk.BOTTOM, fill=tk.X)
    
    # Left border
    left = tk.Frame(root, bg=border_color, width=border_thickness)
    left.pack(side=tk.LEFT, fill=tk.Y)
    
    # Right border
    right = tk.Frame(root, bg=border_color, width=border_thickness)
    right.pack(side=tk.RIGHT, fill=tk.Y)
    
    # Transparent center (click-through)
    center = tk.Frame(root, bg='black')
    center.pack(expand=True, fill=tk.BOTH)
    root.attributes('-transparentcolor', 'black')
    
    # No label - just the border indicator
    
    root.mainloop()


if __name__ == "__main__":
    try:
        create_indicator()
    except KeyboardInterrupt:
        sys.exit(0)
