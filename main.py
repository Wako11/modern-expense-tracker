import tkinter as tk
from tkinter import messagebox
import sqlite3

#---- DATABASE SETUP ----
conn = sqlite3.connect('expenses.db')
cursor = conn.cursor()
cursor.execute('''
    CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    item TEXT NOT NULL,
    amount REAL NOT NULL)

''')
conn.commit()

#main window

root = tk.Tk()
root.geometry('400x600')
root.title('Modern Toggle Menu')

menu_bar_color = '#383838'

# icons
toggle_icon = tk.PhotoImage(file='images/toggle_btn_icon.png')
home_icon = tk.PhotoImage(file='images/home_icon.png')
service_icon = tk.PhotoImage(file='images/services_icon.png')
update_icon = tk.PhotoImage(file='images/updates_icon.png')
contact_icon = tk.PhotoImage(file='images/contact_icon.png')
about_icon = tk.PhotoImage(file='images/about_icon.png')

def switch_indication(indicator_lb, page):

    home_btn_indicator.config(bg=menu_bar_color)
    service_btn_indicator.config(bg=menu_bar_color)
    update_btn_indicator.config(bg=menu_bar_color)
    contact_btn_indicator.config(bg=menu_bar_color)
    about_btn_indicator.config(bg=menu_bar_color)

    indicator_lb.config(bg='white')

    if menu_bar_frame.winfo_width() > 45:
        fold_menu_bar()

    for frame in page_frame.winfo_children():
        frame.destroy()

    page()

close_btn_icon = tk.PhotoImage(file='images/close_btn_icon.png')

def extending_animation():
    current_width = menu_bar_frame.winfo_width()
    if current_width < 205:  # 45 + (16 * 10) = 205 so it lands cleanly on 45 later
        current_width += 10
        menu_bar_frame.config(width=current_width)
        root.after(ms=15, func=extending_animation)

def extend_menu_bar():
    extending_animation()
    toggle_menu_btn.config(image=close_btn_icon)
    toggle_menu_btn.config(command=fold_menu_bar)

def folding_animation():
    current_width = menu_bar_frame.winfo_width()
    if current_width > 45:
        current_width -= 10
        menu_bar_frame.config(width=current_width)
        root.after(ms=8, func=folding_animation)

def fold_menu_bar():
    folding_animation()
    toggle_menu_btn.config(image=toggle_icon)
    toggle_menu_btn.config(command=extend_menu_bar)


def home_page():

    home_page_fm = tk.Frame(page_frame)

    #Title
    tk.Label(home_page_fm, text='Add Expense', font=('Bold', 18)).pack(pady=(15, 10))

    # Item Input
    tk.Label(home_page_fm, text='Item Name:', font=('Arial', 11)).pack(anchor=tk.W, padx=15)
    item_entry = tk.Entry(home_page_fm, font=('Arial', 12))
    item_entry.pack(fill=tk.X, padx=15, pady=(2, 10))

    # Amount Input

    tk.Label(home_page_fm, text='Amount:', font=('Arial', 11)).pack(anchor=tk.W, padx=15)
    amount_entry = tk.Entry(home_page_fm, font=('Arial', 12))
    amount_entry.pack(fill=tk.X, padx=15, pady=(2, 15))

    def load_records():
        records_list.delete(0, tk.END)
        cursor.execute('SELECT id, item, amount FROM expenses ORDER BY id DESC')
        for row in cursor.fetchall():
            records_list.insert(tk.END, f"#{row[0]} - {row[1]}: {row[2]: .2f}")

    def save_expense():
        item = item_entry.get().strip()
        amount_text = amount_entry.get().strip()

        if not item or not amount_text:
            messagebox.showwarning('Input Error', 'Please fill in both fields.')
            return
        try:
            amount = float(amount_text)
        except ValueError:
            messagebox.showerror('Input Error', 'Amount must be a valid number.')
            return

        cursor.execute('INSERT INTO expenses (item, amount) VALUES (?, ?)', (item, amount))
        conn.commit()

        item_entry.delete(0, tk.END)
        amount_entry.delete(0, tk.END)
        load_records()

    # Save Button
    save_btn = tk.Button(home_page_fm, text='Save Expense', bg='#383838', fg='white',
                         font=('Bold', 12), cursor='hand2', command=save_expense)
    save_btn.pack(fill=tk.X, padx=15)

    #Listbox for Saved Records
    tk.Label(home_page_fm, text='Recent Expenses', font=('Arial', 11, 'bold')).pack(anchor=tk.W, padx=15, pady=(15,2))
    records_list = tk.Listbox(home_page_fm, font=('Arial', 11))
    records_list.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))

    load_records()
    
    home_page_fm.pack(fill=tk.BOTH, expand=True)


