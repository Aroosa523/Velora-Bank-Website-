import os
import csv
from flask import Flask, render_template, request, redirect, url_for, session, send_file

app = Flask(__name__)
app.secret_key = "velora_secret"



BASE_DIR = os.path.dirname(os.path.abspath(__file__))

accounts_file = os.path.join(BASE_DIR, "accounts.txt")
admins_file = os.path.join(BASE_DIR, "admins.txt")
import datetime
transactions_file = os.path.join(BASE_DIR, "transactions.txt")
def add_transaction(account, action, amount):
    with open(transactions_file, "a") as file:
        time = datetime.datetime.now().strftime("%d-%m-%Y %H:%M:%S")
        file.write(f"{account},{action},{amount},{time}\n")

def load_accounts():
    accounts = []

    if not os.path.exists(accounts_file):
        return accounts

    with open(accounts_file, "r") as file:
        for line in file:
            line = line.strip()

            if line:
                accounts.append(line.split(","))

    return accounts

def save_accounts(accounts):
    with open(accounts_file, "w") as file:
        for acc in accounts:
            file.write(",".join(acc) + "\n")


def find_account(account_number):
    accounts = load_accounts()

    for acc in accounts:
        if acc[0] == account_number:
            return acc

    return None
def load_admins():

    admins = []

    if not os.path.exists(admins_file):
        return admins

    with open(admins_file, "r") as file:

        for line in file:

            line = line.strip()

            if line:
                data = line.split(",")

                if len(data) >= 3:
                    admins.append(data)

    return admins


def save_admins(admins):

    with open(admins_file, "w") as file:

        for admin in admins:

            file.write(",".join(admin) + "\n")

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/customer", methods=["GET", "POST"])
def customer_login():

    if request.method == "POST":

        account = request.form["account"]
        pin = request.form["pin"]

        accounts = load_accounts()

        for acc in accounts:

            if acc[0] == account and acc[6] == pin:

                if acc[8] == "Frozen":
                    return render_template(
                        "customer_login.html",
                       error="Your account is frozen."
                    )

                session["account"] = account
                return redirect("/customer/dashboard")

        return render_template(
            "customer_login.html",
            error="Invalid Account Number or PIN"
        )

    return render_template("customer_login.html")

@app.route("/admin/add_account", methods=["GET", "POST"])
def admin_add_account():

    if "admin" not in session:
        return redirect("/admin")

    if request.method == "POST":

        name = request.form["name"]
        father = request.form["father"]
        cnic = request.form["cnic"]
        phone = request.form["phone"]
        address = request.form["address"]
        pin = request.form["pin"]
        balance = request.form["balance"]

        accounts = load_accounts()

        for acc in accounts:

            if acc[3] == cnic:
                return "CNIC already exists."

            if acc[4] == phone:
                return "Phone Number already exists."

        account = "VL" + str(100001 + len(accounts))

        new_account = [
            account,
            name,
            father,
            cnic,
            phone,
            address,
            pin,
            balance,
            "Active"
        ]

        accounts.append(new_account)

        save_accounts(accounts)

        return redirect("/accounts")

    return render_template("create_account.html")

@app.route("/customer_portal")
def customer_portal():
    return render_template("customer_portal.html")


@app.route("/admin_portal")
def admin_portal():
    return render_template("admin_portal.html")

@app.route("/customer/dashboard")
def customer_dashboard():

    if "account" not in session:
        return redirect("/customer")

    accounts = load_accounts()

    for acc in accounts:

        if acc[0] == session["account"]:

            return render_template(
                "customer_dashboard.html",
                customer=acc
            )

@app.route("/change_pin", methods=["GET", "POST"])
def change_pin():

    if "account" not in session:
        return redirect("/customer")

    if request.method == "POST":

        old_pin = request.form["old_pin"]
        new_pin = request.form["new_pin"]

        accounts = load_accounts()

        for acc in accounts:

            if acc[0] == session["account"]:

                if acc[6] != old_pin:
                    return render_template(
                        "change_pin.html",
                        error="Old PIN is incorrect."
                    )

                acc[6] = new_pin
                save_accounts(accounts)

                return redirect("/customer/dashboard")

    return render_template("change_pin.html")

