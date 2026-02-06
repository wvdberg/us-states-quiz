#!/usr/bin/env python3
"""
US States and Capitals Quiz Game
A text-based quiz that tests knowledge of US states and their capital cities.
Supports questions by state name, capital name, or map image display.
"""

import random
import os
from difflib import SequenceMatcher

# Complete US States and Capitals data
US_STATES_CAPITALS = {
    "Alabama": "Montgomery",
    "Alaska": "Juneau",
    "Arizona": "Phoenix",
    "Arkansas": "Little Rock",
    "California": "Sacramento",
    "Colorado": "Denver",
    "Connecticut": "Hartford",
    "Delaware": "Dover",
    "Florida": "Tallahassee",
    "Georgia": "Atlanta",
    "Hawaii": "Honolulu",
    "Idaho": "Boise",
    "Illinois": "Springfield",
    "Indiana": "Indianapolis",
    "Iowa": "Des Moines",
    "Kansas": "Topeka",
    "Kentucky": "Frankfort",
    "Louisiana": "Baton Rouge",
    "Maine": "Augusta",
    "Maryland": "Annapolis",
    "Massachusetts": "Boston",
    "Michigan": "Lansing",
    "Minnesota": "Saint Paul",
    "Mississippi": "Jackson",
    "Missouri": "Jefferson City",
    "Montana": "Helena",
    "Nebraska": "Lincoln",
    "Nevada": "Carson City",
    "New Hampshire": "Concord",
    "New Jersey": "Trenton",
    "New Mexico": "Santa Fe",
    "New York": "Albany",
    "North Carolina": "Raleigh",
    "North Dakota": "Bismarck",
    "Ohio": "Columbus",
    "Oklahoma": "Oklahoma City",
    "Oregon": "Salem",
    "Pennsylvania": "Harrisburg",
    "Rhode Island": "Providence",
    "South Carolina": "Columbia",
    "South Dakota": "Pierre",
    "Tennessee": "Nashville",
    "Texas": "Austin",
    "Utah": "Salt Lake City",
    "Vermont": "Montpelier",
    "Virginia": "Richmond",
    "Washington": "Olympia",
    "West Virginia": "Charleston",
    "Wisconsin": "Madison",
    "Wyoming": "Cheyenne",
}

# Regional groupings of US states
REGIONS = {
    "east": {
        "name": "Eastern States",
        "states": [
            "Connecticut", "Delaware", "Maine", "Maryland", "Massachusetts",
            "New Hampshire", "New Jersey", "New York", "Pennsylvania",
            "Rhode Island", "Vermont", "Virginia", "West Virginia"
        ]
    },
    "west": {
        "name": "Western States",
        "states": [
            "Alaska", "Arizona", "California", "Colorado", "Hawaii",
            "Idaho", "Montana", "Nevada", "New Mexico", "Oregon",
            "Utah", "Washington", "Wyoming"
        ]
    },
    "midwest": {
        "name": "Midwestern States",
        "states": [
            "Illinois", "Indiana", "Iowa", "Kansas", "Michigan",
            "Minnesota", "Missouri", "Nebraska", "North Dakota",
            "Ohio", "South Dakota", "Wisconsin"
        ]
    },
    "south": {
        "name": "Southern States",
        "states": [
            "Alabama", "Arkansas", "Florida", "Georgia", "Kentucky",
            "Louisiana", "Mississippi", "North Carolina", "Oklahoma",
            "South Carolina", "Tennessee", "Texas"
        ]
    },
    "all": {
        "name": "All States",
        "states": list(US_STATES_CAPITALS.keys())
    }
}

# ASCII art representations for some states (simplified outlines)
STATE_ASCII_ART = {
    "Texas": """
           ___
          /   \\__
         /       \\
        |    TX   \\
        |          \\
         \\          |
          \\___     /
              \\___/
    """,
    "California": """
         ___
        /   \\
       |     |
       |  CA |
        \\    |
         \\   |
          \\__/
    """,
    "Florida": """
          ____
         |    |
         | FL  \\
          \\     |
           \\____|
              \\ 
               |
    """,
    "New York": """
         ____
        /    \\___
       |   NY    |
       |         /
        \\_______/
    """,
    "Alaska": """
        ___________
       /           \\
      |    AK      |
      |            |
       \\__________/
    """,
    "Hawaii": """
        o  o
         o  HI
        o o
    """,
    "Michigan": """
          ___
         /   \\
        |  MI |_
        |      |
         \\____/
    """,
    "Ohio": """
         ____
        |    \\
        | OH  |
        |     |
         \\___/
    """,
    "Pennsylvania": """
         __________
        |          |
        |    PA    |
        |__________|
    """,
    "Illinois": """
           __
          |  |
          |IL|
          |  |
          |__|
    """,
}


