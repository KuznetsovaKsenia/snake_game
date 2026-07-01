"""Snake Game.

Классическая игра «Змейка» на Python Turtle."""

from __future__ import annotations

import json
import random
import turtle
from pathlib import Path


SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
STEP = 20
GAME_SPEED_MS = 100
DATA_DIR = Path("data")
HIGH_SCORE_FILE = DATA_DIR / "high_score.json"


class SnakeGame:
    """Игра «Змейка»."""

    def __init__(self) -> None:
        self.score = 0
        self.high_score = self._load_high_score()
        self.direction = "stop"
        self.game_over = False
        self.snake: list[turtle.Turtle] = []

        self._setup_screen()
        self._create_snake_head()
        self._create_food()
        self._create_score_board()
        self._create_message_writer()
        self._setup_controls()

        self._show_start_message()
        self.game_loop()

    def _setup_screen(self) -> None:
        self.screen = turtle.Screen()
        self.screen.title("Snake Game")
        self.screen.bgcolor("black")
        self.screen.setup(width=SCREEN_WIDTH, height=SCREEN_HEIGHT)
        self.screen.tracer(0)

    def _create_snake_head(self) -> None:
        head = turtle.Turtle(shape="square")
        head.color("lightgreen")
        head.penup()
        head.goto(0, 0)
        self.snake.append(head)

    def _create_food(self) -> None:
        self.food = turtle.Turtle(shape="circle")
        self.food.color("red")
        self.food.penup()
        self._move_food()

    def _create_score_board(self) -> None:
        self.score_writer = turtle.Turtle()
        self.score_writer.hideturtle()
        self.score_writer.color("white")
        self.score_writer.penup()
        self.score_writer.goto(0, 250)
        self._update_score()

    def _create_message_writer(self) -> None:
        self.message_writer = turtle.Turtle()
        self.message_writer.hideturtle()
        self.message_writer.color("white")
        self.message_writer.penup()
        self.message_writer.goto(0, 0)

    def _setup_controls(self) -> None:
        self.screen.listen()
        self.screen.onkeypress(self.set_direction_up, "Up")
        self.screen.onkeypress(self.set_direction_down, "Down")
        self.screen.onkeypress(self.set_direction_left, "Left")
        self.screen.onkeypress(self.set_direction_right, "Right")
        self.screen.onkeypress(self.start_or_restart_game, "space")
        self.screen.onkeypress(self.start_or_restart_game, "Return")

    def _show_start_message(self) -> None:
        self.message_writer.clear()
        self.message_writer.write(
            "Snake Game\n\nНажмите SPACE или Enter, чтобы начать",
            align="center",
            font=("Courier", 22, "normal"),
        )

    def _show_game_over_message(self) -> None:
        self.message_writer.clear()
        self.message_writer.write(
            "Игра окончена\n\nНажмите SPACE или Enter, чтобы начать заново",
            align="center",
            font=("Courier", 20, "normal"),
        )

    def start_or_restart_game(self) -> None:
        if self.game_over:
            self.reset_game()

        if self.direction == "stop":
            self.message_writer.clear()
            self.direction = "right"

    def set_direction_up(self) -> None:
        if self.direction != "down":
            self.direction = "up"
            self.message_writer.clear()

    def set_direction_down(self) -> None:
        if self.direction != "up":
            self.direction = "down"
            self.message_writer.clear()

    def set_direction_left(self) -> None:
        if self.direction != "right":
            self.direction = "left"
            self.message_writer.clear()

    def set_direction_right(self) -> None:
        if self.direction != "left":
            self.direction = "right"
            self.message_writer.clear()

    def _move_snake(self) -> None:
        for index in range(len(self.snake) - 1, 0, -1):
            previous_segment = self.snake[index - 1]
            self.snake[index].goto(previous_segment.xcor(), previous_segment.ycor())

        head = self.snake[0]

        if self.direction == "up":
            head.sety(head.ycor() + STEP)
        elif self.direction == "down":
            head.sety(head.ycor() - STEP)
        elif self.direction == "left":
            head.setx(head.xcor() - STEP)
        elif self.direction == "right":
            head.setx(head.xcor() + STEP)

    def _check_collision(self) -> None:
        head = self.snake[0]

        if abs(head.xcor()) > SCREEN_WIDTH // 2 - STEP or abs(head.ycor()) > SCREEN_HEIGHT // 2 - STEP:
            self._finish_game()
            return

        if head.distance(self.food) < STEP:
            self._move_food()
            self.score += 10

            if self.score > self.high_score:
                self.high_score = self.score
                self._save_high_score()

            self._update_score()
            self._add_segment()

        for segment in self.snake[1:]:
            if head.distance(segment) < 15:
                self._finish_game()
                return

    def _finish_game(self) -> None:
        self.game_over = True
        self.direction = "stop"
        self._show_game_over_message()

    def _add_segment(self) -> None:
        new_segment = turtle.Turtle(shape="square")
        new_segment.color("green")
        new_segment.penup()
        self.snake.append(new_segment)

    def _move_food(self) -> None:
        x = random.randrange(-(SCREEN_WIDTH // 2 - 40), SCREEN_WIDTH // 2 - 40, STEP)
        y = random.randrange(-(SCREEN_HEIGHT // 2 - 40), SCREEN_HEIGHT // 2 - 40, STEP)
        self.food.goto(x, y)

    def reset_game(self) -> None:
        for segment in self.snake[1:]:
            segment.hideturtle()
            segment.goto(1000, 1000)

        head = self.snake[0]
        head.goto(0, 0)

        self.snake = [head]
        self.score = 0
        self.direction = "stop"
        self.game_over = False

        self._move_food()
        self._update_score()
        self._show_start_message()

    def _update_score(self) -> None:
        self.score_writer.clear()
        self.score_writer.write(
            f"Счет: {self.score}  Рекорд: {self.high_score}",
            align="center",
            font=("Courier", 22, "normal"),
        )

    def _load_high_score(self) -> int:
        try:
            if HIGH_SCORE_FILE.exists():
                data = json.loads(HIGH_SCORE_FILE.read_text(encoding="utf-8"))
                return int(data.get("high_score", 0))
        except (json.JSONDecodeError, ValueError, OSError):
            return 0

        return 0

    def _save_high_score(self) -> None:
        DATA_DIR.mkdir(exist_ok=True)
        data = {"high_score": self.high_score}
        HIGH_SCORE_FILE.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def game_loop(self) -> None:
        if not self.game_over and self.direction != "stop":
            self._move_snake()
            self._check_collision()

        self.screen.update()
        self.screen.ontimer(self.game_loop, GAME_SPEED_MS)


if __name__ == "__main__":
    game = SnakeGame()
    game.screen.mainloop()
