import pygame
import sys
import math
import numpy as np
from swiplserver import PrologMQI, PrologError
import random

# Constants
ROW_COUNT = 6
COLUMN_COUNT = 7
PLAYER = 0
AI = 1
PLAYER_PIECE = 1
AI_PIECE = 2
EMPTY = 0
WINDOW_LENGTH = 4

BACKGROUND_COLOR = (20, 20, 30)  # Dark Gray background for game
GRID_COLOR = (50, 50, 70)  # Slightly lighter grid color
PLAYER_COLOR = (255, 69, 0)  # Red-Orange for Player
AI_COLOR = (255, 215, 0)  # Gold for AI
TEXT_COLOR = (255, 255, 255)  # White text for difficulty selection

# Specific Button Colors
EASY_BUTTON_COLOR = (128, 128, 128)        # Grey
EASY_BUTTON_HOVER_COLOR = (160, 160, 160)  # Light Grey

MEDIUM_BUTTON_COLOR = (0, 200, 0)          # Green
MEDIUM_BUTTON_HOVER_COLOR = (0, 255, 0)    # Bright Green

HARD_BUTTON_COLOR = (200, 0, 0)            # Red
HARD_BUTTON_HOVER_COLOR = (255, 0, 0)      # Bright Red

# Initialize Pygame screen variables globally to be used in functions
screen = None
width = COLUMN_COUNT * 100
height = (ROW_COUNT + 1) * 100

# Game Setup Functions
def create_board():
    return np.zeros((ROW_COUNT, COLUMN_COUNT))

def drop_piece(board, row, col, piece):
    board[row][col] = piece

def is_valid_location(board, col):
    return board[ROW_COUNT-1][col] == 0

def get_next_open_row(board, col):
    for r in range(ROW_COUNT):
        if board[r][col] == 0:
            return r

def is_board_full(board):
    return not any(board[ROW_COUNT-1, col] == 0 for col in range(COLUMN_COUNT))

def handle_player_move(board, col, piece):
    if is_valid_location(board, col):
        row = get_next_open_row(board, col)
        drop_piece(board, row, col, piece)
        return True
    return False

def winning_move(board, piece):
    prolog_board = [[int(cell) for cell in row] for row in board.tolist()]
    try:
        with PrologMQI() as mqi:
            with mqi.create_thread() as prolog_thread:
                consult_query = "consult('enhanced_connect4_advanced.pl')."
                prolog_thread.query(consult_query)

                win_query = f"winning_move({prolog_board}, {piece})."
                result = prolog_thread.query(win_query)
                return bool(result)
    except PrologError as e:
        print(f"Error in checking winning move: {e}")
        return False

def check_player_winning_move(board, col, piece):
    temp_board = board.copy()
    row = get_next_open_row(temp_board, col)
    if row is not None:
        drop_piece(temp_board, row, col, piece)
        return winning_move(temp_board, piece)
    return False

def get_ai_move(board, difficulty):
    prolog_board = [[int(cell) for cell in row] for row in board.tolist()]
    
    if difficulty == "easy":
        # Easy level: AI makes random moves
        valid_locations = [c for c in range(COLUMN_COUNT) if is_valid_location(board, c)]
        return np.random.choice(valid_locations)
    
    elif difficulty == "medium":
        # Medium level: AI prioritizes blocking the player's winning moves
        for col in range(COLUMN_COUNT):
            if is_valid_location(board, col):
                if check_player_winning_move(board, col, PLAYER_PIECE):
                    return col
        # If no immediate threats, AI makes a random move
        valid_locations = [c for c in range(COLUMN_COUNT) if is_valid_location(board, c)]
        return np.random.choice(valid_locations)
    
    elif difficulty == "hard":
        # Hard level: AI balances between blocking and attacking (uses minimax strategy)
        depth = 7 # Depth for hard level minimax
        # Check for immediate threats first
        for col in range(COLUMN_COUNT):
            if is_valid_location(board, col):
                if check_player_winning_move(board, col, PLAYER_PIECE):
                    return col
        
        # Minimax algorithm for attacking and blocking
        try:
            with PrologMQI() as mqi:
                with mqi.create_thread() as prolog_thread:
                    consult_query = "consult('enhanced_connect4_advanced.pl')."
                    prolog_thread.query(consult_query)

                    # Query Minimax algorithm from Prolog
                    ai_move_query = f"minimax({prolog_board}, {depth}, -10000, 10000, true, Column, Value)."
                    minimax_result = prolog_thread.query(ai_move_query)

                    if minimax_result:
                        return int(minimax_result[0]['Column'])

        except PrologError as e:
            print(f"Prolog AI query failed: {e}")
        
        # Fallback if Prolog query fails
        valid_locations = [c for c in range(COLUMN_COUNT) if is_valid_location(board, c)]
        return np.random.choice(valid_locations)


