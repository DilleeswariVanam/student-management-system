import mysql.connector
import tkinter as tk
from tkinter import messagebox
from tkinter import ttk

# Database Connection 
try:
    conn = mysql.connector.connect(
        host='localhost',
        user='root',
        password='dilleeswari',
        database='sms'
    )
    cursor = conn.cursor()
except mysql.connector.Error as e:
    messagebox.showerror("Database Error", f"Could not connect to MySQL:\n{e}")
    exit()

#  Root Window 
root = tk.Tk()
root.title("Student Management System")
root.geometry("1000x700")
root.config(bg="lightgrey")

#  Frames with 35%-65% Layout 
left_frame = tk.Frame(root, width=int(1000 * 0.35), bg="dimgrey")
left_frame.pack(side="left", fill="y")

right_frame = tk.Frame(root, width=int(1000 * 0.65), bg="white")
right_frame.pack(side="right", fill="both", expand=True)

left_frame.pack_propagate(False)
right_frame.pack_propagate(False)

#  Utility: Clear Right Frame 
def clear_right_frame():
    for widget in right_frame.winfo_children():
        widget.destroy()

#  Database Operations 
def add_student(entries):
    try:
        r = entries["roll"].get().strip()
        n = entries["name"].get().strip()
        b = entries["branch"].get().strip()
        m = entries["marks"].get().strip()

        if not (r and n and b and m):
            raise ValueError("All fields are required")
        if not (r.isdigit() and m.isdigit()):
            raise ValueError("Roll No and Marks must be numbers")

        values = (int(r), n, b, int(m))
        query = "INSERT INTO smsstudent (roll_no, name, branch, marks) VALUES (%s, %s, %s, %s)"
        cursor.execute(query, values)
        conn.commit()
        messagebox.showinfo("Success", "Student added successfully!")
    except mysql.connector.Error as e:
        conn.rollback()
        messagebox.showerror("Database Error", str(e))
    except ValueError as ve:
        messagebox.showwarning("Input Error", str(ve))

def update_marks(entries):
    try:
        r = entries["roll"].get().strip()
        m = entries["marks"].get().strip()

        if not (r and m):
            raise ValueError("Roll No and Marks are required")
        if not (r.isdigit() and m.isdigit()):
            raise ValueError("Roll No and Marks must be numbers")

        query = "UPDATE smsstudent SET marks = %s WHERE roll_no = %s"
        cursor.execute(query, (int(m), int(r)))
        if cursor.rowcount == 0:
            messagebox.showinfo("Info", "No student found with that Roll No")
        else:
            conn.commit()
            messagebox.showinfo("Success", "Marks updated successfully!")
    except mysql.connector.Error as e:
        conn.rollback()
        messagebox.showerror("Database Error", str(e))
    except ValueError as ve:
        messagebox.showwarning("Input Error", str(ve))

def delete_student(entries):
    try:
        r = entries["roll"].get().strip()
        if not r:
            raise ValueError("Roll No is required")
        if not r.isdigit():
            raise ValueError("Roll No must be a number")

        query = "DELETE FROM smsstudent WHERE roll_no = %s"
        cursor.execute(query, (int(r),))
        if cursor.rowcount == 0:
            messagebox.showinfo("Info", "No student found with that Roll No")
        else:
            conn.commit()
            messagebox.showinfo("Deleted", "Student deleted successfully!")
    except mysql.connector.Error as e:
        conn.rollback()
        messagebox.showerror("Database Error", str(e))
    except ValueError as ve:
        messagebox.showwarning("Input Error", str(ve))

#  Result Display Helper 
def display_results(rows):
    clear_right_frame()
    frame = tk.Frame(right_frame, bg="white")
    frame.pack(expand=True, fill="both")

    tree = ttk.Treeview(frame, columns=("roll", "name", "branch", "marks"), show="headings")
    tree.heading("roll", text="Roll No")
    tree.heading("name", text="Name")
    tree.heading("branch", text="Branch")
    tree.heading("marks", text="Marks")
    tree.pack(side="left", expand=True, fill="both")

    # Add Scrollbar
    scrollbar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")

    for row in rows:
        tree.insert("", "end", values=row)

#  Search and Show 
def search_student(query, values):
    cursor.execute(query, values)
    rows = cursor.fetchall()
    if rows:
        display_results(rows)
    else:
        messagebox.showinfo("No Results", "No matching records found")

def show_all_students():
    cursor.execute("SELECT roll_no, name, branch, marks FROM smsstudent")
    rows = cursor.fetchall()
    display_results(rows)

