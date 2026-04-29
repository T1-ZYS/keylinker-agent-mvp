"""
KeyLinker 手柄配置 Agent MVP

启动：
    uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

访问：
    http://127.0.0.1:8000

说明：
- 无 OPENAI_API_KEY 时，自动使用本地规则引擎，可完整运行。
- 有 OPENAI_API_KEY 时，会额外调用 LLM 对配置说明进行润色和补充。
"""

from __future__ import annotations

import json
import os
import re
import uuid
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

try:
    from openai import OpenAI
except Exception:  # OpenAI is optional for this MVP.
    OpenAI = None


# =============================
# App setup
# =============================

ROOT_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = ROOT_DIR / "static"

app = FastAPI(
    title="KeyLinker 手柄配置 Agent MVP",
    description="根据游戏、手柄型号、用户问题和操作偏好，自动生成 KeyLinker 手柄配置方案。",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
def health() -> Dict[str, Any]:
    return {
        "ok": True,
        "service": "keylinker-agent-mvp",
        "openai_enabled": bool(os.getenv("OPENAI_API_KEY")) and OpenAI is not None,
        "time": datetime.now().isoformat(timespec="seconds"),
    }


# =============================
# Data models
# =============================

class Platform(str, Enum):
    steam = "steam"
    windows = "windows"
    android = "android"
    ios = "ios"
    switch = "switch"
    cloud = "cloud"
    other = "other"


class PlayStyle(str, Enum):
    balanced = "balanced"          # 均衡
    beginner = "beginner"          # 新手易上手
    precision = "precision"        # 精准瞄准 / 精细操作
    fast_action = "fast_action"    # 快节奏动作
    competitive = "competitive"    # 竞技响应


class Genre(str, Enum):
    action_rpg = "action_rpg"
    fps = "fps"
    tps = "tps"
    racing = "racing"
    fighting = "fighting"
    platformer = "platformer"
    casual = "casual"
    unknown = "unknown"


class GenerateRequest(BaseModel):
    game_name: str = Field(..., min_length=1, examples=["黑神话：悟空"])
    platform: Platform = Field(default=Platform.steam)
    controller_model: str = Field(default="KeyLinker G5")
    play_style: PlayStyle = Field(default=PlayStyle.balanced)
    issues: List[str] = Field(default_factory=list, examples=[["right_stick_drift", "trigger_slow"]])
    user_text: str = Field(default="")
    enable_ai: bool = Field(default=False)


class GenerateResponse(BaseModel):
    ok: bool
    llm_used: bool
    agent_pipeline: List[str]
    intent: Dict[str, Any]
    config: Dict[str, Any]
    app_payload: Dict[str, Any]


# =============================
# Small knowledge base
# =============================

GAME_KB: Dict[str, Dict[str, Any]] = {
    "black_myth_wukong": {
        "match": ["黑神话", "悟空", "black myth", "wukong", "black myth wukong"],
        "genre": Genre.action_rpg,
        "title": "黑神话：悟空",
        "button_mapping": {
            "A": "跳跃 / 交互",
            "B": "闪避 / 翻滚",
            "X": "轻攻击",
            "Y": "重攻击 / 蓄力",
            "LB": "法术 / 道具快捷",
            "RB": "锁定 / 切换目标",
            "LT": "防御 / 特殊能力",
            "RT": "技能释放 / 变身",
            "LS": "奔跑",
            "RS": "镜头重置 / 锁定切换",
            "DPadUp": "使用药品",
            "DPadDown": "切换道具",
        },
    },
    "genshin": {
        "match": ["原神", "genshin", "genshin impact"],
        "genre": Genre.action_rpg,
        "title": "原神",
        "button_mapping": {
            "A": "跳跃",
            "B": "冲刺 / 闪避",
            "X": "普通攻击",
            "Y": "元素战技",
            "LB": "快捷轮盘",
            "RB": "元素爆发",
            "LT": "瞄准 / 辅助视角",
            "RT": "交互 / 拾取",
            "LS": "奔跑",
            "RS": "视角重置",
            "DPadUp": "切换角色 1",
            "DPadDown": "切换角色 2",
        },
    },
    "apex": {
        "match": ["apex", "apex legends", "apex英雄"],
        "genre": Genre.fps,
        "title": "Apex Legends",
        "button_mapping": {
            "A": "跳跃",
            "B": "蹲伏 / 滑铲",
            "X": "换弹 / 互动",
            "Y": "切换武器",
            "LB": "战术技能",
            "RB": "标记 / 轮盘",
            "LT": "瞄准",
            "RT": "射击",
            "LS": "奔跑",
            "RS": "近战",
            "DPadUp": "治疗轮盘",
            "DPadDown": "切换射击模式",
        },
    },
    "forza": {
        "match": ["forza", "极限竞速", "地平线", "forza horizon"],
        "genre": Genre.racing,
        "title": "Forza Horizon",
        "button_mapping": {
            "A": "手刹",
            "B": "返回 / 视角",
            "X": "倒退 / 回放",
            "Y": "切换视角",
            "LB": "降档",
            "RB": "升档",
            "LT": "刹车",
            "RT": "油门",
            "LS": "辅助功能",
            "RS": "后视角",
            "DPadUp": "快速菜单",
            "DPadDown": "车辆设置",
        },
    },
}

GENRE_KEYWORDS: Dict[Genre, List[str]] = {
    Genre.fps: ["fps", "射击", "开枪", "瞄准", "apex", "cod", "cs2", "使命召唤"],
    Genre.tps: ["tps", "第三人称射击", "全境封锁"],
    Genre.racing: ["赛车", "竞速", "forza", "地平线", "极品飞车", "f1"],
    Genre.fighting: ["格斗", "拳皇", "街霸", "铁拳"],
    Genre.platformer: ["平台跳跃", "空洞骑士", "ori", "蔚蓝"],
    Genre.action_rpg: ["黑神话", "悟空", "动作", "魂", "艾尔登", "只狼", "原神", "怪物猎人"],
    Genre.casual: ["休闲", "派对", "双人成行", "胡闹厨房"],
}

ISSUE_WORDS: Dict[str, List[str]] = {
    "right_stick_drift": ["右摇杆漂", "右摇杆飘", "镜头漂", "镜头自己动", "漂移", "太飘"],
    "left_stick_drift": ["左摇杆漂", "人物自己走", "移动漂"],
    "too_sensitive": ["太灵敏", "镜头太快", "转太快", "晕"],
    "too_slow": ["太慢", "转身慢", "跟手差"],
    "trigger_slow": ["扳机慢", "开枪慢", "油门慢", "lt慢", "rt慢"],
    "accidental_touch": ["误触", "容易按错", "按键冲突"],
    "gyro_needed": ["陀螺仪", "体感", "传感器", "校准"],
    "vibration_strong": ["震动太强", "震手", "震动大"],
    "beginner": ["新手", "不会调", "简单", "容易上手"],
}


# =============================
# Helper functions
# =============================

def norm(text: str) -> str:
    return re.sub(r"\s+", "", text.lower().strip())


def contains_any(text: str, words: List[str]) -> bool:
    text_lower = text.lower()
    return any(w.lower() in text_lower for w in words)


def clamp(value: int, low: int, high: int) -> int:
    return max(low, min(high, value))


def detect_known_game(game_name: str) -> Optional[Dict[str, Any]]:
    n = norm(game_name)
    for game in GAME_KB.values():
        for alias in game["match"]:
            if norm(alias) in n or n in norm(alias):
                return game
    return None


def detect_genre(text: str) -> Genre:
    known = detect_known_game(text)
    if known:
        return known["genre"]
    for genre, words in GENRE_KEYWORDS.items():
        if contains_any(text, words):
            return genre
    return Genre.unknown


def default_mapping(genre: Genre) -> Dict[str, str]:
    if genre in [Genre.fps, Genre.tps]:
        return {
            "A": "跳跃", "B": "蹲伏 / 滑铲", "X": "换弹 / 互动", "Y": "切换武器",
            "LB": "战术技能", "RB": "标记 / 投掷物", "LT": "瞄准", "RT": "射击",
            "LS": "奔跑", "RS": "近战", "DPadUp": "治疗 / 背包", "DPadDown": "切换模式",
        }
    if genre == Genre.racing:
        return {
            "A": "手刹", "B": "返回", "X": "倒退", "Y": "切换视角",
            "LB": "降档", "RB": "升档", "LT": "刹车", "RT": "油门",
            "LS": "辅助功能", "RS": "后视角", "DPadUp": "快速菜单", "DPadDown": "车辆设置",
        }
    if genre == Genre.fighting:
        return {
            "A": "轻脚", "B": "重脚", "X": "轻拳", "Y": "重拳",
            "LB": "投技", "RB": "特殊技", "LT": "防御辅助", "RT": "爆发 / 超必杀",
            "LS": "训练快捷", "RS": "训练重置", "DPadUp": "上", "DPadDown": "下",
        }
    return {
        "A": "跳跃 / 交互", "B": "闪避 / 取消", "X": "普通攻击 / 互动", "Y": "重攻击 / 特殊动作",
        "LB": "快捷技能", "RB": "锁定 / 标记", "LT": "防御 / 瞄准", "RT": "主技能 / 攻击",
        "LS": "奔跑", "RS": "视角重置", "DPadUp": "药品 / 快捷菜单", "DPadDown": "切换道具",
    }


# =============================
# Agents
# =============================

class RequirementAnalyzerAgent:
    name = "需求分析 Agent"

    def run(self, req: GenerateRequest) -> Dict[str, Any]:
        merged_text = " ".join([req.game_name, req.user_text, " ".join(req.issues)])
        known_game = detect_known_game(req.game_name)
        genre = known_game["genre"] if known_game else detect_genre(merged_text)

        issue_flags = set(req.issues)
        for flag, words in ISSUE_WORDS.items():
            if contains_any(merged_text, words):
                issue_flags.add(flag)

        if req.play_style == PlayStyle.beginner:
            issue_flags.add("beginner")

        confidence = 0.92 if known_game else (0.78 if genre != Genre.unknown else 0.58)
        return {
            "game_name": req.game_name,
            "normalized_game_name": norm(req.game_name),
            "known_game": known_game["title"] if known_game else None,
            "platform": req.platform.value,
            "controller_model": req.controller_model,
            "genre": genre.value,
            "play_style": req.play_style.value,
            "issue_flags": sorted(issue_flags),
            "confidence": confidence,
        }


class GameProfileAgent:
    name = "游戏配置 Agent"

    def run(self, intent: Dict[str, Any]) -> Dict[str, Any]:
        genre = Genre(intent["genre"])
        known_game = detect_known_game(intent["game_name"])
        mapping = known_game["button_mapping"] if known_game else default_mapping(genre)
        style = PlayStyle(intent["play_style"])
        flags = set(intent["issue_flags"])

        stick = self._stick_settings(genre, style, flags)
        trigger = self._trigger_settings(genre, flags)
        gyro = self._gyro_settings(genre, flags)
        vibration = self._vibration_settings(genre, flags)

        button_reasons = {
            "A": "基础高频动作，适合放在右手拇指最容易触达的位置。",
            "B": "闪避、取消或蹲伏类动作要求反应快，适合保留在 B 位。",
            "X": "攻击、换弹或互动属于高频操作，符合主流手柄肌肉记忆。",
            "Y": "重攻击、切武器或特殊动作频率略低，放在 Y 位降低误触。",
            "LB": "肩键适合技能、轮盘或辅助动作，不会影响右摇杆视角控制。",
            "RB": "适合锁定、标记、切换目标等快速操作。",
            "LT": "适合需要按压幅度或保持状态的动作，例如瞄准、防御、刹车。",
            "RT": "主输出动作位，例如射击、油门、技能释放。",
            "LS": "奔跑类操作常用，但要关注误触。",
            "RS": "适合镜头重置、近战或锁定切换。",
        }

        return {
            "profile_id": str(uuid.uuid4()),
            "profile_name": f"{intent['game_name']} - KeyLinker 智能配置",
            "game_name": intent["game_name"],
            "controller_model": intent["controller_model"],
            "genre": genre.value,
            "summary": self._summary(genre, style, flags),
            "button_mapping": [
                {"key": key, "action": action, "reason": button_reasons.get(key, "低频快捷功能，避免占用核心操作位。")}
                for key, action in mapping.items()
            ],
            "stick_settings": stick,
            "trigger_settings": trigger,
            "gyro_settings": gyro,
            "vibration_settings": vibration,
            "created_at": datetime.now().isoformat(timespec="seconds"),
        }

    def _summary(self, genre: Genre, style: PlayStyle, flags: set[str]) -> str:
        if genre == Genre.action_rpg:
            base = "面向动作 RPG，优先保证闪避、锁定、镜头稳定和技能释放。"
        elif genre in [Genre.fps, Genre.tps]:
            base = "面向射击游戏，优先保证右摇杆微操、扳机响应和误触控制。"
        elif genre == Genre.racing:
            base = "面向赛车游戏，优先保证油门刹车线性、左摇杆转向和震动路感。"
        elif genre == Genre.fighting:
            base = "面向格斗游戏，优先保证方向输入、按键响应和连招稳定性。"
        else:
            base = "采用通用均衡方案，适合新手快速上手，再根据实际体验微调。"

        if "beginner" in flags or style == PlayStyle.beginner:
            base += " 已加入新手保护：降低灵敏度、提高稳定性、减少误触。"
        return base

    def _stick_settings(self, genre: Genre, style: PlayStyle, flags: set[str]) -> Dict[str, Any]:
        left_inner = 8
        right_inner = 8
        right_x = 55
        right_y = 50
        left_curve = "linear"
        right_curve = "linear"
        anti_drift = 2

        if genre in [Genre.fps, Genre.tps]:
            right_inner, right_x, right_y, right_curve = 5, 48, 42, "soft"
        elif genre == Genre.action_rpg:
            right_inner, right_x, right_y, right_curve = 7, 52, 48, "linear"
        elif genre == Genre.racing:
            left_inner, right_inner, left_curve, right_x, right_y = 6, 10, "soft", 45, 45
        elif genre == Genre.fighting:
            left_inner, right_inner, left_curve, right_x, right_y = 4, 12, "aggressive", 40, 40

        if style == PlayStyle.precision:
            right_inner -= 2
            right_x -= 8
            right_y -= 8
            right_curve = "soft"
        elif style == PlayStyle.fast_action:
            right_x += 10
            right_y += 8
            right_curve = "aggressive"
        elif style == PlayStyle.beginner:
            right_inner += 3
            right_x -= 7
            right_y -= 7
            right_curve = "soft"
        elif style == PlayStyle.competitive:
            right_inner -= 1
            right_x += 5
            anti_drift = 1

        if "right_stick_drift" in flags:
            right_inner += 5
            anti_drift = 4
        if "left_stick_drift" in flags:
            left_inner += 5
            anti_drift = max(anti_drift, 4)
        if "too_sensitive" in flags:
            right_x -= 12
            right_y -= 12
            right_curve = "soft"
        if "too_slow" in flags:
            right_x += 12
            right_y += 10

        return {
            "left_deadzone_inner": clamp(left_inner, 0, 30),
            "left_deadzone_outer": 100,
            "left_response_curve": left_curve,
            "right_deadzone_inner": clamp(right_inner, 0, 30),
            "right_deadzone_outer": 100,
            "right_response_curve": right_curve,
            "right_sensitivity_x": clamp(right_x, 1, 100),
            "right_sensitivity_y": clamp(right_y, 1, 100),
            "anti_drift_level": clamp(anti_drift, 0, 5),
        }

    def _trigger_settings(self, genre: Genre, flags: set[str]) -> Dict[str, Any]:
        lt_mode = "linear"
        rt_mode = "linear"
        lt_start = rt_start = 8
        lt_end = rt_end = 100

        if genre in [Genre.fps, Genre.tps]:
            lt_mode = rt_mode = "hair_trigger"
            lt_start, rt_start, lt_end, rt_end = 3, 2, 55, 45
        elif genre == Genre.racing:
            lt_mode = rt_mode = "progressive"
            lt_start, rt_start, lt_end, rt_end = 5, 5, 100, 100
        elif genre == Genre.action_rpg:
            lt_mode, rt_mode = "linear", "hair_trigger"
            lt_start, rt_start, lt_end, rt_end = 8, 5, 100, 70

        if "trigger_slow" in flags and genre != Genre.racing:
            lt_mode = rt_mode = "hair_trigger"
            rt_start = 2
            rt_end = min(rt_end, 60)

        return {
            "lt_mode": lt_mode,
            "rt_mode": rt_mode,
            "lt_start_threshold": lt_start,
            "rt_start_threshold": rt_start,
            "lt_end_threshold": lt_end,
            "rt_end_threshold": rt_end,
        }

    def _gyro_settings(self, genre: Genre, flags: set[str]) -> Dict[str, Any]:
        enabled = "gyro_needed" in flags
        if not enabled:
            return {"enabled": False, "mode": "off", "sensitivity": 0, "activation_key": "None", "calibration_required": False}
        if genre in [Genre.fps, Genre.tps]:
            return {"enabled": True, "mode": "aim_assist", "sensitivity": 35, "activation_key": "LT", "calibration_required": True}
        if genre == Genre.racing:
            return {"enabled": True, "mode": "steering_assist", "sensitivity": 28, "activation_key": "RT", "calibration_required": True}
        return {"enabled": True, "mode": "camera_assist", "sensitivity": 25, "activation_key": "LT", "calibration_required": True}

    def _vibration_settings(self, genre: Genre, flags: set[str]) -> Dict[str, Any]:
        intensity = 55
        if genre == Genre.racing:
            intensity = 70
        elif genre in [Genre.fps, Genre.tps]:
            intensity = 45
        elif genre == Genre.action_rpg:
            intensity = 60
        if "vibration_strong" in flags:
            intensity = 35
        return {
            "enabled": True,
            "intensity": intensity,
            "trigger_vibration": genre in [Genre.fps, Genre.tps, Genre.racing],
            "scene": "动作类强调打击感，射击类降低干扰，赛车类增强路感。",
        }


class CalibrationAgent:
    name = "传感器校准 Agent"

    def run(self, config: Dict[str, Any], intent: Dict[str, Any]) -> Dict[str, Any]:
        flags = set(intent["issue_flags"])
        advices: List[Dict[str, str]] = []

        if "right_stick_drift" in flags:
            advices.append({
                "item": "right_stick",
                "priority": "high",
                "symptom": "右摇杆或镜头自动偏移、回中不准。",
                "action": "进入 KeyLinker APP → 传感器校准 → 右摇杆校准；校准后将右摇杆内死区保持在 10-15 之间测试。",
                "expected_result": "镜头自动漂移减少，轻推摇杆时仍能保持可控响应。",
            })
        if "left_stick_drift" in flags:
            advices.append({
                "item": "left_stick",
                "priority": "high",
                "symptom": "角色自动移动或左摇杆回中不稳定。",
                "action": "进入 KeyLinker APP → 传感器校准 → 左摇杆校准；校准后进行 30 秒静置回中测试。",
                "expected_result": "角色停止自动移动，移动起步更稳定。",
            })
        if "trigger_slow" in flags:
            advices.append({
                "item": "lt_rt",
                "priority": "medium",
                "symptom": "LT/RT 触发不跟手，开枪、刹车或技能释放偏慢。",
                "action": "进入扳机校准；射击类建议短行程，赛车类保留完整线性行程。",
                "expected_result": "扳机触发更快，同时避免无意触发。",
            })
        if config["gyro_settings"]["enabled"]:
            advices.append({
                "item": "gyro",
                "priority": "medium",
                "symptom": "启用陀螺仪后视角漂移或体感方向不准。",
                "action": "把手柄放在水平桌面保持静止 5 秒，再执行陀螺仪零点校准。",
                "expected_result": "体感辅助更稳定，不出现持续偏移。",
            })
        if not advices:
            advices.append({
                "item": "basic",
                "priority": "low",
                "symptom": "首次使用或更换游戏配置。",
                "action": "建议完成一次左右摇杆基础校准，再进入游戏测试 5 分钟。",
                "expected_result": "保证基础输入稳定，后续微调更准确。",
            })

        config["calibration_advices"] = advices
        return config


class MacroAgent:
    name = "宏方案 Agent"

    def run(self, config: Dict[str, Any], intent: Dict[str, Any]) -> Dict[str, Any]:
        genre = Genre(intent["genre"])
        if genre == Genre.action_rpg:
            macro = {
                "name": "新手闪避后轻攻击",
                "enabled": False,
                "trigger_key": "M1",
                "description": "单机动作 RPG 练习宏：先闪避，再接轻攻击。默认关闭，用户确认后再启用。",
                "steps": [{"key": "B", "press_ms": 80, "delay_ms": 120}, {"key": "X", "press_ms": 80, "delay_ms": 80}],
                "safe_use_note": "仅建议用于单机、练习或无排行榜场景；多人竞技或含反作弊的游戏不建议使用宏。",
            }
        elif genre in [Genre.fps, Genre.tps]:
            macro = {
                "name": "治疗轮盘快捷入口",
                "enabled": False,
                "trigger_key": "M1",
                "description": "不做压枪、不做自动瞄准，仅把治疗轮盘做成快捷入口。",
                "steps": [{"key": "DPadUp", "press_ms": 120, "delay_ms": 0}],
                "safe_use_note": "射击竞技游戏中避免使用压枪、连发、自动瞄准等影响公平性的宏。",
            }
        elif genre == Genre.racing:
            macro = {
                "name": "手刹漂移练习",
                "enabled": False,
                "trigger_key": "M1",
                "description": "赛车练习宏：短按手刹，帮助新手理解漂移入弯节奏。",
                "steps": [{"key": "A", "press_ms": 120, "delay_ms": 80}],
                "safe_use_note": "仅用于单机练习或休闲玩法，不建议用于线上排名赛。",
            }
        else:
            macro = {
                "name": "快捷交互",
                "enabled": False,
                "trigger_key": "M1",
                "description": "将低频菜单或交互动作放到背键，减少拇指离开摇杆的次数。",
                "steps": [{"key": "X", "press_ms": 80, "delay_ms": 0}],
                "safe_use_note": "默认关闭；用户需根据游戏规则确认是否允许使用。",
            }
        config["macro_presets"] = [macro]
        return config


class DocumentationAgent:
    name = "文档说明 Agent"

    def run(self, config: Dict[str, Any], intent: Dict[str, Any]) -> Dict[str, Any]:
        genre = Genre(intent["genre"])
        tips: List[str] = []
        warnings: List[str] = []

        if genre in [Genre.fps, Genre.tps]:
            tips.extend([
                "先在训练场测试右摇杆 5 分钟，再决定是否提高灵敏度。",
                "远距离瞄准发飘时，优先降低右摇杆 Y 轴灵敏度，而不是盲目增大死区。",
                "竞技射击游戏不建议启用自动连发、压枪类宏。",
            ])
            warnings.append("涉及线上竞技或反作弊游戏时，请遵守游戏规则，避免使用可能影响公平性的宏。")
        elif genre == Genre.action_rpg:
            tips.extend([
                "先测试闪避、锁定和镜头重置三个动作是否顺手。",
                "Boss 战镜头跟不上时，可小幅提高右摇杆 X 轴灵敏度，每次只调整 3-5。",
                "新手建议先关闭宏，熟悉基础操作后再启用背键快捷动作。",
            ])
        elif genre == Genre.racing:
            tips.extend([
                "油门和刹车建议保留完整线性行程，不要设置成过短触发。",
                "如果转向太敏感，优先把左摇杆曲线调成 soft。",
                "震动太强会影响长时间驾驶，可降到 50 以下。",
            ])
        else:
            tips.extend([
                "先按默认配置试玩 5-10 分钟，再根据实际问题微调。",
                "每次只调整一个参数，方便判断变化是否有效。",
            ])

        config["usage_tips"] = tips
        config["warnings"] = warnings
        return config


class LLMEnhancerAgent:
    name = "AI 润色增强 Agent"

    def run(self, config: Dict[str, Any], intent: Dict[str, Any], enable_ai: bool) -> tuple[Dict[str, Any], bool]:
        if not enable_ai:
            return config, False
        if OpenAI is None or not os.getenv("OPENAI_API_KEY"):
            return config, False

        try:
            client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
            prompt = f"""
你是 KeyLinker 手柄配置专家。请基于以下 intent 和 config，生成一个 120 字以内的中文配置摘要，要求具体、产品化、适合展示在 APP 内，不要夸大。

intent:
{json.dumps(intent, ensure_ascii=False)}

config:
{json.dumps(config, ensure_ascii=False)}
""".strip()
            resp = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
            )
            content = resp.choices[0].message.content.strip()
            if content:
                config["ai_summary"] = content
            return config, True
        except Exception as exc:
            config["ai_error"] = str(exc)
            return config, False


