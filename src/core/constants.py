"""
constants.py - Hospital Escape: Survival Horror
All game-wide configuration constants in one place.
"""

# ---------------------------------------------------------------------------
# Window / Display
# ---------------------------------------------------------------------------
WINDOW_TITLE = "Hospital Escape - Survival Horror"
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
TARGET_FPS = 60
FULLSCREEN = False
ANISOTROPIC_DEGREE = 4

# ---------------------------------------------------------------------------
# Physics
# ---------------------------------------------------------------------------
GRAVITY = -9.8

# ---------------------------------------------------------------------------
# Player Movement
# ---------------------------------------------------------------------------
PLAYER_SPEED = 8.0          # units per second (walk)
PLAYER_SPRINT_SPEED = 14.0  # units per second (sprint)
PLAYER_CROUCH_SPEED = 4.0   # units per second (crouch)
PLAYER_JUMP_FORCE = 5.0     # initial vertical velocity
PLAYER_HEIGHT = 1.8         # capsule height when standing
PLAYER_CROUCH_HEIGHT = 1.0  # capsule height when crouching
PLAYER_RADIUS = 0.4         # capsule radius
PLAYER_MASS = 80.0          # kg (used if physics engine is active)
PLAYER_STEP_HEIGHT = 0.4    # max step the player can climb without jumping
PLAYER_EYE_HEIGHT = 1.65    # camera height when standing
PLAYER_CROUCH_EYE_HEIGHT = 0.85

# ---------------------------------------------------------------------------
# Player Stats
# ---------------------------------------------------------------------------
MAX_HEALTH = 100
MAX_LIVES = 5
LOW_HEALTH_THRESHOLD = 25   # below this the HUD flashes red
HEALTH_REGEN_RATE = 0.0     # HP per second (0 = no passive regen)
HEALTH_REGEN_DELAY = 10.0   # seconds after last damage before regen starts

# ---------------------------------------------------------------------------
# Timing
# ---------------------------------------------------------------------------
GAME_TIME_LIMIT = 1800      # 30 minutes in seconds
LOW_TIME_THRESHOLD = 300    # 5 minutes – HUD turns orange/red

# ---------------------------------------------------------------------------
# Camera / Mouse
# ---------------------------------------------------------------------------
MOUSE_SENSITIVITY = 0.2
CAMERA_FOV = 75.0
CAMERA_NEAR_CLIP = 0.1
CAMERA_FAR_CLIP = 500.0
CAMERA_BOB_AMPLITUDE = 0.06   # walking head-bob height
CAMERA_BOB_FREQUENCY = 2.2    # walking head-bob cycles per second
CAMERA_SPRINT_BOB_AMPLITUDE = 0.12
CAMERA_SPRINT_BOB_FREQUENCY = 3.0
CAMERA_PITCH_LIMIT = 85.0     # max look-up / look-down angle (degrees)

# ---------------------------------------------------------------------------
# Flashlight
# ---------------------------------------------------------------------------
FLASHLIGHT_BATTERY_MAX = 300.0       # seconds of battery life at full charge
FLASHLIGHT_BATTERY_DRAIN_RATE = 0.1  # battery units drained per second
FLASHLIGHT_BATTERY_LOW = 30.0        # below this, light flickers
FLASHLIGHT_INNER_ANGLE = 15.0        # inner cone angle (degrees)
FLASHLIGHT_OUTER_ANGLE = 40.0        # outer cone angle (degrees)
FLASHLIGHT_RANGE = 60.0              # max illumination distance

# ---------------------------------------------------------------------------
# Weapon Constants
# Keys: name, damage, ammo_max, ammo_reserve, fire_rate (rps), range,
#       reload_time (s), spread, is_automatic, critical_hit_chance
# ---------------------------------------------------------------------------
CRITICAL_HIT_CHANCE = 0.2  # global base crit chance (20 %)

WEAPON_FISTS = {
    "name": "Fists",
    "damage": 15,
    "ammo_max": 0,
    "ammo_reserve": 0,
    "fire_rate": 1.5,
    "range": 2.0,
    "reload_time": 0.0,
    "spread": 0.0,
    "is_automatic": False,
    "critical_hit_chance": CRITICAL_HIT_CHANCE,
}

WEAPON_SCALPEL = {
    "name": "Scalpel",
    "damage": 30,
    "ammo_max": 0,
    "ammo_reserve": 0,
    "fire_rate": 2.0,
    "range": 1.8,
    "reload_time": 0.0,
    "spread": 0.0,
    "is_automatic": False,
    "critical_hit_chance": CRITICAL_HIT_CHANCE + 0.1,
}