def service_page():
    service_page_fm = tk.Frame(page_frame)

    #Title
    tk.Label(service_page_fm, text='Expense Summary', font=('Bold', 18)).pack(pady=(15, 10))         

    # Fetch Total Count & Total Spent from SQLite
    cursor.execute('SELECT COUNT(*), COALESCE(SUM(amount), 0) FROM expenses')
    count, total = cursor.fetchone()

    # Summary Card
    summary_box = tk.Frame(service_page_fm, bg=menu_bar_color, padx=15, pady=15)
    summary_box.pack(fill=tk.X, padx=15, pady=(0, 15))

    tk.Label(summary_box, text=f'Total Entries: {count}', bg='#383838', fg='white',
             font=('Arial', 12)).pack(anchor=tk.W)
    tk.Label(summary_box, text=f'Total Spent: {total:,.2f}', bg='#383838', fg='#4ade80',
             font=('Bold', 16)).pack(anchor=tk.W, pady=(5, 0))

    # Search Section
    tk.Label(service_page_fm, text='Search Item:', font=('Arial', 11)).pack(anchor=tk.W, padx=15)
    search_entry = tk.Entry(service_page_fm, font=('Arial',12))
    search_entry.pack(fill=tk.X, padx=15, pady=(2,  8))

    result_list = tk.Listbox(service_page_fm, font=('Arial', 11))

    def search_items():
        query = search_entry.get().strip()
        result_list.delete(0, tk.END)
        cursor.execute('SELECT id, item, amount FROM expenses WHERE item LIKE ? ORDER BY id DESC', (f'%{query}%',))
        for row in cursor.fetchall():
            result_list.insert(tk.END, f"#{row[0]} - {row[1]} - {row[2]:.2f}")

    tk.Button(service_page_fm, text='Search', bg='#383838', fg='white',
              font=('Bold',11), cursor='hand2', command=search_items).pack(fill=tk.X, padx=15, pady=(0, 10))

    result_list.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))

    #Load all record initially
    search_items()

    
    service_page_fm.pack(fill=tk.BOTH, expand=True)

