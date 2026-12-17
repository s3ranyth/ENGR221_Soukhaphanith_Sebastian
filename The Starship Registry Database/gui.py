"""
gui.py - The app window for The Starship Data Registry Database (tkinter).

Purpose: 
    The front end of the project. Lets a user browse, search and rank the 
    ships without ever needing to touch the code. Every button calls one of the data 
    structures underneath, so this file is where everything comes together. 

Layout: 
    Top:       title banner, then a toolbar (Back, search box, Search,
               Top 10 biggest, View picture)
    Left:      the browse tree (franchise -> family -> ship)
    Right:     the ship's profile page, with collapsible sections
               (Overview, Armament, Bio, Notes) in the franchise's color

What's in this file: 
    App                                 - the whole window
        __init__                        - builds the banner, toolbar, tree and text area 
        setup_theme / setup_text_styles - the dark "starship console" look 
        px()                            - scales sizes for high resolution screens 
        start_page / end_page / heading / close_section / toggle
                                        - build a page; each heading can collapse its section 
        show_welcome / show_list / show_profile - the three kinds of page 
        add_rows / on_click             - copy the ShipTree into the browse panel
        open_ship / go_back             - open a ship; Back returns to the last one 
        search / top_ten                - the Search and Top 10 buttons 
        view_picture / load_picture     - the picture pop-up window 

How it fits into the project: 
    ships.csv -> ship.py -> registry.py (list, hash maps, tree) -> gui.py
    Also uses rankings.py (heap) for Top 10. This is the file that you run. 

Data structures: 
    history     (list used as a stack) - Back button: push on open, pop on Back 
    row_to_ship (hash map)             - tree row id -> Ship, so a click finds its ship in O(1)
    hidden      (set)                  - which profile sections are collapsed 
    
    add_rows walks the ShipTree recursively to fill the browse panel. 
    search tries the hasp map first (O(1)), then the list (O(n)).

Pictures: 
    The first time a picture is viewed, it is downloaded from the link in 
    ships.csv and saved in the "images" folder. After that, it loads from 
    the folder, so it works offline. 

How to run: 
    Needs Pillow for pictures: py -m pip install pillow
    Then run "python gui.py". 

"""

import hashlib
import tkinter as tk
import urllib.request
import webbrowser
from pathlib import Path
from tkinter import messagebox, ttk 

from PIL import Image, ImageTk
from rankings import top_k
from registry import build_registry

# ---------------------------------------------------------------- colors
BACKGROUND = "#0b1220"
PANEL = "#121c2e"
BORDER = "#24324a"
TEXT = "#e6edf7"
MUTED = "#8b9bb4"
ACCENT = "#4fd1ff"

FRANCHISE_COLORS = {
    "Star Wars": "#f5c542",
    "Star Trek": "#5aa9ff",
    "Halo": "#7bd389",
    "Battlestar Galactica": "#ff6b6b",
    "Space Battleship Yamato": "#ff9f43",
}
FONT = "Segoe UI"
IMAGE_FOLDER = Path(__file__).parent / "images"  # downloaded pictures are saved here


