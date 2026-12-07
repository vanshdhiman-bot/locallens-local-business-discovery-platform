
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

# ---------------- DATABASE ----------------

DB = "local_lens.db"

conn = sqlite3.connect(DB)
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS businesses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    address TEXT,
    phone TEXT,
    description TEXT
)
""")

cur.execute("SELECT COUNT(*) FROM businesses")

if cur.fetchone()[0] == 0:
    samples = [
        ("Sharma Bakery", "Food", "Main Market", "9876543210",
         "Fresh cakes and bakery products"),
        ("City Book House", "Education", "College Road", "9876543211",
         "Books and stationery"),
        ("Style Studio", "Fashion", "Civil Lines", "9876543212",
         "Fashion and clothing store"),
        ("Tech World", "Electronics", "Sadar Bazar", "9876543213",
         "Electronics and accessories"),
        ("Green Garden", "Other", "Mall Road", "9876543214",
         "Plants and gardening products")
    ]

    cur.executemany("""
    INSERT INTO businesses
    (name, category, address, phone, description)
    VALUES (?, ?, ?, ?, ?)
    """, samples)

conn.commit()

# ---------------- COLORS ----------------

BG = "#F3F6F5"
DARK = "#095CF5"
GREEN = "#006EFF"
WHITE = "#FFFFFF"

# ---------------- MAIN WINDOW ----------------

root = tk.Tk()
root.title("LOCAL LENS | Local Business Platform")
root.geometry("1100x720")
root.minsize(900, 600)
root.configure(bg=BG)

# ---------------- MAIN LAYOUT ----------------

sidebar = tk.Frame(root, bg=DARK, width=235)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

content = tk.Frame(root, bg=BG, padx=30, pady=30)
content.pack(side="right", fill="both", expand=True)

# ---------------- FUNCTIONS ----------------

def get_stats():
    cur.execute("SELECT COUNT(*) FROM businesses")
    total = cur.fetchone()[0]

    cur.execute("SELECT COUNT(DISTINCT category) FROM businesses")
    categories = cur.fetchone()[0]

    return total, categories


def clear_content():
    for widget in content.winfo_children():
        widget.destroy()


def heading(parent, title, subtitle):
    tk.Label(
        parent,
        text=title,
        bg=BG,
        fg=DARK,
        font=("Arial", 25, "bold")
    ).pack(anchor="w")

    tk.Label(
        parent,
        text=subtitle,
        bg=BG,
        fg="#71827D",
        font=("Arial", 11)
    ).pack(anchor="w", pady=(5, 20))


# ---------------- DASHBOARD ----------------

def dashboard():
    clear_content()

    heading(
        content,
        "Welcome to Local Lens",
        "Discover and support the businesses around you."
    )

    total, categories = get_stats()

    stats = tk.Frame(content, bg=BG)
    stats.pack(fill="x", pady=10)

    for title, number in [
        ("LOCAL BUSINESSES", total),
        ("CATEGORIES", categories),
        ("PLATFORM STATUS", "ACTIVE")
    ]:

        card = tk.Frame(
            stats,
            bg=WHITE,
            padx=22,
            pady=20
        )

        card.pack(
            side="left",
            fill="both",
            expand=True,
            padx=7
        )

        tk.Label(
            card,
            text=title,
            bg=WHITE,
            fg="#71827D",
            font=("Arial", 10, "bold")
        ).pack(anchor="w")

        tk.Label(
            card,
            text=str(number),
            bg=WHITE,
            fg=GREEN,
            font=("Arial", 25, "bold")
        ).pack(anchor="w", pady=8)

    tk.Label(
        content,
        text="Why Local Lens?",
        bg=BG,
        fg=DARK,
        font=("Arial", 19, "bold")
    ).pack(anchor="w", pady=(25, 10))

    description = (
        "Local Lens is a platform designed to connect customers "
        "with nearby local businesses.\n\n"
        "It helps small businesses improve their visibility and "
        "allows customers to discover useful local services.\n\n"
        "Our mission: Discover Local. Support Local. Grow Together."
    )

    tk.Label(
        content,
        text=description,
        bg=WHITE,
        fg="#435650",
        justify="left",
        anchor="w",
        padx=25,
        pady=25,
        font=("Arial", 12),
        wraplength=700
    ).pack(fill="x")

    tk.Button(
        content,
        text="Explore Businesses",
        command=show_businesses,
        bg=GREEN,
        fg=WHITE,
        font=("Arial", 11, "bold"),
        relief="flat",
        padx=20,
        pady=12
    ).pack(anchor="w", pady=20)


# ---------------- EXPLORE BUSINESSES ----------------

def show_businesses():
    clear_content()

    heading(
        content,
        "Explore Local Businesses",
        "Find the right shop or service near you."
    )

    controls = tk.Frame(content, bg=BG)
    controls.pack(fill="x", pady=5)

    search_var = tk.StringVar()
    category_var = tk.StringVar(value="All")

    search_entry = tk.Entry(
        controls,
        textvariable=search_var,
        font=("Arial", 11),
        width=27,
        relief="solid",
        bd=1
    )

    search_entry.pack(
        side="left",
        padx=(0, 10),
        ipady=7
    )

    categories = [
        "All", "Food", "Education",
        "Fashion", "Electronics", "Other"
    ]

    combo = ttk.Combobox(
        controls,
        textvariable=category_var,
        values=categories,
        state="readonly",
        width=18
    )

    combo.pack(side="left", padx=5, ipady=5)

    tree = ttk.Treeview(
        content,
        columns=("Name", "Category", "Address", "Phone"),
        show="headings",
        height=15
    )

    for col, width in [
        ("Name", 200),
        ("Category", 130),
        ("Address", 200),
        ("Phone", 150)
    ]:
        tree.heading(col, text=col)
        tree.column(col, width=width)

    tree.pack(fill="both", expand=True, pady=15)

    def load():
        tree.delete(*tree.get_children())

        sql = """
        SELECT id, name, category, address, phone
        FROM businesses
        WHERE name LIKE ?
        """

        params = ["%" + search_var.get() + "%"]

        if category_var.get() != "All":
            sql += " AND category=?"
            params.append(category_var.get())

        sql += " ORDER BY name"

        for row in cur.execute(sql, params):
            tree.insert(
                "",
                "end",
                iid=str(row[0]),
                values=row[1:]
            )

    def details():
        selected = tree.selection()

        if not selected:
            messagebox.showwarning(
                "Select",
                "Select a business first"
            )
            return

        row = cur.execute(
            "SELECT * FROM businesses WHERE id=?",
            (selected[0],)
        ).fetchone()

        if row:
            messagebox.showinfo(
                row[1],
                f"Business: {row[1]}\n"
                f"Category: {row[2]}\n"
                f"Address: {row[3]}\n"
                f"Phone: {row[4]}\n"
                f"Description: {row[5]}"
            )

    tk.Button(
        controls,
        text="Search",
        command=load,
        bg=GREEN,
        fg=WHITE,
        relief="flat",
        padx=15
    ).pack(side="left", padx=5)

    tk.Button(
        controls,
        text="View Details",
        command=details,
        bg=DARK,
        fg=WHITE,
        relief="flat",
        padx=15
    ).pack(side="left", padx=5)

    search_var.trace_add(
        "write",
        lambda *args: load()
    )

    combo.bind(
        "<<ComboboxSelected>>",
        lambda event: load()
    )

    load()


# ---------------- ADD BUSINESS ----------------

def add_business():
    clear_content()

    heading(
        content,
        "Add Your Business",
        "Register a new business on Local Lens."
    )

    fields = {}

    labels = [
        "Business Name",
        "Category",
        "Address",
        "Phone Number",
        "Description"
    ]

    for label in labels:

        tk.Label(
            content,
            text=label,
            bg=BG,
            fg=DARK,
            font=("Arial", 11, "bold")
        ).pack(anchor="w", pady=4)

        if label == "Category":

            var = tk.StringVar(value="Food")

            widget = ttk.Combobox(
                content,
                textvariable=var,
                values=[
                    "Food",
                    "Education",
                    "Fashion",
                    "Electronics",
                    "Other"
                ],
                state="readonly",
                width=45
            )

        elif label == "Description":

            widget = tk.Text(
                content,
                height=4,
                width=50,
                font=("Arial", 11)
            )

        else:

            widget = tk.Entry(
                content,
                width=48,
                font=("Arial", 11)
            )

        widget.pack(
            anchor="w",
            pady=(0, 10),
            ipady=5
        )

        fields[label] = widget

    def save():

        name = fields["Business Name"].get().strip()
        category = fields["Category"].get()
        address = fields["Address"].get().strip()
        phone = fields["Phone Number"].get().strip()

        description = fields["Description"].get(
            "1.0", "end"
        ).strip()

        if not name:
            messagebox.showerror(
                "Error",
                "Business name is required"
            )
            return

        try:
            cur.execute("""
            INSERT INTO businesses
            (name, category, address, phone, description)
            VALUES (?, ?, ?, ?, ?)
            """, (
                name,
                category,
                address,
                phone,
                description
            ))

            conn.commit()

            messagebox.showinfo(
                "Success",
                "Business added successfully!"
            )

            dashboard()

        except sqlite3.Error as e:
            messagebox.showerror("Database Error", str(e))

    tk.Button(
        content,
        text="SAVE BUSINESS",
        command=save,
        bg=GREEN,
        fg=WHITE,
        relief="flat",
        font=("Arial", 11, "bold"),
        padx=25,
        pady=12
    ).pack(anchor="w", pady=10)


# ---------------- MANAGE / DELETE BUSINESS ----------------

def delete_business():
    clear_content()

    heading(
        content,
        "Manage Businesses",
        "Remove a business from the directory."
    )

    tree = ttk.Treeview(
        content,
        columns=("Name", "Category"),
        show="headings",
        height=14
    )

    tree.heading("Name", text="Business Name")
    tree.heading("Category", text="Category")

    tree.column("Name", width=300)
    tree.column("Category", width=200)

    tree.pack(
        fill="both",
        expand=True,
        pady=10
    )

    def refresh():

        tree.delete(*tree.get_children())

        for row in cur.execute(
            "SELECT id, name, category FROM businesses ORDER BY name"
        ):

            tree.insert(
                "",
                "end",
                iid=str(row[0]),
                values=row[1:]
            )

    def remove():

        selected = tree.selection()

        if not selected:
            messagebox.showwarning(
                "Select",
                "Select a business"
            )
            return

        if messagebox.askyesno(
            "Confirm",
            "Delete this business permanently?"
        ):

            try:
                cur.execute(
                    "DELETE FROM businesses WHERE id=?",
                    (selected[0],)
                )

                conn.commit()

                refresh()

                messagebox.showinfo(
                    "Deleted",
                    "Business deleted."
                )

            except sqlite3.Error as e:
                messagebox.showerror(
                    "Database Error",
                    str(e)
                )

    tk.Button(
        content,
        text="DELETE SELECTED",
        command=remove,
        bg="#C74B4B",
        fg=WHITE,
        relief="flat",
        padx=20,
        pady=10
    ).pack(anchor="w")

    refresh()


# ---------------- SIDEBAR DESIGN ----------------

tk.Label(
    sidebar,
    text="◈ LOCAL LENS",
    bg=DARK,
    fg=WHITE,
    font=("Arial", 21, "bold")
).pack(pady=(35, 5))

tk.Label(
    sidebar,
    text="LOCAL BUSINESS PLATFORM",
    bg=DARK,
    fg="#A7C7BC",
    font=("Arial", 8, "bold")
).pack(pady=(0, 35))


def nav(text, command):

    tk.Button(
        sidebar,
        text=text,
        command=command,
        bg=DARK,
        fg=WHITE,
        activebackground=GREEN,
        activeforeground=WHITE,
        relief="flat",
        anchor="w",
        padx=25,
        pady=15,
        font=("Arial", 11)
    ).pack(
        fill="x",
        padx=10,
        pady=3
    )


nav("⌂   Dashboard", dashboard)
nav("⌕   Explore Businesses", show_businesses)
nav("+   Add Business", add_business)
nav("⚙   Manage Businesses", delete_business)


tk.Label(
    sidebar,
    text="Discover Local.\nSupport Local.",
    bg=DARK,
    fg="#A7C7BC",
    font=("Arial", 11, "italic"),
    justify="left"
).pack(
    side="bottom",
    pady=30
)


# ---------------- CLOSE APPLICATION ----------------

def close_app():

    conn.close()
    root.destroy()


root.protocol(
    "WM_DELETE_WINDOW",
    close_app
)

# ---------------- START APPLICATION ----------------

dashboard()

root.mainloop()
