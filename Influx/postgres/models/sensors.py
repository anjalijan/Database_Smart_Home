# Queries for Sensor Table

CREATE_SENSOR_QUERY = """
INSERT INTO sensors (name, metadata, applianceid)
VALUES (%s, %s, %s)
RETURNING sensorid, name, metadata, applianceid;
"""

GET_SENSOR_BY_ID_QUERY = """
SELECT * FROM sensors WHERE sensorid = %s;
"""
UPDATE_SENSOR_BY_ID_QUERY="""
UPDATE sensors
SET {set_clause}
WHERE sensorid = %s
RETURNING sensorid, name, metadata, applianceid;
"""
DELETE_SENSOR_QUERY = """
DELETE FROM sensors 
WHERE sensorid = %s
RETURNING sensorid, metadata, name, applianceid;
"""

RESET_SEQUENCE_QUERY = """
SELECT setval('sensors_sensorid_seq', (SELECT MAX(sensorid) FROM sensors));
"""
