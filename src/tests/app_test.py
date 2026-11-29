import pytest

from app import app, add_warnings, warehouses


@pytest.fixture(autouse=True)
def clear_warehouses():
    warehouses.clear()
    add_warnings.clear()
    yield
    warehouses.clear()
    add_warnings.clear()


@pytest.fixture
def client():
    app.config["TESTING"] = True
    return app.test_client()


def test_empty_home_page(client):
    response = client.get("/")

    assert response.status_code == 200
    assert b"No warehouses" in response.data


def test_create_and_show_warehouse(client):
    response = client.post(
        "/warehouses",
        data={"name": "Main", "capacity": "10"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Main" in response.data
    assert b"Balance: 0" in response.data
    assert b"Capacity: 10" in response.data
    assert b"Free space: 10" in response.data


def test_invalid_and_duplicate_creation(client):
    client.post("/warehouses", data={"name": "", "capacity": "10"})
    client.post("/warehouses", data={"name": "Main", "capacity": "-1"})
    client.post("/warehouses", data={"name": "Main", "capacity": "10"})
    response = client.post(
        "/warehouses",
        data={"name": "Main", "capacity": "20"},
        follow_redirects=True,
    )

    assert b"already exists" in response.data
    assert len(warehouses) == 1


def test_add_and_take_amounts(client):
    client.post("/warehouses", data={"name": "Main", "capacity": "10"})
    client.post("/warehouses/Main/add", data={"amount": "8"})
    response = client.post(
        "/warehouses/Main/take",
        data={"amount": "3"},
        follow_redirects=True,
    )

    assert b"Balance: 5" in response.data
    assert b"Free space: 5" in response.data
    assert warehouses["Main"].saldo == 5


def test_invalid_amount_does_not_change_balance(client):
    client.post("/warehouses", data={"name": "Main", "capacity": "10"})
    client.post("/warehouses/Main/add", data={"amount": "-2"})
    response = client.post(
        "/warehouses/Main/take",
        data={"amount": "not-a-number"},
        follow_redirects=True,
    )

    assert warehouses["Main"].saldo == 0
    assert b"positive number" in response.data


def test_overcapacity_add_shows_dropped_amount(client):
    client.post("/warehouses", data={"name": "Main", "capacity": "10"})
    response = client.post(
        "/warehouses/Main/add",
        data={"amount": "15"},
        follow_redirects=True,
    )

    assert b"overcapacity-warning" in response.data
    assert b"5" in response.data
    assert b"dropped" in response.data
    assert warehouses["Main"].saldo == 10
