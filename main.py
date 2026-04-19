import turtle
import random
import math
import time
import tkinter.messagebox as tkm

screen = turtle.Screen()
screen.setup(900, 900)
screen.bgcolor("black")
turtle.tracer(False)
turtle.colormode(255)

angle_x = 0.5
angle_y = 0.6
scale   = 160

# Global stop flag (used by cosmic loop)
stop_flag = [False]

# MENU

def show_menu():
    stop_flag[0] = True  #  stop any running simulation loop
    screen.clear()
    screen.bgcolor("black")
    screen.title("TurtleSim: Dynamic Systems Engine")
    turtle.tracer(False)
    turtle.colormode(255)

    mt = turtle.Turtle()
    mt.hideturtle()
    mt.penup()
    mt.color("white")
    mt.goto(0, 80)
    mt.write("MAIN MENU", align="center", font=("Menlo", 25, "bold"))
    mt.goto(0, 20)
    mt.write("Press 1 for Cosmic Simulator", align="center", font=("Menlo", 18, "normal"))
    mt.goto(0, -20)
    mt.write("Press 2 for Rubik's Cube",     align="center", font=("Menlo", 18, "normal"))
    mt.goto(0, -60)
    mt.write("Press 3 for Evolution Simulator",     align="center", font=("Menlo", 18, "normal"))
    mt.goto(0, -100)
    mt.write("(Press M in any app to return here)", align="center", font=("Menlo", 12, "normal"))
    screen.update()

    screen.onkey(start_cosmic, "1")
    screen.onkey(start_cube,   "2")
    screen.onkey(start_evolution, "3")
    screen.onkey(None,         "m")  # disable M on menu
    screen.listen()


# RUBIK'S CUBE

