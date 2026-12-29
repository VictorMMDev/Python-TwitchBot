import os
import tkinter as tk
from tkinter import ttk, messagebox
from collections import deque

from database import getallfromtable, addtotable, erasefromtable, getsetting, savesetting


DATABASETABLES = {
    "chatandcommands": "name",
    "pointrewards": "twitchid",
    "settings": "name"
}

READONLYTABLES = ["settings"]

# Secured database table (activated by a button).
PRIVATETABLES = {
    "tokens": "id"
}


class ProgramUI:
    def __init__(self, stopprogram, pausebot, chatqueue, eventqueue, statusqueue):
        self.stopprogram = stopprogram
        self.pausebot = pausebot
        self.chatqueue = chatqueue
        self.eventqueue = eventqueue
        self.statusqueue = statusqueue
        self.root = tk.Tk()
        self.chatlog = deque(maxlen = 500) # Last 500 lines, so the dashboard can be redrawn.
        self.eventlog = deque(maxlen = 500)

        self.root.title("BotCommandCenter")
        self.root.geometry("1500x750")

        self.root.protocol("WM_DELETE_WINDOW", self.close)

        style = ttk.Style()

        # Color config (wanted dark mode and a different theme).

        style.theme_use("clam")
        self.root.configure(bg = "#1e1e1e")
        style.configure("TFrame", background = "#1e1e1e")
        style.configure("Sidebar.TFrame", background = "#252526")
        style.configure("TLabel", background = "#1e1e1e", foreground = "#ffffff")
        style.configure("TLabelframe", background = "#1e1e1e", foreground = "#ffffff")
        style.configure("TLabelframe.Label", background = "#1e1e1e", foreground = "#ffffff")
        style.configure("TButton", background = "#333333", foreground = "#ffffff", borderwidth = 0, padding = 10)
        style.map("TButton", background = [("active", "#444444")], foreground = [("active", "#ffffff")])

        self.createlayout()

        self.root.after(100, self.procesqueues)

    def close(self):
        self.stopprogram.set()# Signal to stop bot thread (main.py).
        self.root.destroy()

    def createlayout(self):
        self.sidebar = ttk.Frame(self.root, width = 180, style = "Sidebar.TFrame")
        self.sidebar.pack(side = "left", fill = "y")

        self.content = ttk.Frame(self.root)
        self.content.pack(side = "right", fill = "both", expand = True)

        self.createsidebar()
        self.showdashboard()


    def createsidebar(self):
        ttk.Button(self.sidebar, text = "Dashboard", command = self.showdashboard).pack(fill = "x", padx = 10, pady = 5)
        ttk.Button(self.sidebar, text = "Database", command = self.showdatabase).pack(fill = "x", padx = 10, pady = 5)
        ttk.Button(self.sidebar, text = "Media", command = self.showmedia).pack(fill = "x", padx = 10, pady = 5)
        ttk.Button(self.sidebar, text = "Settings", command = self.showsettings).pack(fill = "x", padx = 10, pady = 5)
        
        self.pausebutton = ttk.Button(self.sidebar, text = "Pause bot", command = self.togglepause)
        self.pausebutton.pack(side = "bottom", fill = "x", padx = 10, pady = 10)

    def togglepause(self):
        if self.pausebot.is_set():
            self.pausebot.clear()
            self.pausebutton.config(text = "Pause bot")
            self.eventqueue.put("Bot resumed.")
        else:
            self.pausebot.set()
            self.pausebutton.config(text = "Resume bot")
            self.eventqueue.put("Bot paused.")


    def clearcontent(self):
        for widget in self.content.winfo_children():
            widget.destroy()


    def showdashboard(self):
        self.clearcontent()

        ttk.Label(self.content, text = "Dashboard", font = ("Arial", 20)).pack(pady = (20, 10))

        statusframe = ttk.Frame(self.content)
        statusframe.pack(fill = "x", padx = 30, pady = 10)

        self.twitchstatus = ttk.Label(statusframe, text = "Bot: Connecting...", font = ("Arial", 14))
        self.twitchstatus.pack(side = "left")

        self.viewerstatus = ttk.Label(statusframe, text = "Viewers: 0", font = ("Arial", 14))
        self.viewerstatus.pack(side = "right")

        dashboardframe = ttk.Frame(self.content)
        dashboardframe.pack(fill = "both", expand = True, padx = 30, pady = 20)

        dashboardframe.columnconfigure(0, weight = 1)
        dashboardframe.columnconfigure(1, weight = 1)
        dashboardframe.rowconfigure(0, weight = 1)

        eventsframe = ttk.LabelFrame(dashboardframe, text = "Events")
        eventsframe.grid(row = 0, column = 0, sticky = "nsew", padx = (0, 10))
        self.eventstext = tk.Text(eventsframe, bg = "#1e1e1e", fg = "#ffffff", insertbackground = "#ffffff", relief = "flat", borderwidth = 0, font = ("Arial", 11), state = "disabled")
        self.eventstext.pack(fill = "both", expand = True, padx = 10, pady = 10)

        chatframe = ttk.LabelFrame(dashboardframe, text = "Chat")
        chatframe.grid(row = 0, column = 1, sticky = "nsew", padx = (10, 0))
        self.chattext = tk.Text(chatframe, bg = "#1e1e1e", fg = "#ffffff", insertbackground = "#ffffff", relief = "flat", borderwidth = 0, font = ("Arial", 11), state = "disabled")
        self.chattext.pack(fill = "both", expand = True, padx = 10, pady = 10)

        self.obsstatus = ttk.Label(statusframe, text = "OBS: Connecting...", font = ("Arial", 14))
        self.obsstatus.pack(side = "left", padx = 20)

        self.refill(self.chattext, self.chatlog)
        self.refill(self.eventstext, self.eventlog)

    def refill(self, textbox, lines):
        textbox.config(state = "normal")
        for line in lines:
            textbox.insert("end", line + "\n")
        textbox.see("end")
        textbox.config(state = "disabled")


    def showdatabase(self):
        self.clearcontent()

        ttk.Label(self.content, text = "Database", font = ("Arial", 20)).pack(pady = 20)

        toolbar = ttk.Frame(self.content) # One row for all the controls.
        toolbar.pack(fill = "x", padx = 20, pady = 10)

        self.table_selector = ttk.Combobox(toolbar, values = list(DATABASETABLES.keys()), state = "readonly")
        self.table_selector.pack(side = "left")

        self.tokensbutton = ttk.Button(toolbar, text = "Show tokens", command = self.toggletokens)
        self.tokensbutton.pack(side = "left", padx = (10, 0))

        ttk.Button(toolbar, text = "Add", command = self.adddb).pack(side = "left", padx = (30, 0))

        ttk.Button(toolbar, text = "Erase", command = self.erasedb).pack(side = "left", padx = (10, 0))

        self.table_selector.bind("<<ComboboxSelected>>",self.changetable)

        self.databasetable = ttk.Treeview(self.content,columns = self.content, show = "headings")
        self.databasetable.pack(fill = "both", expand = True, padx = 20, pady = 10)

    def toggletokens(self):
        if self.tokensbutton["text"] == "Hide tokens":
            self.showdatabase() # Draws the tab again, with the tokens hidden.
            return

        if messagebox.askyesno("Tokens", "Anyone who sees your tokens can use your account. Are you sure you are NOT live?"):
            self.table_selector.config(values = list(DATABASETABLES) + list(PRIVATETABLES))
            self.tokensbutton.config(text = "Hide tokens")

    def showmedia(self):
        self.clearcontent()

        ttk.Label(self.content, text = "Media", font = ("Arial", 20)).pack(pady = 20)

    def showsettings(self):
        self.clearcontent()

        ttk.Label(self.content, text = "Settings", font = ("Arial", 20)).pack(pady = 20)
        ttk.Label(self.content, text = "OBS scene").pack()

        self.sceneentry = ttk.Entry(self.content)
        self.sceneentry.insert(0, getsetting("scene", ""))
        self.sceneentry.pack(pady = 5)

        ttk.Button(self.content, text = "Save", command = self.savesettings).pack(pady = 10)

    def savesettings(self):
        scene = self.sceneentry.get().strip()

        if scene == "":
            messagebox.showerror("Error", "The scene can't be empty.")
            return

        error = savesetting("scene", scene)

        if error is not None:
            messagebox.showerror("Error", error)
            return

        messagebox.showinfo("Settings", "Saved.")


    def procesqueues(self):

        while not self.chatqueue.empty():

            message = self.chatqueue.get()
            self.chatlog.append(message)

            if hasattr(self, "chattext") and self.chattext.winfo_exists():
                self.chattext.config(state = "normal")

                self.chattext.insert("end", message + "\n")

                self.chattext.see("end")

                self.chattext.config(state = "disabled")

        while not self.eventqueue.empty():

            event = self.eventqueue.get()
            self.eventlog.append(event)

            if hasattr(self, "eventstext") and self.eventstext.winfo_exists():
                self.eventstext.config(state = "normal")

                self.eventstext.insert("end", event + "\n")

                self.eventstext.see("end")

                self.eventstext.config(state = "disabled")
        
        while not self.statusqueue.empty():

            name, value = self.statusqueue.get()

            if name == "obs":
                if hasattr(self, "obsstatus") and self.obsstatus.winfo_exists():
                    if value:
                        self.obsstatus.config(text = "OBS: Connected")
                    else:
                        self.obsstatus.config(text = "OBS: Disconnected")

            elif name == "twitch":
                if hasattr(self, "twitchstatus") and self.twitchstatus.winfo_exists():
                    if value:
                        self.twitchstatus.config(text = "Bot: Connected")
                    else:
                        self.twitchstatus.config(text = "Bot: Disconnected")

            elif name == "viewers":
                if hasattr(self, "viewerstatus") and self.viewerstatus.winfo_exists():
                    self.viewerstatus.config(text = f"Viewers: {value}")

        self.root.after(100, self.procesqueues)


    def changetable(self, event):
        table = self.table_selector.get()

        self.loadtable(table)

    def loadtable(self, table):

        for item in self.databasetable.get_children():
            self.databasetable.delete(item)

        tableinfo = getallfromtable(table)

        if tableinfo is None:
            return

        data, colnames = tableinfo

        self.databasetable["columns"] = colnames

        for i, column in enumerate(colnames):
            self.databasetable.heading(column, text = column)

            self.databasetable.column(column, width = 150)

        for row in data:
            self.databasetable.insert("", "end", values = row)


    def adddb(self):

        table = self.table_selector.get()

        if not table:
            messagebox.showinfo("No table", "Choose a table first.")
            return
        
        if table in READONLYTABLES:
            messagebox.showinfo("Read only", "Change this from the Settings tab.")
            return

        tableinfo = getallfromtable(table)

        if tableinfo is None:
            return

        data, colnames = tableinfo

        addwindow = tk.Toplevel(self.root)

        addwindow.configure(bg="#1e1e1e")

        addwindow.title(f"Add to {table}")

        entries = {}

        for row, column in enumerate(colnames):

            ttk.Label(addwindow, text=column, background="#1e1e1e", foreground="#ffffff").grid(row=row, column=0, padx=10, pady=5)

            entry = tk.Entry(addwindow, bg="#1e1e1e", fg="#ffffff", insertbackground="#ffffff", relief="solid", borderwidth=1, highlightbackground="#ffffff", highlightcolor="#ffffff", highlightthickness=1)

            entry.grid(row=row, column=1, padx=10, pady=5)

            entries[column] = entry

        ttk.Button(addwindow, text="Add", command=lambda: self.confirmadd(table, colnames, entries, addwindow)).grid(row=len(colnames), column=0, columnspan=2, pady=10)


    def confirmadd(self, table, colnames, entries, addwindow):

        values = []

        for column in colnames:
            value = entries[column].get().strip()
            if value == "":
                value = None # Image, sound and video are None when there is no media.
            values.append(value)

        error = addtotable(table, values)

        if error is not None:
            messagebox.showerror("Error", error, parent = addwindow)
            return

        addwindow.destroy()

        self.loadtable(table)


    def erasedb(self):

        table = self.table_selector.get()

        if not table:
            messagebox.showinfo("No table", "Choose a table first.")
            return

        if table in READONLYTABLES:
            messagebox.showinfo("Read only", "Change this from the Settings tab.")
            return

        primarykey = (DATABASETABLES | PRIVATETABLES)[table]

        selected = self.databasetable.selection()

        if not selected:
            messagebox.showinfo("No row", "Select a row first.")
            return

        item = self.databasetable.item(selected[0])
        values = item["values"]

        primarykeyvalue = values[0]

        error = erasefromtable(table, primarykey, primarykeyvalue)

        if error is not None:
            messagebox.showerror("Error", error)
            return

        self.loadtable(table)
        


    def run(self):
        self.root.mainloop()