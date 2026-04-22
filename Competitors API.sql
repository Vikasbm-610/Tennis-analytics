DROP TABLE IF EXISTS Competitor_Rankings;
DROP TABLE IF EXISTS Competitors;

-- Competitors Table
CREATE TABLE Competitors (
    competitor_id VARCHAR(50) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    country VARCHAR(100),
    country_code CHAR(3),
    abbreviation VARCHAR(10)
);

-- Rankings Table (FIXED)
CREATE TABLE Competitor_Rankings (
    rank_id INT AUTO_INCREMENT PRIMARY KEY,
    player_rank INT NOT NULL,
    movement INT,
    points INT,
    competitions_played INT,
    competitor_id VARCHAR(50),
    FOREIGN KEY (competitor_id) REFERENCES Competitors(competitor_id)
);

SELECT COUNT(*) FROM Competitors;