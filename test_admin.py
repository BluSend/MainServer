# BluSend
# Software and Systems
# Internal Testing Code
# DO NOT RUN ON PRODUCTION BUILDS. THIS WILL CLEAR THE DATABASE.

import pytest
import os
from fastapi.testclient import TestClient
import sqlite3 as sq3

# Removes database.db
if os.path.exists("database.db"):
    os.remove("database.db")

# Disables thread checking for sqlite
_orig_connect = sq3.connect
sq3.connect = lambda *args, **kwargs: _orig_connect(*args, check_same_thread=False, **kwargs)
from main import app

client = TestClient(app)


def test_add_users():
    response = client.post('/admin/users/add', json={
        "name": "testDude",
        "roomNumber": "A67",
        "email": "testDude@example.com"
    })

    assert response.status_code == 200
    response = client.post('/admin/users/add', json={
        "name": "testDude1",
        "roomNumber": "A68",
        "email": "testDude1@example.com"
    })

    assert response.status_code == 200

    response = client.post('/admin/users/add', json={
        "name": "testDude2",
        "roomNumber": "A69",
        "email": "testDude2@example.com"
    })

    assert response.status_code == 200

def test_retrieve_users():
    response = client.get('/admin/users/all')
    assert response.status_code == 200
    data = response.json()
    assert data == [{
        "name": "testDude",
        "roomNumber": "A67",
        "userID": 1,
        "email": "testDude@example.com"
    }, {
        "name": "testDude1",
        "roomNumber": "A68",
        "userID": 2,
        "email": "testDude1@example.com"
    }, {
        "name": "testDude2",
        "roomNumber": "A69",
        "userID": 3,
        "email": "testDude2@example.com"
    }]

def test_duplicate_user_add():
    with pytest.raises(Exception):
        client.post('/admin/users/add', json={
        "name": "testDude",
        "roomNumber": "A67",
        "email": "testDude@example.com"
        })

def test_remove_user():
    response = client.delete('/admin/users/remove/2')
    data = response.json()

    assert response.status_code == 200
    assert data == ["User Deleted"]

def test_retrieve_user_by_id():
    response = client.get('/admin/users/3')
    data = response.json()

    assert response.status_code == 200
    assert data == {
        "name": "testDude2",
        "roomNumber": "A69",
        "userID": 3,
        "email": "testDude2@example.com"
    }

def test_add_parcels():
    response = client.post('/admin/parcels/add', json={"id": 3})
    data = response.json()
    assert response.status_code == 200
    assert data == ["Parcel Added"]
    response = client.post('/admin/parcels/add', json={"id": 3})
    data = response.json()
    assert response.status_code == 200
    assert data == ["Parcel Added"]
    response = client.post('/admin/parcels/add', json={"id": 3})
    data = response.json()
    assert response.status_code == 200
    assert data == ["Parcel Added"]
    response = client.post('/admin/parcels/add', json={"id": 3})
    data = response.json()
    assert response.status_code == 200
    assert data == ["Parcel Added"]

def test_remove_parcel():
    response = client.request('DELETE', '/admin/parcels/remove/', json={"id": 1})
    assert response.status_code == 200

    response = client.get('/admin/parcels/all')
    data = response.json()

    assert response.status_code == 200
    assert {
      "userID": 3,
      "status": "Added",
      "tracking_id": 1,
      "nAttempt": 0,
      "compartment_number": 0
    } not in data

def test_retrieve_parcels():
    response = client.get('/admin/parcels/all')
    data = response.json()

    assert response.status_code == 200
    assert data == [
      {
        "userID": 3,
        "status": "Added",
        "tracking_id": 2,
        "nAttempt": 0,
        "compartment_number": 0
      },
      {
        "userID": 3,
        "status": "Added",
        "tracking_id": 3,
        "nAttempt": 0,
        "compartment_number": 0
      },
      {
        "userID": 3,
        "status": "Added",
        "tracking_id": 4,
        "nAttempt": 0,
        "compartment_number": 0
      }
    ]

def test_parcel_compartment_assignment():
    response = client.put("/admin/parcels/modify", json={
      "tracking_id": 4,
      "compartment_number": 4
    })

    assert response.status_code == 200

    response = client.get("/admin/parcels/all")
    data = response.json()

    assert response.status_code == 200
    assert {
      "userID": 3,
      "status": "Added",
      "tracking_id": 4,
      "nAttempt": 0,
      "compartment_number": 4
    } in data


def test_clear_compartment_assignment():
    response = client.put("/admin/parcels/modify", json={
      "tracking_id": 4,
      "compartment_number": 0
    })
    assert response.status_code == 200

    response = client.get("/admin/parcels/all")
    data = response.json()

    assert response.status_code == 200
    assert {
      "userID": 3,
      "status": "Added",
      "tracking_id": 4,
      "nAttempt": 0,
      "compartment_number": 0
    } in data


def test_parcel_status_change():
    response = client.put('/admin/parcels/modify', json={
        "tracking_id": 2,
        "status": "Priority (Collection)"
    })

    assert response.status_code == 200

    response = client.request('GET','/admin/parcels/all')

    data = response.json()

    assert response.status_code == 200
    assert {
        "userID": 3,
        "status": "Priority (Collection)",
        "tracking_id": 2,
        "nAttempt": 0,
        "compartment_number": 0
      } in data

def test_parcel_owner_change():
    response = client.put('/admin/parcels/modify', json={
        "tracking_id": 4,
        "userID": 1
    })

    assert response.status_code == 200

    response = client.request('GET','/admin/parcels/all')

    data = response.json()

    assert response.status_code == 200
    assert {
        "userID": 1,
        "status": "Added",
        "tracking_id": 4,
        "nAttempt": 0,
        "compartment_number": 0
      } in data