@app.route("/update_info", methods=["GET","POST"])
def update_info():

    if "account" not in session:
        return redirect("/customer")

    accounts = load_accounts()

    customer = find_account(session["account"])

    if request.method == "POST":

        for acc in accounts:

            if acc[0] == session["account"]:

                
                acc[4] = request.form["phone"]
                acc[5] = request.form["address"]

        save_accounts(accounts)

        return redirect("/profile")

    return render_template(
        "update_info.html",
        customer=customer
    )

@app.route("/statement")
def statement():

    if "account" not in session:
        return redirect("/customer")

    customer = find_account(session["account"])

    history = []

    if os.path.exists(transactions_file):

        with open(transactions_file, "r") as file:

            for line in file:

                data = line.strip().split(",")

                if len(data) == 4 and data[0] == session["account"]:
                    history.append(data)

    return render_template(
        "statement.html",
        customer=customer,
        history=history
    )
@app.route("/search_cnic", methods=["GET", "POST"])
def search_cnic():

    if "admin" not in session:
        return redirect("/admin")

    customer = None

    if request.method == "POST":

        cnic = request.form["cnic"]

        accounts = load_accounts()

        for acc in accounts:
            if acc[3] == cnic:
                customer = acc
                break

    return render_template(
        "search_cnic.html",
        customer=customer
    )

@app.route("/total_balance")
def total_balance():

    if "admin" not in session:
        return redirect("/admin")

    accounts = load_accounts()

    total = sum(float(acc[7]) for acc in accounts)

    return render_template(
        "total_balance.html",
        total=total
    )
@app.route("/statistics")
def statistics():

    if "admin" not in session:
        return redirect("/admin")

    accounts = load_accounts()

    total = len(accounts)

    active = len([a for a in accounts if a[8] == "Active"])

    frozen = len([a for a in accounts if a[8] == "Frozen"])

    balance = sum(float(a[7]) for a in accounts)

    return render_template(
        "statistics.html",
        total=total,
        active=active,
        frozen=frozen,
        balance=balance
    )

@app.route("/richest")
def richest():

    if "admin" not in session:
        return redirect("/admin")

    accounts = load_accounts()

    richest_accounts = sorted(
        accounts,
        key=lambda x: float(x[7]),
        reverse=True
    )[:5]

    return render_template(
        "richest.html",
        accounts=richest_accounts
    )
@app.route("/all_transactions")
def all_transactions():

    if "admin" not in session:
        return redirect("/admin")

    history = []

    if os.path.exists(transactions_file):

        with open(transactions_file, "r") as file:

            for line in file:
                history.append(line.strip().split(","))

    return render_template(
        "all_transactions.html",
        history=history
    )

@app.route("/deposit", methods=["GET", "POST"])
def deposit():

    if "account" not in session:
        return redirect("/customer")

    account = find_account(session["account"])

    if request.method == "POST":

        amount = float(request.form["amount"])
        if amount <= 0:
           return "Amount must be greater than zero."

        accounts = load_accounts()

        for acc in accounts:

            if acc[0] == session["account"]:

                acc[7] = str(float(acc[7]) + amount)

                break

        save_accounts(accounts)
        add_transaction(session["account"], "Deposit", amount)

        return redirect("/customer/dashboard")

    return render_template("deposit.html", customer=account)
@app.route("/withdraw", methods=["GET", "POST"])
def withdraw():

    if "account" not in session:
        return redirect("/customer")

    account = find_account(session["account"])

    if request.method == "POST":

        amount = float(request.form["amount"])
        if amount <= 0:
           return "Amount must be greater than zero."

        accounts = load_accounts()

        for acc in accounts:

            if acc[0] == session["account"]:

                balance = float(acc[7])

                if balance >= amount:

                    acc[7] = str(balance - amount)

                    save_accounts(accounts)
                    add_transaction(session["account"], "Withdraw", amount)

                    return redirect("/customer/dashboard")

        return "Insufficient Balance"

    return render_template("withdraw.html", customer=account)
