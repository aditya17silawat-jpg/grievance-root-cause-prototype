import math
import random
import pygame

pygame.init()
WIDTH, HEIGHT = 1100, 750
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Save the Insect - X-Ray Creature Game")
clock = pygame.time.Clock()
font = pygame.font.SysFont("arial", 15, bold=True)
big_font = pygame.font.SysFont("arial", 36, bold=True)

BG_COLOR = (6, 8, 20)
GLOW_COLOR = (30, 60, 140)
BONE_MAIN = (235, 245, 255)
BONE_DIM = (140, 175, 230)
PANEL_BG = (16, 22, 46)
ACTIVE_BG = (38, 82, 190)
PREY_COLOR = (90, 255, 165)
PREY_GLOW = (20, 110, 70)
DANGER_COLOR = (255, 80, 90)

CREATURES = ["Lizard", "Snake", "Scorpion", "Dragon", "Centipede"]
SPEED_MODES = {
    "Low": 2.6,
    "Medium": 4.5,
    "High": 7.2,
}
SPEED_ORDER = ["Low", "Medium", "High"]


def draw_glow_line(surface, color, glow_color, p1, p2, width=2):
    pygame.draw.line(surface, glow_color, p1, p2, width + 4)
    pygame.draw.line(surface, color, p1, p2, width)


class Segment:
    def __init__(self, x, y, length, angle=0):
        self.x = x
        self.y = y
        self.length = length
        self.angle = angle

    def move_head_towards(self, tx, ty, speed):
        dx = tx - self.x
        dy = ty - self.y
        dist = math.hypot(dx, dy)
        if dist > 0.001:
            self.angle = math.atan2(dy, dx)
            step = min(speed, dist)
            self.x += math.cos(self.angle) * step
            self.y += math.sin(self.angle) * step

    def follow_leader(self, lx, ly):
        dx = lx - self.x
        dy = ly - self.y
        dist = math.hypot(dx, dy)
        if dist > 0.001:
            self.angle = math.atan2(dy, dx)
            self.x = lx - math.cos(self.angle) * self.length
            self.y = ly - math.sin(self.angle) * self.length


