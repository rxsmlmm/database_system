-- 1. Artist 表
CREATE TABLE IF NOT EXISTS Artist (
    artistid INT PRIMARY KEY AUTO_INCREMENT,
    stagename VARCHAR(50) NOT NULL UNIQUE,
    oriname VARCHAR(50) NOT NULL,
    birthdate DATE NOT NULL,
    nationality VARCHAR(30),
    gender CHAR(1) CHECK (gender IN ('M', 'F')),
    debutdate DATE,
    status VARCHAR(20) DEFAULT 'active'
);

-- 2. Group 表
CREATE TABLE IF NOT EXISTS `Group` (
    groupid INT PRIMARY KEY AUTO_INCREMENT,
    groupname VARCHAR(50) NOT NULL UNIQUE,
    debutdate DATE,
    fanname VARCHAR(30),
    label VARCHAR(50)
);

-- 3. Work 表
CREATE TABLE IF NOT EXISTS Work (
    workid INT PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(100) NOT NULL,
    releasedate DATE NOT NULL,
    type VARCHAR(20),
    sales INT DEFAULT 0,
    stream BIGINT DEFAULT 0
);

-- 4. Schedule 表
CREATE TABLE IF NOT EXISTS Schedule (
    scheduleid INT PRIMARY KEY AUTO_INCREMENT,
    eventname VARCHAR(100) NOT NULL,
    eventtime DATETIME NOT NULL,
    location VARCHAR(100),
    revenue DECIMAL(12,2) DEFAULT 0,
    cost DECIMAL(12,2) DEFAULT 0,
    type VARCHAR(20)
);

-- 5. SoloArtist 表
CREATE TABLE IF NOT EXISTS SoloArtist (
    artistid INT PRIMARY KEY,
    vocal_range VARCHAR(20),
    instrument VARCHAR(30),
    FOREIGN KEY (artistid) REFERENCES Artist(artistid) ON DELETE CASCADE
);

-- 6. GroupMember 表
CREATE TABLE IF NOT EXISTS GroupMember (
    artistid INT PRIMARY KEY,
    groupid INT NOT NULL,
    position VARCHAR(30),
    join_date DATE,
    leave_date DATE,
    FOREIGN KEY (artistid) REFERENCES Artist(artistid) ON DELETE CASCADE,
    FOREIGN KEY (groupid) REFERENCES `Group`(groupid) ON DELETE CASCADE
);

-- 7. Contract 表
CREATE TABLE IF NOT EXISTS Contract (
    contractid INT PRIMARY KEY AUTO_INCREMENT,
    artistid INT NOT NULL,
    startdate DATE NOT NULL,
    enddate DATE NOT NULL,
    revenueshare DECIMAL(5,2),
    isactive BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (artistid) REFERENCES Artist(artistid) ON DELETE CASCADE
);

-- 8. ArtistWork 表
CREATE TABLE IF NOT EXISTS ArtistWork (
    artistid INT NOT NULL,
    workid INT NOT NULL,
    participationtype VARCHAR(20),
    PRIMARY KEY (artistid, workid),
    FOREIGN KEY (artistid) REFERENCES Artist(artistid) ON DELETE CASCADE,
    FOREIGN KEY (workid) REFERENCES Work(workid) ON DELETE CASCADE
);

-- 9. ScheduleArtist 表
CREATE TABLE IF NOT EXISTS ScheduleArtist (
    artistid INT NOT NULL,
    scheduleid INT NOT NULL,
    role VARCHAR(30),
    PRIMARY KEY (artistid, scheduleid),
    FOREIGN KEY (artistid) REFERENCES Artist(artistid) ON DELETE CASCADE,
    FOREIGN KEY (scheduleid) REFERENCES Schedule(scheduleid) ON DELETE CASCADE
);