def start_cube():
    stop_flag[0] = True
    screen.clear()
    screen.bgcolor("#1a1a2e")
    turtle.tracer(False)
    turtle.colormode(255)

    t = turtle.Turtle()
    t.speed(0)
    t.hideturtle()

    label = turtle.Turtle()
    label.hideturtle()
    label.penup()
    label.color("white")

    COLORS = {
        'W': (255, 255, 255),
        'Y': (255, 213,   0),
        'G': (  0, 155,  72),
        'B': (  0,  70, 173),
        'O': (255,  88,   0),
        'R': (183,  18,  52),
    }

    def make_solved():
        return {
            'U': ['W']*9, 'D': ['Y']*9,
            'F': ['B']*9, 'B': ['G']*9,
            'L': ['O']*9, 'R': ['R']*9,
        }

    cube = make_solved()
    
    tutorial = tkm.askyesno("TurtleSim", "Tutorial?")

    if tutorial:
        #Controls
        tkm.showinfo("Tutorial - Controls",
            "This is a 3D Rubik's Cube simulation.\n\n"
            "You are NOT rotating the cube itself —\n"
            "you are rotating the CAMERA around it.\n\n"
            "Arrow Keys → Rotate view\n"
            "+ / - → Zoom\n\n"
            "U D F B L R → Rotate cube faces\n"
            "Uppercase = Clockwise\n"
            "Lowercase = Counterclockwise"
        )

        # Core Math Idea
        tkm.showinfo("Tutorial - The Math (Intuition)",
            "Each small square has a 3D position (x, y, z).\n\n"
            "Example:\n"
            "(1, 1, 1) = top-front-right corner\n\n"
            "When you rotate the view, we rotate ALL points\n"
            "using math (like spinning the cube in space).\n\n"
            "Then we flatten 3D → 2D to draw it on screen."
        )

        # Rotation Explanation
        tkm.showinfo("Tutorial - Rotation",
            "To rotate the cube, we use trigonometry.\n\n"
            "We apply formulas using sin() and cos().\n\n"
            "For example, rotating around X-axis:\n"
            "y' = y*cos(angle) - z*sin(angle)\n"
            "z' = y*sin(angle) + z*cos(angle)\n\n"
            "This is what makes the cube appear to spin."
        )

        # Projection Explanation
        tkm.showinfo("Tutorial - 3D to 2D",
            "Your screen is 2D, but the cube is 3D.\n\n"
            "So we 'project' points:\n\n"
            "x_screen = x * scale / (z + distance)\n"
            "y_screen = y * scale / (z + distance)\n\n"
            "Closer objects look bigger.\n"
            "Farther objects look smaller.\n\n"
            "That's perspective."
        )

        # Face Rotation Logic
        tkm.showinfo("Tutorial - Cube Moves",
            "Each face is just a list of 9 squares.\n\n"
            "Rotating a face = rearranging those 9 values.\n\n"
            "But ALSO:\n"
            "Edges of neighboring faces must shift.\n\n"
            "This is why moves feel 'real'."
        )
    

    # 3-D helpers
    def rot(x, y, z):
        cx, sx = math.cos(angle_x), math.sin(angle_x)
        y, z   = y*cx - z*sx, y*sx + z*cx
        cy, sy = math.cos(angle_y), math.sin(angle_y)
        x, z   = x*cy + z*sy, -x*sy + z*cy
        return x, y, z

    def proj(x, y, z):
        f = scale / (z + 6)
        return x*f, y*f

    def p3d(x, y, z):
        return proj(*rot(x, y, z))

    # Face quads
    def face_quads():
        quads = []
        step  = 2/3
        def grid(r, c):
            lu = -1 + c*step; hu = lu + step
            lv = -1 + r*step; hv = lv + step
            return lu, hu, lv, hv
        for r in range(3):
            for c in range(3):
                idx = r*3 + c
                lu, hu, lv, hv = grid(r, c)
                quads.append(('U', idx, [(lu,1,lv),(hu,1,lv),(hu,1,hv),(lu,1,hv)]))
                quads.append(('D', idx, [(lu,-1,hv),(hu,-1,hv),(hu,-1,lv),(lu,-1,lv)]))
                quads.append(('F', idx, [(lu,hv,1),(hu,hv,1),(hu,lv,1),(lu,lv,1)]))
                quads.append(('B', idx, [(hu,hv,-1),(lu,hv,-1),(lu,lv,-1),(hu,lv,-1)]))
                quads.append(('L', idx, [(-1,hv,lu),(-1,hv,hu),(-1,lv,hu),(-1,lv,lu)]))
                quads.append(('R', idx, [(1,hv,hu),(1,hv,lu),(1,lv,lu),(1,lv,hu)]))
        return quads

    ALL_QUADS = face_quads()

    def avg_z(corners):
        return sum(rot(*c)[2] for c in corners) / 4

    def draw_sticker(corners_2d, rgb, outline):
        xs = [p[0] for p in corners_2d]
        ys = [p[1] for p in corners_2d]
        t.penup(); t.goto(xs[0], ys[0]); t.pendown()
        t.fillcolor(rgb); t.pencolor(outline); t.pensize(1)
        t.begin_fill()
        for x, y in corners_2d[1:]:
            t.goto(x, y)
        t.goto(xs[0], ys[0])
        t.end_fill()

    def draw_cube_state():
        t.clear()
        stickers = []
        for (face, idx, corners) in ALL_QUADS:
            c2d = [p3d(*v) for v in corners]
            z   = avg_z(corners)
            rgb = COLORS[cube[face][idx]]
            stickers.append((z, c2d, rgb))
        stickers.sort(key=lambda s: s[0])
        for (z, c2d, rgb) in stickers:
            p0, p1, p2 = c2d[0], c2d[1], c2d[2]
            cross = ((p1[0]-p0[0])*(p2[1]-p0[1]) - (p1[1]-p0[1])*(p2[0]-p0[0]))
            if cross < 0:
                continue
            dark = tuple(max(0, v-60) for v in rgb)
            draw_sticker(c2d, rgb, dark)
        screen.update()

    # Move logic
    def rotate_face_cw(face):
        f = cube[face]
        cube[face] = [f[6],f[3],f[0], f[7],f[4],f[1], f[8],f[5],f[2]]

    def rotate_face_ccw(face):
        for _ in range(3):
            rotate_face_cw(face)

    def cycle4(af,ai, bf,bi, cf,ci, df,di):
        for i in range(3):
            tmp = cube[af][ai[i]]
            cube[af][ai[i]] = cube[df][di[i]]
            cube[df][di[i]] = cube[cf][ci[i]]
            cube[cf][ci[i]] = cube[bf][bi[i]]
            cube[bf][bi[i]] = tmp


    def scramble():
        moves = [move_U,move_U_prime,move_D,move_D_prime,
                 move_F,move_F_prime,move_B,move_B_prime,
                 move_L,move_L_prime,move_R,move_R_prime]
        for _ in range(20):
            random.choice(moves)()

    def reset():
        nonlocal cube
        cube = make_solved()
        draw_cube_state()

    # View rotation
    def move_U():
        rotate_face_cw('U')
        cycle4('F',[6,7,8],'L',[6,7,8],'B',[8,7,6],'R',[8,7,6])
        draw_cube_state()

    def move_U_prime():
        rotate_face_ccw('U')
        cycle4('F',[6,7,8],'R',[8,7,6],'B',[8,7,6],'L',[6,7,8])
        draw_cube_state()

    def move_D_prime():
        rotate_face_cw('D')
        cycle4('F',[0,1,2],'L',[0,1,2],'B',[2,1,0],'R',[2,1,0])
        draw_cube_state()

    def move_D():
        rotate_face_ccw('D')
        cycle4('F',[0,1,2],'R',[2,1,0],'B',[2,1,0],'L',[0,1,2])
        draw_cube_state()

    def move_B_prime():
        rotate_face_cw('F')
        cycle4('U',[6,7,8], 'L',[2,5,8], 'D',[8,7,6], 'R',[8,5,2])
        draw_cube_state()

    def move_B():
        rotate_face_ccw('F')
        cycle4('U',[6,7,8], 'R',[8,5,2], 'D',[8,7,6], 'L',[2,5,8])
        draw_cube_state()

    def move_F():
        rotate_face_cw('B')
        cycle4('U',[0,1,2], 'L',[0,3,6], 'D',[2,1,0], 'R',[6,3,0])
        draw_cube_state()

    def move_F_prime():
        rotate_face_ccw('B')
        cycle4('U',[0,1,2], 'R',[6,3,0], 'D',[2,1,0], 'L',[0,3,6])
        draw_cube_state()

    def move_L_prime():
        rotate_face_cw('L')
        cycle4('U',[0,3,6], 'B',[0,3,6], 'D',[6,3,0], 'F',[6,3,0])
        draw_cube_state()

    def move_L():
        rotate_face_ccw('L')
        cycle4('U',[0,3,6], 'F',[6,3,0], 'D',[6,3,0], 'B',[0,3,6])
        draw_cube_state()

    def move_R():
        rotate_face_cw('R')
        cycle4('U',[2,5,8], 'B',[2,5,8], 'D',[8,5,2], 'F',[8,5,2])
        draw_cube_state()

    def move_R_prime():
        rotate_face_ccw('R')
        cycle4('U',[2,5,8], 'F',[8,5,2], 'D',[8,5,2], 'B',[2,5,8])
        draw_cube_state()

    def rotate_left():
        global angle_y
        angle_y -= math.radians(8)
        draw_cube_state()

    def rotate_right():
        global angle_y
        angle_y += math.radians(8)
        draw_cube_state()

    def rotate_up():
        global angle_x
        angle_x -= math.radians(8)
        draw_cube_state()

    def rotate_down():
        global angle_x
        angle_x += math.radians(8)
        draw_cube_state()

    def zoom__in():
        global scale
        if scale < 260:
            scale += 15
            draw_cube_state()

    def zoom__out():
        global scale
        if scale > 80:
            scale -= 15
            draw_cube_state()

    # HUD
    def draw_hud():
        label.clear()
        label.goto(-280, -310)
        label.color("#aaaacc")
        label.write(
            "Arrows: rotate   +/-: zoom   "
            "U/u D/d F/f B/b L/l R/r : moves\n"
            "Uppercase is clockwise, lowercase is counterclockwise\n"
            "S: scramble   0: reset   M: main menu",
            font=("Courier", 15, "normal")
        )

    # Key bindings 
    screen.onkey(rotate_left,  "Left")
    screen.onkey(rotate_right, "Right")
    screen.onkey(rotate_up,    "Up")
    screen.onkey(rotate_down,  "Down")
    screen.onkey(zoom__in,      "equal")
    screen.onkey(zoom__out,     "minus")
    screen.onkey(move_U,       "U")
    screen.onkey(move_U_prime, "u")
    screen.onkey(move_D,       "D")
    screen.onkey(move_D_prime, "d")
    screen.onkey(move_F,       "F")
    screen.onkey(move_F_prime, "f")
    screen.onkey(move_B,       "B")
    screen.onkey(move_B_prime, "b")
    screen.onkey(move_L,       "L")
    screen.onkey(move_L_prime, "l")
    screen.onkey(move_R,       "R")
    screen.onkey(move_R_prime, "r")
    screen.onkey(scramble,     "s")
    screen.onkey(reset,        "0")
    screen.onkey(show_menu,    "m")
    screen.listen()

    draw_hud()
    draw_cube_state()