def draw_board(board):
    for c in range(COLUMN_COUNT):
        for r in range(ROW_COUNT):
            pygame.draw.rect(screen, GRID_COLOR, (c * 100, r * 100 + 100, 100, 100))
            pygame.draw.circle(screen, BACKGROUND_COLOR, (int(c * 100 + 100 / 2), int(r * 100 + 100 + 100 / 2)), 45)

    for c in range(COLUMN_COUNT):
        for r in range(ROW_COUNT):
            if board[r][c] == PLAYER_PIECE:
                pygame.draw.circle(screen, PLAYER_COLOR, (int(c * 100 + 100 / 2), height - int(r * 100 + 100 / 2)), 45)
            elif board[r][c] == AI_PIECE:
                pygame.draw.circle(screen, AI_COLOR, (int(c * 100 + 100 / 2), height - int(r * 100 + 100 / 2)), 45)

    pygame.display.update()

def start_game(difficulty):
    pygame.init()

    global screen, width, height
    width = COLUMN_COUNT * 100
    height = (ROW_COUNT + 1) * 100
    size = (width, height)

    screen = pygame.display.set_mode(size)
    pygame.display.set_caption(f"Connect 4 ({difficulty.capitalize()})")  # Set caption with difficulty

    board = create_board()
    game_over = False
    turn = np.random.randint(2)

    draw_board(board)
    pygame.display.update()

    myfont = pygame.font.SysFont("Arial", 75)

    while not game_over:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEMOTION:
                pygame.draw.rect(screen, BACKGROUND_COLOR, (0, 0, width, 100))
                posx = event.pos[0]
                if turn == PLAYER:
                    pygame.draw.circle(screen, PLAYER_COLOR, (posx, int(100 / 2)), 45)
            pygame.display.update()

            if event.type == pygame.MOUSEBUTTONDOWN:
                pygame.draw.rect(screen, BACKGROUND_COLOR, (0, 0, width, 100))
                if turn == PLAYER:
                    posx = event.pos[0]
                    col = int(math.floor(posx / 100))

                    if handle_player_move(board, col, PLAYER_PIECE):
                        if winning_move(board, PLAYER_PIECE):
                            label = myfont.render("   Player 1 wins!! ", 1, PLAYER_COLOR)
                            screen.blit(label, (40, 10))
                            game_over = True
                        elif is_board_full(board):
                            label = myfont.render("  It's a Draw !! ", 1, TEXT_COLOR)
                            screen.blit(label, (40, 10))
                            game_over = True

                        draw_board(board)
                        turn = (turn + 1) % 2

        if turn == AI and not game_over:
            col = get_ai_move(board, difficulty)

            if handle_player_move(board, col, AI_PIECE):
                if winning_move(board, AI_PIECE):
                    label = myfont.render("  Player 2 wins !!", 1, AI_COLOR)
                    screen.blit(label, (40, 10))
                    game_over = True
                elif is_board_full(board):
                    label = myfont.render(" It's a Draw !", 1, TEXT_COLOR)
                    screen.blit(label, (40, 10))
                    game_over = True

                draw_board(board)
                turn = (turn + 1) % 2

        if game_over:
            pygame.display.update()
            pygame.time.wait(3000)
            pygame.quit()
            sys.exit()

