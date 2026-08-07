import arcade
import random

# -------------------------------------------------
# SETTINGS
# -------------------------------------------------

SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 600
SCREEN_TITLE = "Retro Pong"

WHITE = arcade.color.WHITE
BLACK = (20, 20, 20)

BALL_SPEED = 17
BALL_SIZE = 44

PADDLE_SPEED = 16
AI_SPEED = 10
AI_DIFFICULTY = 1


# -------------------------------------------------
# PADDLE
# -------------------------------------------------

class Paddle(arcade.Sprite):

    def __init__(self, filename, x, y):
        super().__init__(filename)

        self.center_x = x
        self.center_y = y

    def move_up(self, speed=PADDLE_SPEED):
        self.center_y += speed
        self.clamp()

    def move_down(self, speed=PADDLE_SPEED):
        self.center_y -= speed
        self.clamp()

    def clamp(self):

        half = self.height / 2

        if self.center_y < half:
            self.center_y = half

        if self.center_y > SCREEN_HEIGHT - half:
            self.center_y = SCREEN_HEIGHT - half


# -------------------------------------------------
# BALL
# -------------------------------------------------

class Ball(arcade.Sprite):

    def __init__(self):

        super().__init__("ball.png")

        # Resize image
        self.scale = BALL_SIZE / self.width

        self.reset()

    def reset(self):

        self.center_x = SCREEN_WIDTH / 2
        self.center_y = SCREEN_HEIGHT / 2

        direction = random.choice([-1, 1])

        self.change_x = BALL_SPEED * direction
        self.change_y = random.choice([-5, -4, -3, 3, 4, 5])

    def update(self):

        self.center_x += self.change_x
        self.center_y += self.change_y

        if self.top >= SCREEN_HEIGHT:
            self.top = SCREEN_HEIGHT
            self.change_y *= -1

        if self.bottom <= 0:
            self.bottom = 0
            self.change_y *= -1


# -------------------------------------------------
# GAME WINDOW
# -------------------------------------------------


class MenuView(arcade.View):

    def __init__(self):
        super().__init__()

        self.ai_mode = True

    def on_show_view(self):
        arcade.set_background_color(arcade.color.BLACK)

    def on_draw(self):

        self.clear()

        arcade.draw_text(
            "RETRO PONG",
            SCREEN_WIDTH / 2,
            500,
            arcade.color.WHITE,
            40,
            anchor_x="center",
        )

        arcade.draw_text(
            "[ PLAY ]",
            SCREEN_WIDTH / 2,
            360,
            arcade.color.YELLOW,
            30,
            anchor_x="center",
        )

        mode = "AI" if self.ai_mode else "2 PLAYER"

        arcade.draw_text(
            f"[ MODE : {mode} ]",
            SCREEN_WIDTH / 2,
            300,
            arcade.color.GREEN,
            25,
            anchor_x="center",
        )

        arcade.draw_text(
            "[ QUIT ]",
            SCREEN_WIDTH / 2,
            240,
            arcade.color.RED,
            25,
            anchor_x="center",
        )

    def on_mouse_press(self, x, y, button, modifiers):

        # PLAY
        if 310 < y < 390:

            game = PongGame(self.ai_mode)
            self.window.show_view(game)

        # MODE
        elif 250 < y < 330:

            self.ai_mode = not self.ai_mode

        # QUIT
        elif 190 < y < 270:

            arcade.exit()



