import streamlit as st
import json
import os
import time
import random
from datetime import datetime
import hashlib

DATA_DIR = "game_data"
os.makedirs(DATA_DIR, exist_ok=True)

def get_room_path(room_id):
    return os.path.join(DATA_DIR, f"{room_id}.json")

def load_game(room_id):
    path = get_room_path(room_id)
    if os.path.exists(path):
        with open(path, "r") as f:
            return json.load(f)
    return None

def save_game(room_id, game_state):
    path = get_room_path(room_id)
    with open(path, "w") as f:
        json.dump(game_state, f, indent=2)

def create_new_game():
    return {
        "room_id": "",
        "players": {"p1": None, "p2": None},
        "current_turn": "p1",
        "round": 1,
        "max_rounds": 10,
        "phase": "placement",
        "game_over": False,
        "winner": None,
        "log": [],
        "p1": {
            "name": "Player 1",
            "points": 0,
            "energy": 0,
            "deck": ["drone"] * 5 + ["energy"] * 5,
            "hand": [],
            "discard": [],
            "workers_placed": [],
            "shields": 0
        },
        "p2": {
            "name": "Player 2",
            "points": 0,
            "energy": 0,
            "deck": ["drone"] * 5 + ["energy"] * 5,
            "hand": [],
            "discard": [],
            "workers_placed": [],
            "shields": 0
        },
        "market": [
            {"id": "power_drone", "name": "Power Drone", "cost": 3, "points": 3, "type": "drone"},
            {"id": "super_energy", "name": "Super Energy", "cost": 2, "value": 2, "type": "energy"},
            {"id": "shield", "name": "Shield", "cost": 2, "type": "shield"},
            {"id": "mega_drone", "name": "Mega Drone", "cost": 5, "points": 5, "type": "drone"}
        ],
        "action_spaces": [
            {"id": "draw", "name": "Draw", "desc": "Træk 2 kort", "max_workers": 1, "workers": []},
            {"id": "buy", "name": "Buy", "desc": "Køb 1 kort fra markedet", "max_workers": 1, "workers": []},
            {"id": "convert", "name": "Convert", "desc": "Byt 2 energy til 1 point", "max_workers": 1, "workers": []},
            {"id": "push_luck", "name": "Push Luck", "desc": "Risiko: 30% Glitch", "max_workers": 1, "workers": []},
            {"id": "rest", "name": "Rest", "desc": "Få 1 point sikkert", "max_workers": 1, "workers": []}
        ],
        "last_update": time.time()
    }

def shuffle_deck(cards):
    random.shuffle(cards)
    return cards

def draw_cards(player_state, count):
    drawn = []
    for _ in range(count):
        if not player_state["deck"]:
            player_state["deck"] = player_state["discard"]
            player_state["discard"] = []
            shuffle_deck(player_state["deck"])
        if player_state["deck"]:
            card = player_state["deck"].pop(0)
            player_state["hand"].append(card)
            drawn.append(card)
    return drawn

def resolve_actions(game, player_id):
    player = game[player_id]
    spaces = game["action_spaces"]
    log_msgs = []
    
    for space_id in player["workers_placed"]:
        space = next(s for s in spaces if s["id"] == space_id)
        if space_id == "draw":
            drawn = draw_cards(player, 2)
            log_msgs.append(f"{player['name']} trak: {drawn}")
        elif space_id == "buy":
            log_msgs.append(f"{player['name']} kan købe et kort (har {player['energy']} energy)")
        elif space_id == "convert":
            if player["energy"] >= 2:
                player["energy"] -= 2
                player["points"] += 1
                log_msgs.append(f"{player['name']} byttede 2 energy til 1 point")
            else:
                log_msgs.append(f"{player['name']} mangler energy til at konvertere")
        elif space_id == "push_luck":
            if random.random() < 0.3 and player["shields"] <= 0:
                player["points"] = max(0, player["points"] - 2)
                log_msgs.append(f"{player['name']} ramte en Glitch! -2 point")
            elif random.random() < 0.3:
                player["shields"] -= 1
                log_msgs.append(f"{player['name']} ramte en Glitch men Shield beskyttede!")
            else:
                drawn = draw_cards(player, 1)
                log_msgs.append(f"{player['name']} trækker sikkert: {drawn}")
        elif space_id == "rest":
            player["points"] += 1
            log_msgs.append(f"{player['name']} hviler sig (+1 point)")
    
    return log_msgs

def next_turn(game):
    if game["current_turn"] == "p1":
        game["current_turn"] = "p2"
    else:
        game["current_turn"] = "p1"
        game["round"] += 1
        if game["round"] > game["max_rounds"]:
            game["game_over"] = True
            p1_pts = game["p1"]["points"] + sum(3 for _ in game["p1"]["hand"] if _ == "drone") + sum(5 for _ in game["p1"]["hand"] if _ == "power_drone")
            p2_pts = game["p2"]["points"] + sum(3 for _ in game["p2"]["hand"] if _ == "drone") + sum(5 for _ in game["p2"]["hand"] if _ == "power_drone")
            if p1_pts > p2_pts:
                game["winner"] = "p1"
            elif p2_pts > p1_pts:
                game["winner"] = "p2"
            else:
                game["winner"] = "draw"
    game["p1"]["workers_placed"] = []
    game["p2"]["workers_placed"] = []
    for space in game["action_spaces"]:
        space["workers"] = []
    game["phase"] = "placement"
    game["last_update"] = time.time()