def draw_difficulty_selection():
    global screen
    screen.fill(BACKGROUND_COLOR)  # Solid Dark Grey Background

    # Removed Gradient Background for a consistent dark grey

    # Title Font and Label
    title_font = pygame.font.SysFont("Arial", 60)
    button_font = pygame.font.SysFont("Arial", 35)

    title_label = title_font.render("Welcome to 4InARoW", True, TEXT_COLOR)
    screen.blit(title_label, (width // 2 - title_label.get_width() // 2, 50))

    # Buttons
    button_width = 300
    button_height = 80
    button_spacing = 100
    easy_button = pygame.Rect(width // 2 - button_width // 2, 200, button_width, button_height)
    medium_button = pygame.Rect(width // 2 - button_width // 2, 200 + button_spacing, button_width, button_height)
    hard_button = pygame.Rect(width // 2 - button_width // 2, 200 + button_spacing * 2, button_width, button_height)

    # Initial Draw of Buttons with Specific Colors
    pygame.draw.rect(screen, EASY_BUTTON_COLOR, easy_button, border_radius=20)
    pygame.draw.rect(screen, MEDIUM_BUTTON_COLOR, medium_button, border_radius=20)
    pygame.draw.rect(screen, HARD_BUTTON_COLOR, hard_button, border_radius=20)

    # Button Text
    easy_text = button_font.render("Easy", True, TEXT_COLOR)
    medium_text = button_font.render("Medium", True, TEXT_COLOR)
    hard_text = button_font.render("Hard", True, TEXT_COLOR)

    # Blit text onto buttons
    screen.blit(easy_text, (width // 2 - easy_text.get_width() // 2, 220))
    screen.blit(medium_text, (width // 2 - medium_text.get_width() // 2, 220 + button_spacing))
    screen.blit(hard_text, (width // 2 - hard_text.get_width() // 2, 220 + button_spacing * 2))

    pygame.display.update()

    # Main loop for detecting button clicks and hover effects
    difficulty = None
    while not difficulty:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            # Handle button click events
            if event.type == pygame.MOUSEBUTTONDOWN:
                if easy_button.collidepoint(event.pos):
                    difficulty = "easy"
                elif medium_button.collidepoint(event.pos):
                    difficulty = "medium"
                elif hard_button.collidepoint(event.pos):
                    difficulty = "hard"

            # Handle hover effect by changing button color
            if event.type == pygame.MOUSEMOTION:
                mouse_pos = event.pos

                # Easy Button Hover
                if easy_button.collidepoint(mouse_pos):
                    pygame.draw.rect(screen, EASY_BUTTON_HOVER_COLOR, easy_button, border_radius=20)
                else:
                    pygame.draw.rect(screen, EASY_BUTTON_COLOR, easy_button, border_radius=20)

                # Medium Button Hover
                if medium_button.collidepoint(mouse_pos):
                    pygame.draw.rect(screen, MEDIUM_BUTTON_HOVER_COLOR, medium_button, border_radius=20)
                else:
                    pygame.draw.rect(screen, MEDIUM_BUTTON_COLOR, medium_button, border_radius=20)

                # Hard Button Hover
                if hard_button.collidepoint(mouse_pos):
                    pygame.draw.rect(screen, HARD_BUTTON_HOVER_COLOR, hard_button, border_radius=20)
                else:
                    pygame.draw.rect(screen, HARD_BUTTON_COLOR, hard_button, border_radius=20)

                # Redraw the text to ensure it stays on top
                screen.blit(easy_text, (width // 2 - easy_text.get_width() // 2, 220))
                screen.blit(medium_text, (width // 2 - medium_text.get_width() // 2, 220 + button_spacing))
                screen.blit(hard_text, (width // 2 - hard_text.get_width() // 2, 220 + button_spacing * 2))

                pygame.display.update()

    start_game(difficulty)

if __name__ == "__main__":
    pygame.init()
    screen = pygame.display.set_mode((width, height))
    draw_difficulty_selection()
