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