def calculate_similarity(str1: str, str2: str) -> float:
    """Calculate similarity ratio between two strings (case-insensitive)."""
    return SequenceMatcher(None, str1.lower(), str2.lower()).ratio()


def is_spelling_mistake(answer: str, correct: str) -> bool:
    """
    Check if the answer is a spelling mistake of the correct answer.
    Returns True if similarity is high enough to be considered a spelling error.
    """
    similarity = calculate_similarity(answer, correct)
    # Consider it a spelling mistake if > 70% similar but not exact
    return 0.7 < similarity < 1.0


def check_answer(user_answer: str, correct_answer: str) -> tuple[bool, bool, float]:
    """
    Check user's answer against correct answer.
    Returns: (is_correct, is_spelling_mistake, similarity_score)
    """
    user_clean = user_answer.strip()
    correct_clean = correct_answer.strip()
    
    # Exact match (case-insensitive)
    if user_clean.lower() == correct_clean.lower():
        return True, False, 1.0
    
    similarity = calculate_similarity(user_clean, correct_clean)
    
    # Check if it's a spelling mistake (similar but not exact)
    if similarity >= 0.7:
        return False, True, similarity
    
    return False, False, similarity


def display_state_map(state: str) -> bool:
    """Display ASCII art for a state if available. Returns True if displayed."""
    if state in STATE_ASCII_ART:
        print("\n" + "=" * 40)
        print("    STATE MAP:")
        print(STATE_ASCII_ART[state])
        print("=" * 40)
        return True
    return False


def print_header():
    """Print the game header."""
    print("\n" + "=" * 50)
    print("   🇺🇸  US STATES AND CAPITALS QUIZ  🇺🇸")
    print("=" * 50)
    print("\nWelcome to the quiz! Test your knowledge of")
    print("US states and their capital cities.")
    print("\nScoring:")
    print("  - Correct answer: 1 point")
    print("  - Spelling mistake: 0.5 points")
    print("  - Wrong answer: 0 points")
    print("-" * 50)


def print_result(is_correct: bool, is_spelling: bool, state: str, capital: str):
    """Print the result of an answer."""
    print(f"\n→ Correct answer: {capital}, {state}")
    
    if is_correct:
        print("✓ CORRECT! +1 point")
    elif is_spelling:
        print("~ CLOSE! Spelling mistake - +0.5 points")
    else:
        print("✗ WRONG! +0 points")


