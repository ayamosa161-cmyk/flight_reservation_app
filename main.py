# main.py
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

DB = "flights.db"

# ---------- Database Setup ----------
def db_setup():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS reservations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        flight_number TEXT,
        departure TEXT,
        destination TEXT,
        date TEXT,
        seat_number TEXT
    )""")
    conn.commit()
    conn.close()

# ---------- CRUD Operations ----------
def add_reservation():
    name = entry_name.get().strip()
    flight = entry_flight.get().strip()
    departure = entry_departure.get().strip()
    destination = entry_destination.get().strip()
    date = entry_date.get().strip()
    seat = entry_seat.get().strip()
    if not name or not flight:
        messagebox.showwarning("Missing data", "Please enter at least Name and Flight Number")
        return
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("INSERT INTO reservations (name, flight_number, departure, destination, date, seat_number) VALUES (?, ?, ?, ?, ?, ?)",
              (name, flight, departure, destination, date, seat))
    conn.commit()
    conn.close()
    clear_fields()
    refresh_tree()

def get_reservations_from_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT * FROM reservations")
    rows = c.fetchall()
    conn.close()
    return rows

def refresh_tree():
    for row in tree.get_children():
        tree.delete(row)
    for r in get_reservations_from_db():
        tree.insert('', 'end', values=r)

selected_id = None

def on_tree_select(event):
    global selected_id
    sel = tree.focus()
    if not sel:
        return
    vals = tree.item(sel, 'values')
    if not vals:
        return
    selected_id = vals[0]
    entry_name.delete(0, tk.END); entry_name.insert(0, vals[1])
    entry_flight.delete(0, tk.END); entry_flight.insert(0, vals[2])
    entry_departure.delete(0, tk.END); entry_departure.insert(0, vals[3])
    entry_destination.delete(0, tk.END); entry_destination.insert(0, vals[4])
    entry_date.delete(0, tk.END); entry_date.insert(0, vals[5])
    entry_seat.delete(0, tk.END); entry_seat.insert(0, vals[6])

def update_reservation():
    global selected_id
    if not selected_id:
        messagebox.showwarning("No selection", "Select a reservation first")
        return
    name = entry_name.get().strip()
    flight = entry_flight.get().strip()
    departure = entry_departure.get().strip()
    destination = entry_destination.get().strip()
    date = entry_date.get().strip()
    seat = entry_seat.get().strip()
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("""UPDATE reservations
                 SET name=?, flight_number=?, departure=?, destination=?, date=?, seat_number=?
                 WHERE id=?""",
              (name, flight, departure, destination, date, seat, selected_id))
    conn.commit()
    conn.close()
    clear_fields()
    selected_id = None
    refresh_tree()

def delete_reservation():
    global selected_id
    if not selected_id:
        messagebox.showwarning("No selection", "Select a reservation first")
        return
    if not messagebox.askyesno("Confirm delete", "Are you sure you want to delete this reservation?"):
        return
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("DELETE FROM reservations WHERE id=?", (selected_id,))
    conn.commit()
    conn.close()
    clear_fields()
    selected_id = None
    refresh_tree()

def clear_fields():
    global selected_id
    selected_id = None
    entry_name.delete(0, tk.END)
    entry_flight.delete(0, tk.END)
    entry_departure.delete(0, tk.END)
    entry_destination.delete(0, tk.END)
    entry_date.delete(0, tk.END)
    entry_seat.delete(0, tk.END)

# ---------- GUI ----------
root = tk.Tk()
root.title("Simple Flight Reservation")
root.geometry("850x500")

# Left frame (form)
left_frame = tk.Frame(root, padx=10, pady=10)
left_frame.pack(side=tk.LEFT, fill=tk.Y)

tk.Label(left_frame, text="Name").grid(row=0, column=0, sticky="w")
entry_name = tk.Entry(left_frame, width=30)
entry_name.grid(row=0, column=1, pady=3)

tk.Label(left_frame, text="Flight Number").grid(row=1, column=0, sticky="w")
entry_flight = tk.Entry(left_frame, width=30)
entry_flight.grid(row=1, column=1, pady=3)

tk.Label(left_frame, text="Departure").grid(row=2, column=0, sticky="w")
entry_departure = tk.Entry(left_frame, width=30)
entry_departure.grid(row=2, column=1, pady=3)

tk.Label(left_frame, text="Destination").grid(row=3, column=0, sticky="w")
entry_destination = tk.Entry(left_frame, width=30)
entry_destination.grid(row=3, column=1, pady=3)

tk.Label(left_frame, text="Date (YYYY-MM-DD)").grid(row=4, column=0, sticky="w")
entry_date = tk.Entry(left_frame, width=30)
entry_date.grid(row=4, column=1, pady=3)

tk.Label(left_frame, text="Seat Number").grid(row=5, column=0, sticky="w")
entry_seat = tk.Entry(left_frame, width=30)
entry_seat.grid(row=5, column=1, pady=3)

btn_frame = tk.Frame(left_frame, pady=10)
btn_frame.grid(row=6, column=0, columnspan=2)

tk.Button(btn_frame, text="Add", width=10, command=add_reservation).grid(row=0, column=0, padx=5)
tk.Button(btn_frame, text="Update", width=10, command=update_reservation).grid(row=0, column=1, padx=5)
tk.Button(btn_frame, text="Delete", width=10, command=delete_reservation).grid(row=0, column=2, padx=5)
tk.Button(btn_frame, text="Clear", width=10, command=clear_fields).grid(row=0, column=3, padx=5)

# Right frame (table)
right_frame = tk.Frame(root, padx=10, pady=10)
right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

cols = ("id", "name", "flight_number", "departure", "destination", "date", "seat_number")
tree = ttk.Treeview(right_frame, columns=cols, show="headings", selectmode="browse")
for c in cols:
    tree.heading(c, text=c.capitalize())
    tree.column(c, anchor="center")
tree.column("id", width=50)

vsb = ttk.Scrollbar(right_frame, orient="vertical", command=tree.yview)
tree.configure(yscrollcommand=vsb.set)
vsb.pack(side=tk.RIGHT, fill=tk.Y)
tree.pack(fill=tk.BOTH, expand=True)

tree.bind("<<TreeviewSelect>>", on_tree_select)

# Initialize DB + Load data
db_setup()
refresh_tree()

root.mainloop()