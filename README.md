# Core Clash

Et abstrakt 2-spiller brætspil kombinerende Deck Building, Worker Placement og Push Your Luck mekanikker.

## Spilregler

### Mål
Vind flest point over 10 runder ved at bruge dine workers, kort og lidt risikovillighed.

### Opsætning
- Hver spiller starter med et deck på 10 kort: 5 Drones (3 point) og 5 Energy (valuta).
- Spillere har 3 workers til rådighed pr. runde.
- Der er 5 action spaces på bordet.

### Action Spaces
1. **Draw**: Træk 2 kort til din hånd.
2. **Buy**: Køb et kort fra markedet (koster energy).
3. **Convert**: Byt 2 energy til 1 point.
4. **Push Luck**: Risiko-space. 30% chance for Glitch (-2 point), ellers træk 1 kort. Shields beskytter mod Glitch.
5. **Rest**: Få 1 point sikkert.

### Kort i markedet
- **Power Drone** (3 energy): Giver 3 point ved spilafslutning.
- **Super Energy** (2 energy): Giver 2 energy når spillet.
- **Shield** (2 energy): Beskytter mod 1 Glitch.
- **Mega Drone** (5 energy): Giver 5 point ved spilafslutning.

### Tur struktur
1. **Placement**: Placer op til 3 workers på forskellige action spaces.
2. **Resolution**: Dine actions udføres automatisk.
3. Når begge spillere har taget deres tur, starter en ny runde.

### Multiplayer
Spillet bruger fælles Room ID. Del ID'et med din modstander. Spillet opdateres hvert 2. sekund.

## Installation

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy til Streamlit Cloud
1. Push til GitHub.
2. Gå til [share.streamlit.io](https://share.streamlit.io).
3. Vælg repoet og `app.py` som main file.
4. Del linket med din modstander.

## Teknisk
- Skrevet i Python med Streamlit.
- State gemmes i JSON filer pr. rum i `game_data/` mappen.
- Real-time opdatering via polling (2 sekunder).