def update_page():

    update_page_fm = tk.Frame(page_frame)

    #Title
    tk.Label(update_page_fm, text='Manage Records', font=('Bold', 18)).pack(pady=(15, 5))
    tk.Label(update_page_fm, text='Select an item below to edit or delete:', font=('Arial', 10)).pack(anchor=tk.W, padx=15)

    # Listbox
    manage_list = tk.Listbox(update_page_fm, font=('Arial',11), height=8)
    manage_list.pack(fill=tk.X, padx=15, pady=(5, 10))

    # Selected ID (Read-only)
    tk.Label(update_page_fm, text='Selected ID:', font=('Arial', 10)).pack(anchor=tk.W, padx=15)
    id_entry = tk.Entry(update_page_fm, font=('Arial', 11), state='readonly')
    id_entry.pack(fill=tk.X, padx=15, pady=(2, 8))

    # Edit Item Name
    tk.Label(update_page_fm, text='Item Name:', font=('Arial', 10)).pack(anchor=tk.W, padx=15)
    edit_item_entry = tk.Entry(update_page_fm, font=('Arial', 11))
    edit_item_entry.pack(fill=tk.X, padx=15, pady=(2, 12))

    # Edit Amount
    tk.Label(update_page_fm, text='Amount: ', font=('Arial', 10)).pack(anchor=tk.W, padx=15)
    edit_amount_entry = tk.Entry(update_page_fm, font=('Arial', 11))
    edit_amount_entry.pack(fill=tk.X, padx=15, pady=(2, 12))

    def refresh_manage_list():
        manage_list.delete(0, tk.END)
        cursor.execute('SELECT id, item, amount FROM expenses ORDER BY id DESC')
        for row in cursor.fetchall():
            manage_list.insert(tk.END, f"#{row[0]} | {row[1]} | {row[2]:.2f}")

    def on_select(event):
        selection = manage_list.curselection()
        if not selection:
            return
        text = manage_list.get(selection[0])
        parts = [p.strip() for p in text.split('|')]
        rec_id = parts[0].replace('#', '')

        id_entry.config(state='normal')
        id_entry.delete(0, tk.END)
        id_entry.insert(0, rec_id)
        id_entry.config(state='readonly')

        edit_item_entry.delete(0, tk.END)
        edit_item_entry.insert(0, parts[1])

        edit_amount_entry.delete(0, tk.END)
        edit_amount_entry.insert(0, parts[2])

    manage_list.bind('<<ListboxSelect>>', on_select)

    def update_record():
        rec_id = id_entry.get()
        item = edit_item_entry.get().strip()
        amount_text = edit_amount_entry.get().strip()

        if not rec_id or not item or not amount_text:
            messagebox.showwarning('Selection Error', 'Please select a record and fill all fields')
            return
        try:
            amount = float(amount_text)
        except ValueError:
            messagebox.showerror('Input Error', 'Amount must be a valid number.')
            return

        cursor.execute('UPDATE expenses SET item=?, amount=? WHERE id=?', (item, amount, rec_id))
        conn.commit()
        refresh_manage_list()
        messagebox.showinfo('Updated', f'Record #{rec_id} updated successfully.')


    def delete_record():
        rec_id = id_entry.get()
        if not rec_id:
            messagebox.showwarning('Selection Error', 'Please select a record to delete.')
            return
        if messagebox.askyesno('Confirm Delete', f'Delete record #{rec_id}?'):
            cursor.execute('DELETE FROM expenses WHERE id=?', (rec_id,))
            conn.commit()

            id_entry.config(state='normal')
            id_entry.delete(0, tk.END)
            id_entry.config(state='readonly')
            edit_item_entry.delete(0, tk.END)
            edit_amount_entry.delete(0, tk.END)
            refresh_manage_list()

    # Action Buttons
    btn_frame = tk.Frame(update_page_fm)
    btn_frame.pack(fill=tk.X, padx=15)

    tk.Button(btn_frame, text='Update', bg=menu_bar_color, fg='white', font=('Bold', 11),
              cursor='hand2', command=update_record).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))

    tk.Button(btn_frame, text='Delete', bg='#b91c1c', fg='white', font=('Bold', 11),
              cursor='hand2', command=delete_record).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))

    refresh_manage_list()
    update_page_fm.pack(fill=tk.BOTH, expand=True)


