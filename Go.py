import tkinter as tk
from tkinter import messagebox

BOARD_SIZE = 9
CELL_SIZE = 50
STONE_RADIUS = 20

class GoGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Go Game (9x9)")

        self.canvas = tk.Canvas(root, width=BOARD_SIZE*CELL_SIZE, height=BOARD_SIZE*CELL_SIZE, bg="#DEB887")
        self.canvas.pack()

        self.quit_btn = tk.Button(root, text="Quit", command=self.root.destroy)
        self.quit_btn.pack()

        self.board = [[None]*BOARD_SIZE for _ in range(BOARD_SIZE)]
        self.current_player = "black"

        self.draw_board()
        self.canvas.bind("<Button-1>", self.click)

    def draw_board(self):
        self.canvas.delete("all")

        # 격자 그리기
        for i in range(BOARD_SIZE):
            self.canvas.create_line(CELL_SIZE//2, CELL_SIZE//2 + i*CELL_SIZE,
                                    CELL_SIZE//2 + (BOARD_SIZE-1)*CELL_SIZE, CELL_SIZE//2 + i*CELL_SIZE)
            self.canvas.create_line(CELL_SIZE//2 + i*CELL_SIZE, CELL_SIZE//2,
                                    CELL_SIZE//2 + i*CELL_SIZE, CELL_SIZE//2 + (BOARD_SIZE-1)*CELL_SIZE)

        # 돌 그리기
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                if self.board[r][c]:
                    x = CELL_SIZE//2 + c*CELL_SIZE
                    y = CELL_SIZE//2 + r*CELL_SIZE
                    color = self.board[r][c]
                    self.canvas.create_oval(x-STONE_RADIUS, y-STONE_RADIUS,
                                            x+STONE_RADIUS, y+STONE_RADIUS,
                                            fill=color)

    def click(self, event):
        col = round((event.x - CELL_SIZE//2) / CELL_SIZE)
        row = round((event.y - CELL_SIZE//2) / CELL_SIZE)

        if not (0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE):
            return

        if self.board[row][col] is not None:
            return

        self.board[row][col] = self.current_player

        self.remove_captured_stones(self.opponent())

        # 자살수 방지 (간단)
        if not self.has_liberty(row, col):
            self.board[row][col] = None
            return

        self.current_player = self.opponent()
        self.draw_board()

    def opponent(self):
        return "white" if self.current_player == "black" else "black"

    def neighbors(self, r, c):
        for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            nr, nc = r+dr, c+dc
            if 0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE:
                yield nr, nc

    def has_liberty(self, r, c, visited=None):
        if visited is None:
            visited = set()
        visited.add((r,c))

        for nr, nc in self.neighbors(r,c):
            if self.board[nr][nc] is None:
                return True
            if self.board[nr][nc] == self.board[r][c] and (nr,nc) not in visited:
                if self.has_liberty(nr,nc, visited):
                    return True
        return False

    def get_group(self, r, c, group=None):
        if group is None:
            group = set()
        group.add((r,c))

        for nr, nc in self.neighbors(r,c):
            if self.board[nr][nc] == self.board[r][c] and (nr,nc) not in group:
                self.get_group(nr, nc, group)
        return group

    def remove_captured_stones(self, color):
        to_remove = []
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                if self.board[r][c] == color:
                    group = self.get_group(r,c)
                    if not any(self.has_liberty(gr, gc) for gr, gc in group):
                        to_remove.extend(group)

        for r,c in to_remove:
            self.board[r][c] = None

if __name__ == "__main__":
    root = tk.Tk()
    game = GoGame(root)
    root.mainloop()