WEAPON_PISTOL = {
    "name": "Pistol",
    "damage": 35,
    "ammo_max": 12,
    "ammo_reserve": 60,
    "fire_rate": 3.0,
    "range": 50.0,
    "reload_time": 1.5,
    "spread": 0.02,
    "is_automatic": False,
    "critical_hit_chance": CRITICAL_HIT_CHANCE,
}

WEAPON_SHOTGUN = {
    "name": "Shotgun",
    "damage": 80,       # per pellet; fires 8 pellets
    "ammo_max": 6,
    "ammo_reserve": 30,
    "fire_rate": 0.8,
    "range": 20.0,
    "reload_time": 2.5,
    "spread": 0.12,
    "is_automatic": False,
    "critical_hit_chance": CRITICAL_HIT_CHANCE,
    "pellets": 8,
}

WEAPON_SMG = {
    "name": "SMG",
    "damage": 22,
    "ammo_max": 30,
    "ammo_reserve": 120,
    "fire_rate": 10.0,
    "range": 35.0,
    "reload_time": 2.0,
    "spread": 0.05,
    "is_automatic": True,
    "critical_hit_chance": CRITICAL_HIT_CHANCE,
}

WEAPON_ASSAULT_RIFLE = {
    "name": "Assault Rifle",
    "damage": 40,
    "ammo_max": 30,
    "ammo_reserve": 90,
    "fire_rate": 7.0,
    "range": 80.0,
    "reload_time": 2.3,
    "spread": 0.03,
    "is_automatic": True,
    "critical_hit_chance": CRITICAL_HIT_CHANCE,
}

WEAPON_SNIPER_RIFLE = {
    "name": "Sniper Rifle",
    "damage": 150,
    "ammo_max": 5,
    "ammo_reserve": 20,
    "fire_rate": 0.5,
    "range": 200.0,
    "reload_time": 3.5,
    "spread": 0.005,
    "is_automatic": False,
    "critical_hit_chance": CRITICAL_HIT_CHANCE + 0.2,
}

WEAPON_FLAMETHROWER = {
    "name": "Flamethrower",
    "damage": 12,       # per tick (continuous)
    "ammo_max": 100,    # fuel units
    "ammo_reserve": 200,
    "fire_rate": 20.0,  # ticks per second
    "range": 8.0,
    "reload_time": 3.0,
    "spread": 0.25,
    "is_automatic": True,
    "critical_hit_chance": 0.0,
}

WEAPON_GRENADE_LAUNCHER = {
    "name": "Grenade Launcher",
    "damage": 200,      # blast damage at epicentre
    "ammo_max": 4,
    "ammo_reserve": 16,
    "fire_rate": 0.6,
    "range": 100.0,
    "reload_time": 3.0,
    "spread": 0.0,
    "is_automatic": False,
    "critical_hit_chance": 0.0,
    "blast_radius": 5.0,
}

WEAPON_MINIGUN = {
    "name": "Minigun",
    "damage": 25,
    "ammo_max": 200,
    "ammo_reserve": 400,
    "fire_rate": 20.0,
    "range": 60.0,
    "reload_time": 5.0,
    "spread": 0.08,
    "is_automatic": True,
    "critical_hit_chance": CRITICAL_HIT_CHANCE,
    "spin_up_time": 1.2,  # seconds before first shot
}

# Ordered list used for weapon cycling
ALL_WEAPONS = [
    WEAPON_FISTS,
    WEAPON_SCALPEL,
    WEAPON_PISTOL,
    WEAPON_SHOTGUN,
    WEAPON_SMG,
    WEAPON_ASSAULT_RIFLE,
    WEAPON_SNIPER_RIFLE,
    WEAPON_FLAMETHROWER,
    WEAPON_GRENADE_LAUNCHER,
    WEAPON_MINIGUN,
]

# ---------------------------------------------------------------------------
# Enemy Constants (5 Zombie Types)
# ---------------------------------------------------------------------------
ZOMBIE_SOUND_DETECTION_RANGE = 150.0  # units – zombies hear footsteps/shots
ZOMBIE_VISION_RANGE = 100.0           # units – line-of-sight range
ZOMBIE_VISION_ANGLE = 45.0            # half-angle (total 90-degree cone)
ZOMBIE_ATTACK_RANGE = 2.5             # units – melee strike distance
ZOMBIE_PATH_UPDATE_RATE = 0.3         # seconds between AI path recalculations
ZOMBIE_WANDER_RADIUS = 15.0           # random wander circle radius
ZOMBIE_ALERT_DECAY_TIME = 8.0         # seconds before zombie forgets player

