import math

from flask import Flask, flash, redirect, render_template, request, url_for

from varasto import Varasto


app = Flask(__name__)
app.secret_key = "development-only"
warehouses = {}
add_warnings = {}


def positive_number(value, field_name):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None, f"{field_name} must be a positive number."
    if not math.isfinite(number) or number <= 0:
        return None, f"{field_name} must be greater than zero."
    return number, None


def warehouse_by_name(name):
    for warehouse_name, warehouse in warehouses.items():
        if warehouse_name.casefold() == name.casefold():
            return warehouse
    return None


def stored_name(name):
    for stored_name_key in warehouses:
        if stored_name_key.casefold() == name.casefold():
            return stored_name_key
    return name


def apply_add(name, warehouse, amount):
    dropped = max(amount - warehouse.paljonko_mahtuu(), 0)
    warehouse.lisaa_varastoon(amount)
    warning_name = stored_name(name)
    if dropped > 0:
        add_warnings[warning_name] = dropped
    else:
        add_warnings.pop(warning_name, None)


@app.route("/", methods=["GET"])
def index():
    return render_template(
        "index.html",
        warehouses=warehouses,
        add_warnings=add_warnings,
    )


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
        apply_add(name, warehouse, amount)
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
        add_warnings.pop(stored_name(name), None)
    return redirect(url_for("index"))