def contact_page():

    contact_page_fm = tk.Frame(page_frame)

    #Title
    tk.Label(contact_page_fm, text='Contact Support', font=('Bold', 18)).pack(pady=(15, 10))

    #Name Input
    tk.Label(contact_page_fm, text='Your Name:', font=('Arial', 11)).pack(anchor=tk.W, padx=15)
    name_entry = tk.Entry(contact_page_fm, font=('Arial',12))
    name_entry.pack(fill=tk.X, padx=15, pady=(2, 10))

    #Email Input
    tk.Label(contact_page_fm, text='Email Address:', font=('Arial', 11)).pack(anchor=tk.W, padx=15)
    email_entry = tk.Entry(contact_page_fm, font=('Arial', 12))
    email_entry.pack(fill=tk.X, padx=15, pady=(2, 10))

    #Message Input
    tk.Label(contact_page_fm, text='Message: ', font=('Arial', 11)).pack(anchor=tk.W, padx=15)
    msg_text = tk.Text(contact_page_fm, font=('Arial', 11), height=8)
    msg_text.pack(fill=tk.X, padx=15, pady=(2, 15))

    def send_message():
        name = name_entry.get().strip()
        email = email_entry.get().strip()
        message = msg_text.get('1.0', tk.END).strip()

        if not name or not email or not message:
            messagebox.showwarning('Missing Info', 'Please fill out all fields before sending.')
            return

        messagebox.showinfo('Message Sent', f'Thank you, {name}! Your message has been received.')
        name_entry.delete(0, tk.END)
        email_entry.delete(0, tk.END)
        msg_text.delete('1.0', tk.END)

    # Send Button
    tk.Button(contact_page_fm, text='Send Message', bg=menu_bar_color, fg='white',
              font=('Bold', 12), cursor='hand2', command=send_message).pack(fill=tk.X, padx=15)

    contact_page_fm.pack(fill=tk.BOTH, expand=True)

def about_page():

    about_page_fm = tk.Frame(page_frame)

    # Title
    tk.Label(about_page_fm, text='About App', font=('Bold', 18)).pack(pady=(15, 10))

    # Info Card
    card = tk.Frame(about_page_fm, bg='#f3f4f6', bd=1, relief=tk.SOLID, padx=15, pady=15)
    card.pack(fill=tk.X, padx=15, pady=(5, 15))

    tk.Label(card, text='Expense Manager v1.0', font=('Bold',14), bg='#f3f4f6').pack(anchor=tk.W)
    tk.Label(card, text='Built by Python, Tkinter & SQLite', font=('Arial', 10, 'italic'),
             fg='#4b5563', bg='#f3f4f6').pack(anchor=tk.W, pady=(2, 10))

    desc = (
        'This desktop application helps you log daily expenses.'
        'search past transactions, calculate total spending, and'
        'update or remove stored locally in SQLite'
    )
    tk.Label(card, text=desc, font=('Arial', 11), bg='#f3f4f6',
             wraplength=200, justify=tk.LEFT).pack(anchor=tk.W)

    # Features Card
    features_card = tk.Frame(about_page_fm, bg=menu_bar_color, padx=15, pady=15)
    features_card.pack(fill=tk.X, padx=15)

    tk.Label(features_card, text='Key Features', font=('Bold', 12), bg=menu_bar_color,
             fg='white').pack(anchor=tk.W, pady=(0, 6))

    features = [
        ".Fast local SQLite storage",
        ".Live expense totals & search",
        ".One-click record editing & deletion"
    ]

    for item in features:
        tk.Label(features_card, text=item, font=('Arial', 10), bg=menu_bar_color,
                 fg='#e5e7eb').pack(anchor=tk.W, pady=2)



    about_page_fm.pack(fill=tk.BOTH, expand=True)

page_frame = tk.Frame(root)
page_frame.place(x=53, y=3, width=343, height=594)


home_page()

menu_bar_frame = tk.Frame(root, bg=menu_bar_color)

toggle_menu_btn = tk.Button(menu_bar_frame, image=toggle_icon, bg=menu_bar_color,
                            bd=0, activebackground=menu_bar_color, command=extend_menu_bar)
toggle_menu_btn.place(x=4, y=10)

home_btn = tk.Button(menu_bar_frame, image=home_icon, bg=menu_bar_color,
                     bd=0, activebackground=menu_bar_color,
                     command=lambda: switch_indication(indicator_lb=home_btn_indicator,
                                                       page=home_page))
home_btn.place(x=9, y=130, width=30, height=40)

home_btn_indicator = tk.Label(menu_bar_frame, bg='white')
home_btn_indicator.place(x=3, y=130, height=40, width=3)

home_page_lb = tk.Label(menu_bar_frame, text='Home', bg=menu_bar_color, fg='white',
                        font=('Bold', 15), anchor=tk.W, cursor='hand2')
