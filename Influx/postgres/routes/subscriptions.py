from fastapi import APIRouter, Request, HTTPException
from utils import execute_query  
from postgres.schemas.subscriptions import SubscriptionCreate, SubscriptionResponse, SubscriptionUpdate,SubscriptionDelete
from postgres.models.subscriptions import (CREATE_SUBSCRIPTION_QUERY, GET_SUBSCRIPTION_BY_ID_QUERY,UPDATA_SUBSCRIPTION_QUERY, 
                                           DELETE_SUBSCRIPTION_QUERY, RESET_SEQUENCE_QUERY)

router = APIRouter()

# GET by subscription id
@router.get("/subscriptions/{subscription_id}", response_model=SubscriptionResponse)
async def get_subscription(subscription_id: int, request: Request):
    async with request.app.async_pool.connection() as conn:
        result = await execute_query(
            conn,
            GET_SUBSCRIPTION_BY_ID_QUERY,
            params=(subscription_id,),
            fetch_one=True,
            as_dict=True
        )
        if not result:
            raise HTTPException(status_code=404, detail="Subscription not found")
        return SubscriptionResponse(**result)

# POST to create a new subscription
@router.post("/subscriptions/", response_model=SubscriptionResponse)
async def create_subscription(subscription: SubscriptionCreate, request: Request):
    async with request.app.async_pool.connection() as conn:
        result = await execute_query(
            conn,
            CREATE_SUBSCRIPTION_QUERY,
            params=(subscription.interval, subscription.thresholdlower,
                    subscription.thresholdupper, subscription.sensorid, subscription.userid),
            fetch_one=True,
            as_dict=True,
        )
        if not result:
            raise HTTPException(status_code=400, detail="Failed to create subscription")
        return SubscriptionResponse(**result)

#PATCH
@router.patch("/subscriptions/{subscription_id}", response_model=SubscriptionResponse)
async def update_subscription(subscription_id: int, subscription: SubscriptionUpdate, request: Request):
    update_fields = []
    params = []
    if subscription.interval is not None:
        update_fields.append("interval = %s")
        params.append(subscription.interval)
    if subscription.thresholdlower is not None:
        update_fields.append("thresholdlower = %s")
        params.append(subscription.thresholdlower)
    if subscription.thresholdupper is not None:
        update_fields.append("thresholdupper = %s")
        params.append(subscription.thresholdupper)
    if subscription.sensorid is not None:
        update_fields.append("sensorid = %s")
        params.append(subscription.sensorid)
    if subscription.userid is not None:
        update_fields.append("userid = %s")
        params.append(subscription.userid)

    if not update_fields:
        raise HTTPException(status_code=400, detail="No valid fields provided to update")

    set_clause = ", ".join(update_fields)
    update_query = UPDATA_SUBSCRIPTION_QUERY.format(set_clause=set_clause)
    params.append(subscription_id)

    async with request.app.async_pool.connection() as conn:
        result = await execute_query(
            conn,
            update_query,
            params=tuple(params), 
            fetch_one=True,
            as_dict=True
        )
        if not result:
            raise HTTPException(status_code=404, detail="Subscription not found")
        return SubscriptionResponse(**result)
    
# DELETE by subscription id
@router.delete("/subscriptions/{subscription_id}", response_model=SubscriptionDelete)
async def delete_subscription(subscription_id: int, request: Request):
    async with request.app.async_pool.connection() as conn:
        result = await execute_query(
            conn,
            DELETE_SUBSCRIPTION_QUERY,
            params=(subscription_id,),
            fetch_one=True,
            as_dict=True
        )
        if not result:
            raise HTTPException(status_code=404, detail="Subscription not found or already deleted")
        await execute_query(
            conn,
            RESET_SEQUENCE_QUERY  
        )
        return SubscriptionResponse(**result)
       