class PongGame(arcade.View):

    def __init__(self, ai_mode=True):

        super().__init__()

        self.ai_mode = ai_mode

        

        arcade.set_background_color(BLACK)

        # Sprite list
        self.sprites = arcade.SpriteList()

        # Game objects
        self.left_paddle = Paddle(
            "paddle.png",
            50,
            SCREEN_HEIGHT / 2,
        )

        self.right_paddle = Paddle(
            "paddle.png",
            SCREEN_WIDTH - 50,
            SCREEN_HEIGHT / 2,
        )

        self.ball = Ball()

        self.sprites.append(self.left_paddle)
        self.sprites.append(self.right_paddle)
        self.sprites.append(self.ball)

        # Scores
        self.left_score = 0
        self.right_score = 0

        # Mode
        self.ai_mode = True

        # Keys
        self.w_pressed = False
        self.s_pressed = False

        self.up_pressed = False
        self.down_pressed = False

        # Text
        self.score_text = arcade.Text(
            "",
            SCREEN_WIDTH / 2,
            SCREEN_HEIGHT - 40,
            WHITE,
            30,
            anchor_x="center",
        )

        self.mode_text = arcade.Text(
            "",
            20,
            SCREEN_HEIGHT - 30,
            WHITE,
            18,
        )

        self.ai_text = arcade.Text(
            "",
            20,
            SCREEN_HEIGHT - 55,
            WHITE,
            18,
        )


            # -------------------------------------------------
    # KEYBOARD INPUT
    # -------------------------------------------------

    def on_key_press(self, key, modifiers):

        if key == arcade.key.W:
            self.w_pressed = True

        elif key == arcade.key.S:
            self.s_pressed = True

        elif key == arcade.key.UP:
            self.up_pressed = True

        elif key == arcade.key.DOWN:
            self.down_pressed = True

        elif key == arcade.key.TAB:
            self.ai_mode = not self.ai_mode

    def on_key_release(self, key, modifiers):

        if key == arcade.key.W:
            self.w_pressed = False

        elif key == arcade.key.S:
            self.s_pressed = False

        elif key == arcade.key.UP:
            self.up_pressed = False

        elif key == arcade.key.DOWN:
            self.down_pressed = False

    # -------------------------------------------------
    # GAME UPDATE
    # -------------------------------------------------

    def on_update(self, delta_time):

        # -----------------------------
        # LEFT PLAYER
        # -----------------------------

        if self.w_pressed:
            self.left_paddle.move_up()

        if self.s_pressed:
            self.left_paddle.move_down()

        # -----------------------------
        # RIGHT PLAYER / AI
        # -----------------------------

        if self.ai_mode:

            ai_speed = AI_SPEED + AI_DIFFICULTY
            ai_margin = max(8, 24 - AI_DIFFICULTY * 2)

            if self.ball.center_y > self.right_paddle.center_y + ai_margin:
                self.right_paddle.move_up(ai_speed)

            elif self.ball.center_y < self.right_paddle.center_y - ai_margin:
                self.right_paddle.move_down(ai_speed)

        else:

            if self.up_pressed:
                self.right_paddle.move_up()

            if self.down_pressed:
                self.right_paddle.move_down()

        # -----------------------------
        # MOVE BALL
        # -----------------------------

        self.ball.update()

        # -----------------------------
        # COLLISION - LEFT PADDLE
        # -----------------------------

        if arcade.check_for_collision(
            self.ball,
            self.left_paddle,
        ):

            self.ball.left = self.left_paddle.right
            self.ball.change_x = abs(self.ball.change_x)

            offset = (
                self.ball.center_y -
                self.left_paddle.center_y
            ) / (self.left_paddle.height / 2)

            self.ball.change_y = offset * BALL_SPEED

        # -----------------------------
        # COLLISION - RIGHT PADDLE
        # -----------------------------

        if arcade.check_for_collision(
            self.ball,
            self.right_paddle,
        ):

            self.ball.right = self.right_paddle.left
            self.ball.change_x = -abs(self.ball.change_x)

            offset = (
                self.ball.center_y -
                self.right_paddle.center_y
            ) / (self.right_paddle.height / 2)

            self.ball.change_y = offset * BALL_SPEED

        # -----------------------------
        # SCORE
        # -----------------------------

        if self.ball.left <= 0:
            self.right_score += 1
            self.ball.reset()

        elif self.ball.right >= SCREEN_WIDTH:
            self.left_score += 1
            self.ball.reset()

        # -----------------------------
        # UPDATE TEXT
        # -----------------------------

        self.score_text.text = (
            f"{self.left_score} : {self.right_score}"
        )

        mode = "AI" if self.ai_mode else "2 PLAYER"

        self.mode_text.text = (
            f"Mode: {mode} (TAB to switch)"
        )

        self.ai_text.text = (
            f"AI Difficulty: {AI_DIFFICULTY}"
        )

            # -------------------------------------------------
    # DRAW
    # -------------------------------------------------

    def on_draw(self):

        self.clear()

        # Center line
        arcade.draw_line(
            SCREEN_WIDTH / 2,
            0,
            SCREEN_WIDTH / 2,
            SCREEN_HEIGHT,
            WHITE,
            3,
        )

        # Draw sprites
        self.sprites.draw()

        # Draw text
        self.score_text.draw()
        self.mode_text.draw()
        self.ai_text.draw()


# -------------------------------------------------
# MAIN
# -------------------------------------------------

def main():

    window = arcade.Window(
        SCREEN_WIDTH,
        SCREEN_HEIGHT,
        SCREEN_TITLE,
    )

    menu = MenuView()

    window.show_view(menu)

    arcade.run()


if __name__ == "__main__":
    main()