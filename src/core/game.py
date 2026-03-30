"""
game.py - Hospital Escape: Survival Horror
Main Game class: inherits from Panda3D ShowBase and orchestrates every
subsystem (player, enemies, environment, UI, audio, effects, NPCs).
"""

from __future__ import annotations

import sys
import os
import math
import random
import time
from typing import Dict, List, Optional, Tuple

# ---------------------------------------------------------------------------
# Panda3D core imports
# ---------------------------------------------------------------------------
from direct.showbase.ShowBase import ShowBase  # type: ignore
from direct.task import Task  # type: ignore
from direct.gui.OnscreenText import OnscreenText  # type: ignore
from direct.gui.DirectGui import (  # type: ignore
    DirectFrame,
    DirectButton,
    DirectLabel,
    DirectWaitBar,
)
from direct.interval.IntervalGlobal import (  # type: ignore
    Sequence,
    Parallel,
    Func,
    Wait,
    LerpColorScaleInterval,
)
from panda3d.core import (  # type: ignore
    AmbientLight,
    DirectionalLight,
    PointLight,
    Spotlight,
    PerspectiveLens,
    NodePath,
    Vec3,
    Vec4,
    Point3,
    LColor,
    BitMask32,
    CollisionTraverser,
    CollisionHandlerPusher,
    CollisionHandlerQueue,
    CollisionNode,
    CollisionSphere,
    CollisionRay,
    CollisionSegment,
    CollisionBox,
    TextNode,
    Fog,
    CardMaker,
    TransparencyAttrib,
    AntialiasAttrib,
    WindowProperties,
)

# ---------------------------------------------------------------------------
# Game constants
# ---------------------------------------------------------------------------
from src.core.constants import (
    # Window
    WINDOW_TITLE, WINDOW_WIDTH, WINDOW_HEIGHT, TARGET_FPS,
    # Physics / movement
    GRAVITY, PLAYER_SPEED, PLAYER_SPRINT_SPEED, PLAYER_CROUCH_SPEED,
    PLAYER_HEIGHT, PLAYER_CROUCH_HEIGHT, PLAYER_RADIUS,
    PLAYER_EYE_HEIGHT, PLAYER_CROUCH_EYE_HEIGHT,
    PLAYER_JUMP_FORCE, MOUSE_SENSITIVITY, CAMERA_FOV,
    CAMERA_NEAR_CLIP, CAMERA_FAR_CLIP, CAMERA_PITCH_LIMIT,
    # Player stats
    MAX_HEALTH, MAX_LIVES, LOW_HEALTH_THRESHOLD,
    HEALTH_REGEN_RATE, HEALTH_REGEN_DELAY,
    # Timing
    GAME_TIME_LIMIT, LOW_TIME_THRESHOLD,
    # Flashlight
    FLASHLIGHT_BATTERY_MAX, FLASHLIGHT_BATTERY_DRAIN_RATE,
    FLASHLIGHT_BATTERY_LOW, FLASHLIGHT_RANGE,
    FLASHLIGHT_INNER_ANGLE, FLASHLIGHT_OUTER_ANGLE, FLASHLIGHT_COLOR,
    # Enemies
    ZOMBIE_VISION_RANGE, ZOMBIE_VISION_ANGLE, ZOMBIE_ATTACK_RANGE,
    ZOMBIE_SOUND_DETECTION_RANGE,
    ZOMBIE_WALKER, ZOMBIE_RUNNER, ZOMBIE_BRUTE, ZOMBIE_CRAWLER,
    ZOMBIE_SCREAMER, BOSS_ZOMBIE, ALL_ZOMBIE_TYPES,
    # Keys / floors
    RED_KEY, BLUE_KEY, GREEN_KEY, YELLOW_KEY, KEY_COLORS,
    FLOOR_BASEMENT, FLOOR_FIRST, FLOOR_SECOND, FLOOR_THIRD,
    FLOOR_NAMES, FLOOR_HEIGHTS,
    # Colors
    RED, GREEN, BLUE, WHITE, BLACK, YELLOW, ORANGE,
    DARK_RED, GRAY, LIGHT_GRAY, BLOOD_RED, AMBIENT_LIGHT_COLOR,
    HUD_COLOR_NORMAL, HUD_COLOR_WARNING, HUD_COLOR_DANGER,
    HUD_COLOR_HEALTH_FULL, HUD_COLOR_HEALTH_LOW,
    HUD_COLOR_BATTERY_FULL, HUD_COLOR_BATTERY_LOW,
    # Fog / atmosphere
    FOG_COLOR, FOG_NEAR, FOG_FAR,
    # Collision masks
    COLLISION_MASK_FLOOR, COLLISION_MASK_WALL,
    COLLISION_MASK_ENEMY, COLLISION_MASK_PLAYER,
    COLLISION_MASK_ITEM, COLLISION_MASK_TRIGGER,
    # Game states
    STATE_MENU, STATE_PLAYING, STATE_PAUSED,
    STATE_GAME_OVER, STATE_VICTORY, STATE_LOADING,
    # Checkpoints
    CHECKPOINT_RADIUS, CHECKPOINT_BASEMENT_START, CHECKPOINT_FLOOR1_START,
    CHECKPOINT_FLOOR2_START, CHECKPOINT_FLOOR3_START,
    # Objectives
    OBJECTIVES,
    # Scoring
    SCORE_ZOMBIE_KILL, SCORE_KEY_FOUND, SCORE_OBJECTIVE_COMPLETE,
    SCORE_BOSS_KILL, SCORE_TIME_BONUS_PER_SECOND, SCORE_LIVES_BONUS,
    # HUD
    HUD_FONT_SIZE_LARGE, HUD_FONT_SIZE_MEDIUM, HUD_FONT_SIZE_SMALL,
    HUD_DAMAGE_FLASH_DURATION,
    # Audio
    MASTER_VOLUME, MUSIC_VOLUME, SFX_VOLUME,
    MUSIC_MENU, MUSIC_GAMEPLAY, MUSIC_BOSS, MUSIC_VICTORY, MUSIC_GAME_OVER,
    SFX_PLAYER_HURT, SFX_PLAYER_DEATH, SFX_CHECKPOINT,
    # Inventory
    MEDKIT_HEAL_AMOUNT, BANDAGE_HEAL_AMOUNT,
    # Weapons
    ALL_WEAPONS, WEAPON_FISTS, CRITICAL_HIT_CHANCE,
)

# ---------------------------------------------------------------------------
# Optional subsystem imports – gracefully degrade if modules are absent
# ---------------------------------------------------------------------------
try:
    from src.player.player import Player  # type: ignore
except ImportError:
    Player = None  # type: ignore

try:
    from src.enemies.enemy_manager import EnemyManager  # type: ignore
except ImportError:
    EnemyManager = None  # type: ignore

try:
    from src.environment.environment import Environment  # type: ignore
except ImportError:
    Environment = None  # type: ignore

try:
    from src.ui.hud import HUD  # type: ignore
except ImportError:
    HUD = None  # type: ignore

try:
    from src.audio.audio_manager import AudioManager  # type: ignore
except ImportError:
    AudioManager = None  # type: ignore

try:
    from src.effects.effects_manager import EffectsManager  # type: ignore
except ImportError:
    EffectsManager = None  # type: ignore

try:
    from src.npc.npc_manager import NPCManager  # type: ignore
except ImportError:
    NPCManager = None  # type: ignore


# ---------------------------------------------------------------------------
# Helper dataclasses / lightweight structures
# ---------------------------------------------------------------------------

class Checkpoint:
    """Stores a respawn position and the keys/items collected up to that point."""

    def __init__(
        self,
        checkpoint_id: str,
        position: Vec3,
        floor: int,
    ) -> None:
        self.checkpoint_id = checkpoint_id
        self.position = Vec3(position)
        self.floor = floor
        self.keys_collected: List[str] = []
        self.timestamp: float = 0.0

    def __repr__(self) -> str:
        return (
            f"Checkpoint({self.checkpoint_id!r}, pos={self.position}, "
            f"floor={self.floor})"
        )


class PlayerState:
    """Lightweight snapshot of the player's current stats."""

    def __init__(self) -> None:
        self.health: float = float(MAX_HEALTH)
        self.lives: int = MAX_LIVES
        self.score: int = 0
        self.current_floor: int = FLOOR_BASEMENT
        self.position: Vec3 = Vec3(0, 0, 0)
        self.keys: List[str] = []
        self.current_weapon: Dict = dict(WEAPON_FISTS)
        self.ammo: Dict[str, int] = {}
        self.last_damage_time: float = 0.0
        self.is_sprinting: bool = False
        self.is_crouching: bool = False


