import pygame
import random
import sys
import os
import json
import math

# Initialize pygame
pygame.init()
pygame.mixer.init()

# --- Screen Settings ---
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("CE Quiz Catch Game")

# --- Colors ---
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
ORANGE = (255, 165, 0)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)
GREEN = (0, 128, 0)
PURPLE = (128, 0, 128)
BROWN = (139, 69, 19)
DARK_GREEN = (0, 100, 0)
DARK_GRAY = (18, 18, 18)
GRAY = (200, 200, 200)
BLUE = (18, 22, 38)

# New fruit-specific colors
APPLE_RED = (200, 0, 0)
APPLE_GREEN = (0, 150, 0)
APPLE_BROWN = (100, 50, 15)
ORANGE_COLOR = (255, 140, 0)
ORANGE_HIGHLIGHT = (255, 180, 50)
WATERMELON_SKIN = (50, 150, 50)
WATERMELON_FLESH = (255, 100, 100)
BANANA_YELLOW = (255, 223, 0)
BANANA_BROWN = (101, 67, 33)
PEAR_COLOR = (190, 210, 80)
PEAR_HIGHLIGHT = (210, 230, 100)

# --- Fonts ---
title_font = pygame.font.Font(None, 72)
instruction_font = pygame.font.Font(None, 16)
question_font = pygame.font.Font(None, 48)
game_font = pygame.font.Font(None, 36)
answer_font = pygame.font.Font(None, 24)

# --- High Score File ---
HIGHSCORE_FILE = "highscore.json"

def load_high_score():
    """Loads the high score from a JSON file, returns 0 if the file doesn't exist or is invalid."""
    if os.path.exists(HIGHSCORE_FILE):
        try:
            with open(HIGHSCORE_FILE, "r") as f:
                data = json.load(f)
                return int(data.get("high_score", 0))
        except (IOError, ValueError, json.JSONDecodeError):
            return 0
    return 0

def save_high_score(score):
    """Saves a new high score to the JSON file."""
    with open(HIGHSCORE_FILE, "w") as f:
        json.dump({"high_score": score}, f)

# --- Game States ---
START_SCREEN = 0
PLAYING = 1
PAUSED = 2
GAME_OVER = 3
game_state = START_SCREEN

# --- Logo Image ---
logo_img = None
try:
    logo_img = pygame.image.load("logo.png").convert_alpha()
    logo_img = pygame.transform.scale(logo_img, (300, 300))
except pygame.error as e:
    print(f"Warning: Could not load logo image. {e}")
    logo_img = None

# --- Game State Variables ---
high_score = load_high_score()
score = 0
level = "Easy"
correct_in_level = 0
incorrect_answers = 0
consecutive_correct = 0
game_over_sound_played = False
used_questions = {}

