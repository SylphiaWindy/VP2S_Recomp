# The settings window (F2) in Chinese: bozo_ui's imgui_draw.cpp replaced by a copy, in the build folder, that calls the
# hooks of bozo/native_panel_zh.cpp. ImGui's own files are left as they are. An ImGui whose code is not the expected one
# stops the configuration rather than leaving the window half translated.
# `added` put after `anchor`, which must be there once.
function(vp2s_put_after anchor added)
  string(FIND "${code}" "${anchor}" first)
  string(FIND "${code}" "${anchor}" last REVERSE)
  if(first EQUAL -1 OR NOT first EQUAL last)
    message(FATAL_ERROR "bozo_panel_zh: not found once in imgui_draw.cpp: ${anchor}")
  endif()
  string(REPLACE "${anchor}" "${anchor}${added}" code "${code}")
  set(code "${code}" PARENT_SCOPE)
endfunction()
function(vp2s_panel_zh hooks_cpp)
  if(NOT TARGET bozo_ui)
    return()
  endif()
  get_target_property(sources bozo_ui SOURCES)
  # An engine release has bozo_ui compiled (0.7.112+, docs/compiled-libraries.md): SOURCES then names objects, and the
  # files they were made from are in BOZO_COMPILED_SOURCES. Only imgui_draw.cpp's object gives way to the copy.
  get_target_property(original bozo_ui BOZO_COMPILED_SOURCES)
  if(NOT original)
    set(original "${sources}")
  endif()
  list(FILTER original INCLUDE REGEX "/imgui_draw\\.cpp$")
  if(NOT original)
    message(FATAL_ERROR "bozo_panel_zh: bozo_ui has no imgui_draw.cpp")
  endif()
  file(READ "${original}" code)
  # Measuring a whole text (not one cut short, nor an input field's).
  vp2s_put_after("    if (!text_end_display)\n        text_end_display = text_end;\n"
    "    if (!out_remaining && !out_offset && text_end_display == text_end)\n    {\n        vp2sPanelText(text_begin, text_end);\n        text_end_display = text_end;\n    }\n")
  # Drawing it.
  vp2s_put_after("text_end = text_begin + ImStrlen(text_begin); // ImGui:: functions generally already provides a valid text_end, so this is merely to handle direct calls.\n"
    "    vp2sPanelText(text_begin, text_end);\n")
  # Wrapping it.
  vp2s_put_after("    int prev_type = ImWcharClass_Other;\n" "    unsigned int prev_c = 0;\n")
  vp2s_put_after("        // Classify current character\n        int curr_type;\n"
    "        if (vp2sPanelBreak(prev_c, c))\n        {\n            span_end = s;\n            line_width += span_width + blank_width;\n            span_width = blank_width = 0.0f;\n        }\n        prev_c = c;\n")
  # The window's font (AddFontFromFileTTF's last line).
  string(FIND "${code}" "ImFont* ImFontAtlas::AddFontFromFileTTF(" at)
  if(at EQUAL -1)
    message(FATAL_ERROR "bozo_panel_zh: no AddFontFromFileTTF in ${original}")
  endif()
  string(SUBSTRING "${code}" 0 ${at} head)
  string(SUBSTRING "${code}" ${at} -1 tail)
  set(add "    return AddFontFromMemoryTTF(data, (int)data_size, size_pixels, &font_cfg, glyph_ranges);\n")
  string(FIND "${tail}" "${add}" call)
  string(FIND "${tail}" "\n}\n" close)
  if(call EQUAL -1 OR call GREATER close)
    message(FATAL_ERROR "bozo_panel_zh: AddFontFromFileTTF does not end as expected in ${original}")
  endif()
  string(LENGTH "${add}" length)
  math(EXPR after "${call} + ${length}")
  string(SUBSTRING "${tail}" 0 ${call} body)
  string(SUBSTRING "${tail}" ${after} -1 rest)
  set(code "${head}${body}    ImFont* font = AddFontFromMemoryTTF(data, (int)data_size, size_pixels, &font_cfg, glyph_ranges);\n    if (font)\n        vp2sPanelFont(this, size_pixels);\n    return font;\n${rest}")
  set(hooks "#include \"imgui.h\"\nvoid vp2sPanelText(const char*& begin, const char*& end);\nvoid vp2sPanelFont(ImFontAtlas* atlas, float size);\nbool vp2sPanelBreak(unsigned int before, unsigned int c);\n")
  # imgui_draw.cpp sets its own macros before it includes imgui.h: the declarations go after its includes.
  vp2s_put_after("#include \"imgui_internal.h\"\n" "${hooks}")
  set(copy "${CMAKE_BINARY_DIR}/panel-zh/imgui_draw.cpp")
  set(before "")
  if(EXISTS "${copy}")
    file(READ "${copy}" before)
  endif()
  if(NOT before STREQUAL code)   # unchanged: not compiled again
    file(WRITE "${copy}" "${code}")
  endif()
  list(LENGTH sources before)
  list(FILTER sources EXCLUDE REGEX "/imgui_draw\\.cpp(\\.o|\\.obj)?$")
  list(LENGTH sources after)
  math(EXPR removed "${before} - ${after}")
  if(NOT removed EQUAL 1)
    message(FATAL_ERROR "bozo_panel_zh: imgui_draw.cpp is ${removed} times in bozo_ui, not once")
  endif()
  list(APPEND sources "${copy}" "${hooks_cpp}")
  set_target_properties(bozo_ui PROPERTIES SOURCES "${sources}")
  set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS "${original}")
endfunction()
