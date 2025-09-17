import os
import time
import sys

# Import the correct library for a non-blocking keypress
try:
    # Windows
    import msvcrt
except ImportError:
    # Linux/macOS
    import tty
    import termios
    import select

# --- Game Variables ---
PADDLE_SIZE = 5
PUCK_CHAR = 'O'
PADDLE_CHAR = '|'
WALL_CHAR = '#'
FIELD_WIDTH = 40
FIELD_HEIGHT = 15

# --- Object Positions ---
puck_x = FIELD_WIDTH // 2
puck_y = FIELD_HEIGHT // 2
puck_dx = 1
puck_dy = 1

player1_paddle_y = FIELD_HEIGHT // 2
player2_paddle_y = FIELD_HEIGHT // 2
score1 = 0
score2 = 0

def clear_screen():
    """Clears the console screen."""
    os.system('cls' if os.name == 'nt' else 'clear')

def draw_game():
    """Draws the game state to the console."""
    clear_screen()
    
    # Top wall
    print(WALL_CHAR * (FIELD_WIDTH + 2))

    for y in range(FIELD_HEIGHT):
        row = WALL_CHAR
        for x in range(FIELD_WIDTH):
            if x == puck_x and y == puck_y:
                row += PUCK_CHAR
            elif x == 0 and y >= player1_paddle_y and y < player1_paddle_y + PADDLE_SIZE:
                row += PADDLE_CHAR
            elif x == FIELD_WIDTH - 1 and y >= player2_paddle_y and y < player2_paddle_y + PADDLE_SIZE:
                row += PADDLE_CHAR
            else:
                row += ' '
        row += WALL_CHAR
        print(row)
    
    # Bottom wall
    print(WALL_CHAR * (FIELD_WIDTH + 2))
    print(f"Player 1: {score1}  |  Player 2: {score2}")

def update_game():
    """Updates the position of the puck and handles collisions."""
    global puck_x, puck_y, puck_dx, puck_dy, score1, score2

    # Move the puck
    puck_x += puck_dx
    puck_y += puck_dy

    # --- Wall Collisions ---
    if puck_y <= 0 or puck_y >= FIELD_HEIGHT - 1:
        puck_dy *= -1
    
    # --- Paddle Collisions ---
    # Player 1 paddle
    if puck_x == 1 and puck_y >= player1_paddle_y and puck_y < player1_paddle_y + PADDLE_SIZE:
        puck_dx *= -1
    # Player 2 paddle
    if puck_x == FIELD_WIDTH - 2 and puck_y >= player2_paddle_y and puck_y < player2_paddle_y + PADDLE_SIZE:
        puck_dx *= -1
    
    # --- Scoring ---
    if puck_x < 0:
        score2 += 1
        reset_puck()
    elif puck_x > FIELD_WIDTH - 1:
        score1 += 1
        reset_puck()

def reset_puck():
    """Resets the puck to the center after a score."""
    global puck_x, puck_y, puck_dx, puck_dy
    puck_x = FIELD_WIDTH // 2
    puck_y = FIELD_HEIGHT // 2
    puck_dx *= -1 # Reverse direction for the next round

def handle_input():
    """Handles player input."""
    global player1_paddle_y, player2_paddle_y

    # Check for a keypress without blocking the program
    if 'msvcrt' in sys.modules:
        if msvcrt.kbhit():
            key = msvcrt.getch().decode()
            if key == 'w' and player1_paddle_y > 0:
                player1_paddle_y -= 1
            elif key == 's' and player1_paddle_y < FIELD_HEIGHT - PADDLE_SIZE:
                player1_paddle_y += 1
            elif key == 'i' and player2_paddle_y > 0:
                player2_paddle_y -= 1
            elif key == 'k' and player2_paddle_y < FIELD_HEIGHT - PADDLE_SIZE:
                player2_paddle_y += 1
    else:
        # For Linux/macOS
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(sys.stdin.fileno())
            if select.select([sys.stdin], [], [], 0) == ([sys.stdin], [], []):
                key = sys.stdin.read(1)
                if key == 'w' and player1_paddle_y > 0:
                    player1_paddle_y -= 1
                elif key == 's' and player1_paddle_y < FIELD_HEIGHT - PADDLE_SIZE:
                    player1_paddle_y += 1
                elif key == 'i' and player2_paddle_y > 0:
                    player2_paddle_y -= 1
                elif key == 'k' and player2_paddle_y < FIELD_HEIGHT - PADDLE_SIZE:
                    player2_paddle_y += 1
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)

# --- Main Game Loop ---
# This loop runs the game continuously until the program is closed.
while True:
    try:
        # Handle player input to move the paddles
        handle_input()
        
        # Update the game's logic (move the puck, check for collisions)
        update_game()
        
        # Draw the game state to the console
        draw_game()
        
        # Pause for a short time to make the game playable
        time.sleep(0.1)
        
    except KeyboardInterrupt:
        print("Game stopped.")
        break