# --- Game Entities ---
basket = pygame.Rect(WIDTH // 2 - 40, HEIGHT - 50, 80, 40)
answer1 = None
answer2 = None
fruit_type1 = None
fruit_type2 = None
clock = pygame.time.Clock()

# --- Answer Fall Delay Timer ---
FALL_DELAY = 1000
time_since_question_display = 0

# --- Background and Music ---
background = None
try:
    background = pygame.image.load("tree.jpg").convert()
    background = pygame.transform.scale(background, (WIDTH, HEIGHT))
except pygame.error as e:
    print(f"Warning: Could not load background image. {e}")
    background = None

MAIN_MUSIC = "background music.mp3"
STREAK_MUSIC = "perfectm.mp3"
GAME_OVER_MUSIC = "gameover.mp3"

try:
    pygame.mixer.music.load(MAIN_MUSIC)
    pygame.mixer.music.play(-1)
except pygame.error as e:
    print(f"Warning: Could not load or play background music. {e}")

streak_sound = None
try:
    streak_sound = pygame.mixer.Sound(STREAK_MUSIC)
except pygame.error as e:
    print(f"Warning: Could not load streak music as sound. {e}")

game_over_sound = None
try:
    game_over_sound = pygame.mixer.Sound(GAME_OVER_MUSIC)
except pygame.error as e:
    print(f"Warning: Could not load game over music as sound. {e}")

MUSIC_END_EVENT = pygame.USEREVENT + 1

# List of fruit drawing functions
fruit_types = ["apple", "orange", "watermelon", "banana", "pear"]

# --- Computer Engineering Questions ---
questions = {
    "Easy": [
        {"question": "What does CPU stand for?", "correct": "Central Processing Unit", "wrong": "Computer Personal Utility", "answer_text": "CPU stands for Central Processing Unit. It's the 'brain' of the computer, executing instructions."},
        {"question": "What is RAM used for?", "correct": "Short-term data storage", "wrong": "Permanent storage", "answer_text": "RAM (Random Access Memory) is used for short-term data storage, which is quickly accessible by the CPU."},
        {"question": "Which is a type of computer memory?", "correct": "ROM", "wrong": "CMOS", "answer_text": "ROM (Read-Only Memory) is a type of non-volatile computer memory."},
        {"question": "What is the smallest unit of data?", "correct": "Bit", "wrong": "Byte", "answer_text": "A bit (binary digit) is the smallest unit of data in computing."},
        {"question": "What is the purpose of a motherboard?", "correct": "Connect components", "wrong": "Store data", "answer_text": "The motherboard connects all the computer's components, allowing them to communicate."},
        {"question": "What is an algorithm?", "correct": "Set of instructions", "wrong": "A type of computer virus", "answer_text": "An algorithm is a step-by-step set of instructions designed to solve a problem or perform a task."},
        {"question": "Which is an output device?", "correct": "Monitor", "wrong": "Keyboard", "answer_text": "A monitor is an output device that displays visual information."},
        {"question": "What language uses 0s and 1s?", "correct": "Binary", "wrong": "Hexadecimal", "answer_text": "Binary is a base-2 number system that uses only two digits, 0 and 1, to represent data."},
        {"question": "What does 'OS' stand for?", "correct": "Operating System", "wrong": "Optical Sensor", "answer_text": "OS stands for Operating System. It is the software that manages computer hardware and software resources."},
        {"question": "What is a 'bug' in programming?", "correct": "An error", "wrong": "A type of program", "answer_text": "A bug is an error, flaw, or fault in a computer program that causes it to produce an incorrect or unexpected result."},
        {"question": "What is a network switch?", "correct": "Connects devices in a network", "wrong": "A type of power outlet", "answer_text": "A network switch is a device that connects other devices within a network."},
        {"question": "What is the main function of a router?", "correct": "Directs data between networks", "wrong": "Manages computer power", "answer_text": "A router directs data packets between different computer networks."},
        {"question": "What does LAN stand for?", "correct": "Local Area Network", "wrong": "Large Apartment Network", "answer_text": "LAN stands for Local Area Network, which connects devices in a limited area."},
        {"question": "What is a firewall?", "correct": "A network security system", "wrong": "A physical fire prevention device", "answer_text": "A firewall is a network security system that monitors and controls incoming and outgoing network traffic."},
        {"question": "What is an SSD?", "correct": "Solid State Drive", "wrong": "Super Storage Device", "answer_text": "An SSD (Solid State Drive) is a storage device that uses integrated circuit assemblies."},
    ],
    "Moderate": [
        {"question": "What is a compiler's role?", "correct": "Translates code to machine code", "wrong": "Executes code directly", "answer_text": "A compiler's role is to translate high-level programming code into low-level machine code."},
        {"question": "What is a 'cache'?", "correct": "High-speed memory", "wrong": "A storage file", "answer_text": "A cache is a high-speed data storage layer that stores a subset of data so that future requests for that data can be served faster."},
        {"question": "What does HTTP stand for?", "correct": "Hypertext Transfer Protocol", "wrong": "High Transfer Text Protocol", "answer_text": "HTTP stands for Hypertext Transfer Protocol. It is the foundation of data communication for the World Wide Web."},
        {"question": "Which logic gate outputs true if both inputs are true?", "correct": "AND gate", "wrong": "OR gate", "answer_text": "An AND gate is a digital logic gate that outputs a high signal only when all its inputs are high."},
        {"question": "What is a microcontroller?", "correct": "Small computer on a single chip", "wrong": "A type of server", "answer_text": "A microcontroller is a small, low-cost microcomputer designed to handle a specific task."},
        {"question": "What is the bus in a computer?", "correct": "Wires for data transfer", "wrong": "A software program", "answer_text": "A bus in a computer is a communication system that transfers data between components."},
        {"question": "What is an IP address?", "correct": "Device identifier on a network", "wrong": "A physical computer part", "answer_text": "An IP (Internet Protocol) address is a unique numerical label assigned to each device on a computer network."},
        {"question": "What is multitasking?", "correct": "Running multiple processes", "wrong": "Using multiple monitors", "answer_text": "Multitasking is the ability of a computer to run multiple processes or programs concurrently."},
        {"question": "What does GPU stand for?", "correct": "Graphics Processing Unit", "wrong": "General Purpose Unit", "answer_text": "GPU stands for Graphics Processing Unit. It's a specialized electronic circuit designed to rapidly manipulate and alter memory to accelerate the creation of images."},
        {"question": "What is a variable?", "correct": "A memory location", "wrong": "A type of computer program", "answer_text": "A variable is a named memory location that stores data."},
        {"question": "What is a database?", "correct": "An organized collection of data", "wrong": "A tool for fixing computers", "answer_text": "A database is an organized collection of structured information or data."},
        {"question": "What is machine code?", "correct": "Binary instructions for a CPU", "wrong": "A type of human language", "answer_text": "Machine code is a set of instructions executed directly by a computer's central processing unit (CPU)."},
        {"question": "What is a function in programming?", "correct": "A block of reusable code", "wrong": "A type of computer", "answer_text": "A function is a block of organized, reusable code that is used to perform a single, related action."},
        {"question": "What does BIOS stand for?", "correct": "Basic Input/Output System", "wrong": "Binary Integrated Operating System", "answer_text": "BIOS stands for Basic Input/Output System. It's the firmware used to perform hardware initialization."},
        {"question": "What is a 'stack overflow'?", "correct": "When a program uses too much stack memory", "wrong": "A type of internet forum", "answer_text": "A stack overflow occurs when a program tries to use more stack memory than is available."},
    ],
    "Hard": [
        {"question": "What is pipelining in CPU design?", "correct": "Executing instructions in parallel", "wrong": "Connecting multiple CPUs", "answer_text": "Pipelining is a technique where multiple instructions are overlapped in execution, like an assembly line."},
        {"question": "What is a 'semiconductor'?", "correct": "Material with properties between a conductor and insulator", "wrong": "A type of metal", "answer_text": "A semiconductor is a material that has electrical conductivity between a conductor and an insulator."},
        {"question": "What is the 'Von Neumann' architecture?", "correct": "Stored-program computer design", "wrong": "Parallel processing design", "answer_text": "The Von Neumann architecture is a design model for a stored-program computer that uses a single shared memory."},
        {"question": "What does CMOS stand for?", "correct": "Complementary Metal-Oxide-Semiconductor", "wrong": "Computer Manufacturing Operating System", "answer_text": "CMOS stands for Complementary Metal-Oxide-Semiconductor. It's a technology used to create integrated circuits."},
        {"question": "What is polymorphism?", "correct": "One interface, multiple forms", "wrong": "A single function for one task", "answer_text": "In object-oriented programming, polymorphism allows a single interface to be used for a general class of actions."},
        {"question": "What is a 'firmware'?", "correct": "Software on hardware devices", "wrong": "A type of computer virus", "answer_text": "Firmware is a type of software that provides control over the hardware of a device."},
        {"question": "What is a 'stack'?", "correct": "A LIFO data structure", "wrong": "A queue data structure", "answer_text": "A stack is a Last-In, First-Out (LIFO) abstract data type, where the last item added is the first one removed."},
        {"question": "What does FPGA stand for?", "correct": "Field-Programmable Gate Array", "wrong": "Fast Parallel Graphics Array", "answer_text": "FPGA stands for Field-Programmable Gate Array. It is an integrated circuit designed to be configured by a customer or a designer after manufacturing."},
        {"question": "What is dynamic memory allocation?", "correct": "Allocating memory at runtime", "wrong": "Pre-allocating memory at compile time", "answer_text": "Dynamic memory allocation is the process of allocating memory during the program's runtime."},
        {"question": "What is the 'Interrupt'?", "correct": "A signal that suspends the main program", "wrong": "A signal to shut down the computer", "answer_text": "An interrupt is a signal from a device or software that suspends a normal program's execution to perform a specific task."},
        {"question": "What is a 'mutex' in multithreading?", "correct": "A tool for exclusive access to shared resources", "wrong": "A type of data variable", "answer_text": "A mutex (mutual exclusion object) is a synchronization primitive used to grant exclusive access to a shared resource."},
        {"question": "What is a 'recursive' function?", "correct": "A function that calls itself", "wrong": "A function that runs in a loop", "answer_text": "A recursive function is a function that calls itself to solve a problem."},
        {"question": "What is a 'big-endian' system?", "correct": "Stores the most significant byte first", "wrong": "Stores the least significant byte first", "answer_text": "A big-endian system stores the most significant byte of a word at the smallest memory address."},
        {"question": "What is 'virtual memory'?", "correct": "Using disk space as extra RAM", "wrong": "A type of cloud storage", "answer_text": "Virtual memory is a memory management technique that allows a computer to compensate for physical memory shortages by temporarily transferring data from RAM to disk storage."},
        {"question": "What is 'packet switching'?", "correct": "Transmitting data in small blocks", "wrong": "A method to power on a computer", "answer_text": "Packet switching is a method of grouping data into packets that are transmitted independently over a network."},
    ]
}
difficulty_levels = ["Easy", "Moderate", "Hard"]

def get_next_question():
    """Gets a new question for the current level, ensuring no repeats."""
    global level, used_questions, time_since_question_display
    current_level_questions = questions[level]
    
    if level not in used_questions:
        used_questions[level] = []

    if len(used_questions[level]) == len(current_level_questions):
        used_questions[level] = []
    
    available_questions = [q for q in current_level_questions if q not in used_questions[level]]
    
    q = random.choice(available_questions)
    used_questions[level].append(q)
    
    time_since_question_display = pygame.time.get_ticks()

    return q["question"], q["correct"], q["wrong"]

# Get initial question, correct and wrong answers
question, correct_answer, wrong_answer = get_next_question()
falling_answers = random.sample([correct_answer, wrong_answer], 2)
falling_text1, falling_text2 = falling_answers[0], falling_answers[1]

# --- Drawing Functions for each fruit type ---

def draw_apple(surface, rect, text):
    pygame.draw.ellipse(surface, APPLE_RED, rect)
    pygame.draw.circle(surface, BLACK, (rect.centerx, rect.y + 5), 2)
    
    # Draw a stem
    stem_x = rect.centerx
    stem_y = rect.y
    pygame.draw.line(surface, APPLE_BROWN, (stem_x, stem_y), (stem_x + 5, stem_y - 10), 3)

    # Draw a leaf
    leaf_points = [
        (stem_x + 5, stem_y - 10),
        (stem_x + 15, stem_y - 15),
        (stem_x + 10, stem_y - 25),
    ]
    pygame.draw.polygon(surface, APPLE_GREEN, leaf_points)
    
    text_surface = answer_font.render(text, True, BLACK)
    text_rect = text_surface.get_rect(center=rect.center)
    surface.blit(text_surface, text_rect)

def draw_orange(surface, rect, text):
    pygame.draw.ellipse(surface, ORANGE_COLOR, rect)
    
    # Simple texture dots
    for _ in range(20):
        x = random.randint(rect.left, rect.right)
        y = random.randint(rect.top, rect.bottom)
        pygame.draw.circle(surface, ORANGE_HIGHLIGHT, (x, y), 1)

    # Draw the stem/navel on top
    navel_rect = pygame.Rect(0, 0, rect.width // 10, rect.height // 10)
    navel_rect.center = (rect.centerx, rect.top + 5)
    pygame.draw.ellipse(surface, ORANGE_HIGHLIGHT, navel_rect)

    text_surface = answer_font.render(text, True, BLACK)
    text_rect = text_surface.get_rect(center=rect.center)
    surface.blit(text_surface, text_rect)

def draw_watermelon(surface, rect, text):
    # Cut half-moon shape
    # The height for the drawing is different from the collision rect height
    draw_height = rect.height * 2 
    arc_rect = pygame.Rect(rect.x, rect.y, rect.width, draw_height)
    pygame.draw.arc(surface, WATERMELON_SKIN, arc_rect, math.pi, 2 * math.pi, draw_height)
    
    # Inner flesh
    flesh_rect = pygame.Rect(rect.x + 5, rect.y + 5, rect.width - 10, draw_height - 10)
    pygame.draw.arc(surface, WATERMELON_FLESH, flesh_rect, math.pi, 2 * math.pi, draw_height - 10)
    
    # Seeds
    for _ in range(5):
        x = random.randint(rect.x + 10, rect.right - 10)
        y = random.randint(rect.centery + 5, rect.bottom - 5)
        pygame.draw.circle(surface, BLACK, (x, y), 2)
    
    text_surface = answer_font.render(text, True, BLACK)
    text_rect = text_surface.get_rect(center=rect.center)
    surface.blit(text_surface, text_rect)

def draw_banana(surface, rect, text):
    # Draw banana shape with arcs
    points = [
        (rect.x, rect.y + rect.height // 3),
        (rect.x + rect.width // 3, rect.y),
        (rect.right - rect.width // 4, rect.y + rect.height // 4),
        (rect.right, rect.y + rect.height // 2),
        (rect.right - rect.width // 3, rect.bottom),
        (rect.x + rect.width // 4, rect.bottom - rect.height // 4)
    ]
    pygame.draw.polygon(surface, BANANA_YELLOW, points)
    
    # Stem
    pygame.draw.line(surface, BANANA_BROWN, (rect.x, rect.y + rect.height // 3), (rect.x - 5, rect.y + rect.height // 4), 5)
    
    # Tip
    pygame.draw.line(surface, BANANA_BROWN, (rect.right, rect.y + rect.height // 2), (rect.right + 5, rect.y + rect.height // 2), 5)

    text_surface = answer_font.render(text, True, BLACK)
    text_rect = text_surface.get_rect(center=rect.center)
    surface.blit(text_surface, text_rect)

def draw_pear(surface, rect, text):
    # Draw pear shape
    pygame.draw.ellipse(surface, PEAR_COLOR, rect)
    
    # Top neck
    neck_rect = pygame.Rect(rect.centerx - rect.width // 8, rect.y - rect.height // 4, rect.width // 4, rect.height // 2)
    pygame.draw.ellipse(surface, PEAR_COLOR, neck_rect)
    
    # Stem
    pygame.draw.line(surface, APPLE_BROWN, neck_rect.center, (neck_rect.centerx + 5, neck_rect.top - 10), 3)

    text_surface = answer_font.render(text, True, BLACK)
    text_rect = text_surface.get_rect(center=rect.center)
    surface.blit(text_surface, text_rect)


def draw_text_wrapped(surface, text, font, color, rect, alignment="center"):
    words = text.split(' ')
    lines = []
    current_line = []
    for word in words:
        current_line.append(word)
        if font.size(' '.join(current_line))[0] > rect.width:
            current_line.pop()
            lines.append(' '.join(current_line))
            current_line = [word]
    lines.append(' '.join(current_line))

    total_height = len(lines) * font.get_linesize()
    y = rect.top + (rect.height - total_height) // 2

    for line in lines:
        text_surface = font.render(line, True, color)
        text_rect = text_surface.get_rect()
        if alignment == "center":
            text_rect.centerx = rect.centerx
        elif alignment == "left":
            text_rect.left = rect.left
        text_rect.top = y
        surface.blit(text_surface, text_rect)
        y += font.get_linesize()

def draw_basket():
    # Base of the basket
    pygame.draw.rect(screen, BROWN, basket)
    # The top rim of the basket to make it look 3D
    rim_rect = pygame.Rect(basket.x - 5, basket.y - 5, basket.width + 10, 10)
    pygame.draw.ellipse(screen, (100, 50, 0), rim_rect)

def reset_answers():
    global question, correct_answer, wrong_answer, falling_text1, falling_text2, time_since_question_display
    global answer1, answer2, fruit_type1, fruit_type2
    
    question, correct_answer, wrong_answer = get_next_question()

    falling_answers = random.sample([correct_answer, wrong_answer], 2)
    falling_text1, falling_text2 = falling_answers[0], falling_answers[1]
    
    text1_surface = answer_font.render(falling_text1, True, BLACK)
    text2_surface = answer_font.render(falling_text2, True, BLACK)

    # Smaller fruit dimensions
    min_width = 80
    min_height = 50
    
    width1 = max(text1_surface.get_width() + 30, min_width)
    height1 = max(text1_surface.get_height() + 10, min_height)
    width2 = max(text2_surface.get_width() + 30, min_width)
    height2 = max(text2_surface.get_height() + 10, min_height)

    x1 = random.randint(0, (WIDTH // 2) - width1)
    x2 = random.randint((WIDTH // 2), WIDTH - width2)
    
    # Randomly select a fruit type for each falling answer
    fruit_type1 = random.choice(fruit_types)
    fruit_type2 = random.choice(fruit_types)
    
    # Watermelon collision fix: Adjust the rectangle's height for a more accurate collision
    if fruit_type1 == "watermelon":
        answer1 = pygame.Rect(x1, -height1, width1, height1 // 2)
    else:
        answer1 = pygame.Rect(x1, -height1, width1, height1)

    if fruit_type2 == "watermelon":
        answer2 = pygame.Rect(x2, -height2, width2, height2 // 2)
    else:
        answer2 = pygame.Rect(x2, -height2, width2, height2)
    
    time_since_question_display = pygame.time.get_ticks()

def draw_game_elements():
    if background:
        screen.blit(background, (0, 0))
    else:
        screen.fill(DARK_GRAY)

    draw_basket()
    
    if pygame.time.get_ticks() - time_since_question_display > FALL_DELAY:
        if fruit_type1 == "apple":
            draw_apple(screen, answer1, falling_text1)
        elif fruit_type1 == "orange":
            draw_orange(screen, answer1, falling_text1)
        elif fruit_type1 == "watermelon":
            draw_watermelon(screen, answer1, falling_text1)
        elif fruit_type1 == "banana":
            draw_banana(screen, answer1, falling_text1)
        elif fruit_type1 == "pear":
            draw_pear(screen, answer1, falling_text1)

        if fruit_type2 == "apple":
            draw_apple(screen, answer2, falling_text2)
        elif fruit_type2 == "orange":
            draw_orange(screen, answer2, falling_text2)
        elif fruit_type2 == "watermelon":
            draw_watermelon(screen, answer2, falling_text2)
        elif fruit_type2 == "banana":
            draw_banana(screen, answer2, falling_text2)
        elif fruit_type2 == "pear":
            draw_pear(screen, answer2, falling_text2)


    question_rect = pygame.Rect(50, HEIGHT / 4 - 40, WIDTH - 100, 100)
    draw_text_wrapped(screen, question, question_font, WHITE, question_rect)

    score_text = game_font.render(f"Score: {score}", True, WHITE)
    high_score_text = game_font.render(f"High Score: {high_score}", True, WHITE)
    level_text = game_font.render(f"Level: {level}", True, WHITE)
    mistakes_text = game_font.render(f"Mistakes: {incorrect_answers}/5", True, WHITE)
    
    screen.blit(score_text, (20, 20))
    screen.blit(high_score_text, (20, 60))
    screen.blit(level_text, (WIDTH - level_text.get_width() - 20, 20))
    screen.blit(mistakes_text, (WIDTH - mistakes_text.get_width() - 20, 60))

# --- Button Class ---
class Button:
    def __init__(self, x, y, width, height, text, font, color, hover_color, action=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.font = font
        self.color = color
        self.hover_color = hover_color
        self.action = action

    def draw(self, screen):
        mouse_pos = pygame.mouse.get_pos()
        if self.rect.collidepoint(mouse_pos):
            pygame.draw.rect(screen, self.hover_color, self.rect)
        else:
            pygame.draw.rect(screen, self.color, self.rect)
        
        text_surface = self.font.render(self.text, True, BLACK)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)

    def is_clicked(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                if self.action:
                    self.action()
                return True
        return False

# Create button objects
start_button = Button(
    x=WIDTH // 2 - 100,
    y=HEIGHT // 2 + 100,
    width=200,
    height=50,
    text="Start Game",
    font=game_font,
    color=GREEN,
    hover_color=DARK_GREEN
)

restart_button = Button(
    x=WIDTH // 2 - 100,
    y=HEIGHT // 2 + 80,
    width=200,
    height=50,
    text="Restart",
    font=game_font,
    color=GREEN,
    hover_color=DARK_GREEN
)

quit_button = Button(
    x=WIDTH // 2 - 100,
    y=HEIGHT // 2 + 140,
    width=200,
    height=50,
    text="Quit",
    font=game_font,
    color=RED,
    hover_color=(150, 0, 0)
)

def draw_start_screen():
    screen.fill(BLUE)
    
    if logo_img:
        logo_rect = logo_img.get_rect(center=(WIDTH / 2, HEIGHT / 2 - 80))
        screen.blit(logo_img, logo_rect)

    start_button.draw(screen)

def draw_pause_screen():
    pause_text = title_font.render("Paused", True, WHITE)
    pause_rect = pause_text.get_rect(center=(WIDTH/2, HEIGHT/2))
    screen.blit(pause_text, pause_rect)

def draw_game_over():
    screen.fill(DARK_GRAY)
    game_over_text = title_font.render("Game Over", True, WHITE)
    score_text = game_font.render(f"Final Score: {score}", True, WHITE)
    high_score_text = game_font.render(f"High Score: {high_score}", True, WHITE)
    
    game_over_rect = game_over_text.get_rect(center=(WIDTH/2, HEIGHT/2 - 100))
    score_rect = score_text.get_rect(center=(WIDTH/2, HEIGHT/2 - 20))
    high_score_rect = high_score_text.get_rect(center=(WIDTH/2, HEIGHT/2 + 20))
    
    screen.blit(game_over_text, game_over_rect)
    screen.blit(score_text, score_rect)
    screen.blit(high_score_text, high_score_rect)
    
    restart_button.draw(screen)
    quit_button.draw(screen)

def reset_game_state():
    global score, level, correct_in_level, incorrect_answers, consecutive_correct, game_state
    global question, correct_answer, falling_text1, falling_text2, high_score, game_over_sound_played, used_questions, time_since_question_display

    score = 0
    level = "Easy"
    correct_in_level = 0
    incorrect_answers = 0
    consecutive_correct = 0
    game_state = START_SCREEN
    high_score = load_high_score()
    used_questions = {}
    game_over_sound_played = False
    reset_answers()

def update_game_logic():
    global score, level, correct_in_level, incorrect_answers, consecutive_correct, game_state
    global question, correct_answer, falling_text1, falling_text2, high_score
    global streak_sound, game_over_sound_played
    
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] and basket.left > 0:
        basket.move_ip(-5, 0)
    if keys[pygame.K_RIGHT] and basket.right < WIDTH:
        basket.move_ip(5, 0)

    if pygame.time.get_ticks() - time_since_question_display > FALL_DELAY:
        fall_speed = 3
        if level == "Moderate":
            fall_speed = 4
        elif level == "Hard":
            fall_speed = 5
        
        if answer1 and answer2:
            answer1.move_ip(0, fall_speed)
            answer2.move_ip(0, fall_speed)
    
            if basket.colliderect(answer1):
                if falling_text1 == correct_answer:
                    score += 1
                    correct_in_level += 1
                    consecutive_correct += 1
                    if consecutive_correct % 3 == 0 and streak_sound:
                        pygame.mixer.music.pause()
                        streak_sound.play()
                        pygame.time.set_timer(MUSIC_END_EVENT, int(streak_sound.get_length() * 1000), 1)
                else:
                    incorrect_answers += 1
                    consecutive_correct = 0
                reset_answers()

            elif basket.colliderect(answer2):
                if falling_text2 == correct_answer:
                    score += 1
                    correct_in_level += 1
                    consecutive_correct += 1
                    if consecutive_correct % 3 == 0 and streak_sound:
                        pygame.mixer.music.pause()
                        streak_sound.play()
                        pygame.time.set_timer(MUSIC_END_EVENT, int(streak_sound.get_length() * 1000), 1)
                else:
                    incorrect_answers += 1
                    consecutive_correct = 0
                reset_answers()
            
            elif (answer1.top > HEIGHT and falling_text1 == correct_answer) or \
                 (answer2.top > HEIGHT and falling_text2 == correct_answer):
                incorrect_answers += 1
                consecutive_correct = 0
                reset_answers()
            
            elif answer1.top > HEIGHT and answer2.top > HEIGHT:
                reset_answers()
    
    if incorrect_answers >= 5:
        game_state = GAME_OVER
        if score > high_score:
            save_high_score(score)
    
    if score > high_score:
        high_score = score
        save_high_score(high_score)

def main_game_loop():
    global game_state, game_over_sound_played
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                
                if game_state == PLAYING and event.key == pygame.K_p:
                    game_state = PAUSED
                    pygame.mixer.music.pause()
                elif game_state == PAUSED and event.key == pygame.K_p:
                    game_state = PLAYING
                    pygame.mixer.music.unpause()
            
            if game_state == START_SCREEN:
                if start_button.is_clicked(event):
                    game_state = PLAYING
            elif game_state == GAME_OVER:
                if restart_button.is_clicked(event):
                    reset_game_state()
                    pygame.mixer.music.play(-1)
                elif quit_button.is_clicked(event):
                    pygame.quit()
                    sys.exit()
            
            if event.type == MUSIC_END_EVENT:
                if game_state == PLAYING:
                    pygame.mixer.music.unpause()
                
        screen.fill(WHITE)
        
        if game_state == START_SCREEN:
            draw_start_screen()
        elif game_state == PLAYING:
            update_game_logic()
            draw_game_elements()
        elif game_state == PAUSED:
            draw_game_elements()
            draw_pause_screen()
        elif game_state == GAME_OVER:
            if not game_over_sound_played:
                pygame.mixer.music.stop()
                if game_over_sound:
                    game_over_sound.play()
                game_over_sound_played = True
            draw_game_over()
        
        pygame.display.flip()
        clock.tick(60)

if __name__ == "__main__":
    reset_answers()
    main_game_loop()
