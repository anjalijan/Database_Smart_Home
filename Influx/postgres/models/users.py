# Query to insert a new user
CREATE_USER_QUERY = """
INSERT INTO users (firstname, lastname, email)
VALUES (%s, %s, %s)
RETURNING userid, firstname, lastname, email;
"""

# Query to get a user by their ID
GET_USER_BY_ID_QUERY = """
SELECT * FROM users WHERE userid = %s;
"""

# Query to delete a user by their ID
DELETE_USER_QUERY = """
DELETE FROM users 
WHERE userid = %s
RETURNING userid, firstname, lastname, email;
"""

# Query to reset the sequence of user_id after deletions or other operations
RESET_SEQUENCE_QUERY = """
SELECT setval('users_userid_seq', (SELECT MAX(userid) FROM users));
"""
