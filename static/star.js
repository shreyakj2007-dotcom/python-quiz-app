document.addEventListener("DOMContentLoaded", () => {
    // 1. Create Canvas for Background & Trail
    const canvas = document.createElement("canvas");
    const ctx = canvas.getContext("2d");
    
    // Style the canvas to sit fixed in the background
    canvas.style.position = "fixed";
    canvas.style.top = "0";
    canvas.style.left = "0";
    canvas.style.width = "100%";
    canvas.style.height = "100%";
    canvas.style.pointerEvents = "none";
    canvas.style.zIndex = "-1";
    document.body.appendChild(canvas);
    let width, height;
    const bgStars = [];
    const trailStars = [];
    // Resize handler
    function resize() {
        width = canvas.width = window.innerWidth;
        height = canvas.height = window.innerHeight;
        
        bgStars.length = 0;
        // Generate static background twinkling stars
        for(let i=0; i<150; i++) {
            bgStars.push({
                x: Math.random() * width,
                y: Math.random() * height,
                r: Math.random() * 1.5,
                opacity: Math.random(),
                speed: (Math.random() * 0.02) + 0.005
            });
        }
    }
    window.addEventListener("resize", resize);
    resize();
    // 2. Mouse Move listener for Trail Stars
    window.addEventListener("mousemove", (e) => {
        // Only add occasionally to avoid too many particles
        if (Math.random() > 0.3) {
            trailStars.push({
                x: e.clientX,
                y: e.clientY,
                r: Math.random() * 4 + 2, // Star size
                opacity: 1,
                vx: (Math.random() - 0.5) * 1.5, // Horizontal drift
                vy: (Math.random() * 1.5) + 0.5, // Fall down
                rot: Math.random() * Math.PI * 2, // Initial rotation
                rotSpeed: (Math.random() - 0.5) * 0.2 // Rotation speed
            });
        }
    });
    // Helper: Draw a perfect 5-point star
    function drawStar(x, y, r, opacity, rot=0) {
        ctx.save();
        ctx.translate(x, y);
        ctx.rotate(rot);
        ctx.beginPath();
        for(let i = 0; i < 5; i++) {
            ctx.lineTo(Math.cos( (18 + i*72) / 180 * Math.PI ) * r,
                       -Math.sin( (18 + i*72) / 180 * Math.PI ) * r);
            ctx.lineTo(Math.cos( (54 + i*72) / 180 * Math.PI ) * (r/2),
                       -Math.sin( (54 + i*72) / 180 * Math.PI ) * (r/2));
        }
        ctx.closePath();
        ctx.fillStyle = `rgba(255, 215, 0, ${opacity})`; // Gold star color
        ctx.fill();
        ctx.restore();
    }
    // Helper: Draw a simple circle (for background dots)
    function drawCircle(x, y, r, opacity) {
        ctx.beginPath();
        ctx.arc(x, y, r, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(255, 255, 255, ${opacity})`;
        ctx.fill();
    }
    // Main animation loop
    function animate() {
        ctx.clearRect(0, 0, width, height);
        // Draw and update background twinkling stars
        bgStars.forEach(s => {
            s.opacity += s.speed;
            if(s.opacity > 1 || s.opacity < 0.1) {
                s.speed = -s.speed; // reverse twinkle direction
            }
            drawCircle(s.x, s.y, s.r, s.opacity);
        });
        // Draw and update mouse trail stars
        for(let i = trailStars.length - 1; i >= 0; i--) {
            let s = trailStars[i];
            
            s.x += s.vx;
            s.y += s.vy;
            s.opacity -= 0.02; // Fade out speed
            s.rot += s.rotSpeed;
            
            if(s.opacity <= 0) {
                trailStars.splice(i, 1);
                continue;
            }
            drawStar(s.x, s.y, s.r, s.opacity, s.rot);
        }
        requestAnimationFrame(animate);
    }
    
    // Start animation
    animate();
});
