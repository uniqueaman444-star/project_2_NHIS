import tkinter as tk
from tkinter import ttk, messagebox
import math
import ast
import operator
from datetime import datetime, date
import calendar

# ---------------- SAFE SCIENTIFIC CALCULATOR ----------------

OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub,
    ast.Mult: operator.mul, ast.Div: operator.truediv,
    ast.Pow: operator.pow, ast.Mod: operator.mod,
    ast.USub: operator.neg, ast.UAdd: operator.pos
}

def safe_eval(expression):
    functions = {
        "sin": lambda x: math.sin(math.radians(x)),
        "cos": lambda x: math.cos(math.radians(x)),
        "tan": lambda x: math.tan(math.radians(x)),
        "sqrt": math.sqrt, "log": math.log10,
        "ln": math.log, "pi": math.pi, "e": math.e,
        "abs": abs
    }

    def calculate(node):
        if isinstance(node, ast.Expression):
            return calculate(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            return OPS[type(node.op)](calculate(node.left), calculate(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in OPS:
            return OPS[type(node.op)](calculate(node.operand))
        if isinstance(node, ast.Name) and node.id in functions:
            value = functions[node.id]
            if isinstance(value, (int, float)):
                return value
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            name = node.func.id
            if name in functions and callable(functions[name]):
                return functions[name](*[calculate(a) for a in node.args])
        raise ValueError("Invalid expression")

    return calculate(ast.parse(expression, mode="eval"))


# ---------------- MAIN WINDOW ----------------

root = tk.Tk()
root.title("10-in-1 MASTER SMART CALCULATOR")
root.geometry("1050x720")
root.minsize(850, 600)
root.configure(bg="#101827")

style = ttk.Style()
style.theme_use("clam")
style.configure("TNotebook", background="#101827", borderwidth=0)
style.configure("TNotebook.Tab", padding=[12, 9],
                background="#25344a", foreground="white")
style.map("TNotebook.Tab",
          background=[("selected", "#087e8b")],
          foreground=[("selected", "white")])

heading = tk.Label(
    root, text="10-IN-1 MASTER SMART CALCULATOR",
    font=("Arial", 22, "bold"), bg="#101827", fg="#38d9e6"
)
heading.pack(pady=12)

notebook = ttk.Notebook(root)
notebook.pack(fill="both", expand=True, padx=12, pady=10)

def make_tab(name):
    tab = tk.Frame(notebook, bg="#172438")
    notebook.add(tab, text=name)
    return tab

def label(parent, text, size=12):
    tk.Label(parent, text=text, font=("Arial", size),
             bg="#172438", fg="white").pack(pady=7)

def entry(parent, default=""):
    e = tk.Entry(parent, font=("Arial", 14), width=25,
                 bg="#e5edf5", fg="#101827", justify="center")
    e.insert(0, default)
    e.pack(pady=5)
    return e

def result_label(parent):
    return tk.Label(parent, text="Result: ",
                    font=("Arial", 14, "bold"),
                    bg="#172438", fg="#42e6a4")

def action_button(parent, text, command):
    tk.Button(parent, text=text, command=command,
              font=("Arial", 11, "bold"),
              bg="#087e8b", fg="white",
              activebackground="#10a5b3",
              width=18, pady=5).pack(pady=7)


# ---------------- 1 SCIENTIFIC CALCULATOR ----------------

tab1 = make_tab("Scientific")

calc_display = tk.Entry(tab1, font=("Arial", 22),
                        justify="right", width=35)
calc_display.pack(pady=18)

def calc_press(value):
    calc_display.insert(tk.END, value)

def calc_clear():
    calc_display.delete(0, tk.END)

def calc_delete():
    current = calc_display.get()
    calc_display.delete(0, tk.END)
    calc_display.insert(0, current[:-1])

def calc_equal():
    try:
        expression = calc_display.get().replace("^", "**")
        answer = safe_eval(expression)
        calc_display.delete(0, tk.END)
        calc_display.insert(0, str(answer))
    except Exception:
        messagebox.showerror("Error", "Invalid calculation")

buttons = [
    ["7", "8", "9", "/", "sin("],
    ["4", "5", "6", "*", "cos("],
    ["1", "2", "3", "-", "tan("],
    ["0", ".", "(", ")", "+"],
    ["sqrt(", "log(", "ln(", "pi", "^"],
]

button_frame = tk.Frame(tab1, bg="#172438")
button_frame.pack()

for r, row in enumerate(buttons):
    for c, value in enumerate(row):
        tk.Button(button_frame, text=value, width=9, height=2,
                  font=("Arial", 11, "bold"),
                  command=lambda v=value: calc_press(v)
                  ).grid(row=r, column=c, padx=4, pady=4)

action_button(tab1, "CALCULATE  =", calc_equal)
action_button(tab1, "DELETE", calc_delete)
action_button(tab1, "CLEAR", calc_clear)


# ---------------- 2 GRAPHING CALCULATOR ----------------

tab2 = make_tab("Graphing")

label(tab2, "Graphing Calculator")
label(tab2, "Enter equation using x (example: x**2 or 2*x+1)")
graph_input = entry(tab2, "x**2")

graph_canvas = tk.Canvas(tab2, width=650, height=350,
                         bg="white")
graph_canvas.pack(pady=10)

def draw_graph():
    graph_canvas.delete("all")
    w, h = 650, 350
    graph_canvas.create_line(0, h/2, w, h/2, fill="black")
    graph_canvas.create_line(w/2, 0, w/2, h, fill="black")

    points = []
    for px in range(w):
        x = (px - w/2) / 30
        try:
            y = safe_eval(graph_input.get().replace("x", f"({x})"))
            py = h/2 - y * 30
            if math.isfinite(py) and -10000 < py < 10000:
                points.append((px, py))
            else:
                points.append(None)
        except Exception:
            points.append(None)

    for i in range(1, len(points)):
        if points[i-1] and points[i]:
            graph_canvas.create_line(*points[i-1], *points[i],
                                     fill="#087e8b", width=2)

action_button(tab2, "DRAW GRAPH", draw_graph)


# ---------------- 3 MATRIX CALCULATOR ----------------

tab3 = make_tab("Matrix")

label(tab3, "2 × 2 Matrix Calculator")
label(tab3, "Matrix A: enter four numbers separated by commas")
matrix_a = entry(tab3, "1,2,3,4")
label(tab3, "Matrix B: enter four numbers separated by commas")
matrix_b = entry(tab3, "5,6,7,8")
matrix_result = result_label(tab3)
matrix_result.pack(pady=10)

def matrix_calculate(operation):
    try:
        a = list(map(float, matrix_a.get().split(",")))
        b = list(map(float, matrix_b.get().split(",")))
        if len(a) != 4 or len(b) != 4:
            raise ValueError("Enter exactly four numbers in each matrix")

        if operation == "+":
            values = [a[i] + b[i] for i in range(4)]
        elif operation == "-":
            values = [a[i] - b[i] for i in range(4)]
        elif operation == "*":
            values = [
                a[0]*b[0] + a[1]*b[2],
                a[0]*b[1] + a[1]*b[3],
                a[2]*b[0] + a[3]*b[2],
                a[2]*b[1] + a[3]*b[3]
            ]

        matrix_result.config(
            text=f"Result: [{values[0]:g}, {values[1]:g}]\n"
                 f"         [{values[2]:g}, {values[3]:g}]"
        )
    except Exception as error:
        messagebox.showerror("Matrix Error", str(error))

for op in ["+", "-", "*"]:
    action_button(tab3, "Matrix A " + op + " B",
                  lambda x=op: matrix_calculate(x))


# ---------------- 4 LOAN EMI CALCULATOR ----------------

tab4 = make_tab("Loan EMI")

label(tab4, "Loan EMI Calculator")
label(tab4, "Loan Amount")
loan_amount = entry(tab4, "500000")
label(tab4, "Annual Interest Rate (%)")
loan_rate = entry(tab4, "8")
label(tab4, "Loan Duration (Years)")
loan_years = entry(tab4, "5")
emi_result = result_label(tab4)
emi_result.pack(pady=15)

def calculate_emi():
    try:
        p = float(loan_amount.get())
        annual = float(loan_rate.get())
        years = float(loan_years.get())
        if p <= 0 or annual < 0 or years <= 0:
            raise ValueError("Enter valid positive values")

        n = years * 12
        r = annual / 1200
        emi = p / n if r == 0 else p*r*(1+r)**n/((1+r)**n-1)
        emi_result.config(
            text=f"Monthly EMI: ₹{emi:,.2f}\n"
                 f"Total Payment: ₹{emi*n:,.2f}\n"
                 f"Total Interest: ₹{emi*n-p:,.2f}"
        )
    except Exception as error:
        messagebox.showerror("EMI Error", str(error))

action_button(tab4, "CALCULATE EMI", calculate_emi)


# ---------------- 5 PROGRAMMER CALCULATOR ----------------

tab5 = make_tab("Programmer")

label(tab5, "Programmer Calculator")
label(tab5, "Enter a whole number")
program_input = entry(tab5, "25")
program_result = result_label(tab5)
program_result.pack(pady=15)

def programmer_calculate():
    try:
        n = int(program_input.get())
        program_result.config(
            text=f"Binary: {bin(n)}\n"
                 f"Octal: {oct(n)}\n"
                 f"Decimal: {n}\n"
                 f"Hexadecimal: {hex(n)}"
        )
    except Exception:
        messagebox.showerror("Error", "Enter a valid integer")

action_button(tab5, "CONVERT NUMBER", programmer_calculate)


# ---------------- 6 UNIT CONVERTER ----------------

tab6 = make_tab("Unit Converter")

label(tab6, "Unit Converter")
label(tab6, "Enter value")
unit_value = entry(tab6, "10")

label(tab6, "Select conversion")
unit_choice = tk.StringVar(value="Kilometres to Miles")
unit_menu = ttk.Combobox(
    tab6, textvariable=unit_choice, state="readonly",
    values=["Kilometres to Miles", "Miles to Kilometres",
            "Metres to Feet", "Feet to Metres",
            "Kilograms to Pounds", "Pounds to Kilograms",
            "Celsius to Fahrenheit", "Fahrenheit to Celsius"]
)
unit_menu.pack(pady=8)

unit_result = result_label(tab6)
unit_result.pack(pady=15)

def convert_unit():
    try:
        x = float(unit_value.get())
        choice = unit_choice.get()
        conversions = {
            "Kilometres to Miles": x * 0.621371,
            "Miles to Kilometres": x / 0.621371,
            "Metres to Feet": x * 3.28084,
            "Feet to Metres": x / 3.28084,
            "Kilograms to Pounds": x * 2.20462,
            "Pounds to Kilograms": x / 2.20462,
            "Celsius to Fahrenheit": x * 9/5 + 32,
            "Fahrenheit to Celsius": (x-32) * 5/9
        }
        unit_result.config(text=f"Result: {conversions[choice]:.4f}")
    except Exception:
        messagebox.showerror("Error", "Enter a valid value")

action_button(tab6, "CONVERT", convert_unit)


# ---------------- 7 GOLD & STOCKS CALCULATOR ----------------

tab7 = make_tab("Gold & Stocks")

label(tab7, "Gold & Stocks Profit / Loss Calculator")
label(tab7, "Purchase Price")
buy_price = entry(tab7, "1000")
label(tab7, "Current / Selling Price")
sell_price = entry(tab7, "1200")
label(tab7, "Quantity")
quantity = entry(tab7, "10")
trade_result = result_label(tab7)
trade_result.pack(pady=15)

def calculate_trade():
    try:
        buy = float(buy_price.get())
        sell = float(sell_price.get())
        qty = float(quantity.get())
        if buy < 0 or sell < 0 or qty < 0:
            raise ValueError("Values cannot be negative")
        profit = (sell-buy)*qty
        trade_result.config(
            text=f"Purchase Value: ₹{buy*qty:,.2f}\n"
                 f"Current Value: ₹{sell*qty:,.2f}\n"
                 f"Profit/Loss: ₹{profit:,.2f}"
        )
    except Exception as error:
        messagebox.showerror("Error", str(error))

action_button(tab7, "CALCULATE PROFIT / LOSS", calculate_trade)


# ---------------- 8 HEALTH TOOLS ----------------

tab8 = make_tab("Health Tools")

label(tab8, "Health Tools – Temperature Converter")
label(tab8, "Enter temperature")
temperature = entry(tab8, "37")
temp_choice = tk.StringVar(value="Celsius to Fahrenheit")

ttk.Combobox(
    tab8, textvariable=temp_choice, state="readonly",
    values=["Celsius to Fahrenheit", "Fahrenheit to Celsius"]
).pack(pady=8)

temp_result = result_label(tab8)
temp_result.pack(pady=15)

def convert_temperature():
    try:
        t = float(temperature.get())
        if temp_choice.get() == "Celsius to Fahrenheit":
            answer = t*9/5+32
            unit = "°F"
        else:
            answer = (t-32)*5/9
            unit = "°C"
        temp_result.config(text=f"Temperature: {answer:.2f}{unit}")
    except Exception:
        messagebox.showerror("Error", "Enter a valid temperature")

action_button(tab8, "CONVERT TEMPERATURE", convert_temperature)


# ---------------- 9 AGE & DATE CALCULATOR ----------------

tab9 = make_tab("Age & Date")

label(tab9, "Age Calculator")
label(tab9, "Date of Birth (YYYY-MM-DD)")
dob_input = entry(tab9, "2000-01-01")
age_result = result_label(tab9)
age_result.pack(pady=15)

def calculate_age():
    try:
        dob = datetime.strptime(dob_input.get(), "%Y-%m-%d").date()
        today = date.today()
        if dob > today:
            raise ValueError("Date of birth cannot be in the future")
        years = today.year-dob.year
        months = today.month-dob.month
        days = today.day-dob.day
        if days < 0:
            months -= 1
            previous_month = today.month-1 or 12
            previous_year = today.year if today.month > 1 else today.year-1
            days += calendar.monthrange(previous_year, previous_month)[1]
        if months < 0:
            years -= 1
            months += 12
        age_result.config(
            text=f"Age: {years} Years, {months} Months, {days} Days"
        )
    except Exception as error:
        messagebox.showerror("Date Error", str(error))

action_button(tab9, "CALCULATE AGE", calculate_age)


# ---------------- 10 ALARM CLOCK ----------------

tab10 = make_tab("Alarm Clock")

label(tab10, "Alarm Clock")
label(tab10, "Enter alarm time (HH:MM, 24-hour format)")
alarm_input = entry(tab10, "23:00")
alarm_status = result_label(tab10)
alarm_status.pack(pady=15)

alarm_running = False
alarm_target = None

def check_alarm():
    global alarm_running
    if not alarm_running:
        return
    if datetime.now() >= alarm_target:
        alarm_running = False
        alarm_status.config(text="ALARM RINGING!")
        messagebox.showinfo("ALARM", "Your alarm time has arrived!")
        return
    root.after(1000, check_alarm)

def start_alarm():
    global alarm_running, alarm_target
    try:
        alarm_time = datetime.strptime(
            alarm_input.get(), "%H:%M"
        ).time()
        now = datetime.now()
        alarm_target = datetime.combine(now.date(), alarm_time)
        if alarm_target <= now:
            from datetime import timedelta
            alarm_target += timedelta(days=1)
        alarm_running = True
        alarm_status.config(
            text=f"Alarm set for {alarm_target.strftime('%Y-%m-%d %H:%M')}"
        )
        check_alarm()
    except Exception:
        messagebox.showerror("Error", "Use HH:MM format, e.g. 07:30")

def stop_alarm():
    global alarm_running
    alarm_running = False
    alarm_status.config(text="Alarm stopped")

action_button(tab10, "SET ALARM", start_alarm)
action_button(tab10, "STOP ALARM", stop_alarm)


# ---------------- START APPLICATION ----------------

root.mainloop()