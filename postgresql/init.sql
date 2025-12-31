-- Create User Table
CREATE TABLE Users (
    UserID SERIAL PRIMARY KEY,
    FirstName VARCHAR(255),
    LastName VARCHAR(255),
    Email VARCHAR(255) UNIQUE
);

-- Create House Table
CREATE TABLE House (
    HouseID SERIAL PRIMARY KEY,
    AddressLine1 VARCHAR(255),
    AddressLine2 VARCHAR(255),
    City VARCHAR(255)
);

-- Create HouseUser Table
CREATE TABLE HouseUser (
    UserType VARCHAR(50),
    HouseID INT,
    UserID INT,
    StartDate DATE,
    EndDate DATE,
    PRIMARY KEY (HouseID, UserID),
    FOREIGN KEY (HouseID) REFERENCES House(HouseID),
    FOREIGN KEY (UserID) REFERENCES Users(UserID)
);
