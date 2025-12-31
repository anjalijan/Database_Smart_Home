# Query to insert a new subscription
CREATE_SUBSCRIPTION_QUERY = """
INSERT INTO subscriptions (interval, thresholdlower, thresholdupper, sensorid, userid)
VALUES (%s, %s, %s, %s, %s, %s)
RETURNING subscriptionid,interval, thresholdlower, thresholdupper, sensorid, userid;
"""

# Query to get a subscription by its ID
GET_SUBSCRIPTION_BY_ID_QUERY = """
SELECT * FROM subscriptions WHERE subscriptionid = %s;
"""

#Query for updating a subscription
UPDATA_SUBSCRIPTION_QUERY="""
    UPDATE subscriptions
    SET {set_clause}
    WHERE subscriptionid = %s
    RETURNING subscriptionid, interval, thresholdlower, thresholdupper, sensorid, userid;
    """

# Query to delete a subscription by its ID
DELETE_SUBSCRIPTION_QUERY = """
DELETE FROM subscriptions 
WHERE subscriptionid = %s
RETURNING subscriptionid,interval, thresholdlower, thresholdupper, sensorid, userid;
"""

# Query to reset the sequence of SubscriptionID after deletions or other operations
RESET_SEQUENCE_QUERY = """
SELECT setval('subscriptions_subscriptionid_seq', (SELECT MAX(subscriptionid) FROM subscriptions));
"""
