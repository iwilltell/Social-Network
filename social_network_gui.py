"""
Mini Social Network - Graphical Interface (Tkinter)
CSM228 Data Structures - Individual Project

Run:  python social_network_gui.py
Needs social_network.py in the same folder (it holds the graph / BFS / heap logic).
"""

import math
import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from social_network import SocialNetwork, load_demo

# ---------- colours ----------
BG = "#0b1220"
PANEL = "#111a2e"
CARD = "#1a2744"
FG = "#e5e7eb"
MUTED = "#94a3b8"
ACCENT = "#6366f1"
GREEN = "#22c55e"
AMBER = "#f59e0b"
RED = "#ef4444"
CYAN = "#22d3ee"

MAX_FRIENDS_DRAWN = 18


def short(name, n=14):
    return name if len(name) <= n else name[: n - 1] + "…"


class App:
    def __init__(self, root):
        self.root = root
        self.net = SocialNetwork()
        self.view = ("empty",)
        self.node_items = {}

        root.title("Mini Social Network  |  Friend Suggestion System")
        root.geometry("1280x760")
        root.minsize(1050, 640)
        root.configure(bg=BG)

        self.setup_style()
        self.build_ui()
        self.refresh()
        self.set_status("Welcome! Load the demo network or generate a random one to begin.", "info")

    # ------------------------------------------------------------------ style
    def setup_style(self):
        s = ttk.Style()
        s.theme_use("clam")
        s.configure(".", background=BG, foreground=FG, fieldbackground=PANEL,
                    font=("Segoe UI", 10), borderwidth=0)
        s.configure("Panel.TFrame", background=PANEL)
        s.configure("Card.TFrame", background=CARD)
        s.configure("Panel.TLabel", background=PANEL, foreground=FG)
        s.configure("Muted.TLabel", background=PANEL, foreground=MUTED, font=("Segoe UI", 9))
        s.configure("Head.TLabel", background=PANEL, foreground=CYAN, font=("Segoe UI", 10, "bold"))
        s.configure("Title.TLabel", background=BG, foreground=FG, font=("Segoe UI", 17, "bold"))
        s.configure("Sub.TLabel", background=BG, foreground=MUTED, font=("Segoe UI", 9))
        s.configure("StatNum.TLabel", background=CARD, foreground=FG, font=("Segoe UI", 16, "bold"))
        s.configure("StatLbl.TLabel", background=CARD, foreground=MUTED, font=("Segoe UI", 8))
        s.configure("Status.TLabel", background=PANEL, foreground=FG, font=("Segoe UI", 10), padding=8)

        s.configure("TButton", background=CARD, foreground=FG, padding=(8, 6), borderwidth=0)
        s.map("TButton", background=[("active", "#243557"), ("pressed", "#243557")])
        s.configure("Accent.TButton", background=ACCENT, foreground="white", font=("Segoe UI", 10, "bold"))
        s.map("Accent.TButton", background=[("active", "#4f46e5"), ("pressed", "#4f46e5")])
        s.configure("Danger.TButton", background="#7f1d1d", foreground="white")
        s.map("Danger.TButton", background=[("active", "#991b1b")])

        s.configure("TCombobox", fieldbackground=CARD, background=CARD, foreground=FG,
                    arrowcolor=FG, insertcolor=FG, padding=5)
        s.map("TCombobox", fieldbackground=[("readonly", CARD)], foreground=[("readonly", FG)])
        s.configure("TSpinbox", fieldbackground=CARD, background=CARD, foreground=FG,
                    arrowcolor=FG, insertcolor=FG, padding=4)
        self.root.option_add("*TCombobox*Listbox.background", CARD)
        self.root.option_add("*TCombobox*Listbox.foreground", FG)
        self.root.option_add("*TCombobox*Listbox.selectBackground", ACCENT)

        s.configure("Treeview", background=PANEL, fieldbackground=PANEL, foreground=FG,
                    rowheight=26, borderwidth=0)
        s.map("Treeview", background=[("selected", ACCENT)], foreground=[("selected", "white")])
        s.configure("Treeview.Heading", background=CARD, foreground=MUTED,
                    font=("Segoe UI", 9, "bold"), borderwidth=0)
        s.map("Treeview.Heading", background=[("active", CARD)])

        s.configure("TNotebook", background=PANEL, borderwidth=0)
        s.configure("TNotebook.Tab", background=CARD, foreground=MUTED, padding=(14, 7))
        s.map("TNotebook.Tab", background=[("selected", ACCENT)], foreground=[("selected", "white")])

    # --------------------------------------------------------------------- ui
    def build_ui(self):
        # ----- header with stat cards -----
        header = ttk.Frame(self.root)
        header.pack(fill="x", padx=14, pady=(12, 6))
        left = ttk.Frame(header)
        left.pack(side="left")
        ttk.Label(left, text="🌐  Mini Social Network", style="Title.TLabel").pack(anchor="w")
        ttk.Label(left, text="Friend suggestions & degrees of separation  •  Graph + BFS + Heap",
                  style="Sub.TLabel").pack(anchor="w")

        self.stat_vars = {}
        cards = ttk.Frame(header)
        cards.pack(side="right")
        for key, label in [("users", "USERS"), ("edges", "FRIENDSHIPS"),
                           ("avg", "AVG FRIENDS"), ("groups", "GROUPS")]:
            card = ttk.Frame(cards, style="Card.TFrame", padding=(14, 6))
            card.pack(side="left", padx=4)
            var = tk.StringVar(value="0")
            ttk.Label(card, textvariable=var, style="StatNum.TLabel").pack()
            ttk.Label(card, text=label, style="StatLbl.TLabel").pack()
            self.stat_vars[key] = var

        # ----- status bar (bottom) -----
        self.status_label = ttk.Label(self.root, text="", style="Status.TLabel", wraplength=1200)
        self.status_label.pack(side="bottom", fill="x", padx=14, pady=(4, 12))

        # ----- body -----
        body = ttk.Frame(self.root)
        body.pack(fill="both", expand=True, padx=14, pady=4)

        self.build_sidebar(body)
        self.build_canvas(body)
        self.build_right_panel(body)

    def build_sidebar(self, parent):
        side = ttk.Frame(parent, style="Panel.TFrame", padding=12, width=290)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)

        ttk.Label(side, text="NETWORK", style="Head.TLabel").pack(anchor="w")
        row = ttk.Frame(side, style="Panel.TFrame")
        row.pack(fill="x", pady=(6, 4))
        ttk.Button(row, text="Load demo", command=self.act_demo).pack(side="left", expand=True, fill="x", padx=(0, 3))
        ttk.Button(row, text="Clear", style="Danger.TButton", command=self.act_clear).pack(side="left", expand=True, fill="x", padx=(3, 0))

        row = ttk.Frame(side, style="Panel.TFrame")
        row.pack(fill="x", pady=4)
        self.n_var = tk.StringVar(value="1000")
        ttk.Spinbox(row, from_=10, to=10000, increment=100, textvariable=self.n_var, width=7).pack(side="left")
        ttk.Button(row, text="Generate random users", command=self.act_generate).pack(side="left", expand=True, fill="x", padx=(6, 0))

        row = ttk.Frame(side, style="Panel.TFrame")
        row.pack(fill="x", pady=4)
        ttk.Button(row, text="Load file…", command=self.act_load).pack(side="left", expand=True, fill="x", padx=(0, 3))
        ttk.Button(row, text="Save file…", command=self.act_save).pack(side="left", expand=True, fill="x", padx=(3, 0))

        ttk.Separator(side).pack(fill="x", pady=12)

        ttk.Label(side, text="USER A", style="Head.TLabel").pack(anchor="w")
        ttk.Label(side, text="Type to search, or click a node in the graph", style="Muted.TLabel").pack(anchor="w")
        self.var_a = tk.StringVar()
        self.cb_a = ttk.Combobox(side, textvariable=self.var_a)
        self.cb_a.pack(fill="x", pady=(4, 6))
        self.cb_a.bind("<KeyRelease>", lambda e: self.filter_combo(self.cb_a, self.var_a, e))
        self.cb_a.bind("<<ComboboxSelected>>", lambda e: self.act_show())
        self.cb_a.bind("<Return>", lambda e: self.act_show())

        row = ttk.Frame(side, style="Panel.TFrame")
        row.pack(fill="x")
        ttk.Button(row, text="🔍 Show", style="Accent.TButton", command=self.act_show).pack(side="left", expand=True, fill="x", padx=(0, 3))
        ttk.Button(row, text="＋ Add user", command=self.act_add_user).pack(side="left", expand=True, fill="x", padx=(3, 3))
        ttk.Button(row, text="✕", style="Danger.TButton", width=3, command=self.act_remove_user).pack(side="left", padx=(3, 0))

        ttk.Separator(side).pack(fill="x", pady=12)

        ttk.Label(side, text="USER B", style="Head.TLabel").pack(anchor="w")
        self.var_b = tk.StringVar()
        self.cb_b = ttk.Combobox(side, textvariable=self.var_b)
        self.cb_b.pack(fill="x", pady=(4, 8))
        self.cb_b.bind("<KeyRelease>", lambda e: self.filter_combo(self.cb_b, self.var_b, e))

        row = ttk.Frame(side, style="Panel.TFrame")
        row.pack(fill="x", pady=2)
        ttk.Button(row, text="🤝 Add friend", command=self.act_add_friend).pack(side="left", expand=True, fill="x", padx=(0, 3))
        ttk.Button(row, text="Unfriend", command=self.act_remove_friend).pack(side="left", expand=True, fill="x", padx=(3, 0))

        ttk.Button(side, text="👥  Mutual friends (A & B)", command=self.act_mutual).pack(fill="x", pady=(8, 4))
        ttk.Button(side, text="🔗  Degrees of separation (A → B)", style="Accent.TButton",
                   command=self.act_path).pack(fill="x", pady=4)

        ttk.Label(side, text="Tip: click any bubble in the graph\nto jump to that user.",
                  style="Muted.TLabel", justify="left").pack(anchor="w", side="bottom")

    def build_canvas(self, parent):
        wrap = ttk.Frame(parent, style="Panel.TFrame", padding=2)
        wrap.pack(side="left", fill="both", expand=True, padx=10)
        self.canvas = tk.Canvas(wrap, bg=BG, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", self.redraw)
        self.canvas.tag_bind("node", "<Button-1>", self.on_node_click)
        self.canvas.tag_bind("node", "<Enter>", lambda e: self.canvas.config(cursor="hand2"))
        self.canvas.tag_bind("node", "<Leave>", lambda e: self.canvas.config(cursor=""))

    def build_right_panel(self, parent):
        right = ttk.Frame(parent, style="Panel.TFrame", padding=8, width=300)
        right.pack(side="left", fill="y")
        right.pack_propagate(False)

        self.nb = ttk.Notebook(right)
        self.nb.pack(fill="both", expand=True)

        self.tree_friends = self.make_tree(self.nb, ("name", "friends"), ("Friend", "Their friends"), (170, 90))
        self.tree_sugg = self.make_tree(self.nb, ("name", "mutual"), ("People you may know", "Mutual"), (170, 90))
        self.tree_pop = self.make_tree(self.nb, ("name", "friends"), ("Most popular", "Friends"), (170, 90))
        for frame, title in [(self.tree_friends[0], "Friends"),
                             (self.tree_sugg[0], "Suggestions"),
                             (self.tree_pop[0], "Popular")]:
            self.nb.add(frame, text=title)

        ttk.Button(right, text="＋ Add selected suggestion as friend", style="Accent.TButton",
                   command=self.act_add_suggestion).pack(fill="x", pady=(8, 0))
        ttk.Label(right, text="Double-click a row to open that user.", style="Muted.TLabel").pack(anchor="w", pady=(6, 0))

    def make_tree(self, parent, cols, headings, widths):
        frame = ttk.Frame(parent, style="Panel.TFrame")
        tree = ttk.Treeview(frame, columns=cols, show="headings", selectmode="browse")
        for c, h, w in zip(cols, headings, widths):
            tree.heading(c, text=h)
            tree.column(c, width=w, anchor="w" if c == "name" else "center")
        sb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        tree.bind("<Double-1>", lambda e, t=tree: self.on_tree_open(t))
        return frame, tree

    # ---------------------------------------------------------------- helpers
    def set_status(self, msg, kind="info"):
        color = {"info": FG, "ok": GREEN, "warn": AMBER, "error": RED}.get(kind, FG)
        self.status_label.configure(text=msg, foreground=color)

    def filter_combo(self, cb, var, event):
        if event.keysym in ("Return", "Up", "Down", "Escape", "Tab"):
            return
        typed = var.get().strip().lower()
        if not typed:
            cb["values"] = self.all_users[:60]
        else:
            cb["values"] = [u for u in self.all_users if typed in u.lower()][:60]

    def existing_user(self, var, label):
        name = var.get().strip()
        if not name:
            self.set_status(f"Please enter {label}.", "warn")
            return None
        if name not in self.net.graph:
            self.set_status(f"'{name}' is not in the network.", "error")
            return None
        return name

    def refresh(self):
        """Update stats, lists and redraw after any change."""
        self.all_users = sorted(self.net.graph)
        self.cb_a["values"] = self.all_users[:60]
        self.cb_b["values"] = self.all_users[:60]

        v, e, avg, comp = self.net.stats()
        self.stat_vars["users"].set(f"{v:,}")
        self.stat_vars["edges"].set(f"{e:,}")
        self.stat_vars["avg"].set(f"{avg:.1f}")
        self.stat_vars["groups"].set(f"{comp:,}")

        tree = self.tree_pop[1]
        tree.delete(*tree.get_children())
        for name, friends in self.net.most_popular(15):
            tree.insert("", "end", iid=name, values=(name, len(friends)))

        self.update_user_tabs()
        self.redraw()

    def update_user_tabs(self):
        for _, tree in (self.tree_friends, self.tree_sugg):
            tree.delete(*tree.get_children())
        a = self.view[1] if self.view[0] in ("ego",) and len(self.view) > 1 else None
        if a and a in self.net.graph:
            for f in self.net.friends_of(a):
                self.tree_friends[1].insert("", "end", iid=f, values=(f, len(self.net.graph[f])))
            for s, c in self.net.suggest_friends(a, 10) or []:
                self.tree_sugg[1].insert("", "end", iid=s, values=(s, c))

    # ---------------------------------------------------------------- actions
    def select(self, name):
        self.var_a.set(name)
        self.view = ("ego", name)
        self.update_user_tabs()
        self.redraw()
        friends = len(self.net.graph[name])
        sugg = self.net.suggest_friends(name, 5) or []
        txt = f"{name} has {friends} friend{'s' if friends != 1 else ''}."
        if sugg:
            txt += "  Top suggestion: " + f"{sugg[0][0]} ({sugg[0][1]} mutual)."
        self.set_status(txt, "info")

    def act_show(self):
        a = self.existing_user(self.var_a, "User A")
        if a:
            self.select(a)
            self.nb.select(1)

    def act_add_user(self):
        name = self.var_a.get().strip()
        if not name:
            return self.set_status("Type a new name in User A first.", "warn")
        if not self.net.add_user(name):
            return self.set_status(f"'{name}' already exists.", "warn")
        self.refresh()
        self.select(name)
        self.set_status(f"Added user '{name}'. Now add some friends for them!", "ok")

    def act_remove_user(self):
        a = self.existing_user(self.var_a, "User A")
        if a and messagebox.askyesno("Remove user", f"Remove '{a}' and all their friendships?"):
            self.net.remove_user(a)
            self.view = ("empty",)
            self.var_a.set("")
            self.refresh()
            self.set_status(f"Removed '{a}'.", "ok")

    def act_add_friend(self):
        a = self.existing_user(self.var_a, "User A")
        b = a and self.existing_user(self.var_b, "User B")
        if not (a and b):
            return
        if a == b:
            return self.set_status("A user can't befriend themselves.", "warn")
        if b in self.net.graph[a]:
            return self.set_status(f"{a} and {b} are already friends.", "warn")
        self.net.add_friend(a, b)
        self.view = ("ego", a)
        self.refresh()
        self.set_status(f"{a} and {b} are now friends.", "ok")

    def act_remove_friend(self):
        a = self.existing_user(self.var_a, "User A")
        b = a and self.existing_user(self.var_b, "User B")
        if not (a and b):
            return
        if b not in self.net.graph[a]:
            return self.set_status(f"{a} and {b} are not friends.", "warn")
        self.net.remove_friend(a, b)
        self.view = ("ego", a)
        self.refresh()
        self.set_status(f"{a} and {b} are no longer friends.", "ok")

    def act_add_suggestion(self):
        a = self.existing_user(self.var_a, "User A")
        sel = self.tree_sugg[1].selection()
        if not a:
            return
        if not sel:
            self.nb.select(1)
            return self.set_status("Select a suggestion in the Suggestions tab first.", "warn")
        b = sel[0]
        self.net.add_friend(a, b)
        self.view = ("ego", a)
        self.refresh()
        self.set_status(f"{a} and {b} are now friends. Suggestions have updated!", "ok")

    def act_mutual(self):
        a = self.existing_user(self.var_a, "User A")
        b = a and self.existing_user(self.var_b, "User B")
        if not (a and b):
            return
        m = self.net.mutual_friends(a, b)
        self.view = ("mutual", a, b, m)
        self.redraw()
        if m:
            self.set_status(f"{a} and {b} have {len(m)} mutual friend{'s' if len(m) > 1 else ''}: "
                            + ", ".join(m[:8]) + ("…" if len(m) > 8 else ""), "ok")
        else:
            self.set_status(f"{a} and {b} have no mutual friends.", "warn")

    def act_path(self):
        a = self.existing_user(self.var_a, "User A")
        b = a and self.existing_user(self.var_b, "User B")
        if not (a and b):
            return
        path = self.net.shortest_path(a, b)
        self.view = ("path", a, b, path)
        self.redraw()
        if path is None:
            self.set_status(f"No connection between {a} and {b}.", "error")
        else:
            self.set_status(f"Degrees of separation: {len(path) - 1}   |   " + "  →  ".join(path), "ok")

    def act_demo(self):
        self.net = SocialNetwork()
        load_demo(self.net)
        self.view = ("empty",)
        self.refresh()
        self.select("Aman")
        self.set_status("Demo network loaded. Try Show on 'Aman', then Degrees of separation Aman → Pooja.", "ok")

    def act_clear(self):
        if self.net.graph and not messagebox.askyesno("Clear", "Delete the whole network?"):
            return
        self.net = SocialNetwork()
        self.view = ("empty",)
        self.var_a.set("")
        self.var_b.set("")
        self.refresh()
        self.set_status("Network cleared.", "info")

    def act_generate(self):
        try:
            n = int(self.n_var.get())
            assert 2 <= n <= 10000
        except (ValueError, AssertionError):
            return self.set_status("Enter a number of users between 2 and 10000.", "error")
        self.root.config(cursor="watch")
        self.root.update_idletasks()
        self.net = SocialNetwork()
        made = self.net.generate_sample(n)
        self.root.config(cursor="")
        self.view = ("empty",)
        self.refresh()
        first = self.all_users[0] if self.all_users else None
        if first:
            self.select(first)
        self.set_status(f"Generated {made:,} random users. Try Degrees of separation between two of them!", "ok")

    def act_load(self):
        fn = filedialog.askopenfilename(title="Open friendship file",
                                        filetypes=[("CSV / text", "*.csv *.txt"), ("All files", "*.*")])
        if not fn:
            return
        self.root.config(cursor="watch")
        self.root.update_idletasks()
        net = SocialNetwork()
        try:
            count = net.load_from_file(fn)
        except Exception as ex:
            self.root.config(cursor="")
            return self.set_status(f"Could not read file: {ex}", "error")
        self.root.config(cursor="")
        if count == 0:
            return self.set_status("File loaded but no friendships were found. Expected 'name1,name2' per line.", "error")
        self.net = net
        self.view = ("empty",)
        self.refresh()
        self.select(self.all_users[0])
        self.set_status(f"Loaded {count:,} friendships from {os.path.basename(fn)}.", "ok")

    def act_save(self):
        if not self.net.graph:
            return self.set_status("Nothing to save yet.", "warn")
        fn = filedialog.asksaveasfilename(defaultextension=".csv", initialfile="friends.csv",
                                          filetypes=[("CSV", "*.csv"), ("Text", "*.txt")])
        if fn:
            self.net.save_to_file(fn)
            self.set_status("Network saved.", "ok")

    def on_tree_open(self, tree):
        sel = tree.selection()
        if sel:
            name = sel[0]
            if name in self.net.graph:
                self.select(name)

    def on_node_click(self, event):
        items = self.canvas.find_withtag("current")
        if items and items[0] in self.node_items:
            name = self.node_items[items[0]]
            if self.view[0] == "path":
                self.var_b.set(name)
                self.set_status(f"User B set to {name}.", "info")
            else:
                self.select(name)

    # ---------------------------------------------------------------- drawing
    def draw_node(self, x, y, r, color, name, label=None, clickable=True):
        c = self.canvas
        tags = ("node",) if clickable else ()
        item = c.create_oval(x - r, y - r, x + r, y + r, fill=color, outline=BG, width=2, tags=tags)
        if clickable:
            self.node_items[item] = name
        c.create_text(x, y + r + 11, text=label or short(name), fill=FG, font=("Segoe UI", 9))
        return item

    def draw_legend(self, items):
        c = self.canvas
        h = c.winfo_height()
        x = 16
        for color, text in items:
            c.create_oval(x, h - 26, x + 12, h - 14, fill=color, outline="")
            c.create_text(x + 18, h - 20, text=text, anchor="w", fill=MUTED, font=("Segoe UI", 9))
            x += 30 + len(text) * 7

    def redraw(self, event=None):
        c = self.canvas
        c.delete("all")
        self.node_items.clear()
        w, h = c.winfo_width(), c.winfo_height()
        if w < 100 or h < 100:
            return
        v = self.view
        if v[0] == "ego" and v[1] in self.net.graph:
            self.draw_ego(v[1], w, h)
        elif v[0] == "mutual":
            self.draw_mutual(v[1], v[2], v[3], w, h)
        elif v[0] == "path":
            self.draw_path(v[1], v[2], v[3], w, h)
        else:
            c.create_text(w / 2, h / 2 - 12, text="No user selected", fill=FG, font=("Segoe UI", 20, "bold"))
            c.create_text(w / 2, h / 2 + 20, text="Load the demo or generate a network, then pick a user.",
                          fill=MUTED, font=("Segoe UI", 11))

    def draw_ego(self, a, w, h):
        c = self.canvas
        g = self.net.graph
        cx, cy = w / 2, h / 2 - 6
        friends = self.net.friends_of(a)
        sugg = self.net.suggest_friends(a, 5) or []
        sugg_names = [s for s, _ in sugg]

        # show friends that connect to suggestions first so dashed lines are visible
        shown = sorted(friends, key=lambda f: (-sum(1 for s in sugg_names if f in g[s]), f))[:MAX_FRIENDS_DRAWN]
        shown.sort()

        rx1, ry1 = w * 0.20, h * 0.25
        rx2, ry2 = w * 0.40, h * 0.40
        pos = {a: (cx, cy)}
        for i, f in enumerate(shown):
            ang = 2 * math.pi * i / len(shown) - math.pi / 2
            pos[f] = (cx + rx1 * math.cos(ang), cy + ry1 * math.sin(ang))
        for i, s in enumerate(sugg_names):
            ang = 2 * math.pi * (i + 0.5) / len(sugg_names) - math.pi / 2
            pos[s] = (cx + rx2 * math.cos(ang), cy + ry2 * math.sin(ang))

        # edges
        for i, f1 in enumerate(shown):
            for f2 in shown[i + 1:]:
                if f2 in g[f1]:
                    c.create_line(*pos[f1], *pos[f2], fill="#1e2b4a", width=1)
        for f in shown:
            c.create_line(*pos[a], *pos[f], fill="#2f855a", width=2)
        for s in sugg_names:
            for f in shown:
                if f in g[s]:
                    c.create_line(*pos[s], *pos[f], fill="#b7791f", width=1, dash=(4, 3))

        # nodes
        for f in shown:
            self.draw_node(*pos[f], 13, GREEN, f)
        for s, cnt in sugg:
            self.draw_node(*pos[s], 15, AMBER, s, label=f"{short(s, 12)} · {cnt}")
        self.draw_node(cx, cy, 24, ACCENT, a, label=short(a, 20))

        title = f"{a}   ·   {len(friends)} friend{'s' if len(friends) != 1 else ''}"
        if len(friends) > len(shown):
            title += f"   (showing {len(shown)})"
        c.create_text(16, 18, text=title, anchor="w", fill=FG, font=("Segoe UI", 13, "bold"))
        self.draw_legend([(ACCENT, "Selected user"), (GREEN, "Friends"),
                          (AMBER, "Suggested (number = mutual friends)")])
        if not friends:
            c.create_text(cx, cy + 60, text="No friends yet. Use User B + 'Add friend'.", fill=MUTED,
                          font=("Segoe UI", 11))

    def draw_mutual(self, a, b, mutual, w, h):
        c = self.canvas
        shown = mutual[:12]
        ax, bx, my = w * 0.12, w * 0.88, h / 2
        mx = w / 2
        n = len(shown)
        ys = [h / 2] if n == 1 else [h * 0.15 + i * (h * 0.65) / (n - 1) for i in range(n)]
        for f, y in zip(shown, ys):
            c.create_line(ax, my, mx, y, fill="#2f855a", width=2)
            c.create_line(bx, my, mx, y, fill="#2f855a", width=2)
        for f, y in zip(shown, ys):
            self.draw_node(mx, y, 12, GREEN, f)
        self.draw_node(ax, my, 24, ACCENT, a, label=short(a, 18))
        self.draw_node(bx, my, 24, CYAN, b, label=short(b, 18))
        c.create_text(16, 18, anchor="w", fill=FG, font=("Segoe UI", 13, "bold"),
                      text=f"Mutual friends of {short(a, 18)} & {short(b, 18)}   ·   {len(mutual)} in common")
        if not mutual:
            c.create_text(w / 2, h / 2 - 50, text="No mutual friends", fill=MUTED, font=("Segoe UI", 14))
        self.draw_legend([(ACCENT, "User A"), (CYAN, "User B"), (GREEN, "Mutual friends")])

    def draw_path(self, a, b, path, w, h):
        c = self.canvas
        c.create_text(16, 18, anchor="w", fill=FG, font=("Segoe UI", 13, "bold"),
                      text=f"Shortest path (BFS): {short(a, 18)} → {short(b, 18)}")
        if not path:
            c.create_text(w / 2, h / 2, text="These two users are not connected.", fill=RED, font=("Segoe UI", 15))
            return
        n = len(path)
        c.create_text(w / 2, 52, text=f"{n - 1} degree{'s' if n - 1 != 1 else ''} of separation",
                      fill=GREEN, font=("Segoe UI", 18, "bold"))
        margin = 70
        pts = []
        for i in range(n):
            x = w / 2 if n == 1 else margin + i * (w - 2 * margin) / (n - 1)
            y = h / 2 + (-55 if i % 2 == 0 else 55) if n > 2 else h / 2
            pts.append((x, y))
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            c.create_line(x1, y1, x2, y2, fill=RED, width=3, arrow=tk.LAST, arrowshape=(14, 16, 6))
        for i, (name, (x, y)) in enumerate(zip(path, pts)):
            color = ACCENT if i == 0 else (CYAN if i == n - 1 else AMBER)
            self.draw_node(x, y, 20, color, name, label=short(name, 13))
        self.draw_legend([(ACCENT, "Start"), (AMBER, "In between"), (CYAN, "End")])


if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    
    # --- AUTO-LOAD THE DATASET ---
    if os.path.exists("friends_dataset.csv"):
        try:
            count = app.net.load_from_file("friends_dataset.csv")
            app.refresh()
            # Select a random user to show the graph immediately
            if app.all_users:
                app.select(app.all_users[0]) 
            app.set_status(f"Successfully loaded {count:,} friendships from friends_dataset.csv", "ok")
        except Exception as e:
            app.set_status(f"Found CSV but failed to load: {e}", "error")
    else:
        app.set_status("friends_dataset.csv not found. Use the Generate or Load buttons.", "warn")
        
    root.mainloop()