class AppPayloadAgent:
    name = "APP Payload Agent"

    def run(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """把配置转换成更接近 APP 下发/保存的数据结构。"""
        return {
            "schema_version": "1.0",
            "profile_id": config["profile_id"],
            "profile_name": config["profile_name"],
            "device": {"model": config["controller_model"]},
            "game": {"name": config["game_name"], "genre": config["genre"]},
            "mapping": {item["key"]: item["action"] for item in config["button_mapping"]},
            "axis": config["stick_settings"],
            "trigger": config["trigger_settings"],
            "gyro": config["gyro_settings"],
            "vibration": config["vibration_settings"],
            "macros": config.get("macro_presets", []),
            "calibration": config.get("calibration_advices", []),
            "meta": {"created_at": config["created_at"], "source": "keylinker-agent-mvp"},
        }


# =============================
# API endpoint
# =============================

@app.post("/api/config/generate", response_model=GenerateResponse)
def generate_config(req: GenerateRequest) -> GenerateResponse:
    pipeline: List[str] = []

    requirement_agent = RequirementAnalyzerAgent()
    profile_agent = GameProfileAgent()
    calibration_agent = CalibrationAgent()
    macro_agent = MacroAgent()
    doc_agent = DocumentationAgent()
    llm_agent = LLMEnhancerAgent()
    payload_agent = AppPayloadAgent()

    intent = requirement_agent.run(req)
    pipeline.append(requirement_agent.name)

    config = profile_agent.run(intent)
    pipeline.append(profile_agent.name)

    config = calibration_agent.run(config, intent)
    pipeline.append(calibration_agent.name)

    config = macro_agent.run(config, intent)
    pipeline.append(macro_agent.name)

    config = doc_agent.run(config, intent)
    pipeline.append(doc_agent.name)

    config, llm_used = llm_agent.run(config, intent, req.enable_ai)
    pipeline.append(llm_agent.name)

    app_payload = payload_agent.run(config)
    pipeline.append(payload_agent.name)

    return GenerateResponse(
        ok=True,
        llm_used=llm_used,
        agent_pipeline=pipeline,
        intent=intent,
        config=config,
        app_payload=app_payload,
    )