# COSMIC SIMULATOR

def start_cosmic():
    stop_flag[0] = True # stop any previous loop
    screen.clear()
    screen.bgcolor("black")
    turtle.tracer(False)
    turtle.colormode(255)
    
    tutorial = tkm.askyesno("TurtleSim", "Tutorial?")

    if tutorial:
        steps = [
            ("COSMIC SIMULATOR",
             "You are observing a THREE-BODY SYSTEM:\n\n"
             "• 3 Stars (massive, chaotic motion)\n"
             "• 1 Planet (trying to survive)\n\n"
             "Your goal: see how long the planet survives."),

            ("GRAVITY",
             "All objects attract each other:\n\n"
             "F = G * (m1 * m2) / r²\n\n"
             "• More mass → stronger pull\n"
             "• More distance → weaker pull\n\n"
             "This creates unstable and chaotic motion."),

            ("CHAOS",
             "This is NOT a stable system.\n\n"
             "• Orbits constantly change\n"
             "• Small differences → huge effects\n"
             "• Most systems collapse quickly\n\n"
             "Stable systems are rare."),

            ("TEMPERATURE",
             "The planet’s temperature depends on stars:\n\n"
             "• Too close → TOO HOT\n"
             "• Too far → TOO COLD\n"
             "• Ideal range: 200K – 400K\n\n"
             "Stay near 300K for survival."),

            ("POPULATION",
             "The planet has a civilization:\n\n"
             "• Good temperature → growth\n"
             "• Extreme temperature → decline\n\n"
             "If population reaches 0 → EXTINCTION."),

            ("CONTROLS",
             "Camera:\n"
             "• Arrow Keys → Pan\n"
             "• I → Zoom in\n"
             "• O → Zoom out\n"
             "• 0 → Reset camera\n\n"
             "Simulation:\n"
             "• R → New system\n"
             "• M → Menu"),

            ("HUD",
             "You will see:\n\n"
             "• Time survived\n"
             "• Temperature\n"
             "• Population\n"
             "• Closest star\n"
             "• Gravitational forces\n\n"
             "Warnings will appear if conditions are dangerous."),

            ("START",
             "Press R to generate a system.\n\n"
             "Each run is random.\n"
             "Most will fail.\n\n"
             "Find a system where life lasts as long as possible.")
        ]

        for title, message in steps:
            tkm.showinfo(title, message)

    # Constants
    G          = 1000
    DT         = 0.05
    TRAIL_LEN  = 300
    BODY_SIZE  = 8
    STAR_COLORS = ["yellow", "orange", "red"]
    STAR_NAMES  = ["Star A", "Star B", "Star C"]
    PLANET_COLOR = "cyan"
    BOUNDARY   = 8000
    TEMP_MIN, TEMP_MAX, TEMP_IDEAL = 200, 400, 300

    # Camera
    cam_x = 0.0
    cam_y = 0.0
    zoom = 1.0
    PAN_STEP  = 60
    ZOOM_STEP = 1.2

    def world_to_screen(x, y):
        return (x - cam_x) * zoom, (y - cam_y) * zoom

    # Body
    class Body:
        def __init__(self, name, x, y, vx, vy, mass, color):
            self.name  = name
            self.x, self.y   = x, y
            self.vx, self.vy = vx, vy
            self.mass  = mass
            self.color = color
            self.ax = self.ay = 0
            self.trail = []
            self.t = turtle.Turtle()
            self.t.shape("circle")
            self.t.shapesize(BODY_SIZE / 10)
            self.t.color(color)
            self.t.penup()

        def draw(self):
            self.trail.append((self.x, self.y))
            if len(self.trail) > TRAIL_LEN:
                self.trail.pop(0)
            sx, sy = world_to_screen(self.x, self.y)
            self.t.shapesize((BODY_SIZE / 10) * zoom)
            self.t.goto(sx, sy)
            self.t.clear()
            self.t.write(self.name, font=("Menlo", 15, "normal"))

    # Physics
    def compute_accels(bodies):
        for b in bodies: b.ax = b.ay = 0
        eps = 5
        for i in range(len(bodies)):
            for j in range(i+1, len(bodies)):
                b1, b2 = bodies[i], bodies[j]
                dx, dy = b2.x-b1.x, b2.y-b1.y
                dist = max(50, math.sqrt(dx*dx + dy*dy + eps*eps))
                force = G * b1.mass * b2.mass / (dist*dist)
                fx, fy = force*dx/dist, force*dy/dist
                b1.ax += fx/b1.mass; b1.ay += fy/b1.mass
                b2.ax -= fx/b2.mass; b2.ay -= fy/b2.mass

    def integrate(bodies):
        compute_accels(bodies)
        for b in bodies:
            b.vx += 0.5*b.ax*DT; b.vy += 0.5*b.ay*DT
            b.x  += b.vx*DT;     b.y  += b.vy*DT
        compute_accels(bodies)
        for b in bodies:
            b.vx += 0.5*b.ax*DT; b.vy += 0.5*b.ay*DT

    # Trails
    trail_t = turtle.Turtle()
    trail_t.hideturtle(); trail_t.penup()

    def draw_trails(bodies):
        trail_t.clear()
        for b in bodies:
            if len(b.trail) < 2: continue
            trail_t.color(b.color)
            for x, y in b.trail:
                sx, sy = world_to_screen(x, y)
                trail_t.goto(sx, sy); trail_t.dot(2)

    # Stats
    def compute_temperature(planet, stars):
        total = 0
        for s in stars:
            dx, dy = planet.x-s.x, planet.y-s.y
            dist = max(10, math.sqrt(dx*dx+dy*dy)/10)
            total += G * s.mass * planet.mass / dist
        return max(0, total / 1250)

    def compute_forces(planet, stars):
        forces = []
        for s in stars:
            dx, dy = planet.x-s.x, planet.y-s.y
            dist = max(50, math.sqrt(dx*dx+dy*dy))
            forces.append(G * s.mass * planet.mass / (dist*dist))
        return forces

    def closest_star(planet, stars):
        best_i, best_d = 0, float("inf")
        for i, s in enumerate(stars):
            dx, dy = planet.x-s.x, planet.y-s.y
            d = math.sqrt(dx*dx+dy*dy)
            if d < best_d: best_i, best_d = i, d
        return best_i, best_d // 10

    def update_population(pop, temp):
        if temp < TEMP_MIN or temp > TEMP_MAX:
            pop = int(pop * 0.85)
        else:
            dev = abs(temp - TEMP_IDEAL) / (TEMP_MAX - TEMP_MIN)
            pop = int(pop * (1 + 0.02*(1-dev))) + random.randint(0, 50)
        return max(0, min(pop, 99_999_999_999))

    def format_pop(n):
        if n >= 1_000_000_000: return f"{n/1_000_000_000:.1f}B"
        if n >= 1_000_000:     return f"{n/1_000_000:.1f}M"
        if n >= 1_000:         return f"{n/1_000:.1f}K"
        return str(n)

    # HUD
    hud_t = turtle.Turtle()
    hud_t.hideturtle(); hud_t.penup()

    def draw_hud(elapsed, temp, forces, c_idx, c_dist, pop):
        hud_t.clear()
        hud_t.color("white")
        lines = [
            f"Time:        {int(elapsed)}s",
            f"Temperature: {temp:.0f} K",
            f"Population:  {format_pop(pop)}",
            f"Closest:     {STAR_NAMES[c_idx]} ({c_dist:.0f} u)",
            "", "Forces:",
            f"  {STAR_NAMES[0]}: {forces[0]:.1f}",
            f"  {STAR_NAMES[1]}: {forces[1]:.1f}",
            f"  {STAR_NAMES[2]}: {forces[2]:.1f}",
            "⚠ TOO COLD" if temp < TEMP_MIN else ("⚠ TOO HOT" if temp > TEMP_MAX else "OPTIMAL TEMPERATURE"),
        ]
        if pop == 0: lines.append("✗ EXTINCT")
        lines.append("")
        lines.append("M: main menu")
        lines.append("R: reset")
        lines.append("Arrow keys: pan")
        lines.append("I/O: zoom in/out")
        lines.append("0: reset camera")
        for i, line in enumerate(lines):
            hud_t.goto(-440, 420 - i*24)
            hud_t.write(line, font=("Courier", 12, "normal"))

    # System generation
    def random_system():
        bodies = []
        for i in range(3):
            x  = random.uniform(-300, 300)
            y  = random.uniform(-300, 300)
            vx = random.uniform(-2, 2)
            vy = random.uniform(-2, 2)
            mass = random.uniform(600, 1200)
            bodies.append(Body(STAR_NAMES[i], x, y, vx, vy, mass, STAR_COLORS[i]))
        s = bodies[0]; r = 200
        bodies.append(Body("Planet", s.x+r, s.y, s.vx,
                           s.vy + math.sqrt(G*s.mass/r), 3, PLANET_COLOR))
        return bodies

    def do_reset(state):
        for b in state["bodies"]:
            b.t.hideturtle(); b.t.clear()
        trail_t.clear(); hud_t.clear()
        state["bodies"]    = random_system()
        state["step"]      = 0
        state["start"]     = time.time()
        state["pop"]       = 1_000_000
        state["reset_req"] = False

    def escaped(bodies):
        return any(abs(b.x) > BOUNDARY or abs(b.y) > BOUNDARY for b in bodies)

    # Camera controls
    def pan_left():
        nonlocal cam_x
        cam_x -= PAN_STEP / zoom
    def pan_right():
        nonlocal cam_x
        cam_x += PAN_STEP / zoom
    def pan_up():
        nonlocal cam_y
        cam_y += PAN_STEP / zoom
    def pan_down():
        nonlocal cam_y
        cam_y -= PAN_STEP / zoom
    def zoom_in():
        nonlocal zoom
        zoom *= ZOOM_STEP
    def zoom_out():
        nonlocal zoom
        zoom /= ZOOM_STEP
    def reset_zoom():
        nonlocal cam_x
        nonlocal cam_y
        nonlocal zoom
        cam_x, cam_y, zoom = 0, 0, 1.0

    state = {
        "bodies":    random_system(),
        "step":      0,
        "start":     time.time(),
        "pop":       1_000_000,
        "reset_req": False,
    }

    def request_reset(): state["reset_req"] = True

    screen.onkey(pan_left,       "Left")
    screen.onkey(pan_right,      "Right")
    screen.onkey(pan_up,         "Up")
    screen.onkey(pan_down,       "Down")
    screen.onkey(zoom_in,        "i")
    screen.onkey(zoom_out,       "o")
    screen.onkey(request_reset,  "r")
    screen.onkey(show_menu,      "m")
    screen.onkey(reset_zoom, "0")
    screen.listen()

    # Event-driven loop via ontimer
    stop_flag[0] = False

    def tick():
        if stop_flag[0]:
            return  # stop when switching scenes

        try:
            if state["reset_req"] or escaped(state["bodies"]):
                do_reset(state)

            integrate(state["bodies"])
            draw_trails(state["bodies"])
            for b in state["bodies"]:
                b.draw()

            if state["step"] % 5 == 0:
                planet = state["bodies"][3]
                stars  = state["bodies"][:3]
                elapsed = time.time() - state["start"]
                temp    = compute_temperature(planet, stars)
                forces  = compute_forces(planet, stars)
                c_idx, c_dist = closest_star(planet, stars)
                state["pop"] = update_population(state["pop"], temp)
                draw_hud(elapsed, temp, forces, c_idx, c_dist, state["pop"])

            screen.update()
            state["step"] += 1
            screen.ontimer(tick, 16)   # ~60 fps

        except turtle.Terminator:
            pass

    # Show a brief intro then start ticking
    intro_t = turtle.Turtle()
    intro_t.hideturtle(); intro_t.penup(); intro_t.color("white")
    intro_t.goto(0, 60)
    intro_t.write("THREE-BODY SIMULATOR", align="center", font=("Courier", 16, "bold"))
    intro_t.goto(0, 20)
    intro_t.write("Arrow Keys: pan  I/O: zoom   R: reset   M: menu",
                  align="center", font=("Courier", 11, "normal"))
    intro_t.goto(0, -20)
    intro_t.write("Press R to begin...", align="center", font=("Courier", 11, "italic"))
    screen.update()

    def start_ticking():
        intro_t.clear()
        screen.onkey(request_reset, "r")   # restore r = reset
        tick()

    screen.onkey(start_ticking, "r")
    screen.listen()