class Leg:
    def __init__(self, spine_idx, side, upper_len=34, lower_len=40, reach=54, step_dist=58):
        self.spine_idx = spine_idx
        self.side = side
        self.upper_len = upper_len
        self.lower_len = lower_len
        self.reach = reach
        self.step_dist = step_dist
        self.foot_x = 0.0
        self.foot_y = 0.0
        self.target_x = 0.0
        self.target_y = 0.0
        self.start_x = 0.0
        self.start_y = 0.0
        self.step_progress = 1.0

    def reset_position(self, spine):
        seg = spine[min(self.spine_idx, len(spine) - 1)]
        perp = seg.angle + (math.pi / 2) * self.side
        self.foot_x = seg.x + math.cos(perp) * self.reach
        self.foot_y = seg.y + math.sin(perp) * self.reach
        self.target_x = self.foot_x
        self.target_y = self.foot_y
        self.step_progress = 1.0

    def update(self, spine, opposite_leg, speed_factor=1.0):
        if self.spine_idx >= len(spine):
            return
        seg = spine[self.spine_idx]
        perp_angle = seg.angle + (math.pi / 2) * self.side

        ideal_x = seg.x + math.cos(seg.angle) * 14 + math.cos(perp_angle) * self.reach
        ideal_y = seg.y + math.sin(seg.angle) * 14 + math.sin(perp_angle) * self.reach

        dist = math.hypot(ideal_x - self.foot_x, ideal_y - self.foot_y)
        can_step = True if opposite_leg is None else opposite_leg.step_progress >= 0.65

        if dist > self.step_dist and self.step_progress >= 1.0 and can_step:
            self.start_x = self.foot_x
            self.start_y = self.foot_y
            self.target_x = ideal_x + math.cos(seg.angle) * 22
            self.target_y = ideal_y + math.sin(seg.angle) * 22
            self.step_progress = 0.0

        if self.step_progress < 1.0:
            step_rate = min(0.38, 0.14 * speed_factor)
            self.step_progress = min(1.0, self.step_progress + step_rate)
            t = self.step_progress * self.step_progress * (3 - 2 * self.step_progress)
            self.foot_x = self.start_x + (self.target_x - self.start_x) * t
            self.foot_y = self.start_y + (self.target_y - self.start_y) * t

    def draw(self, surface, spine):
        if self.spine_idx >= len(spine):
            return
        seg = spine[self.spine_idx]
        perp = seg.angle + (math.pi / 2) * self.side
        shoulder_x = seg.x + math.cos(perp) * 9
        shoulder_y = seg.y + math.sin(perp) * 9

        draw_glow_line(surface, BONE_DIM, GLOW_COLOR, (seg.x, seg.y), (shoulder_x, shoulder_y), 2)

        dx = self.foot_x - shoulder_x
        dy = self.foot_y - shoulder_y
        total_len = self.upper_len + self.lower_len
        dist = max(1.0, min(math.hypot(dx, dy), total_len - 1))
        angle_to_foot = math.atan2(dy, dx)

        cos_angle = (self.upper_len**2 + dist**2 - self.lower_len**2) / (2 * self.upper_len * dist)
        cos_angle = max(-1.0, min(1.0, cos_angle))
        bend_dir = -1 if self.spine_idx < len(spine) // 2 else 1
        knee_angle = angle_to_foot + math.acos(cos_angle) * self.side * bend_dir

        knee_x = shoulder_x + math.cos(knee_angle) * self.upper_len
        knee_y = shoulder_y + math.sin(knee_angle) * self.upper_len

        draw_glow_line(surface, BONE_MAIN, GLOW_COLOR, (shoulder_x, shoulder_y), (knee_x, knee_y), 2)
        draw_glow_line(surface, BONE_MAIN, GLOW_COLOR, (knee_x, knee_y), (self.foot_x, self.foot_y), 2)
        pygame.draw.circle(surface, BONE_MAIN, (int(shoulder_x), int(shoulder_y)), 3)
        pygame.draw.circle(surface, BONE_MAIN, (int(knee_x), int(knee_y)), 3)

        for offset in [-0.45, 0.0, 0.45]:
            toe_angle = seg.angle + offset * self.side
            toe_x = self.foot_x + math.cos(toe_angle) * 8
            toe_y = self.foot_y + math.sin(toe_angle) * 8
            pygame.draw.line(surface, BONE_MAIN, (self.foot_x, self.foot_y), (toe_x, toe_y), 1)


class InsectPrey:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.angle = 0.0
        self.leg_phase = 0.0

    def update(self, mx, my, pred_x, pred_y, t_anim):
        dx_p = self.x - pred_x
        dy_p = self.y - pred_y
        dist_p = math.hypot(dx_p, dy_p)

        dodge_x = 0.0
        dodge_y = 0.0
        if 1 < dist_p < 130:
            strength = (130 - dist_p) / 130
            dodge_x = (dx_p / dist_p) * strength * 10
            dodge_y = (dy_p / dist_p) * strength * 10

        jitter_x = math.sin(t_anim * 14) * 1.8
        jitter_y = math.cos(t_anim * 17) * 1.8

        target_x = max(30, min(WIDTH - 30, mx + dodge_x + jitter_x))
        target_y = max(75, min(HEIGHT - 30, my + dodge_y + jitter_y))

        vx = (target_x - self.x) * 0.25
        vy = (target_y - self.y) * 0.25
        if math.hypot(vx, vy) > 0.2:
            self.angle = math.atan2(vy, vx)
            self.leg_phase += 0.45

        self.x += vx
        self.y += vy

    def draw(self, surface):
        pygame.draw.circle(surface, PREY_GLOW, (int(self.x), int(self.y)), 18)

        for side in [-1, 1]:
            for idx, ang_off in enumerate([-0.7, 0.0, 0.7]):
                swing = math.sin(self.leg_phase + idx * 1.4 + side) * 0.25
                leg_ang = self.angle + side * (math.pi / 2 + ang_off * 0.5) + swing
                kx = self.x + math.cos(leg_ang) * 9
                ky = self.y + math.sin(leg_ang) * 9
                tx = self.x + math.cos(leg_ang + side * 0.3) * 16
                ty = self.y + math.sin(leg_ang + side * 0.3) * 16
                pygame.draw.line(surface, PREY_COLOR, (self.x, self.y), (kx, ky), 2)
                pygame.draw.line(surface, PREY_COLOR, (kx, ky), (tx, ty), 1)

        back_x = self.x - math.cos(self.angle) * 7
        back_y = self.y - math.sin(self.angle) * 7
        head_x = self.x + math.cos(self.angle) * 7
        head_y = self.y + math.sin(self.angle) * 7

        pygame.draw.circle(surface, PREY_COLOR, (int(back_x), int(back_y)), 6)
        pygame.draw.circle(surface, (210, 255, 230), (int(self.x), int(self.y)), 5)
        pygame.draw.circle(surface, PREY_COLOR, (int(head_x), int(head_y)), 4)


