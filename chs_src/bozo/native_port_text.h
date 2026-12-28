#pragma once
#include "bozo/runtime.h"
#include <array>
#include <cstdint>
#include <string>
#include <string_view>
// The port's own words in the game's menus (the camp menu's Cheats list, the Settings page's Video, Graphics, Language and
// Quit). In the USA build they are written with the system font's letters; the fonts of this disc hold only the characters
// each file uses (its system font: 13 glyphs, digits and signs), so letters came out blank. The words get a font of their
// own here: a font object in the game's layout, which a text element is pointed at (+6c) when the port answers its string,
// and glyphs drawn from the PC's Chinese font in the form of the disc's (32 x 28, 4 bits: 0 clear, 7 outline, 9..15 fill).
namespace vp2s {
// Port data below the game's image (with native_camp_cheats.h's and native_coop.h's): the font object, how many characters
// it holds, which ones (UTF-16) and their widths. In guest RAM, so a save state's texts keep their characters.
constexpr uint32_t kPortFont=0x88000,kPortFontCount=0x88080,kPortFontChars=0x88100,kPortFontWidths=0x88900,kPortFontMost=1024;
constexpr uint32_t kPortGlyphWidth=32,kPortGlyphHeight=28,kPortGlyphBorder=2,kPortLineHeight=24;
// Before the game starts: whether the words are shown in Chinese (they are in English without a Chinese font).
void setPortTextChinese(bool on);
// An English text of the port's menus in the language they are shown in.
std::string portWords(std::string_view english);
// UTF-8 text written at `at` for the port's font, at most `most` bytes and the closing 0; and read back.
void putPortText(Runtime *rt,uint32_t at,std::string_view utf8,size_t most=62);
std::string readPortText(Runtime *rt,uint32_t at);
// The text element draws with the port's font (the game sets its own again with the element's next string).
void usePortFont(Runtime *rt,uint32_t element);
// The character of a glyph number of the port's font (0: none), and its picture.
uint32_t portFontCharacter(Runtime *rt,uint32_t glyph);
using PortGlyph=std::array<uint8_t,kPortGlyphWidth*kPortGlyphHeight>;
PortGlyph drawPortGlyph(uint32_t character);
}
