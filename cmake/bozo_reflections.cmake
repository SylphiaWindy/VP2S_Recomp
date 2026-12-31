# Floor reflections (bozo/native_reflections.h): bozo_render's present_gl.cpp replaced by a copy, in the build folder, that
# calls the port between two of a frame's draws (the engine's own hook, setBeforeOverlay, comes after the HUD the game
# draws with its 3D). The engine's files are left as they are; one whose code is not the expected one stops the
# configuration.
function(vp2s_reflections hooks_cpp)
  get_target_property(sources bozo_render SOURCES)
  # An engine release has bozo_render compiled: SOURCES then names objects (see bozo_panel_zh.cmake).
  get_target_property(original bozo_render BOZO_COMPILED_SOURCES)
  if(NOT original)
    set(original "${sources}")
  endif()
  list(FILTER original INCLUDE REGEX "(^|/)present_gl\\.cpp$")
  if(NOT original)
    message(FATAL_ERROR "bozo_reflections: bozo_render has no present_gl.cpp")
  endif()
  if(NOT IS_ABSOLUTE "${original}")
    get_target_property(source_dir bozo_render SOURCE_DIR)
    set(original "${source_dir}/${original}")
  endif()
  file(READ "${original}" code)
  foreach(pair "include" "draw")
    if(pair STREQUAL "include")
      set(anchor "#include \"bozo/render/renderer.h\"\n")
      set(added "#include \"${hooks_cpp}\"\n")
      string(REGEX REPLACE "\\.cpp\"\n$" ".h\"\n" added "${added}")
    else()
      set(anchor "            const float *matrix = !s_lerped.empty() && s_lerped[index].use ? s_lerped[index].matrix : batch.matrix;\n")
      set(added "            static thread_local vp2s::ReflectionPoints reflectBefore;
            if (index == 0u)
                reflectBefore = vp2s::reflectionPoints(*frame);
            for (const bool water : {false, true})
            {
                if (index != (water ? reflectBefore.water : reflectBefore.floor))
                    continue;
                gpu.resolve();
                vp2s::drawReflections(*frame, index, [&](size_t i) { return !s_lerped.empty() && s_lerped[i].use ? s_lerped[i].matrix : frame->batches[i].matrix; },
                                      gpu.fbo, gpu.drawFbo(), w, h, water);
                g.BindFramebuffer(gl::kFramebuffer, gpu.drawFbo());
                activeShader = 0;
            }
")
    endif()
    string(FIND "${code}" "${anchor}" first)
    string(FIND "${code}" "${anchor}" last REVERSE)
    if(first EQUAL -1 OR NOT first EQUAL last)
      message(FATAL_ERROR "bozo_reflections: not found once in present_gl.cpp: ${anchor}")
    endif()
    string(REPLACE "${anchor}" "${anchor}${added}" code "${code}")
  endforeach()
  set(copy "${CMAKE_BINARY_DIR}/reflections/present_gl.cpp")
  set(before "")
  if(EXISTS "${copy}")
    file(READ "${copy}" before)
  endif()
  if(NOT before STREQUAL code)   # unchanged: not compiled again
    file(WRITE "${copy}" "${code}")
  endif()
  list(LENGTH sources before)
  list(FILTER sources EXCLUDE REGEX "(^|/)present_gl\\.cpp(\\.o|\\.obj)?$")
  list(LENGTH sources after)
  math(EXPR removed "${before} - ${after}")
  if(NOT removed EQUAL 1)
    message(FATAL_ERROR "bozo_reflections: present_gl.cpp is ${removed} times in bozo_render, not once")
  endif()
  list(APPEND sources "${copy}" "${hooks_cpp}")
  set_target_properties(bozo_render PROPERTIES SOURCES "${sources}")
  get_filename_component(engine_render "${original}" DIRECTORY)
  target_include_directories(bozo_render PRIVATE "${engine_render}")   # its private headers, beside the original
  set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS "${original}")
endfunction()
