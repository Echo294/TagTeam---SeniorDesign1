
"use strict";

document.addEventListener("DOMContentLoaded", () => {

    // Create background canvas
    const canvas = document.createElement("canvas");
    canvas.id = "tagteam-background";
    canvas.setAttribute("aria-hidden", "true");
    document.body.prepend(canvas);

    const ctx = canvas.getContext("2d");

    // Animation settings
    const PIXEL_SCALE = 3;
    const FRAME_SIZE = 32;
    const FRAME_COUNT = 12;
    const FPS = 12;

    const GROUND_HEIGHT = 24;

    let width;
    let height;

    // Load character sprites
    const character1 = new Image();
    character1.src = "assets/sprites/character1.png";

    const character2 = new Image();
    character2.src = "assets/sprites/character2.png";

    const reducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    );

    // Resize canvas to fit screen
    function resize() {
        width = Math.ceil(window.innerWidth / PIXEL_SCALE);
        height = Math.ceil(window.innerHeight / PIXEL_SCALE);

        canvas.width = width;
        canvas.height = height;

        ctx.imageSmoothingEnabled = false;
    }

    window.addEventListener("resize", resize);
    resize();

    // Draw pixel rectangles
    function rect(x, y, w, h, color) {
        ctx.fillStyle = color;

        ctx.fillRect(
            Math.floor(x),
            Math.floor(y),
            w,
            h
        );
    }

    // =====================================
    // BACKGROUND WALLS
    // =====================================

    function drawWalls(time) {

        rect(0, 0, width, height, "#36383b");

        const spacing = 144;
        const offset = (time * 9) % spacing;

        for (
            let x = -offset;
            x < width;
            x += spacing
        ) {
            rect(x, 0, 140, height, "#3d3f42");
            rect(x + 4, 4, 132, height, "#383a3d");

            // Vertical panel details
            rect(x + 10, 0, 4, height, "#414347");
            rect(x + 125, 0, 4, height, "#2c2e31");

            // Horizontal wall details
            for (let y = 20; y < height; y += 58) {

                rect(x + 22, y, 88, 2, "#303235");

                rect(x + 26, y + 6, 3, 3, "#54565a");
                rect(x + 104, y + 6, 3, 3, "#54565a");
            }
        }
    }

    // =====================================
    // INDUSTRIAL STRUCTURES
    // =====================================

    function drawStructures(time) {

        const spacing = 210;
        const offset = (time * 24) % spacing;

        for (
            let x = -offset - spacing;
            x < width;
            x += spacing
        ) {

            // Support pillars
            rect(x, 0, 24, height, "#292b2e");
            rect(x + 4, 0, 4, height, "#4c4e51");

            // Metal support brackets
            rect(x - 12, 55, 48, 12, "#4b4d50");
            rect(x - 12, 67, 48, 5, "#242629");

            // Floating grey platforms
            const platformY = Math.floor(height * 0.35);

            rect(x + 24, platformY, 94, 10, "#626468");
            rect(x + 24, platformY + 10, 94, 5, "#25272a");

            const lowerY = Math.floor(height * 0.65);

            rect(x + 24, lowerY, 60, 10, "#515356");
            rect(x + 24, lowerY + 10, 60, 5, "#282a2d");
        }
    }

    // =====================================
    // MOVING GROUND PLATFORM
    // =====================================

    function drawGround(time) {

        const groundY = height - GROUND_HEIGHT;

        rect(0, groundY, width, GROUND_HEIGHT, "#242629");

        // Platform surface
        rect(0, groundY, width, 3, "#898b8d");
        rect(0, groundY + 3, width, 4, "#535558");

        const spacing = 32;
        const offset = (time * 100) % spacing;

        // Scrolling floor panels
        for (
            let x = -offset;
            x < width;
            x += spacing
        ) {
            rect(x, groundY + 9, 28, 13, "#393b3e");
            rect(x + 3, groundY + 11, 22, 2, "#484a4d");
            rect(x + 5, groundY + 17, 2, 2, "#66686a");
            rect(x + 22, groundY + 17, 2, 2, "#66686a");
        }
    }

    // =====================================
    // CHARACTER SPRITE ANIMATION
    // =====================================

    function drawCharacter(sprite, x, time, phase) {

        if (!sprite.complete || !sprite.naturalWidth) {
            return;
        }

        const frame =
            Math.floor(time * FPS + phase) % FRAME_COUNT;

        const groundY = height - GROUND_HEIGHT;
        const y = groundY - FRAME_SIZE;

        // Character shadow
        rect(x + 5, groundY - 2, 23, 2, "#1c1d20");

        // Draw current running frame
        ctx.drawImage(
            sprite,

            frame * FRAME_SIZE,
            0,
            FRAME_SIZE,
            FRAME_SIZE,

            Math.floor(x),
            y,
            FRAME_SIZE,
            FRAME_SIZE
        );
    }

    // =====================================
    // MAIN ANIMATION LOOP
    // =====================================

    function animate(timestamp) {

        const time = reducedMotion.matches
            ? 0
            : timestamp / 1000;

        ctx.clearRect(0, 0, width, height);

        drawWalls(time);
        drawStructures(time);
        drawGround(time);

        // Character positions
        const characterX = Math.floor(width * 0.15);

        drawCharacter(
            character1,
            characterX,
            time,
            0
        );

        drawCharacter(
            character2,
            characterX + 42,
            time,
            2
        );

        requestAnimationFrame(animate);
    }

    requestAnimationFrame(animate);

});
