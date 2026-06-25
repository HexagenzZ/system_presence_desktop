import tkinter as tk
from tkinter import ttk

# Visual Design Tokens
BG_COLOR = "#0F172A"       # Deep Slate 900
CARD_BG = "#1E293B"        # Slate 800
TEXT_PRIMARY = "#F8FAFC"   # Slate 50
TEXT_SECONDARY = "#94A3B8" # Slate 400
ACCENT_COLOR = "#6366F1"   # Indigo 500
ACCENT_HOVER = "#4F46E5"   # Indigo 600
SUCCESS_COLOR = "#10B981"  # Emerald 500
WARNING_COLOR = "#F59E0B"  # Amber 500
DANGER_COLOR = "#EF4444"   # Red 500
BORDER_COLOR = "#334155"   # Slate 700
WHITE_MUTED = "#E2E8F0"    # Slate 200

# Fonts
FONT_TITLE = ("Helvetica", 24, "bold")
FONT_SUBTITLE = ("Helvetica", 16, "bold")
FONT_HEADER = ("Helvetica", 12, "bold")
FONT_BODY = ("Helvetica", 10, "normal")
FONT_BODY_BOLD = ("Helvetica", 10, "bold")
FONT_OTP = ("Courier New", 28, "bold")
FONT_CARD_TITLE = ("Helvetica", 14, "bold")
FONT_CARD_VAL = ("Helvetica", 20, "bold")

def configure_ttk_styles():
    """Initializes global style configurations for ttk widgets to match our Dark Slate theme."""
    style = ttk.Style()
    style.theme_use("clam")
    
    # Configure Treeview (Tables)
    style.configure(
        "Treeview",
        background=CARD_BG,
        foreground=TEXT_PRIMARY,
        fieldbackground=CARD_BG,
        rowheight=35,
        font=FONT_BODY,
        borderwidth=0
    )
    style.configure(
        "Treeview.Heading",
        background=BORDER_COLOR,
        foreground=TEXT_PRIMARY,
        font=FONT_HEADER,
        borderwidth=1,
        relief="flat"
    )
    style.map(
        "Treeview",
        background=[("selected", ACCENT_COLOR)],
        foreground=[("selected", "#FFFFFF")]
    )
    style.map(
        "Treeview.Heading",
        background=[("active", ACCENT_COLOR)],
        foreground=[("active", "#FFFFFF")]
    )
    
    # Scrollbar Style
    style.configure(
        "Vertical.TScrollbar",
        gripcount=0,
        background=BORDER_COLOR,
        troughcolor=BG_COLOR,
        bordercolor=BG_COLOR,
        arrowcolor=TEXT_SECONDARY,
        lightcolor=BORDER_COLOR,
        darkcolor=BORDER_COLOR
    )
    
    # Notebook (Tabs) Style
    style.configure(
        "TNotebook",
        background=BG_COLOR,
        borderwidth=0
    )
    style.configure(
        "TNotebook.Tab",
        background=CARD_BG,
        foreground=TEXT_SECONDARY,
        padding=[15, 8],
        font=FONT_HEADER,
        borderwidth=0
    )
    style.map(
        "TNotebook.Tab",
        background=[("selected", ACCENT_COLOR)],
        foreground=[("selected", TEXT_PRIMARY)]
    )

def create_card(parent, **kwargs) -> tk.Frame:
    """Creates a stylized dark card container with border."""
    card = tk.Frame(
        parent,
        bg=CARD_BG,
        highlightbackground=BORDER_COLOR,
        highlightthickness=1,
        bd=0,
        **kwargs
    )
    return card

def create_flat_button(parent, text, bg=ACCENT_COLOR, fg="#FFFFFF", hover_bg=ACCENT_HOVER, font=FONT_HEADER, command=None, **kwargs) -> tk.Button:
    """Creates a custom modern flat button with responsive hover effects."""
    btn = tk.Button(
        parent,
        text=text,
        bg=bg,
        fg=fg,
        activebackground=hover_bg,
        activeforeground=fg,
        font=font,
        bd=0,
        relief="flat",
        cursor="hand2",
        padx=15,
        pady=8,
        command=command,
        **kwargs
    )
    
    def on_enter(e):
        btn.config(bg=hover_bg)
    def on_leave(e):
        btn.config(bg=bg)
        
    btn.bind("<Enter>", on_enter)
    btn.bind("<Leave>", on_leave)
    return btn

def create_input_entry(parent, show=None) -> tk.Entry:
    """Creates a high-contrast styled input text field."""
    entry = tk.Entry(
        parent,
        bg=BG_COLOR,
        fg=TEXT_PRIMARY,
        insertbackground=TEXT_PRIMARY,  # cursor color
        font=FONT_BODY,
        bd=0,
        highlightbackground=BORDER_COLOR,
        highlightthickness=1,
        relief="flat",
        show=show
    )
    
    def on_focus_in(e):
        entry.config(highlightbackground=ACCENT_COLOR)
    def on_focus_out(e):
        entry.config(highlightbackground=BORDER_COLOR)
        
    entry.bind("<FocusIn>", on_focus_in)
    entry.bind("<FocusOut>", on_focus_out)
    return entry
