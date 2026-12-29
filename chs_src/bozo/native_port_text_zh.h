#pragma once
// The words of the port's entries in the game's menus, in Simplified Chinese (native_port_text.cpp). A text not here is
// looked up in the settings window's (native_panel_zh_texts.h). The list's entries are short: six characters fit.
namespace vp2s {
struct PortWords{const char *english,*chinese;};
inline constexpr PortWords kPortZh[]={
    // Settings
    {"Video","画面"},{"Graphics","图像"},{"Language","语言"},{"Quit","退出"},
    {"Adjust the window and screen.","调整窗口和画面。"},{"Adjust the picture quality.","调整画质。"},
    {"Quit the game.","退出游戏。"},{"Choose the language of the voices and text.","选择语音和文本的语言。"},
    {"Quit the game?","要退出游戏吗？"},{"Close the game and return to the desktop.","关闭游戏并返回桌面。"},
    {"Screen Size","画面比例"},{"More at the sides (16:9, 21:9), or stretched as the PS2.","两侧显示更多，或像 PS2 那样拉伸。"},
    {"Standard","标准"},{"Widescreen","宽屏"},{"Ultrawide 21:9","超宽屏 21:9"},{"Stretched 16:9","拉伸 16:9"},
    {"Display","显示模式"},{"Borderless covers the monitor as a window.","无边框：以窗口形式占满显示器。"},
    {"Window","窗口"},{"Borderless","无边框"},{"Full Screen","全屏"},
    {"Resolution","分辨率"},{"The window size, or the full screen mode.","窗口大小，或全屏的显示模式。"},
    {"Pause When Inactive?","失去焦点时暂停"},{"Hold the game while another window is active.","切换到其他窗口时暂停游戏。"},
    {"Yes","是"},{"No","否"},{"On","开"},{"Off","关"},
    {"Frame Rate","帧率"},{"Above 60: pictures drawn between the game's own.","高于 60 时，在游戏的帧之间补画面。"},
    {"Monitor","跟随显示器"},{"Unlimited","不限"},
    {"Anti-aliasing","抗锯齿"},{"Smooth the edges of the 3D.","平滑 3D 画面的边缘。"},
    {"Texture Filtering","纹理过滤"},{"Sharper textures at a distance.","让远处的纹理更清晰。"},
    {"Button Icons","按键图标"},{"Auto follows the controller in use.","自动：跟随正在使用的手柄。"},{"Auto","自动"},
    {"Voices","语音"},{"The spoken language (Japanese: from your disc).","语音的语言（日语来自你的光盘）。"},
    {"Original","原版"},{"Japanese","日语"},
    {"Text","文本"},{"Subtitles and text. Shown from the next start.","字幕和文本，下次启动时生效。"},
    {"English","英语"},{"French","法语"},{"German","德语"},{"Italian","意大利语"},{"Spanish","西班牙语"},{"Portuguese","葡萄牙语"},
    // Cheats
    {"Cheats","作弊"},{"Turn cheats on or off.","打开或关闭作弊项。"},
    {"Health","HP全满"},{"Party HP stays full in battle.","战斗中队伍 HP 始终全满。"},
    {"Foes 1 HP","敌人1HP"},{"Foes Off","敌人正常"},{"Enemies drop to 1 HP in battle.","战斗中敌人的 HP 降到 1。"},
    {"EXP","经验"},{"EXP gains x1 x2 x3 x5 x10 x100 x1000","经验倍率：1、2、3、5、10、100、1000 倍。"},
    {"Money Max","金钱全满"},{"Set money to 99999999.","把金钱设为 99999999。"},
    {"Drops 100%","掉落100%"},{"Drops Off","掉落正常"},{"Battle items always drop.","战斗中道具必定掉落。"},
    {"Items x90","道具90个"},{"Items you own stay at 90.","持有的道具保持 90 个。"},
    {"Copy Leader","复制队长"},{"Copy the first party member.","复制队伍的第一名成员。"},
    {"Remove Copies","移除复制"},{"Remove every party copy.","移除所有复制出的角色。"},
    {"Einherjar","英灵战士"},{"Add einherjar to the party.","让英灵战士加入队伍。"},
    {"Inf AP","无限AP"},{"1 AP Skills","技能1AP"},{"Heavenly 15","天罚15AP"},{"Free Dash","冲刺免费"},{"Menu Ready","菜单随时"},
    {"Auto Attack","自动攻击"},{"Crystal 40k","水晶4万"},{"Late Chars","后期角色"},{"Encounters","随机遇敌"},
    {"Inf Photons","无限光子"},{"36 Members","36名角色"},{"Equip All","装备不限"},{"Dupe Attack","重复攻击"},{"36 SP","36SP"},
    {"Seal Swaps","封石不限"},{"All Seals","封石全开"},{"Keep Party","不离队"},{"Circle Fly","○键浮空"},
    {"Weapon Mods","强化武器"},{"Lead Shadow","队长影子"},{"Shadows","其他影子"},{"Sky Bloom","天空泛光"},{"Sun","太阳"},
    {"Overlay","画面叠层"},{"Forest Tint","森林滤镜"},{"Leaf Shadow","树叶影子"},
    {"Heavenly Punishment 15 AP.","天罚只消耗 15 AP。"},{"Turn random battles off.","打开或关闭随机遇敌。"},
    // The einherjar, as the second Chinese disc's camp menu names them.
    {"Lwyn","璐因"},{"Jessica","杰茜卡"},{"Richelle","莉雪璐"},{"Fraudir","芙洛蒂娅"},{"Celes","塞蕾斯"},{"Crescent","克雷塞特"},
    {"Sylphide","希尔菲德"},{"Tyrith","提丽丝"},{"Circe","琪璐柯"},{"Rasheeka","拉西卡"},{"Falx","法尔库斯"},{"Gerald","杰拉路德"},
    {"Guilm","基罗姆"},{"Roland","罗兰德"},{"Ehlen","艾伦"},{"Adonis","阿德尼斯"},{"Aaron","阿隆"},{"Dyn","迪因"},{"Kraad","克拉德"},
    {"Zunde","赞迪"},{"Atrasia","阿特莱西娅"},{"Phyress","菲蕾丝"},{"Chrystie","克莉斯汀"},{"Sha-kon","纱绀"},{"Lylia","莉莉娅"},
    {"Lydia","莉提娅"},{"Sophalla","索法拉"},{"Millidia","米莉提娅"},{"Arcana","阿璐卡娜"},{"Ehrde","艾路德"},{"Mithra","米托拉"},
    {"Aegis","依吉斯"},{"Psoron","索隆"},{"Khanon","卡农"},{"Farant","法兰德"},{"Xehnon","哉农"},{"Alm","阿鲁姆"},
    {"Seluvia","塞尔维亚"},{"Masato","魔智"},{"Woltar","沃鲁达"},
};
// "{}": any text, translated too.
inline constexpr PortWords kPortZhPatterns[]={
    {"{} On","{} 开"},{"{} Off","{} 关"},{"EXP x{}","经验 x{}"},
    {"{} - In party","{} - 已入队"},{"{} is in the party.","{}已在队伍中。"},{"{} joins on the field.","{}将在场景中加入。"},
    {"Confirm: {} joins.","确认键：{}加入队伍。"},{"{} joined","{} 已加入"},{"{} joins","{} 待加入"},
};
}