ZOMBIE_WALKER = {
    "type": "walker",
    "health": 80,
    "speed": 3.0,
    "sprint_speed": 5.5,
    "damage": 12,
    "detection_range": 30.0,
    "attack_rate": 1.2,      # attacks per second
    "xp_value": 10,
    "loot_chance": 0.3,
}

ZOMBIE_RUNNER = {
    "type": "runner",
    "health": 50,
    "speed": 7.0,
    "sprint_speed": 10.0,
    "damage": 8,
    "detection_range": 40.0,
    "attack_rate": 2.0,
    "xp_value": 15,
    "loot_chance": 0.2,
}

ZOMBIE_BRUTE = {
    "type": "brute",
    "health": 300,
    "speed": 2.0,
    "sprint_speed": 3.5,
    "damage": 35,
    "detection_range": 20.0,
    "attack_rate": 0.7,
    "xp_value": 40,
    "loot_chance": 0.6,
}

ZOMBIE_CRAWLER = {
    "type": "crawler",
    "health": 40,
    "speed": 4.5,
    "sprint_speed": 6.0,
    "damage": 6,
    "detection_range": 15.0,
    "attack_rate": 2.5,
    "xp_value": 8,
    "loot_chance": 0.15,
    "is_low": True,          # moves along floor – harder to hit
}

ZOMBIE_SCREAMER = {
    "type": "screamer",
    "health": 60,
    "speed": 3.5,
    "sprint_speed": 5.0,
    "damage": 5,
    "detection_range": 60.0,   # large – it screams to alert others
    "attack_rate": 0.5,
    "xp_value": 20,
    "loot_chance": 0.25,
    "alert_radius": 40.0,      # radius of its scream alert
    "scream_cooldown": 10.0,
}

ALL_ZOMBIE_TYPES = [
    ZOMBIE_WALKER,
    ZOMBIE_RUNNER,
    ZOMBIE_BRUTE,
    ZOMBIE_CRAWLER,
    ZOMBIE_SCREAMER,
]

# ---------------------------------------------------------------------------
# Boss Zombie
# ---------------------------------------------------------------------------
BOSS_ZOMBIE = {
    "type": "boss",
    "health": 500,
    "speed": 4.0,
    "sprint_speed": 7.0,
    "damage": 50,
    "detection_range": 80.0,
    "attack_rate": 0.8,
    "xp_value": 500,
    "loot_chance": 1.0,
    "stage_thresholds": [333, 166],   # HP values where boss changes phase
    "stage_2_speed_bonus": 1.5,
    "stage_3_speed_bonus": 2.0,
    "stage_3_damage_bonus": 1.5,
}

# ---------------------------------------------------------------------------
# Key / Door Colors
# ---------------------------------------------------------------------------
RED_KEY = "red"
BLUE_KEY = "blue"
GREEN_KEY = "green"
YELLOW_KEY = "yellow"

KEY_COLORS = [RED_KEY, BLUE_KEY, GREEN_KEY, YELLOW_KEY]

# ---------------------------------------------------------------------------
# Map / Floor Constants
# ---------------------------------------------------------------------------
FLOOR_BASEMENT = 0
FLOOR_FIRST = 1
FLOOR_SECOND = 2
FLOOR_THIRD = 3

FLOOR_NAMES = {
    FLOOR_BASEMENT: "Basement",
    FLOOR_FIRST: "1st Floor",
    FLOOR_SECOND: "2nd Floor",
    FLOOR_THIRD: "3rd Floor",
}

FLOOR_HEIGHTS = {
    FLOOR_BASEMENT: -4.0,
    FLOOR_FIRST: 0.0,
    FLOOR_SECOND: 4.5,
    FLOOR_THIRD: 9.0,
}

# ---------------------------------------------------------------------------
# HUD
# ---------------------------------------------------------------------------
HUD_FONT_SIZE_LARGE = 24
HUD_FONT_SIZE_MEDIUM = 18
HUD_FONT_SIZE_SMALL = 14
HUD_HEALTH_BAR_WIDTH = 0.35
HUD_HEALTH_BAR_HEIGHT = 0.04
HUD_ALPHA = 0.85
HUD_DAMAGE_FLASH_DURATION = 0.25  # seconds

