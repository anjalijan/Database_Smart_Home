from fastapi import FastAPI
from routes import calendar, complex_calendar

app = FastAPI(
    title="Calendar Events",
    openapi_tags=[
        {
            "name": "Calendar",
            "description": "Calendar operations and management"
        },
        {
            "name": "Complex Queries",
            "description": "Advanced calendar queries and analytics"
        }
    ]
)

# Include the calendar router with all endpoints
app.include_router(calendar.router, prefix="/calendar")
app.include_router(complex_calendar.router, prefix="/complex")