# ---------------------------------------------------------------------------
# Main Game Class
# ---------------------------------------------------------------------------

class Game(ShowBase):
    """
    Top-level game class.

    Inherits from Panda3D's ShowBase which owns the render pipeline,
    the task manager, the event manager and the window.
    """

    def __init__(self) -> None:
        super().__init__()

        # ---- window setup -----------------------------------------------
        self._configure_window()

        # ---- game state -------------------------------------------------
        self.game_state: str = STATE_MENU
        self.previous_state: str = STATE_MENU

        # ---- timer -------------------------------------------------------
        self.time_remaining: float = float(GAME_TIME_LIMIT)
        self.game_start_wall_time: float = 0.0
        self._timer_active: bool = False

        # ---- player stats -----------------------------------------------
        self.player_state = PlayerState()

        # ---- objectives -------------------------------------------------
        self.current_objective_index: int = 0
        self.objectives_completed: List[bool] = [False] * len(OBJECTIVES)

        # ---- checkpoints ------------------------------------------------
        # Maps checkpoint_id -> Checkpoint
        self.checkpoints: Dict[str, Checkpoint] = {}
        self.last_checkpoint: Optional[Checkpoint] = None
        self._register_default_checkpoints()

        # ---- keys collected ---------------------------------------------
        self.collected_keys: List[str] = []

        # ---- enemy tracking ---------------------------------------------
        self.enemies: List = []          # populated by EnemyManager or spawn_enemies
        self.boss_spawned: bool = False
        self.boss_defeated: bool = False

        # ---- collision --------------------------------------------------
        self.cTrav = CollisionTraverser("main_traverser")
        self.cTrav.setRespectPrevTransform(True)
        self._collision_handler_pusher: Optional[CollisionHandlerPusher] = None
        self._collision_handler_queue: Optional[CollisionHandlerQueue] = None

        # ---- lighting / atmosphere references ---------------------------
        self.ambient_light_np: Optional[NodePath] = None
        self.flashlight_np: Optional[NodePath] = None
        self.flashlight_on: bool = True
        self.flashlight_battery: float = FLASHLIGHT_BATTERY_MAX

        # ---- camera pitch (mouse look) ----------------------------------
        self._camera_pitch: float = 0.0
        self._camera_yaw: float = 0.0

        # ---- HUD references (built inline if HUD module absent) ---------
        self._hud_nodes: Dict[str, NodePath] = {}
        self._hud_health_bar: Optional[DirectWaitBar] = None
        self._hud_battery_bar: Optional[DirectWaitBar] = None
        self._hud_timer_text: Optional[OnscreenText] = None
        self._hud_objective_text: Optional[OnscreenText] = None
        self._hud_lives_text: Optional[OnscreenText] = None
        self._hud_ammo_text: Optional[OnscreenText] = None
        self._hud_keys_text: Optional[OnscreenText] = None
        self._hud_floor_text: Optional[OnscreenText] = None
        self._hud_score_text: Optional[OnscreenText] = None
        self._damage_overlay: Optional[NodePath] = None
        self._menu_frame: Optional[DirectFrame] = None
        self._pause_frame: Optional[DirectFrame] = None
        self._game_over_frame: Optional[DirectFrame] = None
        self._victory_frame: Optional[DirectFrame] = None

        # ---- subsystem instances ----------------------------------------
        self.player: Optional[Player] = None  # type: ignore
        self.enemy_manager: Optional[EnemyManager] = None  # type: ignore
        self.environment: Optional[Environment] = None  # type: ignore
        self.hud: Optional[HUD] = None  # type: ignore
        self.audio_manager: Optional[AudioManager] = None  # type: ignore
        self.effects_manager: Optional[EffectsManager] = None  # type: ignore
        self.npc_manager: Optional[NPCManager] = None  # type: ignore

        # ---- key state map (for smooth movement) ------------------------
        self._key_map: Dict[str, bool] = {
            "forward": False,
            "backward": False,
            "left": False,
            "right": False,
            "sprint": False,
            "crouch": False,
            "jump": False,
            "use": False,
            "flashlight": False,
            "reload": False,
            "attack": False,
        }

        # ---- initialise all subsystems ----------------------------------
        self.setup_scene()
        self.setup_collision()
        self.setup_audio()
        self.setup_controls()
        self._build_hud()
        self._build_menu()
        self._show_menu()

        # ---- register the main update task ------------------------------
        self.taskMgr.add(self.update, "game_update_task")

        print("[Game] Initialisation complete.")

    # -----------------------------------------------------------------------
    # Window
    # -----------------------------------------------------------------------

    def _configure_window(self) -> None:
        """Apply window properties: title, cursor, render settings."""
        props = WindowProperties()
        props.setTitle(WINDOW_TITLE)
        props.setSize(WINDOW_WIDTH, WINDOW_HEIGHT)
        props.setCursorHidden(True)   # hide system cursor during gameplay
        self.win.requestProperties(props)

        # Anti-aliasing
        self.render.setAntialias(AntialiasAttrib.MMultisample)

        # Lens settings
        self.camLens.setFov(CAMERA_FOV)
        self.camLens.setNear(CAMERA_NEAR_CLIP)
        self.camLens.setFar(CAMERA_FAR_CLIP)

        # Disable default Panda3D mouse camera control
        self.disableMouse()

    # -----------------------------------------------------------------------
    # Scene / Environment
    # -----------------------------------------------------------------------

    def setup_scene(self) -> None:
        """
        Set up ambient lighting, fog, and load (or generate) the environment.
        """
        # Fog
        fog = Fog("scene_fog")
        fog.setColor(*FOG_COLOR)
        fog.setLinearRange(FOG_NEAR, FOG_FAR)
        self.render.setFog(fog)

        # Ambient light (very dim, horror atmosphere)
        ambient = AmbientLight("ambient_light")
        ambient.setColor(LColor(*AMBIENT_LIGHT_COLOR))
        self.ambient_light_np = self.render.attachNewNode(ambient)
        self.render.setLight(self.ambient_light_np)

        # Flashlight (Spotlight attached to camera)
        spot = Spotlight("flashlight")
        spot.setColor(LColor(*FLASHLIGHT_COLOR))
        lens = PerspectiveLens()
        lens.setFov(FLASHLIGHT_OUTER_ANGLE * 2)
        lens.setNear(0.5)
        lens.setFar(FLASHLIGHT_RANGE)
        spot.setLens(lens)
        self.flashlight_np = self.camera.attachNewNode(spot)
        self.flashlight_np.setPos(0.3, 0.2, -0.1)
        self.render.setLight(self.flashlight_np)

        # Damage screen overlay (red quad covering the screen)
        cm = CardMaker("damage_overlay")
        cm.setFrame(-1, 1, -1, 1)
        self.damage_overlay = self.aspect2d.attachNewNode(cm.generate())
        self.damage_overlay.setColor(1, 0, 0, 0)
        self.damage_overlay.setTransparency(TransparencyAttrib.MAlpha)
        self.damage_overlay.setBin("fixed", 100)
        self.damage_overlay.setDepthTest(False)
        self.damage_overlay.setDepthWrite(False)
        self._damage_overlay = self.damage_overlay

        # Attempt to load the environment module if available
        if Environment is not None:
            try:
                self.environment = Environment(self.render, self.loader)
                self.environment.load()
            except Exception as exc:
                print(f"[Game] Environment load error: {exc}")
        else:
            # Fallback: generate a simple placeholder hospital room
            self._build_placeholder_scene()

    def _build_placeholder_scene(self) -> None:
        """
        Very simple geometry so the game can run without the Environment module.
        Creates a flat floor plane and surrounding walls.
        """
        from panda3d.core import GeomNode  # type: ignore

        def make_box(
            name: str,
            sx: float, sy: float, sz: float,
            pos: Tuple[float, float, float],
            color: Tuple[float, float, float, float] = (0.15, 0.15, 0.16, 1),
        ) -> NodePath:
            cm = CardMaker(name)
            node = self.render.attachNewNode(name + "_root")
            # We approximate a box with 6 cards
            faces = [
                # bottom
                ((-sx, -sy, 0), (sx, -sy, 0), (sx, sy, 0), (-sx, sy, 0)),
            ]
            _ = faces  # placeholder; full geometry omitted for brevity
            return node

        # Floor
        cm = CardMaker("floor")
        cm.setFrame(-50, 50, -50, 50)
        floor_np = self.render.attachNewNode(cm.generate())
        floor_np.setP(-90)
        floor_np.setColor(0.12, 0.12, 0.13, 1)
        floor_np.setPos(0, 0, FLOOR_HEIGHTS[FLOOR_FIRST])

        # Ceiling
        ceil_np = self.render.attachNewNode(CardMaker("ceil").generate())
        ceil_np.setP(90)
        ceil_np.setColor(0.08, 0.08, 0.09, 1)
        ceil_np.setPos(0, 0, FLOOR_HEIGHTS[FLOOR_FIRST] + 3.5)

    # -----------------------------------------------------------------------
    # Collision
    # -----------------------------------------------------------------------

    def setup_collision(self) -> None:
        """
        Initialise Panda3D collision detection.
        Pusher handles player-vs-world, Queue handles ray-cast hit detection.
        """
        self._collision_handler_pusher = CollisionHandlerPusher()
        self._collision_handler_queue = CollisionHandlerQueue()

        # Player collision capsule (approximated as a sphere here;
        # a full capsule requires a custom collider or physics engine)
        player_col_node = CollisionNode("player_col")
        player_col_node.addSolid(
            CollisionSphere(0, 0, PLAYER_HEIGHT / 2, PLAYER_RADIUS)
        )
        player_col_node.setFromCollideMask(
            BitMask32(COLLISION_MASK_FLOOR | COLLISION_MASK_WALL)
        )
        player_col_node.setIntoCollideMask(BitMask32.allOff())
        player_col_np = self.camera.attachNewNode(player_col_node)

        self.cTrav.addCollider(player_col_np, self._collision_handler_pusher)
        self._collision_handler_pusher.addCollider(
            player_col_np, self.camera
        )

        # Ground ray (keeps player on floor)
        ground_ray_node = CollisionNode("ground_ray")
        ground_ray_node.addSolid(CollisionRay(0, 0, PLAYER_HEIGHT, 0, 0, -1))
        ground_ray_node.setFromCollideMask(BitMask32(COLLISION_MASK_FLOOR))
        ground_ray_node.setIntoCollideMask(BitMask32.allOff())
        self._ground_ray_np = self.camera.attachNewNode(ground_ray_node)
        self.cTrav.addCollider(
            self._ground_ray_np, self._collision_handler_queue
        )

        # Weapon / crosshair ray for hit-scan
        ray_node = CollisionNode("weapon_ray")
        ray_node.addSolid(CollisionRay(0, 0, 0, 0, 1, 0))
        ray_node.setFromCollideMask(BitMask32(COLLISION_MASK_ENEMY))
        ray_node.setIntoCollideMask(BitMask32.allOff())
        self._weapon_ray_np = self.camera.attachNewNode(ray_node)
        self.cTrav.addCollider(
            self._weapon_ray_np, self._collision_handler_queue
        )

        # Trigger zone ray for item/door interaction
        trigger_ray_node = CollisionNode("trigger_ray")
        trigger_ray_node.addSolid(CollisionSegment(0, 0, 0, 0, 2.5, 0))
        trigger_ray_node.setFromCollideMask(
            BitMask32(COLLISION_MASK_ITEM | COLLISION_MASK_TRIGGER)
        )
        trigger_ray_node.setIntoCollideMask(BitMask32.allOff())
        self._trigger_ray_np = self.camera.attachNewNode(trigger_ray_node)
        self.cTrav.addCollider(
            self._trigger_ray_np, self._collision_handler_queue
        )

    # -----------------------------------------------------------------------
    # Controls
    # -----------------------------------------------------------------------

    def setup_controls(self) -> None:
        """Bind keyboard, mouse and gamepad events."""
        # Movement keys
        self.accept("w",            self._set_key, ["forward", True])
        self.accept("w-up",         self._set_key, ["forward", False])
        self.accept("s",            self._set_key, ["backward", True])
        self.accept("s-up",         self._set_key, ["backward", False])
        self.accept("a",            self._set_key, ["left", True])
        self.accept("a-up",         self._set_key, ["left", False])
        self.accept("d",            self._set_key, ["right", True])
        self.accept("d-up",         self._set_key, ["right", False])

        # Arrow-key alternatives
        self.accept("arrow_up",     self._set_key, ["forward", True])
        self.accept("arrow_up-up",  self._set_key, ["forward", False])
        self.accept("arrow_down",   self._set_key, ["backward", True])
        self.accept("arrow_down-up",self._set_key, ["backward", False])
        self.accept("arrow_left",   self._set_key, ["left", True])
        self.accept("arrow_left-up",self._set_key, ["left", False])
        self.accept("arrow_right",  self._set_key, ["right", True])
        self.accept("arrow_right-up",self._set_key, ["right", False])

        # Sprint / crouch / jump
        self.accept("shift",        self._set_key, ["sprint", True])
        self.accept("shift-up",     self._set_key, ["sprint", False])
        self.accept("control",      self._set_key, ["crouch", True])
        self.accept("control-up",   self._set_key, ["crouch", False])
        self.accept("space",        self._on_jump)

        # Interaction
        self.accept("e",            self._set_key, ["use", True])
        self.accept("e-up",         self._set_key, ["use", False])
        self.accept("e",            self._on_interact)

        # Flashlight
        self.accept("f",            self._toggle_flashlight)

        # Reload
        self.accept("r",            self._set_key, ["reload", True])
        self.accept("r-up",         self._set_key, ["reload", False])
        self.accept("r",            self._on_reload)

        # Weapon cycling
        self.accept("wheel_up",     self._cycle_weapon, [1])
        self.accept("wheel_down",   self._cycle_weapon, [-1])
        for i in range(1, 10):
            self.accept(str(i), self._select_weapon_slot, [i - 1])
        self.accept("0",            self._select_weapon_slot, [9])

        # Mouse fire
        self.accept("mouse1",       self._set_key, ["attack", True])
        self.accept("mouse1-up",    self._set_key, ["attack", False])
        self.accept("mouse1",       self._on_fire)

        # System
        self.accept("escape",       self._on_escape)
        self.accept("p",            self.toggle_pause)
        self.accept("f11",          self._toggle_fullscreen)
        self.accept("f1",           self._toggle_debug_overlay)

        # Window close button
        self.accept("window-event", self._on_window_event)

    def _set_key(self, key: str, value: bool) -> None:
        self._key_map[key] = value

    # -----------------------------------------------------------------------
    # Audio
    # -----------------------------------------------------------------------

    def setup_audio(self) -> None:
        """Initialise the audio manager or fall back to Panda3D's built-in loader."""
        if AudioManager is not None:
            try:
                self.audio_manager = AudioManager(self.loader, MASTER_VOLUME)
                self.audio_manager.play_music(MUSIC_MENU, loop=True)
                return
            except Exception as exc:
                print(f"[Game] AudioManager init error: {exc}")

        # Minimal fallback – use Panda3D's loader directly
        self._menu_music = None
        try:
            self._menu_music = self.loader.loadMusic(MUSIC_MENU)
            if self._menu_music:
                self._menu_music.setVolume(MUSIC_VOLUME)
                self._menu_music.setLoop(True)
                self._menu_music.play()
        except Exception:
            pass  # audio assets not present yet

    def _play_sfx(self, path: str, volume: float = 1.0) -> None:
        """Play a one-shot sound effect."""
        if self.audio_manager is not None:
            self.audio_manager.play_sfx(path, volume=volume)
        else:
            try:
                sfx = self.loader.loadSfx(path)
                if sfx:
                    sfx.setVolume(volume * SFX_VOLUME)
                    sfx.play()
            except Exception:
                pass

    def _switch_music(self, path: str, loop: bool = True) -> None:
        """Cross-fade to a different music track."""
        if self.audio_manager is not None:
            self.audio_manager.play_music(path, loop=loop)

    # -----------------------------------------------------------------------
    # HUD construction
    # -----------------------------------------------------------------------

    def _build_hud(self) -> None:
        """Construct HUD elements using DirectGui / OnscreenText."""
        if HUD is not None:
            try:
                self.hud = HUD(self.aspect2d, self.player_state)
                return
            except Exception as exc:
                print(f"[Game] HUD init error: {exc}")

        # --- Inline fallback HUD ------------------------------------------

        # Health bar
        self._hud_health_bar = DirectWaitBar(
            text="",
            value=MAX_HEALTH,
            range=MAX_HEALTH,
            pos=(-1.0, 0, -0.85),
            scale=(0.4, 1, 0.04),
            barColor=(*GREEN[:3], 1),
            frameColor=(0.1, 0.1, 0.1, 0.8),
        )

        # Battery bar
        self._hud_battery_bar = DirectWaitBar(
            text="",
            value=FLASHLIGHT_BATTERY_MAX,
            range=FLASHLIGHT_BATTERY_MAX,
            pos=(-1.0, 0, -0.92),
            scale=(0.4, 1, 0.03),
            barColor=(*HUD_COLOR_BATTERY_FULL[:3], 1),
            frameColor=(0.1, 0.1, 0.1, 0.8),
        )

        # Timer (top centre)
        self._hud_timer_text = OnscreenText(
            text="30:00",
            pos=(0, 0.90),
            scale=0.07,
            fg=WHITE,
            align=TextNode.ACenter,
            mayChange=True,
        )

        # Lives (top left)
        self._hud_lives_text = OnscreenText(
            text=f"Lives: {MAX_LIVES}",
            pos=(-1.55, 0.90),
            scale=0.055,
            fg=WHITE,
            align=TextNode.ALeft,
            mayChange=True,
        )

        # Score (top right)
        self._hud_score_text = OnscreenText(
            text="Score: 0",
            pos=(1.55, 0.90),
            scale=0.055,
            fg=WHITE,
            align=TextNode.ARight,
            mayChange=True,
        )

        # Ammo (bottom right)
        self._hud_ammo_text = OnscreenText(
            text="∞",
            pos=(1.55, -0.85),
            scale=0.07,
            fg=WHITE,
            align=TextNode.ARight,
            mayChange=True,
        )

        # Keys collected (bottom centre)
        self._hud_keys_text = OnscreenText(
            text="Keys: none",
            pos=(0, -0.92),
            scale=0.05,
            fg=YELLOW,
            align=TextNode.ACenter,
            mayChange=True,
        )

        # Current floor (left mid)
        self._hud_floor_text = OnscreenText(
            text=f"Floor: {FLOOR_NAMES[FLOOR_BASEMENT]}",
            pos=(-1.55, 0.80),
            scale=0.05,
            fg=LIGHT_GRAY,
            align=TextNode.ALeft,
            mayChange=True,
        )

        # Objective (bottom left, multi-line)
        self._hud_objective_text = OnscreenText(
            text=f"► {OBJECTIVES[0]}",
            pos=(-1.55, -0.72),
            scale=0.045,
            fg=(0.9, 0.9, 0.4, 1),
            align=TextNode.ALeft,
            mayChange=True,
            wordwrap=28,
        )

        # Crosshair
        self._crosshair = OnscreenText(
            text="+",
            pos=(0, 0),
            scale=0.05,
            fg=(1, 1, 1, 0.6),
            align=TextNode.ACenter,
        )

        # Initially hide the HUD until gameplay starts
        self._set_hud_visible(False)

    def _set_hud_visible(self, visible: bool) -> None:
        """Show or hide all HUD elements."""
        widgets = [
            self._hud_health_bar,
            self._hud_battery_bar,
            self._hud_timer_text,
            self._hud_lives_text,
            self._hud_score_text,
            self._hud_ammo_text,
            self._hud_keys_text,
            self._hud_floor_text,
            self._hud_objective_text,
        ]
        for w in widgets:
            if w is None:
                continue
            if visible:
                w.show()
            else:
                w.hide()

    def _update_hud(self) -> None:
        """Refresh all HUD values from current game state."""
        if self.hud is not None:
            self.hud.update(self.player_state, self.time_remaining,
                            self.flashlight_battery, self.collected_keys)
            return

        ps = self.player_state

        # Health bar colour transitions
        if self._hud_health_bar:
            self._hud_health_bar["value"] = ps.health
            hp_ratio = ps.health / MAX_HEALTH
            r = 1.0
            g = min(1.0, hp_ratio * 2)
            b = 0.0
            self._hud_health_bar["barColor"] = (r, g, b, 1)

        # Battery bar
        if self._hud_battery_bar:
            self._hud_battery_bar["value"] = self.flashlight_battery
            bat_ratio = self.flashlight_battery / FLASHLIGHT_BATTERY_MAX
            if bat_ratio < 0.15:
                bc = (*ORANGE[:3], 1)
            else:
                bc = (*HUD_COLOR_BATTERY_FULL[:3], 1)
            self._hud_battery_bar["barColor"] = bc

        # Timer
        if self._hud_timer_text:
            mins = int(self.time_remaining) // 60
            secs = int(self.time_remaining) % 60
            timer_str = f"{mins:02d}:{secs:02d}"
            self._hud_timer_text.setText(timer_str)
            if self.time_remaining <= LOW_TIME_THRESHOLD:
                self._hud_timer_text.setFg(
                    RED if (int(self.time_remaining * 2) % 2 == 0) else ORANGE
                )
            else:
                self._hud_timer_text.setFg(WHITE)

        if self._hud_lives_text:
            self._hud_lives_text.setText(f"Lives: {ps.lives}")

        if self._hud_score_text:
            self._hud_score_text.setText(f"Score: {ps.score:,}")

        # Ammo
        if self._hud_ammo_text:
            wpn = ps.current_weapon
            if wpn.get("ammo_max", 0) == 0:
                self._hud_ammo_text.setText("∞")
            else:
                current_ammo = ps.ammo.get(wpn["name"] + "_mag", wpn["ammo_max"])
                reserve_ammo = ps.ammo.get(wpn["name"] + "_reserve", wpn["ammo_reserve"])
                self._hud_ammo_text.setText(f"{current_ammo} / {reserve_ammo}")

        if self._hud_keys_text:
            keys_str = ", ".join(self.collected_keys) if self.collected_keys else "none"
            self._hud_keys_text.setText(f"Keys: {keys_str}")

        if self._hud_floor_text:
            floor_name = FLOOR_NAMES.get(ps.current_floor, "Unknown")
            self._hud_floor_text.setText(f"Floor: {floor_name}")

        if self._hud_objective_text and self.current_objective_index < len(OBJECTIVES):
            obj = OBJECTIVES[self.current_objective_index]
            self._hud_objective_text.setText(f"► {obj}")

    # -----------------------------------------------------------------------
    # Menu screens
    # -----------------------------------------------------------------------

    def _build_menu(self) -> None:
        """Construct the main menu, pause, game-over and victory screens."""
        # ---- Main Menu ---------------------------------------------------
        self._menu_frame = DirectFrame(
            frameColor=(0, 0, 0, 0.85),
            frameSize=(-2, 2, -1.2, 1.2),
            parent=self.aspect2d,
        )

        OnscreenText(
            text="HOSPITAL ESCAPE",
            pos=(0, 0.7),
            scale=0.14,
            fg=RED,
            align=TextNode.ACenter,
            parent=self._menu_frame,
            font=self.loader.loadFont("cmtt12"),
        )
        OnscreenText(
            text="Survival Horror",
            pos=(0, 0.53),
            scale=0.06,
            fg=LIGHT_GRAY,
            align=TextNode.ACenter,
            parent=self._menu_frame,
        )

        btn_kw = dict(
            scale=0.08,
            frameSize=(-3.5, 3.5, -0.5, 1.0),
            frameColor=(0.15, 0.0, 0.0, 0.9),
            text_fg=WHITE,
            relief=1,
            parent=self._menu_frame,
        )
        DirectButton(text="NEW GAME", pos=(0, 0, 0.25),
                     command=self.start_new_game, **btn_kw)
        DirectButton(text="QUIT",     pos=(0, 0, -0.05),
                     command=self.quit_game,     **btn_kw)

        # ---- Pause Menu --------------------------------------------------
        self._pause_frame = DirectFrame(
            frameColor=(0, 0, 0, 0.75),
            frameSize=(-1, 1, -0.8, 0.8),
            parent=self.aspect2d,
        )
        self._pause_frame.hide()

        OnscreenText(
            text="PAUSED",
            pos=(0, 0.5),
            scale=0.1,
            fg=WHITE,
            align=TextNode.ACenter,
            parent=self._pause_frame,
        )
        DirectButton(text="RESUME",   pos=(0, 0, 0.2),
                     command=self.toggle_pause, scale=0.07,
                     frameColor=(0.1, 0.1, 0.1, 0.9), text_fg=WHITE,
                     parent=self._pause_frame)
        DirectButton(text="MAIN MENU", pos=(0, 0, 0.05),
                     command=self._return_to_menu, scale=0.07,
                     frameColor=(0.1, 0.1, 0.1, 0.9), text_fg=WHITE,
                     parent=self._pause_frame)
        DirectButton(text="QUIT",      pos=(0, 0, -0.1),
                     command=self.quit_game, scale=0.07,
                     frameColor=(0.1, 0.1, 0.1, 0.9), text_fg=WHITE,
                     parent=self._pause_frame)

        # ---- Game Over screen --------------------------------------------
        self._game_over_frame = DirectFrame(
            frameColor=(0, 0, 0, 0.90),
            frameSize=(-2, 2, -1.2, 1.2),
            parent=self.aspect2d,
        )
        self._game_over_frame.hide()

        self._game_over_title = OnscreenText(
            text="GAME OVER",
            pos=(0, 0.55),
            scale=0.15,
            fg=RED,
            align=TextNode.ACenter,
            parent=self._game_over_frame,
            mayChange=True,
        )
        self._game_over_stats = OnscreenText(
            text="",
            pos=(0, 0.15),
            scale=0.06,
            fg=LIGHT_GRAY,
            align=TextNode.ACenter,
            parent=self._game_over_frame,
            mayChange=True,
            wordwrap=30,
        )
        DirectButton(text="TRY AGAIN", pos=(0, 0, -0.35),
                     command=self.start_new_game, scale=0.08,
                     frameColor=(0.25, 0.0, 0.0, 0.9), text_fg=WHITE,
                     parent=self._game_over_frame)
        DirectButton(text="MAIN MENU", pos=(0, 0, -0.5),
                     command=self._return_to_menu, scale=0.08,
                     frameColor=(0.1, 0.1, 0.1, 0.9), text_fg=WHITE,
                     parent=self._game_over_frame)

        # ---- Victory screen ---------------------------------------------
        self._victory_frame = DirectFrame(
            frameColor=(0, 0, 0, 0.90),
            frameSize=(-2, 2, -1.2, 1.2),
            parent=self.aspect2d,
        )
        self._victory_frame.hide()

        OnscreenText(
            text="YOU ESCAPED!",
            pos=(0, 0.6),
            scale=0.13,
            fg=GREEN,
            align=TextNode.ACenter,
            parent=self._victory_frame,
        )
        self._victory_stats = OnscreenText(
            text="",
            pos=(0, 0.15),
            scale=0.06,
            fg=LIGHT_GRAY,
            align=TextNode.ACenter,
            parent=self._victory_frame,
            mayChange=True,
            wordwrap=30,
        )
        DirectButton(text="PLAY AGAIN", pos=(0, 0, -0.35),
                     command=self.start_new_game, scale=0.08,
                     frameColor=(0.0, 0.25, 0.0, 0.9), text_fg=WHITE,
                     parent=self._victory_frame)
        DirectButton(text="MAIN MENU", pos=(0, 0, -0.5),
                     command=self._return_to_menu, scale=0.08,
                     frameColor=(0.1, 0.1, 0.1, 0.9), text_fg=WHITE,
                     parent=self._victory_frame)

    def _show_menu(self) -> None:
        """Display the main menu screen and hide gameplay elements."""
        self.game_state = STATE_MENU
        if self._menu_frame:
            self._menu_frame.show()
        self._set_hud_visible(False)
        props = WindowProperties()
        props.setCursorHidden(False)
        self.win.requestProperties(props)

    # -----------------------------------------------------------------------
    # New game / reset
    # -----------------------------------------------------------------------

    def start_new_game(self) -> None:
        """Reset all state and begin a fresh game session."""
        # Hide all overlay frames
        for frame in [
            self._menu_frame, self._pause_frame,
            self._game_over_frame, self._victory_frame,
        ]:
            if frame:
                frame.hide()

        # Reset player state
        self.player_state = PlayerState()

        # Reset timer
        self.time_remaining = float(GAME_TIME_LIMIT)
        self.game_start_wall_time = time.time()
        self._timer_active = True

        # Reset objectives
        self.current_objective_index = 0
        self.objectives_completed = [False] * len(OBJECTIVES)

        # Reset keys
        self.collected_keys.clear()

        # Reset enemies
        self.enemies.clear()
        self.boss_spawned = False
        self.boss_defeated = False

        # Spawn enemies
        self.spawn_enemies()

        # Initialise player subsystem if available
        if Player is not None and self.player is None:
            try:
                self.player = Player(
                    self.render, self.camera, self.player_state, self.cTrav
                )
            except Exception as exc:
                print(f"[Game] Player init error: {exc}")

        # Initialise enemy manager if available
        if EnemyManager is not None and self.enemy_manager is None:
            try:
                self.enemy_manager = EnemyManager(self.render, self.enemies)
            except Exception as exc:
                print(f"[Game] EnemyManager init error: {exc}")

        # Initialise effects manager if available
        if EffectsManager is not None and self.effects_manager is None:
            try:
                self.effects_manager = EffectsManager(self.render)
            except Exception as exc:
                print(f"[Game] EffectsManager init error: {exc}")

        # Initialise NPC manager if available
        if NPCManager is not None and self.npc_manager is None:
            try:
                self.npc_manager = NPCManager(self.render)
            except Exception as exc:
                print(f"[Game] NPCManager init error: {exc}")

        # Place camera at player start on basement
        self.camera.setPos(0, 0, FLOOR_HEIGHTS[FLOOR_BASEMENT] + PLAYER_EYE_HEIGHT)
        self.camera.setHpr(0, 0, 0)

        # Switch music
        self._switch_music(MUSIC_GAMEPLAY, loop=True)

        # Show HUD
        self._set_hud_visible(True)

        # Lock cursor for mouse look
        props = WindowProperties()
        props.setCursorHidden(True)
        self.win.requestProperties(props)

        # Set state
        self.game_state = STATE_PLAYING

        print("[Game] New game started.")

    # -----------------------------------------------------------------------
    # Main update loop
    # -----------------------------------------------------------------------

    def update(self, task: Task) -> int:
        """
        Main per-frame task registered with Panda3D's task manager.
        Called every frame while the application is running.
        """
        if self.game_state not in (STATE_PLAYING,):
            return Task.cont

        dt = globalClock.getDt()  # type: ignore  # Panda3D global clock

        # ---- Timer -------------------------------------------------------
        self._update_timer(dt)

        # ---- Mouse look --------------------------------------------------
        self._update_mouse_look()

        # ---- Player movement ---------------------------------------------
        self._update_player_movement(dt)

        # ---- Flashlight battery ------------------------------------------
        self._update_flashlight(dt)

        # ---- Player subsystem -------------------------------------------
        if self.player is not None:
            self.player.update(dt)

        # ---- Enemy subsystem --------------------------------------------
        if self.enemy_manager is not None:
            self.enemy_manager.update(dt, self.camera.getPos())
        else:
            self._update_enemies_simple(dt)

        # ---- Effects subsystem ------------------------------------------
        if self.effects_manager is not None:
            self.effects_manager.update(dt)

        # ---- NPC subsystem ----------------------------------------------
        if self.npc_manager is not None:
            self.npc_manager.update(dt)

        # ---- Health regen -----------------------------------------------
        self._update_health_regen(dt)

        # ---- Checkpoint proximity check ---------------------------------
        self._check_checkpoint_proximity()

        # ---- Objective progress -----------------------------------------
        self.check_objectives()

        # ---- Collision traversal ----------------------------------------
        self.cTrav.traverse(self.render)

        # ---- HUD refresh ------------------------------------------------
        self._update_hud()

        return Task.cont

    # -----------------------------------------------------------------------
    # Timer
    # -----------------------------------------------------------------------

    def _update_timer(self, dt: float) -> None:
        """Count down the game timer; trigger game over when it reaches zero."""
        if not self._timer_active:
            return
        self.time_remaining -= dt
        if self.time_remaining <= 0.0:
            self.time_remaining = 0.0
            self._timer_active = False
            self.handle_game_over("Time's up! The hospital has claimed you.")

    # -----------------------------------------------------------------------
    # Mouse look
    # -----------------------------------------------------------------------

    def _update_mouse_look(self) -> None:
        """Read relative mouse movement and rotate the camera (FPS mouse look)."""
        if not self.mouseWatcherNode.hasMouse():
            return

        # Only do mouse look during active gameplay
        if self.game_state != STATE_PLAYING:
            return

        md = self.win.getPointer(0)
        cx = self.win.getXSize() // 2
        cy = self.win.getYSize() // 2

        dx = md.getX() - cx
        dy = md.getY() - cy

        if dx == 0 and dy == 0:
            return

        # Recenter cursor
        self.win.movePointer(0, cx, cy)

        self._camera_yaw -= dx * MOUSE_SENSITIVITY
        self._camera_pitch = max(
            -CAMERA_PITCH_LIMIT,
            min(CAMERA_PITCH_LIMIT, self._camera_pitch - dy * MOUSE_SENSITIVITY),
        )

        self.camera.setH(self._camera_yaw)
        self.camera.setP(self._camera_pitch)

    # -----------------------------------------------------------------------
    # Player movement
    # -----------------------------------------------------------------------

    def _update_player_movement(self, dt: float) -> None:
        """
        Apply WASD movement relative to camera heading.
        Delegates to the Player module if available, otherwise handles inline.
        """
        if self.player is not None:
            # Player module handles its own movement
            return

        ps = self.player_state

        if self._key_map["crouch"]:
            ps.is_crouching = True
            ps.is_sprinting = False
            speed = PLAYER_CROUCH_SPEED
        elif self._key_map["sprint"]:
            ps.is_crouching = False
            ps.is_sprinting = True
            speed = PLAYER_SPRINT_SPEED
        else:
            ps.is_crouching = False
            ps.is_sprinting = False
            speed = PLAYER_SPEED

        move_vec = Vec3(0, 0, 0)

        if self._key_map["forward"]:
            move_vec.setY(move_vec.getY() + speed * dt)
        if self._key_map["backward"]:
            move_vec.setY(move_vec.getY() - speed * dt)
        if self._key_map["left"]:
            move_vec.setX(move_vec.getX() - speed * dt)
        if self._key_map["right"]:
            move_vec.setX(move_vec.getX() + speed * dt)

        if move_vec.length() > 0:
            # Move relative to camera heading (yaw only, ignore pitch)
            heading_rad = math.radians(self.camera.getH())
            cos_h = math.cos(heading_rad)
            sin_h = math.sin(heading_rad)
            world_x = move_vec.getX() * cos_h + move_vec.getY() * sin_h
            world_y = -move_vec.getX() * sin_h + move_vec.getY() * cos_h
            new_pos = self.camera.getPos() + Vec3(world_x, world_y, 0)
            self.camera.setPos(new_pos)
            ps.position = Vec3(new_pos)

        # Eye-height interpolation for crouch
        target_eye_h = PLAYER_CROUCH_EYE_HEIGHT if ps.is_crouching else PLAYER_EYE_HEIGHT
        current_z = self.camera.getZ()
        floor_z = FLOOR_HEIGHTS.get(ps.current_floor, 0.0)
        desired_z = floor_z + target_eye_h
        self.camera.setZ(current_z + (desired_z - current_z) * min(1.0, dt * 8))

    # -----------------------------------------------------------------------
    # Flashlight
    # -----------------------------------------------------------------------

    def _update_flashlight(self, dt: float) -> None:
        """Drain flashlight battery; flicker when low."""
        if not self.flashlight_on:
            return
        self.flashlight_battery = max(
            0.0, self.flashlight_battery - FLASHLIGHT_BATTERY_DRAIN_RATE * dt
        )
        if self.flashlight_battery <= 0.0:
            self._set_flashlight(False)
            return
        # Flicker effect when battery is low
        if self.flashlight_battery <= FLASHLIGHT_BATTERY_LOW:
            if random.random() < 0.04:
                self._flicker_flashlight()

    def _set_flashlight(self, on: bool) -> None:
        """Turn the flashlight on or off."""
        self.flashlight_on = on
        if self.flashlight_np:
            if on:
                self.render.setLight(self.flashlight_np)
            else:
                self.render.clearLight(self.flashlight_np)

    def _toggle_flashlight(self) -> None:
        if self.game_state != STATE_PLAYING:
            return
        self._set_flashlight(not self.flashlight_on)
        self._play_sfx(
            "assets/audio/sfx/flashlight_click.ogg", volume=0.7
        )

    def _flicker_flashlight(self) -> None:
        """Briefly toggle the flashlight to simulate a low-battery flicker."""
        self._set_flashlight(False)
        self.taskMgr.doMethodLater(
            random.uniform(0.05, 0.15),
            lambda t: [self._set_flashlight(True), Task.done][1],
            "flashlight_flicker",
        )

    # -----------------------------------------------------------------------
    # Health regen
    # -----------------------------------------------------------------------

    def _update_health_regen(self, dt: float) -> None:
        if HEALTH_REGEN_RATE <= 0:
            return
        ps = self.player_state
        since_damage = time.time() - ps.last_damage_time
        if since_damage >= HEALTH_REGEN_DELAY and ps.health < MAX_HEALTH:
            ps.health = min(MAX_HEALTH, ps.health + HEALTH_REGEN_RATE * dt)

    # -----------------------------------------------------------------------
    # Health & damage
    # -----------------------------------------------------------------------

    def apply_damage(self, amount: float, source: str = "unknown") -> None:
        """
        Reduce player health, trigger HUD flash, and handle death if needed.

        Args:
            amount: Raw damage to apply.
            source: Label of the damage source (for logging / UI).
        """
        if self.game_state != STATE_PLAYING:
            return

        ps = self.player_state
        ps.health = max(0.0, ps.health - amount)
        ps.last_damage_time = time.time()

        # Red overlay flash
        self._flash_damage_overlay()
        self._play_sfx(SFX_PLAYER_HURT, volume=0.8)

        print(f"[Game] Player took {amount:.1f} damage from {source}. "
              f"HP: {ps.health:.1f}")

        if ps.health <= 0.0:
            self.handle_player_death()

    def heal_player(self, amount: float) -> None:
        """Restore player HP up to MAX_HEALTH."""
        ps = self.player_state
        ps.health = min(MAX_HEALTH, ps.health + amount)
        print(f"[Game] Player healed {amount:.1f}. HP: {ps.health:.1f}")

    def _flash_damage_overlay(self) -> None:
        """Briefly show the red damage vignette."""
        if self._damage_overlay is None:
            return
        self._damage_overlay.setColor(1, 0, 0, 0.55)
        seq = Sequence(
            LerpColorScaleInterval(
                self._damage_overlay, HUD_DAMAGE_FLASH_DURATION,
                Vec4(1, 1, 1, 0), Vec4(1, 1, 1, 1)
            ),
            Func(lambda: self._damage_overlay.setColor(1, 0, 0, 0)),
        )
        seq.start()

    # -----------------------------------------------------------------------
    # Lives & death
    # -----------------------------------------------------------------------

    def handle_player_death(self) -> None:
        """
        Called when player HP reaches zero.
        Reduces lives; respawns if lives remain, else triggers game over.
        """
        ps = self.player_state
        ps.health = 0.0
        ps.lives -= 1

        self._play_sfx(SFX_PLAYER_DEATH, volume=1.0)

        print(f"[Game] Player died. Lives remaining: {ps.lives}")

        if ps.lives <= 0:
            self.handle_game_over("You have no lives remaining.")
        else:
            self._respawn_player()

    def _respawn_player(self) -> None:
        """
        Restore player HP and teleport to the last activated checkpoint
        (or the floor start if no checkpoint was triggered).
        """
        ps = self.player_state
        ps.health = float(MAX_HEALTH)

        if self.last_checkpoint is not None:
            spawn_pos = self.last_checkpoint.position
            ps.current_floor = self.last_checkpoint.floor
        else:
            floor = ps.current_floor
            spawn_pos = Vec3(0, 0, FLOOR_HEIGHTS.get(floor, 0.0) + PLAYER_EYE_HEIGHT)

        self.camera.setPos(spawn_pos)
        ps.position = Vec3(spawn_pos)

        print(f"[Game] Player respawned at {spawn_pos}. "
              f"HP: {ps.health}, Lives: {ps.lives}")

    # -----------------------------------------------------------------------
    # Pause
    # -----------------------------------------------------------------------

    def toggle_pause(self) -> None:
        """Toggle between PLAYING and PAUSED states."""
        if self.game_state == STATE_PLAYING:
            self.previous_state = STATE_PLAYING
            self.game_state = STATE_PAUSED
            self._timer_active = False
            if self._pause_frame:
                self._pause_frame.show()
            props = WindowProperties()
            props.setCursorHidden(False)
            self.win.requestProperties(props)
            print("[Game] Game paused.")
        elif self.game_state == STATE_PAUSED:
            self.game_state = STATE_PLAYING
            self._timer_active = True
            if self._pause_frame:
                self._pause_frame.hide()
            props = WindowProperties()
            props.setCursorHidden(True)
            self.win.requestProperties(props)
            print("[Game] Game resumed.")

    # -----------------------------------------------------------------------
    # Game over / victory
    # -----------------------------------------------------------------------

    def handle_game_over(self, reason: str) -> None:
        """
        Transition to the GAME_OVER state and display the game-over screen
        with final stats.

        Args:
            reason: Human-readable reason for game over.
        """
        if self.game_state in (STATE_GAME_OVER, STATE_VICTORY):
            return

        self.game_state = STATE_GAME_OVER
        self._timer_active = False
        self._set_hud_visible(False)

        # Compute stats
        elapsed = GAME_TIME_LIMIT - self.time_remaining
        mins = int(elapsed) // 60
        secs = int(elapsed) % 60

        stats_text = (
            f"{reason}\n\n"
            f"Score: {self.player_state.score:,}\n"
            f"Time survived: {mins:02d}:{secs:02d}\n"
            f"Objectives completed: "
            f"{sum(self.objectives_completed)} / {len(OBJECTIVES)}\n"
            f"Enemies killed: "
            f"{self.player_state.score // max(1, SCORE_ZOMBIE_KILL)}"
        )

        if self._game_over_stats:
            self._game_over_stats.setText(stats_text)
        if self._game_over_frame:
            self._game_over_frame.show()

        self._switch_music(MUSIC_GAME_OVER, loop=False)

        props = WindowProperties()
        props.setCursorHidden(False)
        self.win.requestProperties(props)

        print(f"[Game] Game over – {reason}")

    def handle_victory(self) -> None:
        """
        Transition to the VICTORY state and display the victory screen
        with bonus score calculations.
        """
        if self.game_state in (STATE_GAME_OVER, STATE_VICTORY):
            return

        self.game_state = STATE_VICTORY
        self._timer_active = False

        # Final score bonuses
        time_bonus = int(self.time_remaining) * SCORE_TIME_BONUS_PER_SECOND
        lives_bonus = self.player_state.lives * SCORE_LIVES_BONUS
        self.player_state.score += time_bonus + lives_bonus

        self._set_hud_visible(False)

        elapsed = GAME_TIME_LIMIT - self.time_remaining
        mins = int(elapsed) // 60
        secs = int(elapsed) % 60

        stats_text = (
            f"You escaped the hospital!\n\n"
            f"Final Score: {self.player_state.score:,}\n"
            f"Time bonus: +{time_bonus:,}\n"
            f"Lives remaining bonus: +{lives_bonus:,}\n"
            f"Completion time: {mins:02d}:{secs:02d}\n"
            f"Lives remaining: {self.player_state.lives}"
        )

        if self._victory_stats:
            self._victory_stats.setText(stats_text)
        if self._victory_frame:
            self._victory_frame.show()

        self._switch_music(MUSIC_VICTORY, loop=False)

        props = WindowProperties()
        props.setCursorHidden(False)
        self.win.requestProperties(props)

        print(f"[Game] Victory! Final score: {self.player_state.score:,}")

    # -----------------------------------------------------------------------
    # Objectives
    # -----------------------------------------------------------------------

    def check_objectives(self) -> None:
        """
        Check whether the current objective's completion condition is met.
        Delegates to specialised checks per objective index.
        """
        idx = self.current_objective_index
        if idx >= len(OBJECTIVES):
            return
        if self.objectives_completed[idx]:
            self.advance_objective()
            return

        # Objective-specific completion logic
        completed = False

        if idx == 0:
            # "Find the basement generator and restore power."
            completed = getattr(self, "_generator_restored", False)

        elif idx == 1:
            # "Locate the Red Key in the basement morgue."
            completed = RED_KEY in self.collected_keys

        elif idx == 2:
            # "Reach the 1st floor and find the security office."
            completed = (
                self.player_state.current_floor >= FLOOR_FIRST
                and getattr(self, "_security_office_found", False)
            )

        elif idx == 3:
            # "Retrieve the Blue Key from the operating room."
            completed = BLUE_KEY in self.collected_keys

        elif idx == 4:
            # "Access the 2nd floor pharmacy and collect medicine."
            completed = getattr(self, "_medicine_collected", False)

        elif idx == 5:
            # "Find the Green Key in the patient ward."
            completed = GREEN_KEY in self.collected_keys

        elif idx == 6:
            # "Reach the 3rd floor and confront the Director."
            completed = self.boss_defeated

        elif idx == 7:
            # "Escape through the rooftop helipad."
            completed = getattr(self, "_helipad_reached", False)

        if completed:
            self.objectives_completed[idx] = True
            self.advance_objective()

    def advance_objective(self) -> None:
        """
        Mark the current objective complete, award score, and move to the next.
        Triggers victory if all objectives are done.
        """
        idx = self.current_objective_index
        self.objectives_completed[idx] = True
        self.player_state.score += SCORE_OBJECTIVE_COMPLETE

        self.current_objective_index += 1
        print(f"[Game] Objective {idx} complete: {OBJECTIVES[idx]}")

        self._play_sfx(SFX_CHECKPOINT, volume=0.9)

        if self.current_objective_index >= len(OBJECTIVES):
            self.handle_victory()

    # -----------------------------------------------------------------------
    # Enemies
    # -----------------------------------------------------------------------

    def spawn_enemies(self) -> None:
        """
        Populate each floor with a mix of zombie types.
        Uses the EnemyManager when available; otherwise stores simple dicts.
        """
        floor_spawns = {
            FLOOR_BASEMENT: [ZOMBIE_WALKER, ZOMBIE_CRAWLER, ZOMBIE_CRAWLER],
            FLOOR_FIRST:    [ZOMBIE_WALKER, ZOMBIE_RUNNER, ZOMBIE_SCREAMER],
            FLOOR_SECOND:   [ZOMBIE_BRUTE, ZOMBIE_RUNNER, ZOMBIE_WALKER],
            FLOOR_THIRD:    [ZOMBIE_BRUTE, ZOMBIE_SCREAMER, ZOMBIE_RUNNER,
                              ZOMBIE_WALKER],
        }

        for floor, types in floor_spawns.items():
            floor_z = FLOOR_HEIGHTS.get(floor, 0.0)
            for i, ztype in enumerate(types):
                angle = (360.0 / len(types)) * i
                rad = math.radians(angle)
                spawn_radius = 8.0 + random.uniform(-2.0, 2.0)
                pos = Vec3(
                    math.cos(rad) * spawn_radius,
                    math.sin(rad) * spawn_radius,
                    floor_z + 0.1,
                )
                enemy_data = {
                    "type": ztype["type"],
                    "config": ztype,
                    "health": float(ztype["health"]),
                    "position": pos,
                    "floor": floor,
                    "state": "wander",
                    "alert": False,
                }
                self.enemies.append(enemy_data)

        print(f"[Game] Spawned {len(self.enemies)} enemies across all floors.")

    def _update_enemies_simple(self, dt: float) -> None:
        """
        Minimal inline enemy AI used when the EnemyManager module is absent.
        Enemies move toward the player when within detection range.
        """
        player_pos = self.camera.getPos()
        for enemy in self.enemies:
            if enemy["health"] <= 0:
                continue
            epos = enemy["position"]
            diff = player_pos - epos
            dist = diff.length()
            cfg = enemy["config"]

            detection = cfg.get("detection_range", 30.0)
            if dist < detection:
                enemy["alert"] = True

            if enemy["alert"] and dist > 0.1:
                direction = diff / dist
                speed = cfg.get("speed", 3.0)
                move = direction * speed * dt
                enemy["position"] = epos + move

                # Deal damage on contact
                if dist < ZOMBIE_ATTACK_RANGE:
                    self.apply_damage(
                        cfg.get("damage", 10) * dt,
                        source=cfg.get("type", "zombie"),
                    )

    def kill_enemy(self, enemy: Dict, is_critical: bool = False) -> None:
        """
        Mark an enemy as dead, award score/XP, and trigger death effects.

        Args:
            enemy: The enemy data dict.
            is_critical: Whether this was a critical hit kill.
        """
        enemy["health"] = 0.0
        enemy["state"] = "dead"

        xp = enemy["config"].get("xp_value", 10)
        score = SCORE_ZOMBIE_KILL * (2 if is_critical else 1)
        self.player_state.score += score

        if self.effects_manager is not None:
            self.effects_manager.spawn_blood_splatter(enemy["position"])

        # Check if this was the boss
        if enemy["config"].get("type") == "boss":
            self.boss_defeated = True
            self.player_state.score += SCORE_BOSS_KILL
            print("[Game] Boss defeated!")

        print(f"[Game] Enemy killed: {enemy['config']['type']} "
              f"(+{score} score, +{xp} xp)")

    # -----------------------------------------------------------------------
    # Checkpoint system
    # -----------------------------------------------------------------------

    def _register_default_checkpoints(self) -> None:
        """Create the default set of checkpoints for all floors."""
        defaults = [
            (CHECKPOINT_BASEMENT_START,
             Vec3(0, 0, FLOOR_HEIGHTS[FLOOR_BASEMENT] + PLAYER_EYE_HEIGHT),
             FLOOR_BASEMENT),
            (CHECKPOINT_FLOOR1_START,
             Vec3(0, 0, FLOOR_HEIGHTS[FLOOR_FIRST] + PLAYER_EYE_HEIGHT),
             FLOOR_FIRST),
            (CHECKPOINT_FLOOR2_START,
             Vec3(0, 0, FLOOR_HEIGHTS[FLOOR_SECOND] + PLAYER_EYE_HEIGHT),
             FLOOR_SECOND),
            (CHECKPOINT_FLOOR3_START,
             Vec3(0, 0, FLOOR_HEIGHTS[FLOOR_THIRD] + PLAYER_EYE_HEIGHT),
             FLOOR_THIRD),
        ]
        for cid, pos, floor in defaults:
            self.checkpoints[cid] = Checkpoint(cid, pos, floor)

    def _check_checkpoint_proximity(self) -> None:
        """Activate a checkpoint when the player steps within its radius."""
        player_pos = self.camera.getPos()
        for cp in self.checkpoints.values():
            dist = (player_pos - cp.position).length()
            if dist <= CHECKPOINT_RADIUS:
                if self.last_checkpoint is None or \
                        self.last_checkpoint.checkpoint_id != cp.checkpoint_id:
                    self._activate_checkpoint(cp)

    def _activate_checkpoint(self, cp: Checkpoint) -> None:
        """Save current state to the given checkpoint."""
        cp.keys_collected = list(self.collected_keys)
        cp.timestamp = time.time()
        self.last_checkpoint = cp
        self._play_sfx(SFX_CHECKPOINT, volume=0.7)
        print(f"[Game] Checkpoint activated: {cp.checkpoint_id}")

    def save_checkpoint(self, checkpoint_id: str, position: Vec3) -> None:
        """
        Register a new or update an existing checkpoint at runtime
        (e.g. triggered by a trigger volume in the environment).
        """
        if checkpoint_id not in self.checkpoints:
            floor = self.player_state.current_floor
            self.checkpoints[checkpoint_id] = Checkpoint(
                checkpoint_id, position, floor
            )
        self._activate_checkpoint(self.checkpoints[checkpoint_id])

    def load_checkpoint(self, checkpoint_id: str) -> Optional[Checkpoint]:
        """Return the checkpoint by ID, or None if not found."""
        return self.checkpoints.get(checkpoint_id)

    # -----------------------------------------------------------------------
    # Key collection
    # -----------------------------------------------------------------------

    def collect_key(self, color: str) -> None:
        """Add a key to the player's inventory and play a pick-up sound."""
        if color not in self.collected_keys:
            self.collected_keys.append(color)
            self.player_state.score += SCORE_KEY_FOUND
            self._play_sfx("assets/audio/sfx/key_pickup.ogg", volume=0.9)
            print(f"[Game] Collected key: {color}")

    def has_key(self, color: str) -> bool:
        """Return True if the player holds a key of the given color."""
        return color in self.collected_keys

    # -----------------------------------------------------------------------
    # Input callbacks
    # -----------------------------------------------------------------------

    def _on_jump(self) -> None:
        if self.game_state != STATE_PLAYING:
            return
        if self.player is not None:
            self.player.jump()

    def _on_interact(self) -> None:
        """Handle 'use' key – doors, pickups, switches, etc."""
        if self.game_state != STATE_PLAYING:
            return
        # A real implementation would ray-cast into the scene and call
        # the interactable object's activate() method.
        print("[Game] Interact triggered.")

    def _on_fire(self) -> None:
        if self.game_state != STATE_PLAYING:
            return
        if self.player is not None:
            self.player.fire()
        else:
            self._inline_hitscan()

    def _inline_hitscan(self) -> None:
        """Simple ray-cast hit-scan used when the Player module is absent."""
        if self._collision_handler_queue is None:
            return
        self._collision_handler_queue.sortEntries()
        for i in range(self._collision_handler_queue.getNumEntries()):
            entry = self._collision_handler_queue.getEntry(i)
            into_node = entry.getIntoNode()
            if "enemy" in into_node.getName().lower():
                # Find the matching enemy and apply damage
                wpn = self.player_state.current_weapon
                dmg = wpn.get("damage", 10)
                is_crit = random.random() < wpn.get(
                    "critical_hit_chance", CRITICAL_HIT_CHANCE
                )
                if is_crit:
                    dmg *= 2
                print(f"[Game] Hit enemy node '{into_node.getName()}' "
                      f"for {dmg} damage (crit={is_crit}).")
                break

    def _on_reload(self) -> None:
        if self.game_state != STATE_PLAYING:
            return
        if self.player is not None:
            self.player.reload()

    def _cycle_weapon(self, direction: int) -> None:
        if self.game_state != STATE_PLAYING:
            return
        current_name = self.player_state.current_weapon.get("name", "")
        names = [w["name"] for w in ALL_WEAPONS]
        try:
            idx = names.index(current_name)
        except ValueError:
            idx = 0
        new_idx = (idx + direction) % len(ALL_WEAPONS)
        self.player_state.current_weapon = dict(ALL_WEAPONS[new_idx])
        if self.player is not None:
            self.player.equip_weapon(self.player_state.current_weapon)
        print(f"[Game] Weapon selected: {self.player_state.current_weapon['name']}")

    def _select_weapon_slot(self, slot: int) -> None:
        if self.game_state != STATE_PLAYING:
            return
        if 0 <= slot < len(ALL_WEAPONS):
            self.player_state.current_weapon = dict(ALL_WEAPONS[slot])
            if self.player is not None:
                self.player.equip_weapon(self.player_state.current_weapon)

    def _on_escape(self) -> None:
        """Escape key handler – pause during gameplay, quit from menus."""
        if self.game_state == STATE_PLAYING:
            self.toggle_pause()
        elif self.game_state == STATE_PAUSED:
            self.toggle_pause()
        elif self.game_state == STATE_MENU:
            self.quit_game()

    def _return_to_menu(self) -> None:
        """Return to the main menu from pause / game-over / victory."""
        for frame in [self._pause_frame, self._game_over_frame,
                      self._victory_frame]:
            if frame:
                frame.hide()
        self._timer_active = False
        self.game_state = STATE_MENU
        self._switch_music(MUSIC_MENU, loop=True)
        self._show_menu()

    def _toggle_fullscreen(self) -> None:
        """Toggle fullscreen mode."""
        props = WindowProperties()
        props.setFullscreen(not self.win.isFullscreen())
        self.win.requestProperties(props)

    def _toggle_debug_overlay(self) -> None:
        """Toggle the frame-rate meter and debug info."""
        current = self.frameRateMeter.isHidden() if self.frameRateMeter else True
        if self.frameRateMeter:
            if current:
                self.frameRateMeter.show()
            else:
                self.frameRateMeter.hide()

    def _on_window_event(self, window) -> None:
        if window is not None and not window.is_open():
            self.quit_game()

    # -----------------------------------------------------------------------
    # Cleanup / quit
    # -----------------------------------------------------------------------

    def cleanup(self) -> None:
        """Release all resources; called on shutdown."""
        self._timer_active = False
        self.taskMgr.remove("game_update_task")

        if self.player is not None:
            try:
                self.player.cleanup()
            except Exception:
                pass

        if self.enemy_manager is not None:
            try:
                self.enemy_manager.cleanup()
            except Exception:
                pass

        if self.effects_manager is not None:
            try:
                self.effects_manager.cleanup()
            except Exception:
                pass

        if self.audio_manager is not None:
            try:
                self.audio_manager.shutdown()
            except Exception:
                pass

        print("[Game] Cleanup complete.")

    def quit_game(self) -> None:
        """Cleanly exit the application."""
        self.cleanup()
        self.destroy()
        sys.exit(0)

    def __del__(self) -> None:
        try:
            self.cleanup()
        except Exception:
            pass