def build_creature(creature_name, center_x, center_y):
    if creature_name == "Snake":
        num_seg, seg_len = 65, 9
    elif creature_name == "Scorpion":
        num_seg, seg_len = 36, 9
    elif creature_name == "Centipede":
        num_seg, seg_len = 48, 10
    elif creature_name == "Dragon":
        num_seg, seg_len = 56, 10
    else:  # Lizard
        num_seg, seg_len = 50, 10

    spine = [Segment(center_x - i * seg_len, center_y, seg_len) for i in range(num_seg)]
    leg_pairs = []

    if creature_name == "Lizard":
        indices = [7, 22]
        leg_pairs = [(Leg(idx, -1, 34, 40, 52, 55), Leg(idx, 1, 34, 40, 52, 55)) for idx in indices]
    elif creature_name == "Dragon":
        indices = [7, 24]
        leg_pairs = [(Leg(idx, -1, 38, 44, 56, 60), Leg(idx, 1, 38, 44, 56, 60)) for idx in indices]
    elif creature_name == "Scorpion":
        indices = [6, 10, 14, 18]
        leg_pairs = [(Leg(idx, -1, 24, 28, 38, 42), Leg(idx, 1, 24, 28, 38, 42)) for idx in indices]
    elif creature_name == "Centipede":
        indices = list(range(4, num_seg - 4, 3))
        leg_pairs = [(Leg(idx, -1, 18, 22, 30, 34), Leg(idx, 1, 18, 22, 30, 34)) for idx in indices]

    for left_leg, right_leg in leg_pairs:
        left_leg.reset_position(spine)
        right_leg.reset_position(spine)

    return spine, leg_pairs


