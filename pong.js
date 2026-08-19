// Simple Pong converted from Python to JavaScript
// Uses the existing <canvas id="canvas"> if present, otherwise creates one.

(() => {
    const SCREEN_WIDTH = 1000;
    const SCREEN_HEIGHT = 600;
    const WHITE = '#FFFFFF';
    const BLACK = '#141414';

    const BALL_SPEED = 10;
    const BALL_SIZE = 54;
    const PADDLE_SPEED = 10;
    const AI_SPEED = 10;
    const AI_DIFFICULTY = 1;

    // Find or create canvas
    let canvas = document.getElementById('canvas');
    if (!canvas) {
        canvas = document.createElement('canvas');
        canvas.id = 'canvas';
        document.body.appendChild(canvas);
    }
    canvas.width = SCREEN_WIDTH;
    canvas.height = SCREEN_HEIGHT;
    const ctx = canvas.getContext('2d');

    class Paddle {
        constructor(x, y, width = 24, height = 120) {
            this.x = x;
            this.y = y;
            this.width = width;
            this.height = height;
        }

        moveUp(speed = PADDLE_SPEED) {
            this.y -= speed; // canvas origin is top-left
            this.clamp();
        }

        moveDown(speed = PADDLE_SPEED) {
            this.y += speed;
            this.clamp();
        }

        clamp() {
            if (this.y < 0) this.y = 0;
            if (this.y + this.height > SCREEN_HEIGHT) this.y = SCREEN_HEIGHT - this.height;
        }

        draw() {
            ctx.fillStyle = WHITE;
            ctx.fillRect(this.x, this.y, this.width, this.height);
        }
    }

    class Ball {
        constructor() {
            this.size = BALL_SIZE;
            this.radius = this.size / 2;
            this.reset();
        }

        reset() {
            this.x = SCREEN_WIDTH / 2;
            this.y = SCREEN_HEIGHT / 2;
            const dir = Math.random() < 0.5 ? -1 : 1;
            this.vx = BALL_SPEED * dir;
            this.vy = [ -5, -4, -3, 3, 4, 5 ][ Math.floor(Math.random() * 6) ];
        }

        update() {
            this.x += this.vx;
            this.y += this.vy;

            if (this.y - this.radius <= 0) {
                this.y = this.radius;
                this.vy *= -1;
            }
            if (this.y + this.radius >= SCREEN_HEIGHT) {
                this.y = SCREEN_HEIGHT - this.radius;
                this.vy *= -1;
            }
        }

        draw() {
            ctx.fillStyle = 'orange';
            ctx.beginPath();
            ctx.arc(this.x, this.y, this.radius, 0, Math.PI * 2);
            ctx.fill();
        }
    }

    // Utility collision AABB
    function checkCollisionBallPaddle(ball, paddle) {
        const left = ball.x - ball.radius;
        const right = ball.x + ball.radius;
        const top = ball.y - ball.radius;
        const bottom = ball.y + ball.radius;

        const pLeft = paddle.x;
        const pRight = paddle.x + paddle.width;
        const pTop = paddle.y;
        const pBottom = paddle.y + paddle.height;

        return !(right < pLeft || left > pRight || bottom < pTop || top > pBottom);
    }

    // Game state
    let leftPaddle = new Paddle(50 - 12, (SCREEN_HEIGHT - 120) / 2);
    let rightPaddle = new Paddle(SCREEN_WIDTH - 50 - 12, (SCREEN_HEIGHT - 120) / 2);
    let ball = new Ball();

    let leftScore = 0;
    let rightScore = 0;

    let aiMode = true;

    // Input
    const keys = {};
    window.addEventListener('keydown', (e) => { keys[e.key] = true; if (e.key === 'Tab') { e.preventDefault(); aiMode = !aiMode; } });
    window.addEventListener('keyup', (e) => { keys[e.key] = false; });

    // Menu handling
    let inMenu = true;

    function drawMenu() {
        ctx.fillStyle = BLACK;
        ctx.fillRect(0,0,SCREEN_WIDTH,SCREEN_HEIGHT);

        ctx.fillStyle = WHITE;
        ctx.font = '64px Arial';
        ctx.textAlign = 'center';
        ctx.fillText('PONG', SCREEN_WIDTH/2, 140);

        ctx.fillStyle = 'yellow';
        ctx.font = '36px Arial';
        ctx.fillText('[ PLAY ]', SCREEN_WIDTH/2, 260);

        ctx.fillStyle = 'green';
        ctx.font = '28px Arial';
        const modeText = aiMode ? 'AI' : '2 PLAYER';
        ctx.fillText(`[ MODE : ${modeText} ]`, SCREEN_WIDTH/2, 320);

        ctx.fillStyle = 'red';
        ctx.fillText('[ QUIT ]', SCREEN_WIDTH/2, 380);
    }

    canvas.addEventListener('mousedown', (e) => {
        if (!inMenu) return;
        const rect = canvas.getBoundingClientRect();
        const cx = e.clientX - rect.left;
        const cy = e.clientY - rect.top;

        // Approximate Y ranges used in drawMenu
        if (cy > 230 && cy < 290) { // PLAY
            inMenu = false;
            resetGame();
        } else if (cy > 300 && cy < 340) { // MODE
            aiMode = !aiMode;
        } else if (cy > 360 && cy < 400) { // QUIT
            // close not possible in browsers; reload page as a proxy
            location.reload();
        }
    });

    function resetGame() {
        leftPaddle = new Paddle(50 - 12, (SCREEN_HEIGHT - 120) / 2);
        rightPaddle = new Paddle(SCREEN_WIDTH - 50 - 12, (SCREEN_HEIGHT - 120) / 2);
        ball = new Ball();
        leftScore = 0;
        rightScore = 0;
    }

    function update() {
        // Left player
        if (keys['w'] || keys['W']) leftPaddle.moveUp();
        if (keys['s'] || keys['S']) leftPaddle.moveDown();

        // Right player / AI
        if (aiMode) {
            const aiSpeed = AI_SPEED + AI_DIFFICULTY;
            const aiMargin = Math.max(8, 24 - AI_DIFFICULTY * 2);
            const paddleCenter = rightPaddle.y + rightPaddle.height/2;
            if (ball.y < paddleCenter - aiMargin) rightPaddle.moveUp(aiSpeed);
            else if (ball.y > paddleCenter + aiMargin) rightPaddle.moveDown(aiSpeed);
        } else {
            if (keys['ArrowUp']) rightPaddle.moveUp();
            if (keys['ArrowDown']) rightPaddle.moveDown();
        }

        // Move ball
        ball.update();

        // Collisions
        if (checkCollisionBallPaddle(ball, leftPaddle)) {
            ball.x = leftPaddle.x + leftPaddle.width + ball.radius;
            ball.vx = Math.abs(ball.vx);
            const offset = (ball.y - (leftPaddle.y + leftPaddle.height/2)) / (leftPaddle.height/2);
            ball.vy = offset * BALL_SPEED;
        }

        if (checkCollisionBallPaddle(ball, rightPaddle)) {
            ball.x = rightPaddle.x - ball.radius;
            ball.vx = -Math.abs(ball.vx);
            const offset = (ball.y - (rightPaddle.y + rightPaddle.height/2)) / (rightPaddle.height/2);
            ball.vy = offset * BALL_SPEED;
        }

        // Score
        if (ball.x - ball.radius <= 0) {
            rightScore += 1;
            ball.reset();
        } else if (ball.x + ball.radius >= SCREEN_WIDTH) {
            leftScore += 1;
            ball.reset();
        }
    }

    function draw() {
        // Clear
        ctx.fillStyle = BLACK;
        ctx.fillRect(0,0,SCREEN_WIDTH,SCREEN_HEIGHT);

        // Middle line
        ctx.strokeStyle = WHITE;
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.moveTo(SCREEN_WIDTH/2, 0);
        ctx.lineTo(SCREEN_WIDTH/2, SCREEN_HEIGHT);
        ctx.stroke();

        // Sprites
        leftPaddle.draw();
        rightPaddle.draw();
        ball.draw();

        // Text
        ctx.fillStyle = WHITE;
        ctx.font = '30px Arial';
        ctx.textAlign = 'center';
        ctx.fillText(`${leftScore} : ${rightScore}`, SCREEN_WIDTH/2, 40);

        ctx.textAlign = 'left';
        ctx.font = '18px Arial';
        const mode = aiMode ? 'AI' : '2 PLAYER';
        ctx.fillText(`Mode: ${mode} (TAB to switch)`, 20, SCREEN_HEIGHT - 30);
        ctx.fillText(`AI Difficulty: ${AI_DIFFICULTY}`, 20, SCREEN_HEIGHT - 10);
    }

    // Main loop
    function loop() {
        if (inMenu) {
            drawMenu();
        } else {
            update();
            draw();
        }
        requestAnimationFrame(loop);
    }

    // Start
    loop();

})();