def run_quiz(num_questions: int = 10, region: str = "all"):
    """Run the quiz game."""
    print_header()
    
    # Prepare questions based on region
    region_data = REGIONS.get(region, REGIONS["all"])
    states_list = region_data["states"]
    region_name = region_data["name"]
    
    print(f"Region: {region_name} ({len(states_list)} states)")
    print("-" * 50)
    
    if num_questions > len(states_list):
        num_questions = len(states_list)
    
    selected_states = random.sample(states_list, num_questions)
    
    score = 0.0
    question_num = 0
    
    for state in selected_states:
        capital = US_STATES_CAPITALS[state]
        question_num += 1
        
        print(f"\n{'─' * 50}")
        print(f"Question {question_num} of {num_questions}")
        print(f"{'─' * 50}")
        
        # Randomly choose question type
        # 0: Given state, ask for capital
        # 1: Given capital, ask for state
        # 2: Given map (if available), ask for both
        question_type = random.choice([0, 1, 2])
        
        # If map not available for this state, fall back to random 0 or 1
        if question_type == 2 and state not in STATE_ASCII_ART:
            question_type = random.choice([0, 1])
        
        if question_type == 0:
            # Given state, ask for capital
            print(f"\nWhat is the capital of {state}?")
            user_answer = input("Your answer: ").strip()
            
            is_correct, is_spelling, _ = check_answer(user_answer, capital)
            print_result(is_correct, is_spelling, state, capital)
            
            if is_correct:
                score += 1.0
            elif is_spelling:
                score += 0.5
                
        elif question_type == 1:
            # Given capital, ask for state
            print(f"\n{capital} is the capital of which state?")
            user_answer = input("Your answer: ").strip()
            
            is_correct, is_spelling, _ = check_answer(user_answer, state)
            print_result(is_correct, is_spelling, state, capital)
            
            if is_correct:
                score += 1.0
            elif is_spelling:
                score += 0.5
                
        else:
            # Given map, ask for state and capital
            display_state_map(state)
            print("\nLook at the map above.")
            print("What state is this, and what is its capital?")
            
            state_answer = input("State name: ").strip()
            capital_answer = input("Capital city: ").strip()
            
            state_correct, state_spelling, _ = check_answer(state_answer, state)
            capital_correct, capital_spelling, _ = check_answer(capital_answer, capital)
            
            print_result(state_correct and capital_correct, 
                        state_spelling or capital_spelling, 
                        state, capital)
            
            # Calculate partial scores for map questions
            state_score = 0.5 if state_correct else (0.25 if state_spelling else 0)
            capital_score = 0.5 if capital_correct else (0.25 if capital_spelling else 0)
            score += state_score + capital_score
            
            # Show individual feedback
            if state_correct:
                print("  State: ✓ Correct!")
            elif state_spelling:
                print("  State: ~ Close (spelling)")
            else:
                print("  State: ✗ Wrong")
                
            if capital_correct:
                print("  Capital: ✓ Correct!")
            elif capital_spelling:
                print("  Capital: ~ Close (spelling)")
            else:
                print("  Capital: ✗ Wrong")
    
    # Final results
    print("\n" + "=" * 50)
    print("           QUIZ COMPLETE!")
    print("=" * 50)
    print(f"\nFinal Score: {score:.1f} / {num_questions}")
    percentage = (score / num_questions) * 100
    print(f"Percentage: {percentage:.1f}%")
    
    # Grade feedback
    if percentage >= 90:
        print("\n🌟 EXCELLENT! You're a geography master!")
    elif percentage >= 70:
        print("\n👍 GREAT JOB! You know your states well!")
    elif percentage >= 50:
        print("\n📚 GOOD EFFORT! Keep studying!")
    else:
        print("\n💪 KEEP PRACTICING! You'll get better!")
    
    print("\n" + "=" * 50)
    return score, num_questions


def select_region() -> str:
    """Let the user select a region to quiz on."""
    print("\n" + "-" * 50)
    print("Select a region:")
    print("  1. All States (50)")
    print("  2. Eastern States (13)")
    print("  3. Western States (13)")
    print("  4. Midwestern States (12)")
    print("  5. Southern States (12)")
    
    choice = input("\nEnter region (1-5): ").strip()
    
    region_map = {
        "1": "all",
        "2": "east",
        "3": "west",
        "4": "midwest",
        "5": "south"
    }
    
    return region_map.get(choice, "all")


def main():
    """Main entry point for the quiz."""
    while True:
        print("\n" + "=" * 50)
        print("   US STATES AND CAPITALS QUIZ")
        print("=" * 50)
        print("\nOptions:")
        print("  1. Quick Quiz (5 questions)")
        print("  2. Standard Quiz (10 questions)")
        print("  3. Full Quiz (all states in region)")
        print("  4. Custom Quiz")
        print("  5. Exit")
        
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == "1":
            region = select_region()
            run_quiz(5, region)
        elif choice == "2":
            region = select_region()
            run_quiz(10, region)
        elif choice == "3":
            region = select_region()
            max_questions = len(REGIONS[region]["states"])
            run_quiz(max_questions, region)
        elif choice == "4":
            region = select_region()
            max_questions = len(REGIONS[region]["states"])
            try:
                num = int(input(f"How many questions? (1-{max_questions}): "))
                num = max(1, min(max_questions, num))
                run_quiz(num, region)
            except ValueError:
                print("Invalid number. Using 10 questions.")
                run_quiz(min(10, max_questions), region)
        elif choice == "5":
            print("\nThanks for playing! Goodbye! 👋\n")
            break
        else:
            print("Invalid choice. Please try again.")
        
        play_again = input("\nPlay again? (y/n): ").strip().lower()
        if play_again != 'y':
            print("\nThanks for playing! Goodbye! 👋\n")
            break


if __name__ == "__main__":
    main()