def start_evolution():
    stop_flag[0] = False

    screen.clear()
    screen.bgcolor("black")
    turtle.tracer(False)

    import random
    import math
    import time

    W, H = 350, 250

    draw = turtle.Turtle()
    draw.hideturtle()
    draw.penup()

    hud = turtle.Turtle()
    hud.hideturtle()
    hud.penup()
    hud.color("white")

    stats = turtle.Turtle()
    stats.hideturtle()
    stats.penup()
    stats.color("white")

    # SETTINGS

    MAX_GEN = 15   # adjustable 10–20
    gen = 1

    ROUND_TIME = 15
    round_start = time.time()

    selected = None
    started = False

    def food_count(g):
        return max(1, MAX_GEN + 1 - g)

    # START SCREEN
    ui = turtle.Turtle()
    ui.hideturtle()
    ui.penup()
    ui.color("white")

    tutorial = tkm.askyesno("TurtleSim", "Tutorial?")

    if tutorial:
        steps = [
            ("EVOLUTION SIMULATOR",
            "This is a NATURAL SELECTION simulation.\n\n"
            "Creatures compete for limited food.\n"
            "Only the successful ones survive and reproduce."),

            ("GOAL",
            "Each round, creatures must find food.\n\n"
            "• Eat food → survive\n"
            "• Eat more → reproduce\n"
            "• Eat nothing → die\n\n"
            "Try to evolve the best population."),

            ("TRAITS",
            "Each creature has:\n\n"
            "• Speed → how fast it moves\n"
            "• Vision → how far it can detect food\n\n"
            "These traits determine survival."),

            ("COLORS",
            "Creature color shows performance:\n\n"
            "• Red → starving (0 food)\n"
            "• Yellow → survived (1 food)\n"
            "• Cyan → strong (2+ food, can reproduce)"),

            ("EVOLUTION",
            "Creatures that eat 2+ food reproduce.\n\n"
            "Their offspring have slightly mutated traits.\n\n"
            "Over generations, better traits spread."),

            ("FOOD SYSTEM",
            "Food becomes more scarce over time.\n\n"
            "Later generations have fewer food pieces.\n\n"
            "This increases difficulty and selection pressure."),

            ("CONTROLS",
            "• R → Start simulation\n"
            "• Click creature → view its stats (speed, vision, food)\n"
            "• + / - → change max generations (before start)\n"
            "• M → return to menu"),

            ("STRATEGY",
            "Balance is key:\n\n"
            "• Too slow → can't reach food\n"
            "• Too fast → inefficient wandering\n"
            "• Low vision → misses food\n"
            "• High vision → better targeting\n\n"
            "Watch evolution find the balance."),

            ("START",
            "Press R to begin.\n\n"
            "Observe how traits evolve over generations.\n"
            "Will your population survive?")
            ]

        for title, message in steps:
            tkm.showinfo(title, message)



    def draw_start_screen():
        draw.clear()
        hud.clear()
        stats.clear()
        ui.clear()

        ui.goto(0, 100)
        ui.write("EVOLUTION SIMULATOR", align="center",
                 font=("Courier", 20, "bold"))

        ui.goto(0, 50)
        ui.write("Press R to Start", align="center",
                 font=("Courier", 14, "normal"))

        ui.goto(0, 0)
        ui.write(f"MAX GENERATIONS: {MAX_GEN}", align="center",
                 font=("Courier", 14, "normal"))

        ui.goto(-100, -50)
        ui.write("[-]", align="center", font=("Courier", 18, "bold"))

        ui.goto(100, -50)
        ui.write("[+]", align="center", font=("Courier", 18, "bold"))

        screen.update()

    def handle_menu_click(x, y):
        nonlocal MAX_GEN
        if -150 < x < -50 and -80 < y < -20:
            if MAX_GEN > 10:
                MAX_GEN -= 1
                draw_start_screen()

        if 50 < x < 150 and -80 < y < -20:
            if MAX_GEN < 20:
                MAX_GEN += 1
                draw_start_screen()

    # CREATURE

    class Creature:
        def __init__(self, speed, vision):
            self.x = random.randint(-W, W)
            self.y = random.randint(-H, H)

            self.vx = 0
            self.vy = 0

            self.speed = speed
            self.vision = vision

            self.food = 0
            self.alive = True

            self.t = turtle.Turtle()
            self.t.shape("circle")
            self.t.penup()

        def get_color(self):
            if self.food >= 2:
                return "cyan"
            elif self.food == 1:
                return "yellow"
            else:
                return "red"

        def sense(self):
            best = None
            best_d = self.vision * self.vision

            for fx, fy in food:
                dx = fx - self.x
                dy = fy - self.y
                d2 = dx*dx + dy*dy

                if d2 < best_d:
                    best_d = d2
                    best = (fx, fy)

            return best

        def update(self):
            if not self.alive:
                return

            if self.food >= 2:
                self.vx *= 0.2
                self.vy *= 0.2
                self.x += self.vx
                self.y += self.vy
                return

            target = self.sense()

            if target:
                dx = target[0] - self.x
                dy = target[1] - self.y
                dist = math.sqrt(dx*dx + dy*dy) + 0.001

                self.vx += dx/dist * 0.9
                self.vy += dy/dist * 0.9
            else:
                self.vx += random.uniform(-0.6, 0.6)
                self.vy += random.uniform(-0.6, 0.6)

            sp = math.sqrt(self.vx*self.vx + self.vy*self.vy)
            if sp > self.speed:
                self.vx *= self.speed / sp
                self.vy *= self.speed / sp

            self.x += self.vx
            self.y += self.vy

            if self.x < -W or self.x > W:
                self.vx *= -1
            if self.y < -H or self.y > H:
                self.vy *= -1

        def eat(self):
            if not self.alive:
                return

            for f in food:
                if abs(self.x - f[0]) < 10 and abs(self.y - f[1]) < 10:
                    self.food += 1
                    f[0], f[1] = 9999, 9999
                    break

        def draw(self):
            if self.alive:
                self.t.color(self.get_color())
                self.t.goto(self.x, self.y)

        def kill(self):
            self.alive = False
            self.t.hideturtle()

    # STATE

    def spawn_food():
        return [
            [random.randint(-W, W), random.randint(-H, H)]
            for _ in range(food_count(gen))
        ]

    pop = []
    food = []

    def start_game():
        nonlocal started, pop, food, gen, round_start, selected

        for c in pop:
            c.t.hideturtle()
            c.t.clear()

        pop.clear()
        food.clear()
        selected = None

        started = True
        ui.clear()

        gen = 1
        round_start = time.time()

        pop.extend([
            Creature(
                speed=random.uniform(1.5, 3.5),
                vision=random.uniform(40, 80)
            )
            for _ in range(food_count(gen))
        ])
        food.extend(spawn_food())

    # CLICK SYSTEM

    def find_clicked(x, y):
        best = None
        best_d = 30 * 30

        for c in pop:
            dx = c.x - x
            dy = c.y - y
            d2 = dx*dx + dy*dy

            if d2 < best_d:
                best_d = d2
                best = c

        return best

    def draw_stats(c):
        stats.clear()
        if not c:
            return

        stats.goto(-420, -250)
        stats.write(
            f"SELECTED\n"
            f"Speed: {c.speed:.2f}\n"
            f"Vision: {c.vision:.2f}\n"
            f"Food: {c.food}\n"
            f"State: {c.get_color()}",
            font=("Courier", 14, "normal")
        )

    def on_click(x, y):
        nonlocal selected
        selected = find_clicked(x, y)
        draw_stats(selected)

    def global_click(x, y):
        if not started:
            handle_menu_click(x, y)
        else:
            on_click(x, y)

    screen.onclick(global_click)

    def increase_gen():
        nonlocal MAX_GEN
        if not started and MAX_GEN < 20:
            MAX_GEN += 1
            draw_start_screen()

    def decrease_gen():
        nonlocal MAX_GEN
        if not started and MAX_GEN > 10:
            MAX_GEN -= 1
            draw_start_screen()


    # EVOLUTION

    def next_gen():
        nonlocal pop, food, gen, round_start

        survivors = [c for c in pop if c.food >= 1]

        if not survivors:
            pop[:] = [
                Creature(
                    speed=random.uniform(1.5, 3.5),
                    vision=random.uniform(40, 80)
                )
                for _ in range(food_count(gen))
            ]
            food[:] = spawn_food()
            return

        new_pop = []

        for parent in survivors:
            new_pop.append(parent)

            if parent.food >= 2:
                child = Creature(
                    speed=max(0.5, min(5, parent.speed + random.uniform(-0.3, 0.3))),
                    vision=max(20, min(100, parent.vision + random.uniform(-5, 5)))
                )
                new_pop.append(child)

        for c in pop:
            if c not in new_pop:
                c.kill()

        pop[:] = new_pop

        for c in pop:
            c.food = 0

        gen += 1
        food[:] = spawn_food()
        round_start = time.time()


    # LOOP

    def loop():
        nonlocal round_start

        if stop_flag[0]:
            return

        if not started:
            draw_start_screen()
            screen.ontimer(loop, 30)
            return

        draw.clear()
        hud.clear()

        draw.color("green")
        for f in food:
            draw.goto(f[0], f[1])
            draw.dot(6)

        for c in pop:
            c.update()
            c.eat()
            c.draw()

        food[:] = [f for f in food if f[0] != 9999]

        time_up = time.time() - round_start > ROUND_TIME
        all_food_gone = len(food) == 0

        if (time_up or all_food_gone) and gen < MAX_GEN:
            next_gen()

        hud.goto(-420, 200)
        hud.write(
            f"Generation: {gen}/{MAX_GEN}\nPopulation: {len(pop)}\nFood: {len(food)}",
            font=("Courier", 14, "normal")
        )

        draw_stats(selected)

        screen.update()
        screen.ontimer(loop, 30)

    screen.onkey(start_game, "r")
    screen.onkey(show_menu, "m")
    screen.onkey(increase_gen, "plus")   # + key
    screen.onkey(decrease_gen, "minus")   # - key
    screen.listen()

    loop()    
    
# Entry point
show_menu()
turtle.mainloop()
