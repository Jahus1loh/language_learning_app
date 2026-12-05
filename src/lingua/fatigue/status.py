"""Puts the pieces together: camera score, behaviour score, fused score and held level."""
from src.lingua.fatigue.assessment import fused_score, level_of
from src.lingua.fatigue.behaviour_score import behaviour_score
from src.lingua.fatigue.vision_score import vision_score


def camera_score(monitor, account_id):
    """Score of the learner's last finished camera minute, None when the camera is off."""
    return vision_score(*monitor.last_minute(account_id))


def fatigue_status(state, camera, now):
    """The learner's held level with the scores behind it (scores may be None)."""
    behaviour = behaviour_score(state.event_list(), now)
    score = fused_score(camera, behaviour)
    level = state.held_level(level_of(score), now)
    return {"level": level, "score": score, "camera": camera, "behaviour": behaviour}