@app.route("/transfer", methods=["GET", "POST"])
def transfer():

    if "account" not in session:
        return redirect("/customer")

    if request.method == "POST":

        receiver = request.form["receiver"]
        amount = float(request.form["amount"])
        if amount <= 0:
            return "Amount must be greater than zero."
        if receiver == session["account"]:
            return "You cannot transfer money to your own account."

        accounts = load_accounts()

        sender = None
        receiver_acc = None

        for acc in accounts:

            if acc[0] == session["account"]:
                sender = acc
            if acc[0] == receiver: 
               receiver_acc = acc
        if sender is None:
            return "Sender account not found."


        if receiver_acc is None:
            return "Receiver account not found."
        if float(sender[7]) < amount: 
            return "Insufficient Balance."
        sender[7] = str(float(sender[7]) - amount)
        receiver_acc[7] = str(float(receiver_acc[7]) + amount) 
        save_accounts(accounts) 
        add_transaction(session["account"], "Transfer", amount) 
        return redirect("/customer/dashboard")
    return render_template("transfer.html")


@app.route("/admin_register", methods=["GET", "POST"])
def admin_register():

    if request.method == "POST":

        username = request.form["username"]
        cnic = request.form["cnic"]
        password = request.form["password"]
        confirm = request.form["confirm_password"]


        if password != confirm:
            return "Passwords do not match."


        admins = load_admins()


        for admin in admins:

            if admin[0] == username:
                return "Username already exists."

            if admin[1] == cnic:
                return "CNIC already exists."


        admins.append([
            username,
            cnic,
            password
        ])


        save_admins(admins)


        return redirect("/admin")


    return render_template("admin_register.html")

@app.route("/admin", methods=["GET", "POST"])
def admin():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        admins = load_admins()

        print(admins)   # temporary check

        for admin in admins:

            if admin[0] == username and admin[2] == password:

                session["admin"] = username

                return redirect("/admin/dashboard")

        return render_template(
            "admin_login.html",
            error="Invalid Username or Password"
        )

    return render_template("admin_login.html")


@app.route("/change_admin_password", methods=["GET","POST"])
def change_admin_password():

    if "admin" not in session:
        return redirect("/admin")

    if request.method == "POST":

        old = request.form["old"]
        new = request.form["new"]

        admins = load_admins()

        for admin in admins:

            if admin[0].strip() == session["admin"].strip():

                if admin[2].strip() != old.strip():
                    return render_template(
                        "change_admin_password.html",
                        error="Wrong old password."
                    )

                admin[2] = new

                save_admins(admins)

                return redirect("/admin/dashboard")

    return render_template("change_admin_password.html")
from flask import send_file

@app.route("/export")
def export():

    if "admin" not in session:
        return redirect("/admin")

    accounts = load_accounts()

    filename = "Bank_Report.csv"

    with open(filename, "w", newline="") as file:

        writer = csv.writer(file)

        writer.writerow([
            "Account Number",
            "Customer Name",
            "Father Name",
            "CNIC",
            "Phone",
            "Address",
            "Balance",
            "Status"
        ])

        for acc in accounts:

            writer.writerow([
                acc[0],
                acc[1],
                acc[2],
                acc[3],
                acc[4],
                acc[5],
                acc[7],
                acc[8]
            ])

    return send_file(filename, as_attachment=True)

@app.route("/search_date", methods=["GET","POST"])
def search_date():

    if "admin" not in session:
        return redirect("/admin")

    history=[]

    if request.method=="POST":

        date=request.form["date"]

        if os.path.exists(transactions_file):

            with open(transactions_file,"r") as file:

                for line in file:

                    data=line.strip().split(",")

                    if date in data[3]:

                        history.append(data)

    return render_template(
        "search_date.html",
        history=history
    )

@app.route("/backup")
def backup():

    if "admin" not in session:
        return redirect("/admin")

    return render_template(
        "backup.html",
        accounts_file=accounts_file,
        transactions_file=transactions_file
    )


@app.route("/download_backup/<filename>")
def download_backup(filename):

    if "admin" not in session:
        return redirect("/admin")

    file_path = os.path.join(BASE_DIR, filename)

    if os.path.exists(file_path):
        return send_file(file_path, as_attachment=True)

    return "Backup file not found."