st.set_page_config(page_title="Core Clash", layout="wide")
st.title("Core Clash")

if "room_id" not in st.session_state:
    st.session_state.room_id = ""
if "player_id" not in st.session_state:
    st.session_state.player_id = ""

col1, col2 = st.columns(2)
with col1:
    room_input = st.text_input("Room ID", placeholder="Indtast eller generer")
with col2:
    player_choice = st.selectbox("Vælg spiller", ["p1", "p2"])

if st.button("Tilslut/Opret Rum"):
    if room_input:
        st.session_state.room_id = room_input
        st.session_state.player_id = player_choice
        game = load_game(room_input)
        if game is None:
            game = create_new_game()
            game["room_id"] = room_input
            game["players"][player_choice] = True
            save_game(room_input, game)
            st.success(f"Rum {room_input} oprettet! Del ID'et med modstanderen.")
        else:
            game["players"][player_choice] = True
            save_game(room_input, game)
            st.success(f"Tilsluttet rum {room_input}")
        st.rerun()

if st.session_state.room_id:
    game = load_game(st.session_state.room_id)
    if game:
        player_id = st.session_state.player_id
        opponent_id = "p2" if player_id == "p1" else "p1"
        player = game[player_id]
        opponent = game[opponent_id]
        
        st.sidebar.header(f"Spiller: {player['name']}")
        st.sidebar.metric("Point", player["points"])
        st.sidebar.metric("Energy", player["energy"])
        st.sidebar.metric("Shields", player["shields"])
        st.sidebar.metric("Kort i deck", len(player["deck"]))
        st.sidebar.metric("Kort på hånd", len(player["hand"]))
        
        st.header(f"Runde {game['round']}/{game['max_rounds']} - {game['phase'].title()} Fase")
        st.subheader(f"Tur: {game['current_turn']}")
        
        if game["game_over"]:
            st.balloons()
            if game["winner"] == "draw":
                st.success("Uafgjort!")
            elif game["winner"] == player_id:
                st.success("Du vandt!")
            else:
                st.error("Du tabte!")
        elif game["current_turn"] != player_id:
            st.info("Venter på modstanderen...")
            time.sleep(2)
            st.rerun()
        else:
            if game["phase"] == "placement":
                st.subheader("Placer dine workers (maks 3)")
                available_spaces = [s for s in game["action_spaces"] if len(s["workers"]) < s["max_workers"] and s["id"] not in player["workers_placed"]]
                cols = st.columns(len(available_spaces))
                for idx, space in enumerate(available_spaces):
                    with cols[idx]:
                        st.markdown(f"**{space['name']}**")
                        st.caption(space['desc'])
                        if st.button(f"Placer her", key=f"place_{space['id']}") and len(player["workers_placed"]) < 3:
                            player["workers_placed"].append(space["id"])
                            space["workers"].append(player_id)
                            save_game(st.session_state.room_id, game)
                            st.rerun()
                if len(player["workers_placed"]) >= 3 or len(available_spaces) == 0:
                    if st.button("Færdig med placement -> Udfør actions"):
                        game["phase"] = "resolution"
                        msgs = resolve_actions(game, player_id)
                        game["log"].extend(msgs)
                        save_game(st.session_state.room_id, game)
                        st.rerun()
            elif game["phase"] == "resolution":
                st.subheader("Udfører actions...")
                for msg in game["log"][-5:]:
                    st.write(msg)
                if st.button("Afslut tur"):
                    next_turn(game)
                    save_game(st.session_state.room_id, game)
                    st.rerun()
        
        st.subheader("Markekdet")
        cols = st.columns(len(game["market"]))
        for idx, card in enumerate(game["market"]):
            with cols[idx]:
                st.markdown(f"**{card['name']}**")
                st.caption(f"Cost: {card['cost']} energy")
                if st.button(f"Køb", key=f"buy_{card['id']}") and game["phase"] == "placement" and card["id"] not in [c["id"] for c in player["hand"]]:
                    if player["energy"] >= card["cost"]:
                        player["energy"] -= card["cost"]
                        player["hand"].append(card["id"])
                        if card["type"] == "shield":
                            player["shields"] += 1
                        st.success(f"Købte {card['name']}!")
                        save_game(st.session_state.room_id, game)
                        st.rerun()
                    else:
                        st.error("Ikke nok energy!")
        
        st.subheader("Hånd (første 5 kort)")
        if player["hand"]:
            st.write(player["hand"][:5])
        
        st.subheader("Spil log")
        for msg in game["log"][-10:]:
            st.caption(msg)
else:
    st.info("Opret eller tilslut et rum for at starte spillet.")
    st.markdown("""
    ### Core Clash - Regler
    1. **Deck Building**: Start med 10 kort (5 drones, 5 energy). Køb bedre kort i markedet.
    2. **Worker Placement**: Placer op til 3 workers på 5 action spaces hver tur.
    3. **Push Your Luck**: 'Push Luck' space giver risiko - 30% chance for Glitch (-2 point).
    4. Spillet kører over 10 runder. Vinderen er den med flest point.
    """)
