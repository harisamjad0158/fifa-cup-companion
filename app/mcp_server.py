from mcp.server.fastmcp import FastMCP

mcp = FastMCP("fifa-cup-data")

# Mock tournament database
TEAMS = {
    "argentina": {
        "roster": [
            {"name": "Emiliano Martinez", "position": "Goalkeeper", "price": "20M"},
            {"name": "Cristian Romero", "position": "Defender", "price": "25M"},
            {"name": "Alexis Mac Allister", "position": "Midfielder", "price": "30M"},
            {"name": "Rodrigo De Paul", "position": "Midfielder", "price": "25M"},
            {"name": "Lionel Messi", "position": "Forward", "price": "55M"},
            {"name": "Julian Alvarez", "position": "Forward", "price": "35M"}
        ],
        "formation": "4-3-3",
        "tactic": "Possession-based, playmaker-focused via Messi, high press from midfield."
    },
    "france": {
        "roster": [
            {"name": "Mike Maignan", "position": "Goalkeeper", "price": "25M"},
            {"name": "William Saliba", "position": "Defender", "price": "30M"},
            {"name": "Aurelien Tchouameni", "position": "Midfielder", "price": "35M"},
            {"name": "Eduardo Camavinga", "position": "Midfielder", "price": "30M"},
            {"name": "Kylian Mbappe", "position": "Forward", "price": "65M"},
            {"name": "Ousmane Dembele", "position": "Forward", "price": "35M"}
        ],
        "formation": "4-2-3-1",
        "tactic": "Rapid wing counter-attacks, physical midfield, solid defensive transition."
    },
    "brazil": {
        "roster": [
            {"name": "Alisson Becker", "position": "Goalkeeper", "price": "25M"},
            {"name": "Marquinhos", "position": "Defender", "price": "25M"},
            {"name": "Bruno Guimaraes", "position": "Midfielder", "price": "35M"},
            {"name": "Lucas Paqueta", "position": "Midfielder", "price": "25M"},
            {"name": "Vinicius Junior", "position": "Forward", "price": "60M"},
            {"name": "Rodrygo", "position": "Forward", "price": "40M"}
        ],
        "formation": "4-3-3",
        "tactic": "Creative wing plays (Vinicius Jr), fluid attacking interchanges, high full-backs."
    },
    "germany": {
        "roster": [
            {"name": "Marc-Andre ter Stegen", "position": "Goalkeeper", "price": "20M"},
            {"name": "Antonio Ruediger", "position": "Defender", "price": "25M"},
            {"name": "Joshua Kimmich", "position": "Midfielder", "price": "30M"},
            {"name": "Jamal Musiala", "position": "Midfielder", "price": "45M"},
            {"name": "Florian Wirtz", "position": "Midfielder", "price": "45M"},
            {"name": "Kai Havertz", "position": "Forward", "price": "35M"}
        ],
        "formation": "4-2-3-1",
        "tactic": "Intense counter-pressing, creative playmakers in half-spaces (Musiala/Wirtz), false nine."
    }
}

@mcp.tool()
def get_team_roster(team_name: str) -> str:
    """Gets the team roster, formation, and primary tactics for a given national football team.
    
    Args:
        team_name: The name of the country/team (e.g., 'argentina', 'france', 'brazil', 'germany').
    """
    name = team_name.lower().strip()
    if name not in TEAMS:
        return f"Team '{team_name}' not found. Available teams: Argentina, France, Brazil, Germany."
    
    team_data = TEAMS[name]
    roster_lines = [f"| Player | Position | Fantasy Price |", "| --- | --- | --- |"]
    for p in team_data["roster"]:
        roster_lines.append(f"| {p['name']} | {p['position']} | {p['price']} |")
    
    roster_table = "\n".join(roster_lines)
    return f"**Team:** {team_name.capitalize()}\n**Formation:** {team_data['formation']}\n**Tactics:** {team_data['tactic']}\n\n**Roster:**\n{roster_table}"

