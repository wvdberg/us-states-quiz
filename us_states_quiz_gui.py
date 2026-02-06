#!/usr/bin/env python3
"""
US States and Capitals Quiz - Graphical Version
A GUI-based quiz with real state map images.

Created with love by a beautiful father figure for Teddy.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import random
import os
import urllib.request
import io
import math
from difflib import SequenceMatcher
from pathlib import Path

# Initialize pygame for sound (optional - gracefully handle if unavailable)
try:
    import pygame
    pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
    SOUND_ENABLED = True
except Exception:
    SOUND_ENABLED = False

# Get the script directory for storing images and sounds
SCRIPT_DIR = Path(__file__).parent
IMAGES_DIR = SCRIPT_DIR / "state_images"
SOUNDS_DIR = SCRIPT_DIR / "sounds"


class SoundManager:
    """Manages crunchy 8-bit sound effects for the quiz (Minecraft style)."""
    
    def __init__(self):
        self.enabled = SOUND_ENABLED
        self.sounds = {}
        if self.enabled:
            self._generate_sounds()
    
    def _generate_sounds(self):
        """Generate crunchy 8-bit sound effects."""
        try:
            import numpy as np
            SOUNDS_DIR.mkdir(exist_ok=True)
            
            # Correct answer - happy crunchy munch sequence (ascending)
            self._create_crunch_sound("correct", num_crunches=4, 
                                      base_freq=400, freq_direction=1.2, volume=0.5)
            
            # Wrong answer - sad low crunch (descending) 
            self._create_crunch_sound("wrong", num_crunches=2,
                                      base_freq=200, freq_direction=0.7, volume=0.4)
            
            # Partial credit - medium crunch
            self._create_crunch_sound("partial", num_crunches=3,
                                      base_freq=300, freq_direction=1.0, volume=0.45)
            
            # Click - single quick crunch
            self._create_crunch_sound("click", num_crunches=1,
                                      base_freq=600, freq_direction=1.0, volume=0.3)
            
            # Start - excited crunchy fanfare
            self._create_crunch_sound("start", num_crunches=5,
                                      base_freq=350, freq_direction=1.25, volume=0.5)
            
            # Victory - big celebration crunch fest
            self._create_crunch_sound("victory", num_crunches=8,
                                      base_freq=300, freq_direction=1.15, volume=0.55)
            
        except ImportError:
            self.enabled = False
    
    def _create_crunch_sound(self, name: str, num_crunches: int, 
                             base_freq: float, freq_direction: float, volume: float):
        """Create a crunchy Minecraft-style eating sound."""
        try:
            import numpy as np
            sample_rate = 22050
            crunch_duration = 0.06  # Each crunch is short
            gap_duration = 0.03    # Small gap between crunches
            
            total_duration = num_crunches * (crunch_duration + gap_duration)
            total_samples = int(sample_rate * total_duration)
            sound_array = np.zeros(total_samples, dtype=np.float32)
            
            current_freq = base_freq
            
            for i in range(num_crunches):
                start_sample = int(i * (crunch_duration + gap_duration) * sample_rate)
                crunch_samples = int(crunch_duration * sample_rate)
                end_sample = start_sample + crunch_samples
                
                if end_sample > total_samples:
                    break
                
                t = np.linspace(0, crunch_duration, crunch_samples, False)
                
                # Base square wave (8-bit style)
                square = np.sign(np.sin(2 * np.pi * current_freq * t))
                
                # Add noise for crunch texture
                noise = np.random.uniform(-1, 1, crunch_samples)
                
                # Filtered noise (more like real crunch)
                noise_filtered = np.convolve(noise, np.ones(5)/5, mode='same')
                
                # Mix square wave with noise
                crunch = 0.4 * square + 0.6 * noise_filtered
                
                # Sharp attack, quick decay envelope (punchy crunch)
                attack = np.minimum(t * 50, 1.0)  # Fast attack
                decay = np.exp(-t * 25)  # Quick decay
                envelope = attack * decay
                
                # Add some pitch wobble for organic feel
                wobble = 1.0 + 0.1 * np.sin(2 * np.pi * 15 * t)
                
                # Apply envelope
                crunch = crunch * envelope * wobble
                
                # Bit crush effect (quantize to fewer levels for 8-bit feel)
                bit_depth = 16  # Fewer levels = more crunchy
                crunch = np.round(crunch * bit_depth) / bit_depth
                
                sound_array[start_sample:end_sample] = crunch
                
                # Adjust frequency for next crunch
                current_freq *= freq_direction
                # Add randomness
                current_freq *= np.random.uniform(0.95, 1.05)
            
            # Normalize and convert to int16
            sound_array = sound_array / np.max(np.abs(sound_array) + 0.001)
            sound_array = (sound_array * 32767 * volume).astype(np.int16)
            
            # Create stereo
            stereo = np.column_stack((sound_array, sound_array))
            sound = pygame.sndarray.make_sound(stereo)
            self.sounds[name] = sound
            
        except Exception as e:
            pass
    
    def play(self, sound_name: str):
        """Play a sound effect."""
        if self.enabled and sound_name in self.sounds:
            try:
                self.sounds[sound_name].play()
            except Exception:
                pass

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

# Regional groupings
REGIONS = {
    "all": {"name": "All States", "states": list(US_STATES_CAPITALS.keys())},
    "east": {
        "name": "Eastern States",
        "states": ["Connecticut", "Delaware", "Maine", "Maryland", "Massachusetts",
                   "New Hampshire", "New Jersey", "New York", "Pennsylvania",
                   "Rhode Island", "Vermont", "Virginia", "West Virginia"]
    },
    "west": {
        "name": "Western States",
        "states": ["Alaska", "Arizona", "California", "Colorado", "Hawaii",
                   "Idaho", "Montana", "Nevada", "New Mexico", "Oregon",
                   "Utah", "Washington", "Wyoming"]
    },
    "midwest": {
        "name": "Midwestern States",
        "states": ["Illinois", "Indiana", "Iowa", "Kansas", "Michigan",
                   "Minnesota", "Missouri", "Nebraska", "North Dakota",
                   "Ohio", "South Dakota", "Wisconsin"]
    },
    "south": {
        "name": "Southern States",
        "states": ["Alabama", "Arkansas", "Florida", "Georgia", "Kentucky",
                   "Louisiana", "Mississippi", "North Carolina", "Oklahoma",
                   "South Carolina", "Tennessee", "Texas"]
    },
}

# State abbreviations for Wikipedia URLs
STATE_ABBREV = {
    "Alabama": "AL", "Alaska": "AK", "Arizona": "AZ", "Arkansas": "AR",
    "California": "CA", "Colorado": "CO", "Connecticut": "CT", "Delaware": "DE",
    "Florida": "FL", "Georgia": "GA", "Hawaii": "HI", "Idaho": "ID",
    "Illinois": "IL", "Indiana": "IN", "Iowa": "IA", "Kansas": "KS",
    "Kentucky": "KY", "Louisiana": "LA", "Maine": "ME", "Maryland": "MD",
    "Massachusetts": "MA", "Michigan": "MI", "Minnesota": "MN", "Mississippi": "MS",
    "Missouri": "MO", "Montana": "MT", "Nebraska": "NE", "Nevada": "NV",
    "New Hampshire": "NH", "New Jersey": "NJ", "New Mexico": "NM", "New York": "NY",
    "North Carolina": "NC", "North Dakota": "ND", "Ohio": "OH", "Oklahoma": "OK",
    "Oregon": "OR", "Pennsylvania": "PA", "Rhode Island": "RI", "South Carolina": "SC",
    "South Dakota": "SD", "Tennessee": "TN", "Texas": "TX", "Utah": "UT",
    "Vermont": "VT", "Virginia": "VA", "Washington": "WA", "West Virginia": "WV",
    "Wisconsin": "WI", "Wyoming": "WY"
}


def calculate_similarity(str1: str, str2: str) -> float:
    """Calculate similarity ratio between two strings."""
    return SequenceMatcher(None, str1.lower().strip(), str2.lower().strip()).ratio()


def check_answer(user_answer: str, correct_answer: str) -> tuple[bool, bool, float]:
    """Check user's answer. Returns (is_correct, is_spelling_mistake, similarity)."""
    user_clean = user_answer.strip()
    correct_clean = correct_answer.strip()
    
    if user_clean.lower() == correct_clean.lower():
        return True, False, 1.0
    
    similarity = calculate_similarity(user_clean, correct_clean)
    if similarity >= 0.7:
        return False, True, similarity
    
    return False, False, similarity