def draw_head_and_extras(surface, creature_name, spine, t_anim):
    head = spine[0]
    ang = head.angle
    hx, hy = head.x, head.y

    def pt(forward, side):
        return (
            hx + math.cos(ang) * forward - math.sin(ang) * side,
            hy + math.sin(ang) * forward + math.cos(ang) * side,
        )

    if creature_name == "Scorpion":
        for side in [-1, 1]:
            p_base = pt(8, side * 12)
            p_joint = pt(22 + math.sin(t_anim * 3 + side) * 3, side * 22)
            p_tip = pt(34, side * 14)
            draw_glow_line(surface, BONE_MAIN, GLOW_COLOR, p_base, p_joint, 3)
            draw_glow_line(surface, BONE_MAIN, GLOW_COLOR, p_joint, p_tip, 3)
            pygame.draw.line(surface, BONE_DIM, p_tip, pt(40, side * 10), 2)
            pygame.draw.line(surface, BONE_DIM, p_tip, pt(39, side * 19), 2)

        tail_end = spine[-1]
        stinger_x = tail_end.x - math.cos(tail_end.angle) * 12
        stinger_y = tail_end.y - math.sin(tail_end.angle) * 12 - 8
        draw_glow_line(surface, BONE_MAIN, GLOW_COLOR, (tail_end.x, tail_end.y), (stinger_x, stinger_y), 3)
        pygame.draw.circle(surface, BONE_MAIN, (int(stinger_x), int(stinger_y)), 4)

    elif creature_name == "Dragon":
        for side in [-1, 1]:
            draw_glow_line(surface, BONE_MAIN, GLOW_COLOR, pt(-6, side * 8), pt(-22, side * 18), 3)

        w_seg = spine[min(9, len(spine) - 1)]
        flap = math.sin(t_anim * 5) * 0.35
        for side in [-1, 1]:
            base_ang = w_seg.angle + side * (1.2 + flap)
            mid_x = w_seg.x + math.cos(base_ang) * 65
            mid_y = w_seg.y + math.sin(base_ang) * 65
            tip_x = w_seg.x + math.cos(base_ang + side * 0.4) * 125
            tip_y = w_seg.y + math.sin(base_ang + side * 0.4) * 125

            draw_glow_line(surface, BONE_MAIN, GLOW_COLOR, (w_seg.x, w_seg.y), (mid_x, mid_y), 3)
            draw_glow_line(surface, BONE_MAIN, GLOW_COLOR, (mid_x, mid_y), (tip_x, tip_y), 2)

            for r_ang_off in [-0.25, 0.0, 0.25]:
                rib_x = mid_x + math.cos(base_ang + r_ang_off * side) * 45
                rib_y = mid_y + math.sin(base_ang + r_ang_off * side) * 45
                pygame.draw.line(surface, BONE_DIM, (mid_x, mid_y), (rib_x, rib_y), 1)

    skull_pts = [
        pt(26, 0),
        pt(14, 8),
        pt(2, 13),
        pt(-8, 10),
        pt(-12, 0),
        pt(-8, -10),
        pt(2, -13),
        pt(14, -8),
    ]
    pygame.draw.polygon(surface, GLOW_COLOR, skull_pts, 5)
    pygame.draw.polygon(surface, BONE_MAIN, skull_pts, 2)

    for side in [-1, 1]:
        ex, ey = pt(5, side * 6)
        pygame.draw.circle(surface, BG_COLOR, (int(ex), int(ey)), 4)
        pygame.draw.circle(surface, BONE_DIM, (int(ex), int(ey)), 4, 1)


def draw_curved_rib(surface, seg, rib_len):
    perp = seg.angle + math.pi / 2
    back_curve = seg.angle + math.pi
    for side in [-1, 1]:
        pts = [(seg.x, seg.y)]
        for step in range(1, 5):
            t = step / 4.0
            out_dist = rib_len * math.sin(t * math.pi * 0.75)
            back_dist = (t**1.8) * (rib_len * 0.65)
            px = seg.x + math.cos(perp * side) * out_dist + math.cos(back_curve) * back_dist
            py = seg.y + math.sin(perp * side) * out_dist + math.sin(back_curve) * back_dist
            pts.append((px, py))
        pygame.draw.lines(surface, GLOW_COLOR, False, pts, 3)
        pygame.draw.lines(surface, BONE_DIM, False, pts, 1)


