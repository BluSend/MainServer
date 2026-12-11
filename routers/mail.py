# BluSend
#
#
# Development Completed
# Fully Compliant with Component Specific Requirements
# Basic Functionality tests passed

import os
from fastapi import APIRouter, HTTPException
from queries import parcels
from queries import users
from security import otp_gen
from mailer import email_system
from models import security




mailRouter = APIRouter()


@mailRouter.get('/list/')
async def all_parcels_due():
    rawList = parcels.parcels_by_status("Priority (Delivery)")
    rawList += parcels.parcels_by_status("Priority (Collection)")
    rawList += parcels.parcels_by_status("Delivery Due")
    rawList += parcels.parcels_by_status("Collection Due")
    processedList = []

    for parcel in rawList:
        processed_parcel = {}
        user = users.retrieve_user(parcel[0])
        processed_parcel["roomNumber"] = user[1]
        processed_parcel["status"] = parcel[1]
        processed_parcel["tracking_id"] = parcel[2]
        processed_parcel["compartment_number"] = parcel[5] # May be obselete depending on future design, consider removing if needed. Present right now to maximise options
        processedList.append(processed_parcel)
    return processedList


# Delivery Endpoints
@mailRouter.put('/delivery/attempt/{id}')
async def generate_delivery_otp(id: int):
    parcel = parcels.parcels_by_id(id)[0]
    if parcel[1] in ["Delivery Due", "Priority (Delivery)"]:
        raw_otp, hashed_otp = otp_gen.generate_otp(6)
        parcels.set_otp(id, hashed_otp)
        user = users.retrieve_user(parcel[0])
        parcels.increment_attempt(id)
        if os.environ["OPERATIONAL_MODE"] == "TEST":
            return raw_otp
        else:
            email_system.delivery_email(user[0], user[3], raw_otp)
            return f"OTP generated successfully for user {user[0]}"
    else:
        raise HTTPException(status_code=400, detail=f"Parcel {id} status is '{parcel[1]}'. Not possible to generate a delivery OTP")




@mailRouter.put('/delivery/failure/{id}')
async def fail_delivery(id):
    parcel = parcels.parcels_by_id(id)[0]
    if parcel[1] in ["Delivery Due", "Priority (Delivery)"]:
        parcels.set_otp(id, hashed_otp=None)
        return parcels.change_status(id, "Delivery Failed")
    else:
        raise HTTPException(status_code=400, detail= f"Parcel {id} status is '{parcel[1]}', Delivery of this parcel is not possible")


# System assumes delivery is successful if OTP is verfied. Mutation of database is done automatically
#  if delivery fails later the '/failure/{id}' endpoint must be used to correct the status
@mailRouter.put('/delivery/verify/{id}')
async def authenticate_delivery(id, otp: security.otp):
    auth_status = parcels.verify_otp(id, otp.value)
    if auth_status == False:
        raise HTTPException(status_code=401, detail="Authentication Failed!")
    parcels.change_status(id, "Delivered")
    parcels.assign_compartment(id, 0)
    return f"Authentication Successful! Status of parcel {id} changed to delivered."



# Collection Endpoints
@mailRouter.put('/collection/attempt/{id}')
async def generate_collection_otp(id):
    parcel = parcels.parcels_by_id(id)[0]
    if parcel[1] in ["Collection Due", "Priority (Collection)"]:
        otp, hashed_otp = otp_gen.generate_otp(6)
        parcels.set_otp(id, hashed_otp)
        user = users.retrieve_user(parcel[0])
        parcels.increment_attempt(id)
        if os.environ["OPERATIONAL_MODE"] == "TEST":
            return otp
        else:
            email_system.collection_email(user[0], user[3], otp)
            return f"OTP generated successfully for user {user[0]}"
    else:
        raise HTTPException(status_code=400, detail=f"Parcel {id} status is '{parcel[1]}'. Not possible to generate a collection OTP.")


@mailRouter.put('/collection/verify/{id}')
async def authenticate_collection(id, otp: security.otp):
    auth_status = parcels.verify_otp(id, otp.value)
    if auth_status == False:
        raise HTTPException(status_code=401, detail="Authentication Failed!")
    parcels.change_status(id, "Collected")
    return f"Authentication Successful! Status of parcel {id} changed to 'Collected'."

@mailRouter.put('/collection/failure/{id}')
async def collection_failure(id):
    parcel = parcels.parcels_by_id(id)[0]
    if parcel[1] in ["Collection Due", "Priority (Collection)"]:
        return parcels.change_status(id, "Collection Failed")
    else:
        raise HTTPException(status_code=400, detail= f"Parcel {id} status is '{parcel[1]}', Collection of this parcel is not possible")