# ---------------------------------------------------------------------------
# Colors (RGBA tuples for Panda3D)
# ---------------------------------------------------------------------------
RED = (1, 0, 0, 1)
GREEN = (0, 1, 0, 1)
BLUE = (0, 0, 1, 1)
WHITE = (1, 1, 1, 1)
BLACK = (0, 0, 0, 1)
YELLOW = (1, 1, 0, 1)
ORANGE = (1, 0.5, 0, 1)
DARK_RED = (0.5, 0, 0, 1)
DARK_GREEN = (0, 0.5, 0, 1)
GRAY = (0.5, 0.5, 0.5, 1)
LIGHT_GRAY = (0.8, 0.8, 0.8, 1)
TRANSPARENT = (0, 0, 0, 0)
BLOOD_RED = (0.7, 0.0, 0.0, 0.8)
FLASHLIGHT_COLOR = (1.0, 0.95, 0.85, 1)  # warm white

HUD_COLOR_NORMAL = WHITE
HUD_COLOR_WARNING = ORANGE
HUD_COLOR_DANGER = RED
HUD_COLOR_HEALTH_FULL = GREEN
HUD_COLOR_HEALTH_LOW = RED
HUD_COLOR_BATTERY_FULL = (0.4, 0.8, 1.0, 1)   # light blue
HUD_COLOR_BATTERY_LOW = ORANGE

# ---------------------------------------------------------------------------
# Audio Volumes (0.0 – 1.0)
# ---------------------------------------------------------------------------
MASTER_VOLUME = 0.8
MUSIC_VOLUME = 0.5
SFX_VOLUME = 0.9
VOICE_VOLUME = 1.0

# ---------------------------------------------------------------------------
# Audio Paths (relative to assets/)
# ---------------------------------------------------------------------------
AUDIO_BASE = "assets/audio"
MUSIC_MENU = f"{AUDIO_BASE}/music/menu_theme.ogg"
MUSIC_GAMEPLAY = f"{AUDIO_BASE}/music/gameplay_ambient.ogg"
MUSIC_BOSS = f"{AUDIO_BASE}/music/boss_fight.ogg"
MUSIC_VICTORY = f"{AUDIO_BASE}/music/victory.ogg"
MUSIC_GAME_OVER = f"{AUDIO_BASE}/music/game_over.ogg"

SFX_FOOTSTEP_WALK = f"{AUDIO_BASE}/sfx/footstep_walk.ogg"
SFX_FOOTSTEP_RUN = f"{AUDIO_BASE}/sfx/footstep_run.ogg"
SFX_PLAYER_HURT = f"{AUDIO_BASE}/sfx/player_hurt.ogg"
SFX_PLAYER_DEATH = f"{AUDIO_BASE}/sfx/player_death.ogg"
SFX_ZOMBIE_GROAN = f"{AUDIO_BASE}/sfx/zombie_groan.ogg"
SFX_ZOMBIE_ATTACK = f"{AUDIO_BASE}/sfx/zombie_attack.ogg"
SFX_ZOMBIE_DEATH = f"{AUDIO_BASE}/sfx/zombie_death.ogg"
SFX_ZOMBIE_SCREAM = f"{AUDIO_BASE}/sfx/zombie_scream.ogg"
SFX_GUN_PISTOL = f"{AUDIO_BASE}/sfx/gun_pistol.ogg"
SFX_GUN_SHOTGUN = f"{AUDIO_BASE}/sfx/gun_shotgun.ogg"
SFX_GUN_RELOAD = f"{AUDIO_BASE}/sfx/gun_reload.ogg"
SFX_DOOR_UNLOCK = f"{AUDIO_BASE}/sfx/door_unlock.ogg"
SFX_DOOR_OPEN = f"{AUDIO_BASE}/sfx/door_open.ogg"
SFX_KEY_PICKUP = f"{AUDIO_BASE}/sfx/key_pickup.ogg"
SFX_ITEM_PICKUP = f"{AUDIO_BASE}/sfx/item_pickup.ogg"
SFX_FLASHLIGHT_CLICK = f"{AUDIO_BASE}/sfx/flashlight_click.ogg"
SFX_HEARTBEAT = f"{AUDIO_BASE}/sfx/heartbeat.ogg"
SFX_CHECKPOINT = f"{AUDIO_BASE}/sfx/checkpoint.ogg"

# ---------------------------------------------------------------------------
# Particle Effect Settings
# ---------------------------------------------------------------------------
BLOOD_PARTICLE_COUNT = 40
BLOOD_PARTICLE_LIFETIME = 1.2     # seconds
BLOOD_PARTICLE_SPEED = 5.0        # units per second
BLOOD_PARTICLE_SPREAD = 0.8       # radians half-cone