@app.route("/monthly_summary")
def monthly_summary():

    if "admin" not in session:
        return redirect("/admin")

    total_transactions=0
    total_amount=0

    if os.path.exists(transactions_file):

        with open(transactions_file,"r") as file:

            for line in file:

                data=line.strip().split(",")

                if len(data)==4:

                    total_transactions+=1
                    total_amount+=float(data[2])

    return render_template(
        "monthly_summary.html",
        total_transactions=total_transactions,
        total_amount=total_amount
    )

@app.route("/accounts")
def view_accounts():

    if "admin" not in session:
        return redirect("/admin")

    accounts = load_accounts()

    return render_template(
        "accounts.html",
        accounts=accounts
    )

@app.route("/customer/create", methods=["GET", "POST"])
def customer_create_account():

    if request.method == "POST":

        name = request.form["name"]
        father = request.form["father"]
        cnic = request.form["cnic"]
        phone = request.form["phone"]
        address = request.form["address"]
        pin = request.form["pin"]
        confirm_pin = request.form["confirm_pin"]
        balance = request.form["balance"]

        if pin != confirm_pin:
            return "PIN and Confirm PIN do not match."

        accounts = load_accounts()

        # Check duplicate CNIC
        for acc in accounts:
            if acc[3] == cnic:
                return "CNIC already exists."

        # Check duplicate Phone Number
        for acc in accounts:
            if acc[4] == phone:
                return "Phone number already exists."

        # Auto Generate Account Number
        account = "VL" + str(100001 + len(accounts))

        new_account = [
            account,      # 0
            name,         # 1
            father,       # 2
            cnic,         # 3
            phone,        # 4
            address,      # 5
            pin,          # 6
            balance,      # 7
            "Active"      # 8
        ]

        accounts.append(new_account)

        save_accounts(accounts)

        return render_template(
        "account_created.html",
         account=account
        )

    return render_template("create_account.html")



@app.route("/search", methods=["GET", "POST"])
def search():

    if "admin" not in session:
        return redirect("/admin")

    customer = None

    if request.method == "POST":

        number = request.form["account"]

        customer = find_account(number)

    return render_template(
        "search.html",
        customer=customer
    )

@app.route("/delete/<account>")
def delete(account):

    if "admin" not in session:
        return redirect("/admin")

    accounts = load_accounts()

    accounts = [acc for acc in accounts if acc[0] != account]

    save_accounts(accounts)

    return redirect("/accounts")

@app.route("/update/<account>", methods=["GET","POST"])
def update(account):

    if "admin" not in session:
        return redirect("/admin")

    accounts = load_accounts()

    customer = None

    for acc in accounts:

        if acc[0] == account:

            customer = acc

            if request.method == "POST":

                acc[1] = request.form["name"]
               
                acc[4] = request.form["phone"]
                acc[5] = request.form["address"]

                save_accounts(accounts)

                return redirect("/accounts")

    return render_template(
        "update.html",
        customer=customer
    )

@app.route("/freeze/<account>")
def freeze(account):

    if "admin" not in session:
        return redirect("/admin")

    accounts = load_accounts()

    for acc in accounts:

        if acc[0] == account:

            if acc[8] == "Active":
                acc[8] = "Frozen"
            else:
                acc[8] = "Active"

            break

    save_accounts(accounts)

    return redirect("/accounts")

@app.route("/transactions")
def transactions():

    if "account" not in session:
        return redirect("/customer")

    history = []

    if os.path.exists(transactions_file):

        with open(transactions_file, "r") as file:

            for line in file:

                data = line.strip().split(",")

                if len(data) == 4 and data[0] == session["account"]:
                    history.append(data)

    return render_template(
        "transactions.html",
        history=history
    )


@app.route("/admin/dashboard")
def admin_dashboard():

    if "admin" not in session:
        return redirect("/admin")

    accounts = load_accounts()

    total = len(accounts)

    active = len([a for a in accounts if a[8] == "Active"])

    frozen = len([a for a in accounts if a[8] == "Frozen"])

    return render_template(
        "admin_dashboard.html",
        total=total,
        active=active,
        frozen=frozen
    )

@app.route("/profile")
def profile():

    if "account" not in session:
        return redirect("/customer")

    customer = find_account(session["account"])

    return render_template(
        "profile.html",
        customer=customer
    )

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)