def get_state_image(state: str) -> Path | None:
    """Get the state map image from the local images directory."""
    safe_name = state.replace(" ", "_")
    image_path = IMAGES_DIR / f"{safe_name}.png"
    
    if image_path.exists():
        return image_path
    
    # If image doesn't exist, generate it
    try:
        generate_state_image(state)
        if image_path.exists():
            return image_path
    except Exception:
        pass
    
    return None


def generate_state_image(state: str):
    """Generate a state locator map image."""
    from PIL import Image, ImageDraw, ImageFont
    
    IMAGES_DIR.mkdir(exist_ok=True)
    
    # State positions on US map (normalized 0-1)
    STATE_POSITIONS = {
        "Alabama": (0.70, 0.68), "Alaska": (0.15, 0.85), "Arizona": (0.25, 0.62),
        "Arkansas": (0.58, 0.60), "California": (0.12, 0.52), "Colorado": (0.35, 0.50),
        "Connecticut": (0.90, 0.35), "Delaware": (0.88, 0.42), "Florida": (0.78, 0.82),
        "Georgia": (0.75, 0.68), "Hawaii": (0.28, 0.90), "Idaho": (0.22, 0.30),
        "Illinois": (0.62, 0.45), "Indiana": (0.68, 0.45), "Iowa": (0.55, 0.38),
        "Kansas": (0.48, 0.52), "Kentucky": (0.72, 0.52), "Louisiana": (0.58, 0.75),
        "Maine": (0.95, 0.18), "Maryland": (0.85, 0.42), "Massachusetts": (0.92, 0.32),
        "Michigan": (0.68, 0.32), "Minnesota": (0.55, 0.25), "Mississippi": (0.65, 0.70),
        "Missouri": (0.58, 0.52), "Montana": (0.28, 0.22), "Nebraska": (0.45, 0.40),
        "Nevada": (0.18, 0.45), "New Hampshire": (0.92, 0.25), "New Jersey": (0.88, 0.38),
        "New Mexico": (0.32, 0.62), "New York": (0.85, 0.30), "North Carolina": (0.82, 0.55),
        "North Dakota": (0.45, 0.22), "Ohio": (0.75, 0.42), "Oklahoma": (0.48, 0.60),
        "Oregon": (0.12, 0.28), "Pennsylvania": (0.82, 0.38), "Rhode Island": (0.93, 0.34),
        "South Carolina": (0.80, 0.62), "South Dakota": (0.45, 0.30), "Tennessee": (0.70, 0.58),
        "Texas": (0.45, 0.72), "Utah": (0.25, 0.48), "Vermont": (0.90, 0.22),
        "Virginia": (0.82, 0.48), "Washington": (0.15, 0.18), "West Virginia": (0.78, 0.45),
        "Wisconsin": (0.62, 0.30), "Wyoming": (0.32, 0.35),
    }
    
    x_pos, y_pos = STATE_POSITIONS.get(state, (0.5, 0.5))
    safe_name = state.replace(" ", "_")
    image_path = IMAGES_DIR / f"{safe_name}.png"
    
    width, height = 400, 280
    img = Image.new('RGB', (width, height), '#1a365d')
    draw = ImageDraw.Draw(img)
    
    # Draw simplified US shape
    us_points = [
        (40, 80), (60, 60), (100, 50), (140, 45), (180, 50),
        (220, 45), (260, 50), (300, 55), (340, 70), (360, 90),
        (355, 110), (360, 130), (350, 150), (355, 170), (340, 190),
        (310, 200), (280, 195), (250, 210), (220, 200), (200, 210),
        (170, 200), (140, 210), (110, 200), (80, 190), (50, 180),
        (35, 150), (30, 120), (35, 100)
    ]
    draw.polygon(us_points, fill='#2d5a87', outline='#4a90c2')
    
    # Alaska and Hawaii
    draw.polygon([(20, 220), (60, 210), (70, 230), (50, 250), (25, 245)], 
                 fill='#2d5a87', outline='#4a90c2')
    for hx, hy in [(90, 240), (100, 245), (110, 240), (115, 250)]:
        draw.ellipse([hx-3, hy-3, hx+3, hy+3], fill='#2d5a87', outline='#4a90c2')
    
    # Highlight target state
    state_x = int(x_pos * (width - 80) + 30)
    state_y = int(y_pos * (height - 80) + 30)
    
    for radius in range(25, 5, -5):
        draw.ellipse([state_x - radius, state_y - radius, 
                      state_x + radius, state_y + radius], fill='#ff6b6b')
    draw.ellipse([state_x - 15, state_y - 15, state_x + 15, state_y + 15],
                 fill='#e74c3c', outline='#ffffff', width=3)
    
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 16)
        title_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 14)
    except:
        font = ImageFont.load_default()
        title_font = font
    
    draw.text((state_x, state_y), "?", fill='white', font=font, anchor='mm')
    draw.text((width // 2, 15), "Which state is highlighted?", 
              fill='#ffffff', font=title_font, anchor='mt')
    
    img.save(image_path, 'PNG')


class QuizApp:
    def __init__(self, root):
        self.root = root
        self.root.title("US States & Capitals Quiz")
        self.root.geometry("800x700")
        self.root.configure(bg="#1a1a2e")
        
        # Initialize sound manager
        self.sound = SoundManager()
        
        # Quiz state
        self.score = 0.0
        self.question_num = 0
        self.total_questions = 10
        self.current_state = ""
        self.current_capital = ""
        self.question_type = 0
        self.states_list = []
        self.region = "all"
        
        # Animation state
        self.animation_id = None
        
        # Image cache
        self.current_image = None
        
        # Create main container
        self.main_frame = tk.Frame(root, bg="#1a1a2e")
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Show splash screen first
        self.show_splash()
    
    def show_splash(self):
        """Show animated splash screen."""
        self.clear_frame()
        self.root.configure(bg="#1a1a2e")
        self.main_frame.configure(bg="#1a1a2e")
        
        # Canvas for animated background
        self.splash_canvas = tk.Canvas(self.main_frame, width=760, height=640, 
                                       bg="#1a1a2e", highlightthickness=0)
        self.splash_canvas.pack(fill=tk.BOTH, expand=True)
        
        # Draw animated stars
        self.stars = []
        for _ in range(50):
            x = random.randint(0, 760)
            y = random.randint(0, 640)
            size = random.randint(1, 3)
            star = self.splash_canvas.create_oval(x, y, x+size, y+size, 
                                                   fill="#ffffff", outline="")
            self.stars.append((star, random.random() * 0.1))
        
        # Main title with glow effect
        self.splash_canvas.create_text(380, 120, text="🇺🇸", font=("Arial", 60), fill="#ffffff")
        
        self.splash_canvas.create_text(380, 200, text="TEDDY'S", 
                                       font=("Helvetica", 48, "bold"), fill="#e94560")
        self.splash_canvas.create_text(380, 270, text="US STATES & CAPITALS", 
                                       font=("Helvetica", 28, "bold"), fill="#ffffff")
        self.splash_canvas.create_text(380, 320, text="QUIZ ADVENTURE", 
                                       font=("Helvetica", 24, "bold"), fill="#0f3460")
        
        # Decorative line
        self.splash_canvas.create_line(180, 360, 580, 360, fill="#e94560", width=3)
        
        # Creator credit
        self.splash_canvas.create_text(380, 440, 
            text="Made by Dad",
            font=("Helvetica", 16), fill="#a0a0a0")
        
        # Version and date
        self.splash_canvas.create_text(380, 540, 
            text="🌟 Learn all 50 states and capitals! 🌟",
            font=("Helvetica", 12), fill="#16c79a")
        
        # Start button
        start_btn = tk.Button(self.main_frame, text="🚀 START ADVENTURE 🚀", 
                             font=("Helvetica", 18, "bold"),
                             bg="#ff2d55", fg="white", padx=40, pady=15,
                             command=self.transition_to_menu, cursor="hand2",
                             activebackground="#ff5277", relief="raised", bd=3)
        self.splash_canvas.create_window(380, 600, window=start_btn)
        
        # Start star animation
        self.animate_stars()
    
    def animate_stars(self):
        """Animate twinkling stars on splash screen."""
        try:
            for star, speed in self.stars:
                # Get current position
                coords = self.splash_canvas.coords(star)
                if coords:
                    # Random twinkle
                    if random.random() < 0.1:
                        color = random.choice(["#ffffff", "#ffffaa", "#aaaaff", "#ffaaff"])
                        self.splash_canvas.itemconfig(star, fill=color)
            
            # Continue animation
            self.animation_id = self.root.after(100, self.animate_stars)
        except tk.TclError:
            pass  # Canvas destroyed
    
    def transition_to_menu(self):
        """Transition from splash to menu with sound."""
        if self.animation_id:
            self.root.after_cancel(self.animation_id)
            self.animation_id = None
        self.sound.play("start")
        self.root.configure(bg="#2c3e50")
        self.main_frame.configure(bg="#2c3e50")
        self.show_menu()
    
    def clear_frame(self):
        """Clear all widgets from main frame."""
        for widget in self.main_frame.winfo_children():
            widget.destroy()
    
    def show_menu(self):
        """Show the main menu."""
        self.clear_frame()
        
        # Title
        title = tk.Label(self.main_frame, text="🇺🇸 US States & Capitals Quiz 🇺🇸",
                        font=("Helvetica", 28, "bold"), fg="#ecf0f1", bg="#2c3e50")
        title.pack(pady=30)
        
        # Subtitle
        subtitle = tk.Label(self.main_frame, text="Test your geography knowledge!",
                           font=("Helvetica", 14), fg="#bdc3c7", bg="#2c3e50")
        subtitle.pack(pady=10)
        
        # Region selection
        region_frame = tk.Frame(self.main_frame, bg="#2c3e50")
        region_frame.pack(pady=20)
        
        tk.Label(region_frame, text="Select Region:", font=("Helvetica", 12, "bold"),
                fg="#ecf0f1", bg="#2c3e50").pack()
        
        self.region_var = tk.StringVar(value="all")
        regions = [("All States (50)", "all"), ("Eastern (13)", "east"),
                   ("Western (13)", "west"), ("Midwestern (12)", "midwest"),
                   ("Southern (12)", "south")]
        
        for text, value in regions:
            rb = tk.Radiobutton(region_frame, text=text, variable=self.region_var,
                               value=value, font=("Helvetica", 11), fg="#ecf0f1",
                               bg="#2c3e50", selectcolor="#34495e", activebackground="#2c3e50")
            rb.pack(anchor=tk.W, padx=20)
        
        # Question count
        count_frame = tk.Frame(self.main_frame, bg="#2c3e50")
        count_frame.pack(pady=20)
        
        tk.Label(count_frame, text="Number of Questions:", font=("Helvetica", 12, "bold"),
                fg="#ecf0f1", bg="#2c3e50").pack()
        
        self.question_count = tk.Scale(count_frame, from_=5, to=50, orient=tk.HORIZONTAL,
                                       length=300, font=("Helvetica", 10), fg="#ecf0f1",
                                       bg="#34495e", troughcolor="#7f8c8d", highlightthickness=0)
        self.question_count.set(10)
        self.question_count.pack(pady=10)
        
        # Buttons
        button_frame = tk.Frame(self.main_frame, bg="#2c3e50")
        button_frame.pack(pady=30)
        
        start_btn = tk.Button(button_frame, text="START QUIZ", font=("Helvetica", 16, "bold"),
                             bg="#00d26a", fg="white", padx=40, pady=15,
                             command=self.start_quiz, cursor="hand2",
                             activebackground="#00ff7f", relief="raised", bd=3)
        start_btn.pack(pady=10)
        
        quit_btn = tk.Button(button_frame, text="QUIT", font=("Helvetica", 12),
                            bg="#ff3b30", fg="white", padx=30, pady=8,
                            command=self.root.quit, cursor="hand2",
                            activebackground="#ff6961", relief="raised", bd=2)
        quit_btn.pack(pady=10)
        
        # Scoring info
        info = tk.Label(self.main_frame, text="Scoring: Correct = 1pt | Spelling mistake = 0.5pt | Wrong = 0pt",
                       font=("Helvetica", 10), fg="#95a5a6", bg="#2c3e50")
        info.pack(pady=20)
    
    def start_quiz(self):
        """Initialize and start a new quiz."""
        self.sound.play("click")
        self.region = self.region_var.get()
        self.states_list = REGIONS[self.region]["states"].copy()
        random.shuffle(self.states_list)
        
        max_q = len(self.states_list)
        self.total_questions = min(self.question_count.get(), max_q)
        self.states_list = self.states_list[:self.total_questions]
        
        self.score = 0.0
        self.question_num = 0
        
        self.next_question()
    
    def next_question(self):
        """Display the next question."""
        if self.question_num >= self.total_questions:
            self.show_results()
            return
        
        self.clear_frame()
        
        # Get current state/capital
        self.current_state = self.states_list[self.question_num]
        self.current_capital = US_STATES_CAPITALS[self.current_state]
        self.question_num += 1
        
        # Random question type: 0=state->capital, 1=capital->state, 2=map->both
        self.question_type = random.choice([0, 1, 2])
        
        # Header with progress
        header_frame = tk.Frame(self.main_frame, bg="#2c3e50")
        header_frame.pack(fill=tk.X, pady=10)
        
        progress_text = f"Question {self.question_num} of {self.total_questions}"
        progress = tk.Label(header_frame, text=progress_text, font=("Helvetica", 14, "bold"),
                           fg="#3498db", bg="#2c3e50")
        progress.pack(side=tk.LEFT)
        
        score_text = f"Score: {self.score:.1f}"
        score_label = tk.Label(header_frame, text=score_text, font=("Helvetica", 14, "bold"),
                              fg="#f39c12", bg="#2c3e50")
        score_label.pack(side=tk.RIGHT)
        
        # Progress bar
        progress_pct = (self.question_num - 1) / self.total_questions
        progress_bar = ttk.Progressbar(self.main_frame, length=400, mode='determinate', value=progress_pct * 100)
        progress_bar.pack(pady=10)
        
        if self.question_type == 2:
            self.show_map_question()
        elif self.question_type == 0:
            self.show_state_question()
        else:
            self.show_capital_question()
    
    def show_state_question(self):
        """Show a 'What is the capital of X?' question."""
        question = tk.Label(self.main_frame, text=f"What is the capital of\n{self.current_state}?",
                           font=("Helvetica", 24, "bold"), fg="#ecf0f1", bg="#2c3e50")
        question.pack(pady=40)
        
        # Answer entry
        self.answer_entry = tk.Entry(self.main_frame, font=("Helvetica", 18), width=25,
                                     justify=tk.CENTER)
        self.answer_entry.pack(pady=20)
        self.answer_entry.focus()
        self.answer_entry.bind('<Return>', lambda e: self.submit_capital_answer())
        
        # Submit button
        submit_btn = tk.Button(self.main_frame, text="SUBMIT", font=("Helvetica", 14, "bold"),
                              bg="#007aff", fg="white", padx=30, pady=10,
                              command=self.submit_capital_answer, cursor="hand2",
                              activebackground="#4da3ff", relief="raised", bd=3)
        submit_btn.pack(pady=20)
    
    def show_capital_question(self):
        """Show a 'X is the capital of which state?' question."""
        question = tk.Label(self.main_frame, text=f"{self.current_capital}\nis the capital of which state?",
                           font=("Helvetica", 24, "bold"), fg="#ecf0f1", bg="#2c3e50")
        question.pack(pady=40)
        
        # Answer entry
        self.answer_entry = tk.Entry(self.main_frame, font=("Helvetica", 18), width=25,
                                     justify=tk.CENTER)
        self.answer_entry.pack(pady=20)
        self.answer_entry.focus()
        self.answer_entry.bind('<Return>', lambda e: self.submit_state_answer())
        
        # Submit button
        submit_btn = tk.Button(self.main_frame, text="SUBMIT", font=("Helvetica", 14, "bold"),
                              bg="#007aff", fg="white", padx=30, pady=10,
                              command=self.submit_state_answer, cursor="hand2",
                              activebackground="#4da3ff", relief="raised", bd=3)
        submit_btn.pack(pady=20)
    
    def show_map_question(self):
        """Show a map-based question."""
        question = tk.Label(self.main_frame, text="Identify this state and its capital:",
                           font=("Helvetica", 20, "bold"), fg="#ecf0f1", bg="#2c3e50")
        question.pack(pady=10)
        
        # Load state image
        image_path = get_state_image(self.current_state)
        
        # Image display area
        image_frame = tk.Frame(self.main_frame, bg="#34495e", width=420, height=300)
        image_frame.pack(pady=15)
        image_frame.pack_propagate(False)
        
        if image_path and image_path.exists():
            try:
                img = Image.open(image_path)
                img.thumbnail((400, 280), Image.Resampling.LANCZOS)
                self.current_image = ImageTk.PhotoImage(img)
                img_label = tk.Label(image_frame, image=self.current_image, bg="#34495e")
                img_label.pack(expand=True)
            except Exception as e:
                self.show_map_placeholder(image_frame)
        else:
            self.show_map_placeholder(image_frame)
        
        # Answer entries
        entry_frame = tk.Frame(self.main_frame, bg="#2c3e50")
        entry_frame.pack(pady=15)
        
        tk.Label(entry_frame, text="State:", font=("Helvetica", 14), fg="#ecf0f1", bg="#2c3e50").grid(row=0, column=0, padx=10, pady=5)
        self.state_entry = tk.Entry(entry_frame, font=("Helvetica", 16), width=20)
        self.state_entry.grid(row=0, column=1, padx=10, pady=5)
        
        tk.Label(entry_frame, text="Capital:", font=("Helvetica", 14), fg="#ecf0f1", bg="#2c3e50").grid(row=1, column=0, padx=10, pady=5)
        self.capital_entry = tk.Entry(entry_frame, font=("Helvetica", 16), width=20)
        self.capital_entry.grid(row=1, column=1, padx=10, pady=5)
        
        self.state_entry.focus()
        self.capital_entry.bind('<Return>', lambda e: self.submit_map_answer())
        
        # Submit button
        submit_btn = tk.Button(self.main_frame, text="SUBMIT", font=("Helvetica", 14, "bold"),
                              bg="#007aff", fg="white", padx=30, pady=10,
                              command=self.submit_map_answer, cursor="hand2",
                              activebackground="#4da3ff", relief="raised", bd=3)
        submit_btn.pack(pady=10)
    
    def show_map_placeholder(self, frame):
        """Show placeholder when map not available."""
        placeholder = tk.Label(frame, text="🗺️\n[Map Loading...]\nHint: Think about this state!",
                              font=("Helvetica", 16), fg="#bdc3c7", bg="#34495e")
        placeholder.pack(expand=True)
    
    def submit_capital_answer(self):
        """Check the capital answer."""
        self.sound.play("click")
        user_answer = self.answer_entry.get()
        is_correct, is_spelling, _ = check_answer(user_answer, self.current_capital)
        
        points = 1.0 if is_correct else (0.5 if is_spelling else 0)
        self.score += points
        
        self.root.after(150, lambda: self.show_feedback(is_correct, is_spelling, points))
    
    def submit_state_answer(self):
        """Check the state answer."""
        self.sound.play("click")
        user_answer = self.answer_entry.get()
        is_correct, is_spelling, _ = check_answer(user_answer, self.current_state)
        
        points = 1.0 if is_correct else (0.5 if is_spelling else 0)
        self.score += points
        
        self.root.after(150, lambda: self.show_feedback(is_correct, is_spelling, points))
    
    def submit_map_answer(self):
        """Check both state and capital answers."""
        self.sound.play("click")
        state_answer = self.state_entry.get()
        capital_answer = self.capital_entry.get()
        
        state_correct, state_spelling, _ = check_answer(state_answer, self.current_state)
        capital_correct, capital_spelling, _ = check_answer(capital_answer, self.current_capital)
        
        state_points = 0.5 if state_correct else (0.25 if state_spelling else 0)
        capital_points = 0.5 if capital_correct else (0.25 if capital_spelling else 0)
        total_points = state_points + capital_points
        self.score += total_points
        
        self.root.after(150, lambda: self.show_map_feedback(state_correct, state_spelling, capital_correct, capital_spelling, total_points))
    
    def show_feedback(self, is_correct: bool, is_spelling: bool, points: float):
        """Show feedback for single-answer questions."""
        self.clear_frame()
        
        # Play appropriate sound
        if is_correct:
            self.sound.play("correct")
            result_text = "✓ CORRECT!"
            result_color = "#27ae60"
        elif is_spelling:
            self.sound.play("partial")
            result_text = "~ CLOSE! (Spelling)"
            result_color = "#f39c12"
        else:
            self.sound.play("wrong")
            result_text = "✗ WRONG"
            result_color = "#c0392b"
        
        result = tk.Label(self.main_frame, text=result_text, font=("Helvetica", 32, "bold"),
                         fg=result_color, bg="#2c3e50")
        result.pack(pady=30)
        
        # Points
        points_text = f"+{points:.1f} points"
        points_label = tk.Label(self.main_frame, text=points_text, font=("Helvetica", 18),
                               fg="#ecf0f1", bg="#2c3e50")
        points_label.pack(pady=10)
        
        # Correct answer
        answer_frame = tk.Frame(self.main_frame, bg="#34495e", padx=30, pady=20)
        answer_frame.pack(pady=20)
        
        tk.Label(answer_frame, text="Correct Answer:", font=("Helvetica", 14),
                fg="#bdc3c7", bg="#34495e").pack()
        tk.Label(answer_frame, text=f"{self.current_capital}, {self.current_state}",
                font=("Helvetica", 20, "bold"), fg="#ecf0f1", bg="#34495e").pack(pady=10)
        
        # Next button
        next_btn = tk.Button(self.main_frame, text="NEXT →", font=("Helvetica", 16, "bold"),
                            bg="#af52de", fg="white", padx=40, pady=15,
                            command=self.next_question, cursor="hand2",
                            activebackground="#c77dff", relief="raised", bd=3)
        next_btn.pack(pady=30)
        self.root.bind('<Return>', lambda e: self.next_question())
        self.root.bind('<space>', lambda e: self.next_question())
    
    def show_map_feedback(self, state_correct, state_spelling, capital_correct, capital_spelling, points):
        """Show feedback for map questions."""
        self.clear_frame()
        
        # Play appropriate sound and determine result
        if state_correct and capital_correct:
            self.sound.play("correct")
            result_text = "✓ PERFECT!"
            result_color = "#27ae60"
        elif points >= 0.5:
            self.sound.play("partial")
            result_text = "~ PARTIAL CREDIT"
            result_color = "#f39c12"
        else:
            self.sound.play("wrong")
            result_text = "✗ INCORRECT"
            result_color = "#c0392b"
        
        result = tk.Label(self.main_frame, text=result_text, font=("Helvetica", 28, "bold"),
                         fg=result_color, bg="#2c3e50")
        result.pack(pady=20)
        
        # Points
        points_text = f"+{points:.2f} points"
        points_label = tk.Label(self.main_frame, text=points_text, font=("Helvetica", 18),
                               fg="#ecf0f1", bg="#2c3e50")
        points_label.pack(pady=10)
        
        # Detailed feedback
        detail_frame = tk.Frame(self.main_frame, bg="#34495e", padx=30, pady=20)
        detail_frame.pack(pady=20)
        
        # State result
        state_icon = "✓" if state_correct else ("~" if state_spelling else "✗")
        state_color = "#27ae60" if state_correct else ("#f39c12" if state_spelling else "#c0392b")
        tk.Label(detail_frame, text=f"State: {state_icon} {self.current_state}",
                font=("Helvetica", 16), fg=state_color, bg="#34495e").pack(pady=5)
        
        # Capital result
        cap_icon = "✓" if capital_correct else ("~" if capital_spelling else "✗")
        cap_color = "#27ae60" if capital_correct else ("#f39c12" if capital_spelling else "#c0392b")
        tk.Label(detail_frame, text=f"Capital: {cap_icon} {self.current_capital}",
                font=("Helvetica", 16), fg=cap_color, bg="#34495e").pack(pady=5)
        
        # Next button
        next_btn = tk.Button(self.main_frame, text="NEXT →", font=("Helvetica", 16, "bold"),
                            bg="#af52de", fg="white", padx=40, pady=15,
                            command=self.next_question, cursor="hand2",
                            activebackground="#c77dff", relief="raised", bd=3)
        next_btn.pack(pady=30)
        self.root.bind('<Return>', lambda e: self.next_question())
        self.root.bind('<space>', lambda e: self.next_question())
    
    def show_results(self):
        """Show final quiz results."""
        self.clear_frame()
        self.root.unbind('<Return>')
        self.root.unbind('<space>')
        
        # Play victory sound
        self.sound.play("victory")
        
        # Title
        title = tk.Label(self.main_frame, text="🎉 QUIZ COMPLETE! 🎉",
                        font=("Helvetica", 28, "bold"), fg="#ecf0f1", bg="#2c3e50")
        title.pack(pady=30)
        
        # Score
        percentage = (self.score / self.total_questions) * 100
        
        score_frame = tk.Frame(self.main_frame, bg="#34495e", padx=50, pady=30)
        score_frame.pack(pady=20)
        
        tk.Label(score_frame, text="Final Score", font=("Helvetica", 16),
                fg="#bdc3c7", bg="#34495e").pack()
        tk.Label(score_frame, text=f"{self.score:.1f} / {self.total_questions}",
                font=("Helvetica", 36, "bold"), fg="#ecf0f1", bg="#34495e").pack(pady=10)
        tk.Label(score_frame, text=f"{percentage:.1f}%",
                font=("Helvetica", 24), fg="#3498db", bg="#34495e").pack()
        
        # Grade
        if percentage >= 90:
            grade = "🌟 EXCELLENT! Geography Master!"
            grade_color = "#27ae60"
        elif percentage >= 70:
            grade = "👍 GREAT JOB! Well Done!"
            grade_color = "#3498db"
        elif percentage >= 50:
            grade = "📚 GOOD EFFORT! Keep Studying!"
            grade_color = "#f39c12"
        else:
            grade = "💪 KEEP PRACTICING!"
            grade_color = "#e74c3c"
        
        grade_label = tk.Label(self.main_frame, text=grade, font=("Helvetica", 18, "bold"),
                              fg=grade_color, bg="#2c3e50")
        grade_label.pack(pady=20)
        
        # Buttons
        button_frame = tk.Frame(self.main_frame, bg="#2c3e50")
        button_frame.pack(pady=30)
        
        def play_again():
            self.sound.play("click")
            self.root.after(100, self.show_menu)
        
        play_again_btn = tk.Button(button_frame, text="PLAY AGAIN", font=("Helvetica", 14, "bold"),
                                  bg="#00d26a", fg="white", padx=30, pady=10,
                                  command=play_again, cursor="hand2",
                                  activebackground="#00ff7f", relief="raised", bd=3)
        play_again_btn.pack(side=tk.LEFT, padx=10)
        
        quit_btn = tk.Button(button_frame, text="QUIT", font=("Helvetica", 14, "bold"),
                            bg="#ff3b30", fg="white", padx=30, pady=10,
                            command=self.root.quit, cursor="hand2",
                            activebackground="#ff6961", relief="raised", bd=2)
        quit_btn.pack(side=tk.LEFT, padx=10)


def main():
    root = tk.Tk()
    app = QuizApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