@mcp.tool()
def get_player_stats(player_name: str) -> str:
    """Gets detailed statistics and fantasy values for a specific football player.
    
    Args:
        player_name: The name of the player (e.g., 'Lionel Messi', 'Kylian Mbappe', 'Vinicius Junior', 'Jamal Musiala').
    """
    query = player_name.lower().strip()
    
    # Search in mock database
    for team, data in TEAMS.items():
        for p in data["roster"]:
            if query in p["name"].lower():
                goals = "12" if p["position"] == "Forward" else "2"
                assists = "8" if p["position"] in ("Forward", "Midfielder") else "1"
                rating = "9.2" if "messi" in query or "mbappe" in query else "8.4"
                return (
                    f"**Player:** {p['name']}\n"
                    f"**Team:** {team.capitalize()}\n"
                    f"**Position:** {p['position']}\n"
                    f"**Fantasy Price:** {p['price']}\n"
                    f"**Form / Rating:** {rating}/10\n"
                    f"**Season Goals:** {goals}\n"
                    f"**Season Assists:** {assists}"
                )
                
    return f"Player '{player_name}' not found in the tournament database."

@mcp.tool()
def get_match_history(team_a: str, team_b: str) -> str:
    """Gets the head-to-head match history between two football teams.
    
    Args:
        team_a: First team name (e.g., 'Argentina').
        team_b: Second team name (e.g., 'France').
    """
    ta = team_a.lower().strip()
    tb = team_b.lower().strip()
    
    h2h_data = {
        ("argentina", "france"): "Matches: 13 | Argentina Wins: 6 | France Wins: 3 | Draws: 4. Last Meeting: Argentina 3-3 France (4-2 pens), 2022 World Cup Final.",
        ("argentina", "brazil"): "Matches: 110 | Argentina Wins: 42 | Brazil Wins: 43 | Draws: 25. Last Meeting: Brazil 0-1 Argentina, 2023 World Cup Qualifiers.",
        ("france", "germany"): "Matches: 33 | France Wins: 15 | Germany Wins: 10 | Draws: 8. Last Meeting: France 0-2 Germany, 2024 Friendly.",
        ("brazil", "germany"): "Matches: 23 | Brazil Wins: 13 | Germany Wins: 5 | Draws: 5. Last Meeting: Germany 0-1 Brazil, 2018 Friendly (Famous past meeting: Brazil 1-7 Germany, 2014 World Cup Semifinal)."
    }
    
    record = h2h_data.get((ta, tb)) or h2h_data.get((tb, ta))
    if record:
        return f"**Head-to-Head History between {team_a.capitalize()} and {team_b.capitalize()}:**\n{record}"
    
    return f"No recent competitive head-to-head records found between {team_a.capitalize()} and {team_b.capitalize()} in our database."

@mcp.tool()
def simulate_match_odds(team_a: str, team_b: str) -> str:
    """Generates simulated win probabilities and key tactical odds between two teams.
    
    Args:
        team_a: First team name.
        team_b: Second team name.
    """
    ta = team_a.lower().strip()
    tb = team_b.lower().strip()
    
    if ta not in TEAMS or tb not in TEAMS:
        return f"Cannot simulate odds. Both teams must be from: Argentina, France, Brazil, Germany."
        
    if ta == "argentina" and tb == "france":
        odds = "Argentina Win: 35% | Draw: 30% | France Win: 35%. Match intensity is high, heavily dependent on Messi's playmaking vs Mbappe's counter speed."
    elif ta == "argentina" and tb == "brazil":
        odds = "Argentina Win: 40% | Draw: 30% | Brazil Win: 30%. Superclasico de las Americas odds favor Argentina due to recent Copa America and Qualifiers success."
    elif ta == "brazil" and tb == "france":
        odds = "Brazil Win: 38% | Draw: 28% | France Win: 34%. Extremely balanced. Vinicius Jr vs Mbappe wings battle."
    else:
        odds = f"{team_a.capitalize()} Win: 33% | Draw: 34% | {team_b.capitalize()} Win: 33%. A highly competitive match between two giants."
        
    return f"**Simulated Match Odds for {team_a.capitalize()} vs {team_b.capitalize()}:**\n{odds}"

if __name__ == "__main__":
    mcp.run("stdio")
