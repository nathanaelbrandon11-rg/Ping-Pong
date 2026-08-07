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

class PongGame(arcade.Window):

    def __init__(self):

        super().__init__(
            SCREEN_WIDTH,
            SCREEN_HEIGHT,
            SCREEN_TITLE,
        )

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

        # Menu state
        self.state = "menu"
        self.menu_options = ["Start AI Game", "Start 2 Player", "Quit"]
        self.menu_index = 0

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
            if self.state == "playing":
                self.ai_mode = not self.ai_mode

        elif key == arcade.key.UP and self.state == "menu":
            self.menu_index = (self.menu_index - 1) % len(self.menu_options)

        elif key == arcade.key.DOWN and self.state == "menu":
            self.menu_index = (self.menu_index + 1) % len(self.menu_options)

        elif key in (arcade.key.ENTER, arcade.key.RETURN) and self.state == "menu":
            self._activate_menu_option()

        elif key == arcade.key.ESCAPE and self.state == "playing":
            self.state = "menu"

    def on_key_release(self, key, modifiers):

        if key == arcade.key.W:
            self.w_pressed = False

        elif key == arcade.key.S:
            self.s_pressed = False

        elif key == arcade.key.UP:
            self.up_pressed = False

        elif key == arcade.key.DOWN:
            self.down_pressed = False

    def on_mouse_press(self, x, y, button, modifiers):
        if self.state != "menu":
            return

        if button == arcade.MOUSE_BUTTON_LEFT:
            for index, label in enumerate(self.menu_options):
                option_center_x = SCREEN_WIDTH / 2
                option_center_y = SCREEN_HEIGHT / 2 + index * 60
                option_width = arcade.get_text_width(label, 28)
                option_height = 32
                option_left = option_center_x - option_width / 2
                option_right = option_center_x + option_width / 2
                option_bottom = option_center_y - option_height / 2
                option_top = option_center_y + option_height / 2
                if option_left <= x <= option_right and option_bottom <= y <= option_top:
                    self.menu_index = index
                    self._activate_menu_option()
                    break

    def _activate_menu_option(self):
        option = self.menu_options[self.menu_index]

        if option == "Start AI Game":
            self.ai_mode = True
            self.left_score = 0
            self.right_score = 0
            self.ball.reset()
            self.left_paddle.center_y = SCREEN_HEIGHT / 2
            self.right_paddle.center_y = SCREEN_HEIGHT / 2
            self.state = "playing"

        elif option == "Start 2 Player":
            self.ai_mode = False
            self.left_score = 0
            self.right_score = 0
            self.ball.reset()
            self.left_paddle.center_y = SCREEN_HEIGHT / 2
            self.right_paddle.center_y = SCREEN_HEIGHT / 2
            self.state = "playing"

        elif option == "Quit":
            arcade.exit()

    def draw_menu(self):
        arcade.draw_text(
            "Retro Pong",
            SCREEN_WIDTH / 2,
            SCREEN_HEIGHT - 140,
            WHITE,
            48,
            anchor_x="center",
        )
        arcade.draw_text(
            "Use UP/DOWN and ENTER to select",
            SCREEN_WIDTH / 2,
            SCREEN_HEIGHT - 190,
            WHITE,
            20,
            anchor_x="center",
        )

        for index, option in enumerate(self.menu_options):
            color = WHITE
            if index == self.menu_index:
                color = arcade.color.YELLOW
            arcade.draw_text(
                option,
                SCREEN_WIDTH / 2,
                SCREEN_HEIGHT / 2 + index * 60,
                color,
                32,
                anchor_x="center",
                anchor_y="center",
            )

    # -------------------------------------------------
    # GAME UPDATE
    # -------------------------------------------------

    def on_update(self, delta_time):

        if self.state == "menu":
            return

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

        if self.state == "menu":
            self.clear()
            self.draw_menu()
            return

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

    PongGame()

    arcade.run()


if __name__ == "__main__":
    main()