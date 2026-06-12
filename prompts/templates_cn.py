"""Chinese prompt templates for 即梦 API."""

from .ir import Direction, FrameSpec, CharacterSpec

DIRECTION_CN = {
    Direction.S:  "朝向下方，正面视角",
    Direction.SW: "朝向左下方，斜侧面视角",
    Direction.W:  "朝向左方，侧面视角",
    Direction.NW: "朝向左上方，斜背面视角",
    Direction.N:  "朝向上方，背面视角",
    Direction.NE: "朝向右上方，斜背面视角",
    Direction.E:  "朝向右方，侧面视角",
    Direction.SE: "朝向右下方，斜侧面视角",
}

FRAME_CN = {
    1: "站立姿势，双脚并拢",
    2: "右脚向前迈步，左臂自然前摆",
    3: "身体重心落在右脚上",
    4: "右脚完全着地，身体回正",
    5: "左脚向前迈步，右臂自然前摆",
    6: "身体重心落在左脚上",
    7: "左脚完全着地",
    8: "回到站立姿势",
}

STYLE_CN = (
    "像素艺术风格，俯视RPG游戏角色精灵图，{size}x{size}像素网格，"
    "限色调色板，硬边缘无抗锯齿，纯色背景便于抠图，"
    "角色居中站立，画面中只有这一个角色"
)


def build_prompt_cn(character: CharacterSpec, frame: FrameSpec) -> str:
    """Build a Chinese prompt for a single frame."""
    direction_text = DIRECTION_CN.get(frame.direction, "正面视角")
    frame_text = FRAME_CN.get(frame.frame_number, "站立姿势")
    style_text = STYLE_CN.format(size=character.size_px)

    return (
        f"{style_text}。"
        f"角色描述：{character.description_cn}。"
        f"方向：{direction_text}。"
        f"动作：{frame_text}。"
    )
