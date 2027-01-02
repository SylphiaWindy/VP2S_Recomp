#pragma once
// The launcher's Simplified Chinese: each English text of L(en, fr) in main.cpp and its translation. A text that is not
// here is shown in English; launcher/check_zh.py lists the missing and the unused ones, and compares the %-formats.
// What follows "##" is the widget's id and stays as it is.

#include <string_view>
#include <unordered_map>

inline const char *zhText(const char *en)
{
    static const std::unordered_map<std::string_view, const char *> texts = {
        // the steps
        {"Checking the disc", "检查光盘"},
        {"Copying the disc image", "复制光盘镜像"},
        {"Reading the disc's files", "读取光盘文件"},
        {"Converting textures and models", "转换贴图和模型"},
        {"Recompiling and compiling (the long part)", "重编译并编译（耗时最长）"},
        {"Assembling the game folder", "整理游戏文件夹"},

        {"improved by SylphiaWindy", "由 SylphiaWindy 改进"},

        // language discs
        {"French", "法语"},
        {"German", "德语"},
        {"Italian", "意大利语"},
        {"Spanish", "西班牙语"},
        {"Japanese", "日语"},
        {"Simplified Chinese", "简体中文"},
        {"The game reads these discs as .iso images only (not .bin/.cue).", "这类光盘只支持 .iso 镜像（不支持 .bin/.cue）。"},
        {"This is the USA disc: it adds no language to a game made from the Japanese disc.",
         "这是美版光盘：用日版光盘构建的游戏无法从它添加语言。"},
        {"This is the USA disc: the game's own languages are already there.", "这是美版光盘：它的语言游戏里已经有了。"},
        {"This is the game's own disc: its language is Original.", "这就是游戏本身的光盘：它的语言就是“原版”。"},
        {"This image is not one of Valkyrie Profile 2: Silmeria's European or Japanese discs.",
         "这个镜像不是《女神侧身像2：希尔梅莉亚》的欧版或日版光盘。"},
        {"This is the %s disc (kept), not the %s one.", "这是%s光盘（已保留），不是%s光盘。"},
        {"Select your %s disc image (%s)", "选择%s光盘镜像（%s）"},
        {"Disc images", "光盘镜像"},
        {"All files", "所有文件"},
        {"Build the game first (Play tab): a translation is read with what the build found on your disc.",
         "请先在“开始游戏”页构建游戏：读取翻译时要用到构建时从光盘得到的数据。"},
        {"The translation could not be read.", "无法读取这个翻译。"},
        {"This image is not a translation of the USA disc the game reads.", "这个镜像不是游戏能读取的美版光盘翻译。"},

        // the update
        {"The download failed: ", "下载失败："},
        {"The update could not start: ", "无法开始更新："},
        {"The update stopped (exit code ", "更新中断（退出代码 "},
        {"Version ", "版本 "},
        {" is installed: start the launcher again. ", " 已安装，请重新打开启动器。"},

        // the disc and the build
        {"Select your Valkyrie Profile 2: Silmeria disc image", "选择《女神侧身像2：希尔梅莉亚》的光盘镜像"},
        {"The disc could not be checked.", "无法检查这张光盘。"},
        {"This is the European disc. The game disc must be the USA disc (SLUS-21452) or the Japanese disc (SLPM-66419), "
         "Chinese translation included.",
         "这是欧版光盘。主光盘必须是美版（SLUS-21452）或日版（SLPM-66419，包括汉化版）。"},
        {"This is another Japanese release. The game disc must be the USA disc (SLUS-21452) or the Japanese disc "
         "(SLPM-66419), Chinese translation included.",
         "这是另一个日版版本。主光盘必须是美版（SLUS-21452）或日版（SLPM-66419，包括汉化版）。"},
        {"This disc image is another game.", "这个光盘镜像是别的游戏。"},
        {"This copy differs from the original disc: modified or damaged. Make a fresh copy of your disc.",
         "这个镜像与原版光盘不一致，可能被修改过或已损坏。请重新制作光盘镜像。"},
        {"This file is no longer there.", "这个文件已经不在原处。"},
        {"This file is not a PS2 disc image.", "这个文件不是 PS2 光盘镜像。"},
        {"The build could not start: ", "无法开始构建："},
        {"The game is ready. Prepared in ", "游戏已准备好。用时 "},
        {"Stopped. Preparing continues from there next time.", "已停止，下次会从这里继续。"},
        {"The build stopped unexpectedly (exit code ", "构建意外中断（退出代码 "},

        // HD textures: the conversion
        {"The conversion could not start.", "无法开始转换。"},
        {"Stopped. Give the same pack again to go on from there.", "已停止。再次选择同一个贴图包即可继续。"},
        {"Removed: the game uses its own textures.", "已移除，游戏将使用自带贴图。"},
        {"This file cannot be read as a zip. Download it again.", "无法作为 zip 文件读取，请重新下载。"},
        {"This zip is not a PCSX2 texture pack.", "这个 zip 不是 PCSX2 贴图包。"},
        {"This pack is not for the USA version of the game.", "这个贴图包不适用于美版游戏。"},
        {"The game's files are incomplete: prepare the game again.", "游戏文件不完整，请重新准备游戏。"},
        {"The textures could not be written. Is the drive full?", "无法写入贴图。磁盘是不是满了？"},
        {"Done. The game uses them the next time it starts.", "完成。下次启动游戏时生效。"},
        {"The conversion stopped.", "转换中断。"},

        // the header, the welcome page
        {"Play", "开始游戏"},
        {"Settings", "设置"},
        {"Languages", "语言"},
        {"HD textures", "高清贴图"},
        {"Maintenance", "维护"},
        {"Silmeria · PC port — your own disc required", "希尔梅莉亚 · PC 移植版 — 需要自备光盘"},
        {"Welcome", "欢迎"},
        {"This launcher turns your own copy of Valkyrie Profile 2: Silmeria into a PC game. Nothing from the game comes "
         "with it: the game is built here, on your PC, from your disc.",
         "这个启动器会把你自己的《女神侧身像2：希尔梅莉亚》光盘变成 PC 游戏。它不附带任何游戏内容：游戏是在你的电脑上，用你的光盘构建出来的。"},
        {"You need a disc image: the USA release (SLUS-21452), or the Japanese one (SLPM-66419) or its Chinese fan "
         "translation; a .iso, or a .bin with its .cue. The other releases' discs can add their text and voices later, in "
         "the game's settings (F2).",
         "你需要一个光盘镜像：美版（SLUS-21452）、日版（SLPM-66419）或基于日版的汉化版，格式为 .iso，或 .bin 加 .cue。"
         "其他版本的光盘可以之后在游戏设置（F2）里用来添加文本和语音。"},
        {"Checking the disc…", "正在检查光盘…"},
        {"Select your disc image…", "选择光盘镜像…"},

        // building
        {"Preparing the game", "正在准备游戏"},
        {"This happens once. You can keep using your PC meanwhile.", "只需要做一次，期间可以照常使用电脑。"},
        {"Elapsed ", "已用时 "},
        {"about a minute left", "大约还剩 1 分钟"},
        {"about %d min left", "大约还剩 %d 分钟"},
        {"done before", "之前已完成"},
        {"Stopping…", "正在停止…"},
        {"Stop", "停止"},
        {"Stopping is safe: it continues from there next time.", "可以放心停止，下次会从这里继续。"},
        {"Preparing stopped", "准备过程中断"},
        {"At: ", "所在步骤："},
        {"The drive is full. Free some space and try again.", "磁盘已满。请腾出一些空间后重试。"},
        {"The disc image is no longer where it was. Select it again.", "光盘镜像已不在原来的位置，请重新选择。"},
        {"Try again. If it stops at the same place, copy the details and send them to us.",
         "请重试。如果还是停在同一处，请复制详细信息并发给我们。"},
        {"Try again", "重试"},
        {"Open log", "打开日志"},
        {"Copied", "已复制"},
        {"Copy details", "复制详细信息"},
        {"Change disc image", "更换光盘镜像"},

        // the Play page
        {"Play##play", "开始游戏##play"},
        {"Play rebuilds the game first", "点击后会先重新构建游戏"},
        {"Ready to play", "可以开始游戏了"},
        {"In the game, F2 opens the settings: controls, video, languages and cheats.",
         "在游戏中按 F2 打开设置：操作、画面、语言和作弊。"},
        {"Preparing was stopped", "准备过程曾被停止"},
        {"Your disc is ready", "光盘已就绪"},
        {"USA disc (SLUS-21452)", "美版光盘（SLUS-21452）"},
        {"Japanese disc (SLPM-66419)", "日版光盘（SLPM-66419）"},
        {"Chinese translation (SLPM-66419)", "汉化版光盘（SLPM-66419）"},
        {"Game disc", "游戏光盘"},
        {"It continues where it left off.", "会从上次停下的地方继续。"},
        {"The game is built once, from your disc. It takes 10 to 45 minutes, depending on the PC, and about 20 GB of free "
         "space.",
         "游戏只需用你的光盘构建一次。根据电脑性能，需要 10 到 45 分钟，以及约 20 GB 可用空间。"},
        {"Only %.1f GB free on this drive.", "这个磁盘只剩 %.1f GB 可用空间。"},
        {"Continue preparing", "继续准备"},
        {"Prepare the game", "准备游戏"},
        {"New code is installed.", "已安装新的程序代码。"},
        {" is installed.", " 已安装。"},
        {"The game is built again before it starts (Play or Rebuild now): only what changed. Your saves and settings are "
         "kept.",
         "启动前会重新构建游戏（点“开始游戏”或“立即重新构建”），只处理有变化的部分。存档和设置会保留。"},
        {"Rebuild now", "立即重新构建"},
        {"What's new", "更新内容"},
        {"Updating to version ", "正在更新到版本 "},
        {"Downloading: %.0f of %.0f MB.", "正在下载：%.0f / %.0f MB。"},
        {"Checking the download.", "正在校验下载的文件。"},
        {"Unpacking.", "正在解压。"},
        {"Installing.", "正在安装。"},
        {"Finishing.", "即将完成。"},
        {" is available.", " 可以更新。"},
        {"Update downloads and installs it here, then the launcher restarts and Rebuild prepares the game again (only what "
         "changed). Your saves and settings stay.",
         "点“更新”会下载并安装到这里，然后启动器会重新打开，再重新构建游戏（只处理有变化的部分）。存档和设置会保留。"},
        {"Download the new AppImage and put it in this one's place. Your game folder, saves and settings stay; the game is prepared again.",
         "请下载新的 AppImage 并替换当前这个。游戏文件夹、存档和设置都会保留，游戏会重新准备一次。"},
        {"Update", "更新"},
        {"Open the release page", "打开发布页面"},
        {"The game could not start.", "游戏无法启动。"},
        {"The game closed unexpectedly.", "游戏意外关闭。"},
        {"Open crash report", "打开崩溃报告"},

        // settings
        {"Controls, video, languages and cheats are in the game: press F2 while playing. Here, the window the game opens "
         "with.",
         "操作、画面、语言和作弊在游戏里设置：游戏中按 F2。这里设置的是游戏启动时的窗口。"},
        {"Window", "窗口"},
        {"Windowed", "窗口模式"},
        {"Full screen", "全屏"},
        {"Borderless window", "无边框窗口"},
        {"Resolution", "分辨率"},
        {"Game default (1280 × 960)", "游戏默认（1280 × 960）"},
        {"The monitor's own size.", "与显示器分辨率相同。"},
        {"Saved. The game uses it the next time it starts.", "已保存，下次启动游戏时生效。"},
        {"Launcher", "启动器"},
        {"Background motion: on", "背景动画：开"},
        {"Background motion: off", "背景动画：关"},
        {"Check for updates at start: on", "启动时检查更新：开"},
        {"Check for updates at start: off", "启动时检查更新：关"},
        {"It only asks GitHub for the latest version number; nothing is downloaded or sent.",
         "只向 GitHub 查询最新版本号，不会下载或上传任何内容。"},

        // 3D models
        {"3D models", "3D 模型"},
        {"The characters, monsters and objects of your disc, with their skeletons, animations and faces, as .glb files for Blender and other 3D programs. They are the game's: for your own use.", "把光盘里的角色、怪物和物件导出为 .glb 文件，带骨骼、动画和表情，可在 Blender 等 3D 软件中打开。版权归游戏所有，仅供个人使用。"},
        {"Looking through the disc's files (about a minute)…", "正在查找光盘里的模型（约一分钟）…"},
        {"Starting…", "正在启动…"},
        {"Exporting… %llu of %llu files", "正在导出… %llu / %llu 个文件"},
        {"Stop##models", "停止##models"},
        {"List the models##models", "列出模型##models"},
        {"Needed once. It takes about a minute.", "只需列出一次，约一分钟。"},
        {"All##models", "全部##models"},
        {"Characters", "角色"},
        {"Monsters", "怪物"},
        {"Objects", "物件"},
        {"Effects", "特效"},
        {"Search", "搜索"},
        {"Nothing found.", "没有找到。"},
        {"battle", "战斗"},
        {"field", "探索"},
        {"cutscenes", "过场"},
        {" animation", " 个动画"},
        {" animations", " 个动画"},
        {"face", "表情"},
        {"Export this one##models", "导出这一个##models"},
        {"Export the %d shown##models-all", "导出列出的 %d 个##models-all"},
        {"Open the folder##models", "打开文件夹##models"},
        {"The export could not start.", "无法开始导出。"},
        {"Stopped. The files made so far are kept.", "已停止，已导出的文件会保留。"},
        {"The files could not be written. Is the drive full?", "无法写入文件，磁盘是不是满了？"},
        {" file made.", " 个文件已导出。"},
        {" files made.", " 个文件已导出。"},
        {" could not be.", " 个导出失败。"},
        {"The export stopped.", "导出中断了。"},

        // HD textures
        {"Sharper textures from a texture pack made for PCSX2 and the USA version of the game. Download the pack yourself, "
         "then give its .zip here: the launcher converts it on this PC. No pack comes with this port.",
         "使用为 PCSX2 和美版游戏制作的贴图包，可以让贴图更清晰。请自行下载贴图包，再在这里选择它的 .zip 文件，"
         "启动器会在这台电脑上转换。本移植版不附带贴图包。"},
        {"Converting the textures… %d %%", "正在转换贴图… %d %%"},
        {"Stop##textures", "停止##textures"},
        {"Choose another pack…##textures", "选择其他贴图包…##textures"},
        {"Choose the pack (.zip)…##textures", "选择贴图包（.zip）…##textures"},
        {"Select the texture pack", "选择贴图包"},
        {"Texture packs", "贴图包"},
        {"Remove##textures", "移除##textures"},
        {"Prepare the game first (Play).", "请先准备游戏（“开始游戏”页）。"},
        {"Rebuild the game first (Play).", "请先重新构建游戏（“开始游戏”页）。"},
        {"It takes a few minutes and about 4 GB of free space.", "需要几分钟，以及约 4 GB 可用空间。"},
        {" HD textures from ", " 张高清贴图，来自 "},
        {" (not finished: give the same pack again to go on)", "（未完成：再次选择同一个贴图包即可继续）"},
        {"In the game", "游戏中使用"},
        {"HD textures##tex-on", "高清贴图##tex-on"},
        {"The game's own##tex-off", "游戏自带贴图##tex-off"},
        {"Also in the game: F2 > Video.", "也可以在游戏中切换：F2 > Video。"},

        // the Languages page
        {"Original is your game disc's own language. Your other discs of the game add their text and voices: pick a "
         "language, and give that disc's image (.iso) once. A fan translation made from your USA disc (.iso) is added the "
         "same way. Used from the game's next start (F2 > Languages in the game too).",
         "“原版”是主光盘自带的语言。其他版本的光盘可以添加文本和语音：选择一种语言，再选一次对应光盘的镜像（.iso）即可。"
         "基于美版光盘的民间翻译（.iso）也用同样的方法添加。下次启动游戏时生效，也可以在游戏中按 F2 > Languages 设置。"},
        {"Text and menus", "文本和菜单"},
        {"Original", "原版"},
        {"Original##voices-en", "原版##voices-en"},
        {"Chinese", "中文"},
        {"Voices", "语音"},
        {"Japanese, lip sync included", "日语（含口型同步）"},
        {"Your discs", "你的光盘"},
        {"Add a disc image…##adddisc", "添加光盘镜像…##adddisc"},
        {"Select a European or Japanese disc image", "选择欧版或日版光盘镜像"},
        {"None yet: the game disc's own language only.", "还没有添加，目前只有主光盘自带的语言。"},
        {"Remove", "移除"},
        {" (folder)", "（文件夹中）"},
        {"Reading the translation (a few minutes)…", "正在读取翻译（需要几分钟）…"},

        // maintenance
        {"Rebuild", "重新构建"},
        {"After an update: builds the game again (only what changed).", "更新后使用：重新构建游戏（只处理有变化的部分）。"},
        {"Use another copy of your disc.", "改用另一个光盘镜像。"},
        {"Memory cards and settings: ", "记忆卡和设置："},
        {"Open saves folder", "打开存档文件夹"},
        {"Open game logs", "打开游戏日志"},
        {"What the game wrote, and crash reports.", "游戏运行记录和崩溃报告。"},
        {"Open build logs", "打开构建日志"},
        {"One file per step of preparing the game.", "准备游戏的每个步骤各有一个文件。"},
        {"This is version ", "当前版本："},
        {" Checking…", " 正在检查…"},
        {" Version ", " 版本 "},
        {" is available (Play tab).", " 可以更新（见“开始游戏”页）。"},
        {" It is the latest.", " 已是最新版本。"},
        {" Could not check: ", " 无法检查："},
        {"Check for updates", "检查更新"},

        // the end of a joined sentence
        {".", "。"},
        {").", "）。"},

        // missing files, the footer, the questions
        {"Some files are missing", "缺少一些文件"},
        {"Python 3 is not installed. Install your distribution's python3 package, then start the launcher again.",
         "没有安装 Python 3。请安装系统的 python3 软件包，然后重新打开启动器。"},
        {"The launcher did not find ", "启动器在自己旁边找不到 "},
        {" next to it. Unzip the whole download again, keeping its folders together.",
         "。请重新解压整个下载包，并让里面的文件夹保持在一起。"},
        {"  ·  update available", "  ·  有新版本"},
        {"What's new ›##whatsnew-footer", "更新内容 ›##whatsnew-footer"},
        {"Preparing… %d %%", "正在准备… %d %%"},
        {"Stop preparing and quit?", "停止准备并退出？"},
        {"It continues from there next time.", "下次会从这里继续。"},
        {"Keep going", "继续准备"},
        {"Stop and quit", "停止并退出"},
        {"What's new in ", "更新内容：版本 "},
        {"Close", "关闭"},
    };
    const auto it = texts.find(en);
    return it == texts.end() ? en : it->second;
}