home_page_lb.place(x=45, y=130, width=180, height=40)

home_page_lb.bind('<Button-1>', lambda e:switch_indication(indicator_lb=home_btn_indicator,
                                                           page=home_page))

service_btn = tk.Button(menu_bar_frame, image=service_icon, bg=menu_bar_color,
                     bd=0, activebackground=menu_bar_color,
                     command=lambda: switch_indication(indicator_lb=service_btn_indicator,
                                                       page=service_page))
service_btn.place(x=9, y=190, width=30, height=40)

service_btn_indicator = tk.Label(menu_bar_frame, bg=menu_bar_color)
service_btn_indicator.place(x=3, y=190, height=40, width=3)

service_page_lb = tk.Label(menu_bar_frame, text='Services', bg=menu_bar_color, fg='white',
                        font=('Bold', 15), anchor=tk.W, cursor='hand2')
service_page_lb.place(x=45, y=190, width=180, height=40)

service_page_lb.bind('<Button-1>', lambda e:switch_indication(indicator_lb=service_btn_indicator,
                                                              page=service_page))

update_btn = tk.Button(menu_bar_frame, image=update_icon, bg=menu_bar_color,
                     bd=0, activebackground=menu_bar_color,
                     command=lambda: switch_indication(indicator_lb=update_btn_indicator,
                                                       page=update_page))
update_btn.place(x=9, y=250, width=30, height=40)

update_btn_indicator = tk.Label(menu_bar_frame, bg=menu_bar_color)
update_btn_indicator.place(x=3, y=250, height=40, width=3)

update_page_lb = tk.Label(menu_bar_frame, text='Update', bg=menu_bar_color, fg='white',
                        font=('Bold', 15), anchor=tk.W, cursor='hand2')
update_page_lb.place(x=45, y=250, width=180, height=40)

update_page_lb.bind('<Button-1>', lambda e:switch_indication(indicator_lb=update_btn_indicator,
                                                             page=update_page))

contact_btn = tk.Button(menu_bar_frame, image=contact_icon, bg=menu_bar_color,
                     bd=0, activebackground=menu_bar_color,
                     command=lambda: switch_indication(indicator_lb=contact_btn_indicator,
                                                       page=contact_page))
contact_btn.place(x=9, y=310, width=30, height=40)

contact_btn_indicator = tk.Label(menu_bar_frame, bg=menu_bar_color)
contact_btn_indicator.place(x=3, y=310, height=40, width=3)

contact_page_lb = tk.Label(menu_bar_frame, text='Contact', bg=menu_bar_color, fg='white',
                        font=('Bold', 15), anchor=tk.W, cursor='hand2')
contact_page_lb.place(x=45, y=310, width=180, height=40)

contact_page_lb.bind('<Button-1>', lambda e:switch_indication(indicator_lb=contact_btn_indicator,
                                                              page=contact_page))

about_btn = tk.Button(menu_bar_frame, image=about_icon, bg=menu_bar_color,
                     bd=0, activebackground=menu_bar_color,
                     command=lambda: switch_indication(indicator_lb=about_btn_indicator,
                                                       page=about_page))
about_btn.place(x=9, y=370, width=30, height=40)

about_btn_indicator = tk.Label(menu_bar_frame, bg=menu_bar_color)
about_btn_indicator.place(x=3, y=370, height=40, width=3)

about_page_lb = tk.Label(menu_bar_frame, text='About Us', bg=menu_bar_color, fg='white',
                        font=('Bold', 15), anchor=tk.W, cursor='hand2')
about_page_lb.place(x=45, y=370, width=180, height=40)

about_page_lb.bind('<Button-1>', lambda e:switch_indication(indicator_lb=about_btn_indicator,
                                                            page=about_page))

menu_bar_frame.pack(side=tk.LEFT, fill=tk.Y, padx=4, pady=3)

menu_bar_frame.pack_propagate(flag=False)


menu_bar_frame.configure(width=45)


root.mainloop()