def draw_hud(surface, current_creature, current_speed_mode, survival_pts):
    creature_buttons = []
    start_x = 16
    y = 14
    btn_w = 104
    btn_h = 34
    gap = 6

    for idx, name in enumerate(CREATURES):
        rect = pygame.Rect(start_x + idx * (btn_w + gap), y, btn_w, btn_h)
        is_active = name == current_creature
        pygame.draw.rect(surface, ACTIVE_BG if is_active else PANEL_BG, rect, border_radius=8)
        pygame.draw.rect(surface, BONE_MAIN if is_active else BONE_DIM, rect, 2, border_radius=8)

        label = font.render(f"{idx + 1}. {name}", True, BONE_MAIN)
        surface.blit(label, label.get_rect(center=rect.center))
        creature_buttons.append((rect, name))

    speed_buttons = []
    sp_btn_w = 66
    sp_start_x = start_x + len(CREATURES) * (btn_w + gap) + 14
    for idx, mode in enumerate(SPEED_ORDER):
        rect = pygame.Rect(sp_start_x + idx * (sp_btn_w + gap), y, sp_btn_w, btn_h)
        is_active = mode == current_speed_mode
        pygame.draw.rect(surface, ACTIVE_BG if is_active else PANEL_BG, rect, border_radius=8)
        pygame.draw.rect(surface, PREY_COLOR if is_active else BONE_DIM, rect, 2, border_radius=8)

        label = font.render(mode, True, PREY_COLOR if is_active else BONE_MAIN)
        surface.blit(label, label.get_rect(center=rect.center))
        speed_buttons.append((rect, mode))

    stats_text = font.render(f"Score: {int(survival_pts)}", True, PREY_COLOR)
    surface.blit(stats_text, (WIDTH - stats_text.get_width() - 20, 22))
    return creature_buttons, speed_buttons


def reset_game(creature_name):
    start_x = random.choice([160, WIDTH - 160])
    start_y = random.randint(150, HEIGHT - 120)
    spine, leg_pairs = build_creature(creature_name, start_x, start_y)
    prey_x = WIDTH - start_x
    prey_y = HEIGHT // 2
    prey = InsectPrey(prey_x, prey_y)
    return spine, leg_pairs, prey, 0.0, False


current_creature = "Lizard"
current_speed_mode = "Low"
spine, leg_pairs, prey, survival_pts, game_over = reset_game(current_creature)
game_started = False

