#pragma once
// The settings window (F2) in Simplified Chinese. The window is the engine's (a pinned release, used as it is) and its
// texts are written in it, in English; so are the port's own tabs. The text is translated where Dear ImGui measures and
// draws it: cmake/bozo_panel_zh.cmake builds a copy of ImGui's imgui_draw.cpp that calls the hooks below. Everything
// else (widget ids, input.ini, what the focus listeners hear) keeps the English text.
namespace vp2s {
// Before the window opens: whether the settings window is in Chinese. It stays in English without a Chinese font.
void setPanelChinese(bool on);
bool panelChinese();
}
