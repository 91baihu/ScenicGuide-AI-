import * as PROTOCOL from "./protocol";

export const DROPDOWN_DELAY = 500;
export const PUBLIC_SRC_PATH = "/"
// 关于
export const ABOUT_US = `
景小游 — ScenicGuide AI，让每一处风景都会说话。
Live2D × 大模型，AI驱动的景区数字导游系统。
取名"景小游"，是希望它像一个真正的小导游一样，陪伴每一位游客。
愿你沐光而行，探索世界每一处风景。
`;
// 语言选项
export const LANUSAGE_ZH = "中文"
export const LANUSAGE_EN = "English"

// url
export const BUSINESS_COOPERATION_URL = "https://light4ai.feishu.cn/share/base/form/shrcnb0d1Au4dvMaswHNGDbUNTR"
export const JOIN_US_URL = "https://light4ai.feishu.cn/share/base/form/shrcn5zSQvM4c8kjK69LXvtdgqh"
export const FEEDBACK_URL = "https://light4ai.feishu.cn/share/base/form/shrcnL4pzrdKlED6oB94nT9Yiyg"
// sentio
export const SENTIO_GUIDE_URL = "https://github.com/wan-h/awesome-digital-human-live2d"
export const SENTIO_GITHUB_URL = "https://github.com/wan-h/awesome-digital-human-live2d"
export const SENTIO_BACKGROUND_PATH = "sentio/backgrounds/"
export const SENTIO_BACKGROUND_STATIC_PATH = "sentio/backgrounds/static"
export const SENTIO_BACKGROUND_DYNAMIC_PATH = "sentio/backgrounds/dynamic"
export const SENTIO_BACKGROUND_STATIC_IMAGES: string[] = ["夜晚街道.jpg", "赛博朋克.jpg", "火影忍者.jpg", "插画.jpg", "艺术.jpg", "简约.jpg", "抽象.jpg"]
export const SENTIO_BACKGROUND_DYNAMIC_IMAGES: string[] = ["太空站.mp4", "赛博朋克.mp4", "可爱城市.mp4", "悟空.mp4", "火影忍者.mp4", "几何线条.mp4", "公式.mp4"]
export const SENTIO_CHARACTER_PATH = "sentio/characters/"
export const SENTIO_CHARACTER_IP_PATH = "sentio/characters/ip"
export const SENTIO_CHARACTER_FREE_PATH = "sentio/characters/free"
export const SENTIO_CHARACTER_IP_MODELS: string[] = []
export const SENTIO_CHARACTER_FREE_MODELS: string[] = ["HaruGreeter", "Haru", "Kei", "Chitose", "Epsilon", "Hibiki", "Hiyori", "Izumi", "Mao", "Rice", "Shizuku", "Tsumiki"]
export const SENTIO_CHARACTER_DEFAULT = "HaruGreeter"
export const SENTIO_CHARACTER_DEFAULT_PORTRAIT: string = `${SENTIO_CHARACTER_FREE_PATH}/${SENTIO_CHARACTER_DEFAULT}/${SENTIO_CHARACTER_DEFAULT}.png`
export const SENTIO_TTS_PUNC: string[] = ['；', '！', '？', '。', '?']
export const SENTIO_TTS_SENTENCE_LENGTH_MIN = 6
export const SENTIO_RECODER_MIN_TIME: number = 1000 // 1s
export const SENTIO_RECODER_MAX_TIME: number = 30000 // 30s
export const SENTIO_LIPFACTOR_MIN: number = 0.0
export const SENTIO_LIPFACTOR_DEFAULT = 5.0
export const SENTIO_LIPFACTOR_MAX: number = 10.0
export const SENTIO_VOICE_TEST_ZH: string[] = ["今天最浪漫的事就是遇见你。", "你有百般模样，我也会百般喜欢。", "这里什么都好，因为这就是你。"]
export const SENTIO_VOICE_TEST_EN: string[] = ["Someone said you were looking for me?"]
export const SENTIO_CHATMODE_DEFULT = PROTOCOL.CHAT_MODE.DIALOGUE
export const SENTIO_THENE_DEFAULT = PROTOCOL.APP_TYPE.FREEDOM

// 景区主题背景预设
export interface ScenicBackgroundPreset {
    id: string;
    name: string;
    category: string;
    type: "gradient" | "solid";
    value: string;
}

export const SCENIC_BACKGROUND_PRESETS: ScenicBackgroundPreset[] = [
    // 实景类 — 渐变模拟山水意境
    { id: "scenic_mountain", name: "山水晨曦", category: "实景", type: "gradient", value: "linear-gradient(135deg, #1a3a2a 0%, #2d5a3f 30%, #87CEEB 70%, #f0e6d3 100%)" },
    { id: "scenic_garden", name: "园林雅韵", category: "实景", type: "gradient", value: "linear-gradient(135deg, #2d4a3e 0%, #4a7c59 30%, #8fbc8f 60%, #f5e6c8 100%)" },
    { id: "scenic_ancient", name: "古建风韵", category: "实景", type: "gradient", value: "linear-gradient(135deg, #3d2b1f 0%, #6b4c3b 30%, #c4956a 60%, #fdf5e6 100%)" },
    // 纯色主题
    { id: "solid_cyan", name: "古风青", category: "纯色", type: "solid", value: "#1a4a3c" },
    { id: "solid_green", name: "山水绿", category: "纯色", type: "solid", value: "#2d6a4f" },
    { id: "solid_beige", name: "雅致米白", category: "纯色", type: "solid", value: "#f5efe0" },
]