class App: 
    def __init__(self, root):
        self.registry = build_registry(Path(__file__).parent / "ships.csv")
        self.history = []      # stack: ships viewed before (for the back button)
        self.current = None    # the ship on the screen right now 
        self.row_to_ship = {}  # tree row id -> Ship

        root.title("The Starship Registry Database")
        self.scale = root.winfo_fpixels("1i") / 96
        root.geometry(f"{self.px(950)}x{self.px(550)}")
        root.configure(bg=BACKGROUND)
        self.setup_theme()

        # --- title banner ---
        banner = ttk.Frame(root, style="Banner.TFrame", padding=(16,12))
        banner.pack(fill="x")
        ttk.Label(banner,text="STARSHIP REGISTRY DATABASE",
                  style="BannerTitle.TLabel").pack(side="left")
        ttk.Label(banner, text="Star Wars · Star Trek · Halo · "
                               "Battlestar Galactica · Space Battleship Yamato",
                  style="BannerSub.TLabel").pack(side="left", padx=16, pady=(6,0))

        # --- toolbar: back button, search box, top 10 button, picture button ---
        bar = ttk.Frame(root, padding=(16, 10))
        bar.pack(fill="x")
        ttk.Button(bar, text="◀  Back", command=self.go_back).pack(side="left")
        self.search_box = ttk.Entry(bar, width=32, font=(FONT, 11))
        self.search_box.pack(side="left",padx=(16, 6), ipady=3)
        self.search_box.bind("<Return>", lambda event: self.search())
        ttk.Button(bar, text="Search", command=self.search).pack(side="left")
        ttk.Button(bar, text="Top 10 biggest", command=self.top_ten).pack(side="left", padx=6)
        ttk.Button(bar, text="View picture", command=self.view_picture).pack(side="left")

        # --- left: the browse tree (click the arrows to open and close) ---
        self.tree = ttk.Treeview(root, show = "tree")
        self.tree.column("#0", width=self.px(300))
        self.tree.pack(side="left", fill="y", padx=(16, 0), pady=(0, 16))
        self.tree.bind("<<TreeviewSelect>>", self.on_click)
        self.add_rows("", self.registry.tree.root)

        # --- right: the profile text, with a scrollbar ---
        scrollbar = ttk.Scrollbar(root)
        scrollbar.pack(side="right", fill="y", padx=(0,16), pady=(0,16))
        self.text = tk.Text(root, wrap="word", font=(FONT, 11), padx=24, pady=18,
                          bg=PANEL, fg=TEXT, relief="flat",highlightthickness=1,
                          highlightbackground=BORDER, highlightcolor=BORDER,
                          tabs=self.px(120), yscrollcommand=scrollbar.set, cursor="arrow")
        scrollbar.config(command=self.text.yview)
        self.text.pack(side="left", fill="both", expand=True, padx=(12,0), pady=(0,16))
        self.text.bind("<Configure>", self.keep_readable_width)
        self.setup_text_styles()
        self.show_welcome()

    def px(self, size):
        """Scale a pixel size to match the screen (for high-res screens)."""
        return int(size * self.scale)

    # ---------------------------------------------------------------- styling
    def setup_theme(self):
        """Dark colors for the buttons, search box, tree and scrollbar."""
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background=BACKGROUND)
        style.configure("Banner.TFrame", background=PANEL)
        style.configure("BannerTitle.TLabel", background=PANEL, foreground=ACCENT,
                        font=(FONT, 16, "bold"))
        style.configure("BannerSub.TLabel", background=PANEL, foreground=MUTED,
                        font=(FONT, 9))
        style.configure("TButton", background=PANEL, foreground=TEXT, bordercolor=BORDER,
                        lightcolor=PANEL, darkcolor=PANEL, focuscolor=PANEL,
                        font=(FONT, 10), padding=(12, 6))
        style.map("TButton", background=[("active", BORDER)],
                  foreground=[("active", ACCENT)])
        style.configure("TEntry", fieldbackground=PANEL, foreground=TEXT,
                        insertcolor=TEXT, bordercolor=BORDER,
                        lightcolor=BORDER, darkcolor=BORDER)
        style.configure("Treeview", background=PANEL, fieldbackground=PANEL,
                        foreground=TEXT, bordercolor=BORDER, lightcolor=BORDER,
                        darkcolor=BORDER, rowheight=self.px(26), font=(FONT, 10))
        style.map("Treeview", background=[("selected", BORDER)],
                  foreground=[("selected", ACCENT)])
        for name in ("TScrollbar", "Vertical.TScrollbar"):
            style.configure(name, background=BORDER, troughcolor=PANEL,
                            bordercolor=PANEL, arrowcolor=MUTED,
                            lightcolor=BORDER, darkcolor=BORDER)
            style.map(name, background=[("active", MUTED)])

    def setup_text_styles(self):
        """Text styles ("tags") used on the profile page."""
        t = self.text
        t.tag_configure("title", font=(FONT, 22, "bold"))
        t.tag_configure("subtitle", font=(FONT, 11, "italic"), foreground=MUTED, spacing3=4)
        t.tag_configure("heading", font=(FONT, 11, "bold"), spacing1=18, spacing3=6)
        t.tag_configure("label", font=(FONT, 10, "bold"), foreground=MUTED)
        t.tag_configure("body", font=(FONT, 11), spacing2=4)
        t.tag_configure("bullet", font=(FONT, 11), lmargin1=6, lmargin2=24, spacing3=4)

    def keep_readable_width(self, event):
        """Stop lines from stretching across a wide window (about 90 characters max)."""
        extra_space = max(0, event.width - self.px(780))
        self.text.tag_configure("page", rmargin=extra_space)

    # ---------------------------------------------------------------- showing text
    def start_page(self, accent):
        """Clear the profile area and set this page's accent color."""
        self.text.config(state="normal")
        self.text.delete("1.0", "end")
        self.text.tag_configure("title", foreground=accent)
        self.text.tag_configure("heading", foreground=accent)
        for name in self.text.tag_names():                 # forget the last page's sections
            if name.startswith(("section", "button")):
                self.text.tag_delete(name)
        self.section_count = 0     # how many sections this page has
        self.section_start = None  # where the open section's text begins
        self.hidden = set()        # sections the user has collapsed
        self.listed = []           # ships shown in a list page (Top 10, search results)

    def end_page(self):
        """Finish the page: close the last section and lock the text."""
        self.close_section()
        self.text.tag_add("page", "1.0", "end")
        self.text.config(state="disabled")

    def heading(self, words, start_open=False):
        """Start a new section. Clicking its heading hides or shows the section."""
        self.close_section()
        self.section_count +=1
        button = f"button{self.section_count}"
        section = f"section{self.section_count}"
        self.text.tag_configure(section, elide=not start_open)  # closed unless start_open
        if not start_open:
            self.hidden.add(section)                      # remember it starts hidden
        arrow = "▾" if start_open else "▸"
        self.text.insert("end", f"{arrow}  {words.upper()}\n", ("heading", button))
        self.text.tag_bind(button, "<Button-1>",
                           lambda event: self.toggle(section, button))
        self.text.tag_bind(button, "<Enter>", lambda event: self.text.config(cursor="hand2"))
        self.text.tag_bind(button, "<Leave>", lambda event: self.text.config(cursor="arrow"))
        self.section_start = self.text.index("end-1c")

    def close_section(self):
        """Tag everything since the last heading as that section's text."""
        if self.section_start is not None: 
            section = f"section{self.section_count}"
            self.text.tag_add(section, self.section_start, "end-1c")
            self.section_start = None

    def toggle(self, section, button):
        """Hide a section if it is showing, or show it if it is hidden."""
        hidden = section in self.hidden           # is it hidden right now?
        if hidden:                          
            self.hidden.remove(section)           # it will show again
        else:                               
            self.hidden.add(section)              # it will be hidden
        self.text.tag_configure(section, elide=not hidden)
        arrow ="▾" if hidden else "▸"
        start = self.text.tag_ranges(button)[0]
        self.text.config(state="normal")
        self.text.delete(start, f"{start}+1c")
        self.text.insert(start, arrow, ("heading", button))
        self.text.config(state="disabled")

    def show_welcome(self):
        """The start page, with a short how-to."""
        self.start_page(ACCENT)
        t = self.text
        t.insert("end", "Welcome aboard\n", "title")
        t.insert("end", f"{len(self.registry.all_ships)} ships in the registry\n", "subtitle")
        self.heading("How to use", start_open=True)
        t.insert("end", "• Open a franchise on the left and pick a ship\n", "bullet")
        t.insert("end", "• Search a ship by name, or a part of a name\n", "bullet")
        t.insert("end", "• Rank the biggest ships with Top 10\n", "bullet")
        t.insert("end", "• Use Back to return to the last ship you viewed\n", "bullet")
        self.end_page()

    def show_list(self, title, lines):
        """Show a titled list (search results or rankings)."""
        self.start_page(ACCENT)
        self.text.insert("end", title + "\n", "title")
        for line in lines: 
            self.text.insert("end", line + "\n", "bullet")
        self.end_page()

    def show_profile(self, ship):
        """Show a ship's profile with a title, sections, and bullet points."""
        def number(value, unit=""): 
            return "unknown" if value is None else f"{value:,}{unit}"

        t = self.text
        self.start_page(FRANCHISE_COLORS.get(ship.franchise, ACCENT))
        t.insert("end", ship.name + "\n", "title")
        t.insert("end", f"{ship.franchise}  ·  {ship.affiliation}\n", "subtitle")

        self.heading("Overview")
        rows = [("Family", ship.family), ("Role", ship.role),
                ("Length", number(ship.length_m, " m")), ("Crew", number(ship.crew))]
        ship_class = getattr(ship, "ship_class", "")
        if ship_class:
            rows.insert(1, ("Class", ship_class))
        for label, value in rows: 
            t.insert("end", label.upper() + "\t", "label")
            t.insert("end", f"{value or 'unknown'}\n", "body")

        if ship.weapons: 
            self.heading("Armament")
            for kind, count in ship.weapons.items(): 
                t.insert("end", f"•  {kind[:1].upper() + kind[1:]}: {count:,}\n", "bullet")

        if ship.bio: 
            self.heading("Bio")
            t.insert("end", ship.bio +"\n", "body")

        if ship.notes:
            self.heading("Notes")
            for note in ship.notes.splitlines():
                if note.strip():
                    t.insert("end", f"•  {note.strip()}\n", "bullet")
        self.end_page()

    # ---------------------------------------------------------------- tree
    def add_rows(self, parent_row, node):
        """Copy the ShipTree into the window, one row per node (recursion)."""
        for label in sorted(node.children):
            child = node.children[label]
            row = self.tree.insert(parent_row, "end", text=label)
            if child.ship is not None: 
                self.row_to_ship[row] = child.ship   # a ship: remember it
            else: 
                self.add_rows(row, child)            # a folder: go one level deeper 
        
    def on_click(self, event):
        """When a ship in the tree is clicked, show its profile."""
        row = self.tree.focus()
        if row in self.row_to_ship:
            self.open_ship(self.row_to_ship[row])

    # ---------------------------------------------------------------- buttons
    def open_ship(self, ship): 
        """Show a ship and remember the previous one for the For button."""
        if self.current is not None: 
            self.history.append(self.current)
        self.current = ship
        self.show_profile(ship)

    def go_back(self): 
        """Show the previous ship."""
        if not self.history: 
            return
        ship = self.history.pop()
        self.current = ship
        self.show_profile(ship)

    def search(self):
        """Search by exact name first, then by partial name."""
        text = self.search_box.get().strip()
        if not text:
            return
        ship = self.registry.search_name(text)
        if ship is not None:
            self.open_ship(ship)
            return
        matches = self.registry.search_partial(text)
        if not matches:
            self.show_list(f'No ships match "{text}"', [])
        else: 
            self.show_list(f'Ships matching "{text}"',
                           [f"•  {s.name}" for s in matches])
            self.listed = matches

    def top_ten(self):
        """Show the 10 longest ships, using the heap."""
        ships = top_k(self.registry.all_ships,
                     lambda s: s.length_m, 10)
        lines = [f"{i}. {s.name} - {s.length_m:,} m"
                 for i, s in enumerate(ships, 1)]
        self.show_list("Top 10 biggest ships", lines)
        self.listed = ships                           # so View picture shows all ten

    def view_picture(self):
        """Show pictures in a pop-up window: the current ship's, or ever ship in a list."""
        if self.listed:                               # a list page is showing (Top 10, search)
            ships = self.listed                          
        elif self.current is not None:                # a ship profile is showing
            ships = [self.current] 
        else:                                         # nothing picked yet
            messagebox.showinfo("View picture", "Pick a ship first.")
            return 
        pictures = [(ship.name, link)                 # (ship name, picture link) pairs
                    for ship in ships for link in ship.image_url.split()]
        if not pictures: 
            messagebox.showinfo("View picture", "No pictures saved for these ships yet.")
            return
        position = [0]       # which picture is showing (a list so show() can change it)

        window = tk.Toplevel(bg=BACKGROUND)
        picture_label = tk.Label(window, bg=BACKGROUND, fg = MUTED, font = (FONT, 11))
        picture_label.pack(padx=16, pady=16)
        bar = ttk.Frame(window)
        bar.pack(pady=(0,16))
        counter = tk.Label(bar, bg=BACKGROUND, fg=MUTED, font=(FONT, 10))

        def show(step):
            """Move 'step' pictures forward or back, then display that picture."""
            position[0] = (position[0] + step) % len(pictures)
            name, link = pictures[position[0]]
            window.title(name)                                       # which ship this is 
            try: 
                picture = self.load_picture(link)
                max_w = int(window.winfo_screenwidth() * 0.8)        # up to 80% of the screen 
                max_h = int(window.winfo_screenheight() * 0.7)
                scale = min(max_w / picture.width, max_h / picture.height)
                picture = picture.resize((int(picture.width * scale), int(picture.height * scale)),
                                         Image.Resampling.LANCZOS)   # grow or shrink to fit)
                picture_label.image = ImageTk.PhotoImage(picture)    # keep a reference
                picture_label.config(image=picture_label.image, text="")
            except Exception:                                        # blocked, offline, etc.
                picture_label.image = None 
                picture_label.config(image="", text="Couldn't load this picture here.\n"
                                                    "Use 'Open in browser' instead.")
            counter.config(text=f"{name}  ·  {position[0] + 1} / {len(pictures)}")

        ttk.Button(bar, text="◀  Previous", command=lambda: show(-1)).pack(side="left")
        counter.pack(side="left", padx=16)
        ttk.Button(bar, text="Next  ▶", command=lambda: show(1)).pack(side="left")
        ttk.Button(bar, text="Open in browser",
                   command=lambda: webbrowser.open(pictures[position[0]][1])).pack(side="left", padx=(16, 0))
        show(0)

    def load_picture(self, link):
        """Get a picture from the images folder, downloading it the first time."""
        IMAGE_FOLDER.mkdir(exist_ok=True)
        file = IMAGE_FOLDER / (hashlib.md5(link.encode()).hexdigest() + ".img")
        if not file.exists(): 
            request = urllib.request.Request(link, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(request, timeout=10) as response: 
                file.write_bytes(response.read())
        return Image.open(file)                              

# Run the app: python gui.py                  
if __name__ == "__main__":
    try: 
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(2)   # sharp text on high-res screens
    except Exception:      
        try:
            ctypes.windll.user32.SetProcessDPIAware()    # older Windows fallback
        except Exception:                               
            pass                                         # not on Windows: skip it
    root = tk.Tk()
    App(root)
    root.mainloop()