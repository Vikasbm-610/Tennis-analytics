# 1. Import libraries
import requests
import mysql.connector

API_KEY = "FLkkumgTNVqItT1BNNkWqEPCAtaRDZpZBwcESBeL"

# 2. DB Connection
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="arcious",
    database="tennis_db"
)
cursor = conn.cursor()

# =========================
# 3. COMPETITIONS API
# =========================
comp_url = f"https://api.sportradar.com/tennis/trial/v3/en/competitions.json?api_key={API_KEY}"
comp_data = requests.get(comp_url).json()

for comp in comp_data.get("competitions", []):
    category = comp.get("category", {})
    
    cursor.execute("INSERT IGNORE INTO Categories VALUES (%s,%s)",
                   (category.get("id"), category.get("name")))

    cursor.execute("""
        INSERT IGNORE INTO Competitions
        (competition_id, competition_name, parent_id, type, gender, category_id)
        VALUES (%s,%s,%s,%s,%s,%s)
    """, (
        comp.get("id"),
        comp.get("name"),
        comp.get("parent_id"),
        comp.get("type"),
        comp.get("gender"),
        category.get("id")
    ))

# =========================
# 4. COMPLEXES API
# =========================
complex_url = f"https://api.sportradar.com/tennis/trial/v3/en/complexes.json?api_key={API_KEY}"
complex_data = requests.get(complex_url).json()

for comp in complex_data.get("complexes", []):
    cursor.execute("INSERT IGNORE INTO Complexes VALUES (%s,%s)",
                   (comp.get("id"), comp.get("name")))

    for v in comp.get("venues", []):
        cursor.execute("""
            INSERT IGNORE INTO Venues
            VALUES (%s,%s,%s,%s,%s,%s,%s)
        """, (
            v.get("id"),
            v.get("name"),
            v.get("city_name"),
            v.get("country_name"),
            v.get("country_code"),
            v.get("timezone"),
            comp.get("id")
        ))

# =========================
# 5. RANKINGS API
# =========================
rank_url = f"https://api.sportradar.com/tennis/trial/v3/en/double_competitors_rankings.json?api_key={API_KEY}"
rank_data = requests.get(rank_url).json()

for item in rank_data.get("rankings", []):
    player_rank = item.get("rank")
    if player_rank is None:
        continue

    comp = item.get("competitor", {})

    cursor.execute("""
        INSERT IGNORE INTO Competitors VALUES (%s,%s,%s,%s,%s)
    """, (
        comp.get("id"),
        comp.get("name"),
        comp.get("country"),
        comp.get("country_code"),
        comp.get("abbreviation")
    ))

    cursor.execute("""
        INSERT INTO Competitor_Rankings
        (player_rank, movement, points, competitions_played, competitor_id)
        VALUES (%s,%s,%s,%s,%s)
    """, (
        player_rank,
        item.get("movement"),
        item.get("points"),
        item.get("competitions_played"),
        comp.get("id")
    ))

# =========================
# 6. FINAL SAVE
# =========================
conn.commit()
cursor.close()
conn.close()

print("✅ All APIs data inserted successfully")