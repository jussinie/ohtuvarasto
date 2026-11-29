import math

from flask import Flask, flash, redirect, render_template, request, url_for

from varasto import Varasto


app = Flask(__name__)
app.secret_key = "development-only"
warehouses = {}


def positive_number(value, field_name):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None, f"{field_name} must be a positive number."
    if not math.isfinite(number) or number <= 0:
        return None, f"{field_name} must be greater than zero."
    return number, None


def warehouse_by_name(name):
    for stored_name, warehouse in warehouses.items():
        if stored_name.casefold() == name.casefold():
            return warehouse
    return None


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html", warehouses=warehouses)


@app.route("/create", methods=["POST"])
@app.route("/warehouses", methods=["POST"])
def create_warehouse():
    name = request.form.get("name", "").strip()
    capacity, error = positive_number(
        request.form.get("capacity"), "Capacity"
    )
    if not name:
        flash("Name cannot be empty.")
        return redirect(url_for("index"))
    if error:
        flash(error)
        return redirect(url_for("index"))
    if warehouse_by_name(name):
        flash("A warehouse with that name already exists.")
        return redirect(url_for("index"))
    warehouses[name] = Varasto(capacity)
    return redirect(url_for("index"))


@app.route("/warehouses/<name>/add", methods=["POST"])
@app.route("/add/<name>", methods=["POST"])
def add_to_warehouse(name):
    warehouse = warehouse_by_name(name)
    amount, error = positive_number(request.form.get("amount"), "Amount")
    if warehouse is None:
        flash("Warehouse not found.")
    elif error:
        flash(error)
    else:
        warehouse.lisaa_varastoon(amount)
    return redirect(url_for("index"))


@app.route("/warehouses/<name>/take", methods=["POST"])
@app.route("/take/<name>", methods=["POST"])
def take_from_warehouse(name):
    warehouse = warehouse_by_name(name)
    amount, error = positive_number(request.form.get("amount"), "Amount")
    if warehouse is None:
        flash("Warehouse not found.")
    elif error:
        flash(error)
    else:
        warehouse.ota_varastosta(amount)
    return redirect(url_for("index"))
