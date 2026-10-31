board = [[' ' for _ in range(3)] for _ in range(3)]
player = 'X'
def print_board():
    for row in board:
        print('|'.join(row))
        print('-----' if row != board[-1] else '')

def check_winner():
    # Check rows, columns, and diagonals for a winner
    pass

def make_move(player):
    while True:
        try:
            row, col = map(int, input(f'Player {player}, enter row and column (0-2): ').split())
            if board[row][col] == ' ':
                board[row][col] = player
                break
            else:
                print('Cell already taken, try again.')
        except (ValueError, IndexError):
            print('Invalid input, try again.')

def main():
    global player
    while True:
        print_board()
        make_move(player)
        if check_winner():
            print_board()
            print(f'Player {player} wins!')  
            break
        player = 'O' if player == 'X' else 'X'

if __name__ == '__main__':
    main()