#  Forms 
def show_add_form():
    clear_right_frame()
    tk.Label(right_frame, text="Add Student", font=("Arial", 16, "bold"), bg="white").pack(pady=10)

    entries = {}
    for field in ["Roll No", "Name", "Branch", "Marks"]:
        tk.Label(right_frame, text=field, bg="white", font=("Arial", 12)).pack(pady=5)
        entry = tk.Entry(right_frame, font=("Arial", 12))
        entry.pack()
        entries[field.lower().split()[0]] = entry

    tk.Button(right_frame, text="Submit", command=lambda: add_student(entries),
              bg="cornflowerblue", fg="white", font=("Arial", 12, "bold")).pack(pady=15)

def show_update_form():
    clear_right_frame()
    tk.Label(right_frame, text="Update Marks", font=("Arial", 16, "bold"), bg="white").pack(pady=10)

    entries = {}
    for field in ["Roll No", "Marks"]:
        tk.Label(right_frame, text=field, bg="white", font=("Arial", 12)).pack(pady=5)
        entry = tk.Entry(right_frame, font=("Arial", 12))
        entry.pack()
        entries[field.lower().split()[0]] = entry

    tk.Button(right_frame, text="Update", command=lambda: update_marks(entries),
              bg="cornflowerblue", fg="white", font=("Arial", 12, "bold")).pack(pady=15)

def show_delete_form():
    clear_right_frame()
    tk.Label(right_frame, text="Delete Student", font=("Arial", 16, "bold"), bg="white").pack(pady=10)

    entries = {}
    tk.Label(right_frame, text="Roll No", bg="white", font=("Arial", 12)).pack(pady=5)
    entry = tk.Entry(right_frame, font=("Arial", 12))
    entry.pack()
    entries["roll"] = entry

    tk.Button(right_frame, text="Delete", command=lambda: delete_student(entries),
              bg="cornflowerblue", fg="white", font=("Arial", 12, "bold")).pack(pady=15)

def show_search_roll():
    clear_right_frame()
    tk.Label(right_frame, text="Search by Roll No", font=("Arial", 16, "bold"), bg="white").pack(pady=10)

    tk.Label(right_frame, text="Roll No", bg="white", font=("Arial", 12)).pack(pady=5)
    entry = tk.Entry(right_frame, font=("Arial", 12))
    entry.pack()

    tk.Button(right_frame, text="Search", command=lambda: search_student(
        "SELECT roll_no, name, branch, marks FROM smsstudent WHERE roll_no = %s", (entry.get(),)),
              bg="cornflowerblue", fg="white", font=("Arial", 12, "bold")).pack(pady=15)

def show_search_name():
    clear_right_frame()
    tk.Label(right_frame, text="Search by Name", font=("Arial", 16, "bold"), bg="white").pack(pady=10)

    tk.Label(right_frame, text="Name", bg="white", font=("Arial", 12)).pack(pady=5)
    entry = tk.Entry(right_frame, font=("Arial", 12))
    entry.pack()

    tk.Button(right_frame, text="Search", command=lambda: search_student(
        "SELECT roll_no, name, branch, marks FROM smsstudent WHERE name LIKE %s", (f"%{entry.get()}%",)),
              bg="cornflowerblue", fg="white", font=("Arial", 12, "bold")).pack(pady=15)

def show_search_branch():
    clear_right_frame()
    tk.Label(right_frame, text="Search by Branch", font=("Arial", 16, "bold"), bg="white").pack(pady=10)

    tk.Label(right_frame, text="Branch (partial allowed)", bg="white", font=("Arial", 12)).pack(pady=5)
    entry = tk.Entry(right_frame, font=("Arial", 12))
    entry.pack()

    tk.Button(right_frame, text="Search", command=lambda: search_student(
        "SELECT roll_no, name, branch, marks FROM smsstudent WHERE branch LIKE %s", (f"%{entry.get()}%",)),
              bg="cornflowerblue", fg="white", font=("Arial", 12, "bold")).pack(pady=15)

#  Left Menu Buttons 
buttons = [
    ("Add Student", show_add_form),
    ("Update Marks", show_update_form),
    ("Delete Student", show_delete_form),
    ("Search by Roll No", show_search_roll),
    ("Search by Name", show_search_name),
    ("Search by Branch", show_search_branch),
    ("Show All Students", show_all_students),
]

for text, cmd in buttons:
    tk.Button(left_frame, text=text, width=20, height=2, command=cmd,
              bg="white", fg="blue", font=("Arial", 11, "bold")).pack(pady=10)

#  Safe Exit 
def on_closing():
    try:
        cursor.close()
        conn.close()
    except:
        pass
    root.destroy()

root.protocol("WM_DELETE_WINDOW", on_closing)

#  Run 
root.mainloop()
