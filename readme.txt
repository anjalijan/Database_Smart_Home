Requirements: 
Docker Desktop should be running 

Procedures to run the project:
1)open the terminal from the project location and run 
 docker compose down
 docker compose up --build

2)Open the docker desktop and verify all the containers are up and running at docker desktop under smart_home network.

3)As backup.sql is provided, open terminal at same location and run following command to get dump the sql data to postgres container.
 "Get-Content backup.sql | docker exec -i postgres-container psql -U postgres_user -d smart_home_system"

can verify now  data present in using below commond:
"docker exec -it postgres-container psql -U postgres_user -d smart_home_system"
smart_home_system=# \dt

4) open all the local host to perform tasks, here are the credentials mentioned to authenticate 
i) http://localhost:8150/docs
Admin Access: 
username: admin, password: admin123.
User Access: 
Username: user password: user123
ii) http://localhost:8000/docs username: 9, password: password9 (we have other users: 1 to 10, with password1, password2 ..password10 respectively with access level)
there are 8 operations and 2 complex operations
1)GET->Get user main calendar- click on try it out and execute to see user 10 main calendar 
2)GET->Get user sub calendar entries- click on try it out and execute to see user 10 main calendar 
3)POST->Create Main calendar
{
    "house_id": 9,
    "title": "Work Calendar",
    "description": "Schedule for work"
}
we have see data will be created at calendar in docker "docker exec -it postgres-container psql -U postgres_user -d smart_home_system" and in container run-> select * from calendar;
4)POST ->create sub calendar entries
calendar_id=9
{
    "title": "Team Meeting",
    "description": "Weekly sync-up",
    "start_time": "2025-01-15 10:00:00",
    "end_time": "2025-06-15 10:00:00",
    "is_recurring": true,
    "recurrence_pattern": "weekly"
}
5)Delete:delete main calendar 
calendar_id=9
6)Delete:delete sub calendar
7)put:calendar update
{
    "title": "Social Calendar",
    "description": "Social schedule"
}

8)put: calendar_entries update
{
    "title": "Visiting aunt's house",
    "description": "Purchasing gift for aunty ",
    "start_time": "2025-01-15 11:00:00",
    "end_time": "2025-01-15 12:00:00",
    "is_recurring": false,
    "recurrence_pattern": null
}
9 and 10)excecute to check count and view all calendar for that users

iii)http://localhost:8100/docs username: admin, password: admin
Go to the port and after login run excecute second "POST", once you see results the data send successfully open the http://localhost:3000/ to have a look at all the mails sent to the users 

To enter into mongoDB 
docker exec -it mongodb_notifications mongosh
->Shows dbs
->use government_notifications
To get into mongodb
Select the object ld


To delete or get a notifications
iv) http://localhost:8086/docs username:ishara, password: Ishara@98

README

Docker container creation
Access the folder "Ishara" from the Docker terminal and run the command " docker-compose up -d"
This will create all the required containers.

Accessing influxdb
Click on the port number shown in the influxdb docker container (8086). 
Enter the credentials given in the .env file 
INFLUXDB_ADMIN_USER=ishara
INFLUXDB_ADMIN_PASSWORD=Ishara@98
INFLUXDB_ORG=OTH
INFLUXDB_BUCKET=sensor_values

This will create a token,replace the  INFLUXDB_TOKEN in .env file with the new token.

Grafana.
Click on the port number shown in the influxdb docker container (3000).
Enter the credentials given in the .env file 
GF_SECURITY_ADMIN_USER=ishara
GF_SECURITY_ADMIN_PASSWORD=Ishara@98

Sensor data creation.
run the influx_data.py file in the working folder.

The changes could be seen in the influxDB user interface.

Running FastAPI routers.
run the command "uvicorn app:main --reload" in the console of the working folder. Click on the  url and add /Docs at the end of the url to see all the routers.
