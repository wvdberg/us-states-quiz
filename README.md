# US States & Capitals Quiz

A fun quiz game to learn all 50 US states and their capital cities. Features both a text-based version and a graphical version with maps and sound effects.

## Quick Start

```bash
# 1. Clone the repo
git clone https://github.com/wvdberg/us-states-quiz.git
cd us-states-quiz

# 2. Set up Python environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 3. Run the GUI version
python3 us_states_quiz_gui.py

# Or run the text-based version
python3 us_states_quiz.py
```

## Features

- **50 US States** - Complete coverage of all states and capitals
- **Three Question Types:**
  - Given state name → guess the capital
  - Given capital → guess the state
  - Given map → guess both state and capital
- **Regional Filtering** - Practice by region (East, West, Midwest, South)
- **Smart Scoring:**
  - Correct answer: 1 point
  - Spelling mistake (close enough): 0.5 points
  - Wrong answer: 0 points
- **Crunchy Sound Effects** - Minecraft-style 8-bit sounds
- **Animated Splash Screen**

## Requirements

- Python 3.10+
- macOS, Linux, or Windows

## Screenshots

The GUI version includes:
- Animated splash screen with twinkling stars
- Interactive map questions showing highlighted states
- Progress tracking and score display
- Satisfying crunchy sound feedback

## File Structure

```
us-states-quiz/
├── us_states_quiz_gui.py   # Graphical version (recommended)
├── us_states_quiz.py       # Text-based version
├── run_quiz.sh             # Quick launcher script
├── requirements.txt        # Python dependencies
├── state_images/           # Generated state map images
└── README.md
```

## License

MIT - Feel free to use and modify!

---
Made by Dad 🇺🇸
