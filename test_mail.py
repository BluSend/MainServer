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

OTPS = []

client = TestClient(app)


def test_initiate_test_data():
    # Uses admin router to create dummy test data for mail endpoint testing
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
    response = client.post('/admin/parcels/add', json={"id": 3})
    assert response.status_code == 200
    response = client.post('/admin/parcels/add', json={"id": 3})
    assert response.status_code == 200
    response = client.post('/admin/parcels/add', json={"id": 3})
    assert response.status_code == 200
    response = client.post('/admin/parcels/add', json={"id": 3})
    assert response.status_code == 200
    response = client.post('/admin/parcels/add', json={"id": 3})
    assert response.status_code == 200
    response = client.post('/admin/parcels/add', json={"id": 3})
    assert response.status_code == 200

    response = client.put('/admin/parcels/modify', json={
        "tracking_id": 2,
        "status": "Priority (Collection)"
    })
    assert response.status_code == 200
    response = client.put('/admin/parcels/modify', json={
        "tracking_id": 3,
        "status": "Priority (Delivery)"
    })
    assert response.status_code == 200
    response = client.put('/admin/parcels/modify', json={
        "tracking_id": 4,
        "status": "Delivery Due"
    })
    assert response.status_code == 200
    response = client.put('/admin/parcels/modify', json={
        "tracking_id": 5,
        "status": "Collection Due"
    })
    assert response.status_code == 200
    response = client.put('/admin/parcels/modify', json={
        "tracking_id": 6,
        "status": "Delivery Failed"
    })
    assert response.status_code == 200


def test_list_priority():
    response = client.get('/mail/list')

    data = response.json()
    assert response.status_code == 200
    assert data == [
      {
        "roomNumber": "A69",
        "status": "Priority (Delivery)",
        "tracking_id": 3,
        "compartment_number": 0
      },
      {
        "roomNumber": "A69",
        "status": "Priority (Collection)",
        "tracking_id": 2,
        "compartment_number": 0
      },
      {
        "roomNumber": "A69",
        "status": "Delivery Due",
        "tracking_id": 4,
        "compartment_number": 0
      },
      {
        "roomNumber": "A69",
        "status": "Collection Due",
        "tracking_id": 5,
        "compartment_number": 0
      }
    ]


def test_delivery_otp_generation():
    response = client.put('/mail/delivery/attempt/3')
    assert response.status_code == 200
    OTPS.append(response.json())
    response = client.put('/mail/delivery/attempt/4')
    assert response.status_code == 200
    OTPS.append(response.json())

def test_illegal_delivery_otp_generation():
    response = client.put('/mail/delivery/attempt/2')
    assert response.status_code == 400

def test_collection_otp_generation():
    response = client.put('/mail/collection/attempt/2')
    assert response.status_code == 200
    OTPS.append(response.json())
    response = client.put('/mail/collection/attempt/5')
    assert response.status_code == 200
    OTPS.append(response.json())

def test_illegal_collection_otp_generation():
    response = client.put('/mail/collection/attempt/3')
    assert response.status_code == 400

def test_nAttempt_increment():
    response = client.get('/admin/parcels/all')
    data = response.json()

    assert response.status_code == 200
    assert data == [
      {
        "userID": 3,
        "status": "Added",
        "tracking_id": 1,
        "nAttempt": 0,
        "compartment_number": 0
      },
      {
        "userID": 3,
        "status": "Priority (Collection)",
        "tracking_id": 2,
        "nAttempt": 1,
        "compartment_number": 0
      },
      {
        "userID": 3,
        "status": "Priority (Delivery)",
        "tracking_id": 3,
        "nAttempt": 1,
        "compartment_number": 0
      },
      {
        "userID": 3,
        "status": "Delivery Due",
        "tracking_id": 4,
        "nAttempt": 1,
        "compartment_number": 0
      },
      {
        "userID": 3,
        "status": "Collection Due",
        "tracking_id": 5,
        "nAttempt": 1,
        "compartment_number": 0
      },
      {
        "userID": 3,
        "status": "Delivery Failed",
        "tracking_id": 6,
        "nAttempt": 0,
        "compartment_number": 0
      }
    ]

def test_delivery_otp_verification():
    response = client.put('/mail/delivery/verify/3', json={
        "value": OTPS[0]
    })

    assert response.status_code == 200
    assert response.json() == "Authentication Successful! Status of parcel 3 changed to delivered."

def test_delivery_incorrect_otp_rejection():
    response = client.put('/mail/delivery/verify/4', json={
        "value": "000000"
    })
    assert response.status_code == 401
    assert response.json() == {"detail": "Authentication Failed!"}

def test_collection_otp_verification():
    response = client.put('/mail/collection/verify/2', json={
        "value": OTPS[2]
    })

    assert response.status_code == 200
    assert response.json() == "Authentication Successful! Status of parcel 2 changed to 'Collected'."

def test_collection_incorrect_otp_rejection():
    response = client.put('/mail/delivery/verify/5', json={
        "value": "000000"
    })
    assert response.status_code == 401
    assert response.json() == {"detail": "Authentication Failed!"}

def test_delivery_status_failure():
    response = client.put("/mail/delivery/failure/4")
    assert response.status_code == 200

    response = client.get('/admin/parcels/all')
    assert response.status_code == 200
    data = response.json()

    assert   {
      "userID": 3,
      "status": "Delivery Failed",
      "tracking_id": 4,
      "nAttempt": 1,
      "compartment_number": 0
    } in data

def test_collection_status_failure():
    response = client.put("/mail/collection/failure/5")
    assert response.status_code == 200

    response = client.get('/admin/parcels/all')
    assert response.status_code == 200
    data = response.json()

    assert {
      "userID": 3,
      "status": "Collection Failed",
      "tracking_id": 5,
      "nAttempt": 1,
      "compartment_number": 0
    } in data

def test_illegal_delivery_failure():
    response = client.put('mail/delivery/failure/3')

    assert response.status_code == 400

    assert response.json() == {"detail": "Parcel 3 status is 'Delivered', Delivery of this parcel is not possible"}

def test_illegal_collection_failure():
    response = client.put('mail/collection/failure/2')

    assert response.status_code == 400

    assert response.json() == {"detail": "Parcel 2 status is 'Collected', Collection of this parcel is not possible"}