MUZZLE_FLASH_PARTICLE_COUNT = 10
MUZZLE_FLASH_LIFETIME = 0.08

EXPLOSION_PARTICLE_COUNT = 80
EXPLOSION_PARTICLE_LIFETIME = 2.0
EXPLOSION_PARTICLE_SPEED = 8.0

SMOKE_PARTICLE_COUNT = 30
SMOKE_PARTICLE_LIFETIME = 3.5
SMOKE_PARTICLE_SPEED = 0.8

DUST_PARTICLE_COUNT = 15
DUST_PARTICLE_LIFETIME = 1.0

# ---------------------------------------------------------------------------
# Game State Constants
# ---------------------------------------------------------------------------
STATE_MENU = "MENU"
STATE_PLAYING = "PLAYING"
STATE_PAUSED = "PAUSED"
STATE_GAME_OVER = "GAME_OVER"
STATE_VICTORY = "VICTORY"
STATE_LOADING = "LOADING"
STATE_CUTSCENE = "CUTSCENE"

# ---------------------------------------------------------------------------
# Checkpoint Constants
# ---------------------------------------------------------------------------
CHECKPOINT_RADIUS = 2.0           # how close player must be to activate
CHECKPOINT_SAVE_INTERVAL = 0.0    # 0 = immediate on trigger
MAX_CHECKPOINTS_PER_FLOOR = 3

# Checkpoint IDs per floor (used as save-state keys)
CHECKPOINT_BASEMENT_START = "basement_start"
CHECKPOINT_BASEMENT_MID = "basement_mid"
CHECKPOINT_FLOOR1_START = "floor1_start"
CHECKPOINT_FLOOR1_MID = "floor1_mid"
CHECKPOINT_FLOOR2_START = "floor2_start"
CHECKPOINT_FLOOR2_MID = "floor2_mid"
CHECKPOINT_FLOOR3_START = "floor3_start"

# ---------------------------------------------------------------------------
# Objectives (in order)
# ---------------------------------------------------------------------------
OBJECTIVES = [
    "Find the basement generator and restore power.",
    "Locate the Red Key in the basement morgue.",
    "Reach the 1st floor and find the security office.",
    "Retrieve the Blue Key from the operating room.",
    "Access the 2nd floor pharmacy and collect medicine.",
    "Find the Green Key in the patient ward.",
    "Reach the 3rd floor and confront the Director.",
    "Escape through the rooftop helipad.",
]

# ---------------------------------------------------------------------------
# Lighting / Atmosphere
# ---------------------------------------------------------------------------
AMBIENT_LIGHT_COLOR = (0.05, 0.04, 0.04, 1)    # near-black red-tinted ambient
FOG_COLOR = (0.02, 0.02, 0.03, 1)               # dark blue-grey fog
FOG_DENSITY = 0.04                               # exponential fog density
FOG_NEAR = 5.0
FOG_FAR = 80.0

# Flickering corridor lights
FLICKER_MIN_INTERVAL = 0.05   # seconds
FLICKER_MAX_INTERVAL = 0.4
FLICKER_CHANCE = 0.08          # probability per frame at 60 fps

# ---------------------------------------------------------------------------
# Collision Bitmasks (Panda3D)
# ---------------------------------------------------------------------------
COLLISION_MASK_FLOOR = 0x01
COLLISION_MASK_WALL = 0x02
COLLISION_MASK_ENEMY = 0x04
COLLISION_MASK_PLAYER = 0x08
COLLISION_MASK_ITEM = 0x10
COLLISION_MASK_TRIGGER = 0x20

# ---------------------------------------------------------------------------
# Inventory
# ---------------------------------------------------------------------------
MAX_INVENTORY_SLOTS = 8
MAX_MEDKIT_STACK = 5
MEDKIT_HEAL_AMOUNT = 40
BANDAGE_HEAL_AMOUNT = 15
PAINKILLER_HEAL_AMOUNT = 25
ADRENALINE_SPRINT_DURATION = 10.0  # seconds of unlimited sprint

# ---------------------------------------------------------------------------
# Scoring
# ---------------------------------------------------------------------------
SCORE_ZOMBIE_KILL = 100
SCORE_KEY_FOUND = 500
SCORE_OBJECTIVE_COMPLETE = 1000
SCORE_BOSS_KILL = 5000
SCORE_TIME_BONUS_PER_SECOND = 2    # bonus per second remaining on victory
SCORE_LIVES_BONUS = 1000           # bonus per life remaining on victory