start_btn = pygame.Rect(WIDTH // 2 - 100, HEIGHT // 2 + 25, 200, 48)
restart_btn = pygame.Rect(WIDTH // 2 - 95, HEIGHT // 2 + 45, 190, 44)
t_anim = 0.0

running = True
while running:
    screen.fill(BG_COLOR)
    t_anim += 0.04
    creature_speed = SPEED_MODES[current_speed_mode]
    speed_factor = creature_speed / SPEED_MODES["Low"]
    creature_buttons, speed_buttons = draw_hud(screen, current_creature, current_speed_mode, survival_pts)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            key_map = {
                pygame.K_1: "Lizard",
                pygame.K_2: "Snake",
                pygame.K_3: "Scorpion",
                pygame.K_4: "Dragon",
                pygame.K_5: "Centipede",
            }
            speed_key_map = {
                pygame.K_l: "Low",
                pygame.K_m: "Medium",
                pygame.K_h: "High",
            }
            if event.key in key_map:
                new_creature = key_map[event.key]
                if new_creature != current_creature:
                    current_creature = new_creature
                    spine, leg_pairs = build_creature(current_creature, spine[0].x, spine[0].y)
            elif event.key in speed_key_map:
                current_speed_mode = speed_key_map[event.key]
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE) and not game_started and not game_over:
                game_started = True
            elif event.key == pygame.K_r and game_over:
                spine, leg_pairs, prey, survival_pts, game_over = reset_game(current_creature)
                game_started = True

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if not game_started and not game_over and start_btn.collidepoint(event.pos):
                game_started = True
            elif game_over and restart_btn.collidepoint(event.pos):
                spine, leg_pairs, prey, survival_pts, game_over = reset_game(current_creature)
                game_started = True
            else:
                for rect, name in creature_buttons:
                    if rect.collidepoint(event.pos) and name != current_creature:
                        current_creature = name
                        spine, leg_pairs = build_creature(current_creature, spine[0].x, spine[0].y)
                for rect, mode in speed_buttons:
                    if rect.collidepoint(event.pos):
                        current_speed_mode = mode

    if game_started and not game_over:
        mx, my = pygame.mouse.get_pos()
        prey.update(mx, my, spine[0].x, spine[0].y, t_anim)

        spine[0].move_head_towards(prey.x, prey.y, creature_speed)
        for i in range(1, len(spine)):
            spine[i].follow_leader(spine[i - 1].x, spine[i - 1].y)

        if math.hypot(spine[0].x - prey.x, spine[0].y - prey.y) < 22:
            game_over = True
        else:
            survival_pts += 0.1 * speed_factor

    num_segments = len(spine)
    if current_creature in ("Lizard", "Dragon", "Snake"):
        rib_end = min(26, num_segments - 2)
        for i in range(3, rib_end):
            rib_scale = math.sin(((i - 2) / max(1, rib_end - 2)) * math.pi)
            rib_len = 7 + rib_scale * (26 if current_creature != "Snake" else 16)
            draw_curved_rib(screen, spine[i], rib_len)

    for left_leg, right_leg in leg_pairs:
        if game_started and not game_over:
            left_leg.update(spine, right_leg, speed_factor)
            right_leg.update(spine, left_leg, speed_factor)
        left_leg.draw(screen, spine)
        right_leg.draw(screen, spine)

    for i in range(num_segments - 1):
        p1 = (spine[i].x, spine[i].y)
        p2 = (spine[i + 1].x, spine[i + 1].y)
        thickness = max(1, int(4 * (1 - i / num_segments)))
        draw_glow_line(screen, BONE_MAIN, GLOW_COLOR, p1, p2, thickness)

        node_r = max(1, int(3.5 * (1 - i / num_segments)))
        pygame.draw.circle(screen, BONE_MAIN, (int(p1[0]), int(p1[1])), node_r)

        if i >= num_segments // 2 and i % 2 == 0:
            spike_len = max(3, int(9 * (1 - (i - num_segments // 2) / max(1, num_segments // 2))))
            perp = spine[i].angle + math.pi / 2
            s1 = (p1[0] + math.cos(perp) * spike_len, p1[1] + math.sin(perp) * spike_len)
            s2 = (p1[0] - math.cos(perp) * spike_len, p1[1] - math.sin(perp) * spike_len)
            pygame.draw.line(screen, BONE_DIM, s1, s2, 1)

    draw_head_and_extras(screen, current_creature, spine, t_anim)
    if not game_over:
        prey.draw(screen)

    if not game_started and not game_over:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((6, 8, 20, 150))
        screen.blit(overlay, (0, 0))

        title_txt = big_font.render("SAVE THE INSECT", True, BONE_MAIN)
        sub_txt = font.render("Move mouse to guide the insect away from the creature", True, PREY_COLOR)
        screen.blit(title_txt, title_txt.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 55)))
        screen.blit(sub_txt, sub_txt.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 12)))

        pygame.draw.rect(screen, ACTIVE_BG, start_btn, border_radius=8)
        pygame.draw.rect(screen, PREY_COLOR, start_btn, 2, border_radius=8)
        btn_txt = font.render("Start Game", True, BONE_MAIN)
        screen.blit(btn_txt, btn_txt.get_rect(center=start_btn.center))

    if game_over:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((6, 8, 20, 175))
        screen.blit(overlay, (0, 0))

        over_txt = big_font.render("GAME OVER", True, DANGER_COLOR)
        score_txt = font.render(
            f"Final Score: {int(survival_pts)}  |  Mode: {current_speed_mode}  |  Press R to Restart",
            True,
            BONE_MAIN,
        )
        screen.blit(over_txt, over_txt.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 45)))
        screen.blit(score_txt, score_txt.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 5)))

        pygame.draw.rect(screen, ACTIVE_BG, restart_btn, border_radius=8)
        pygame.draw.rect(screen, BONE_MAIN, restart_btn, 2, border_radius=8)
        btn_txt = font.render("Restart Game", True, BONE_MAIN)
        screen.blit(btn_txt, btn_txt.get_rect(center=restart_btn.center))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()