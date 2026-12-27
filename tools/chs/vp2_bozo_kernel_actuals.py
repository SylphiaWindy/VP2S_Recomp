"""Print the CHS kernel's actual outputs for the failing guard tests' expected values."""
import sys
sys.path.insert(0, r'VP2S_Recomp/chs_src')
from pathlib import Path
from vp2_bozo_kernel import overlay_adaptations, game_entries
from vp2_bozo_prepare import overlay_entries

img = Path(r'VP2S_Recomp/_chs_game/build/bozo/images')
main = (img / 'main.elf').read_bytes()
m1 = (img / 'mod001.elf').read_bytes()
m2 = (img / 'mod002.elf').read_bytes()
m3 = (img / 'mod003.elf').read_bytes()

print('### graphics_enable_retirement (mod001 adaptations)')
lines = overlay_adaptations('mod001', m1).splitlines()
print('[' + ','.join("'%s'" % l for l in lines) + ']')

print('### menu_hblank_retirement (mod002 adaptations)')
lines = overlay_adaptations('mod002', m2).splitlines()
print('[' + ','.join("'%s'" % l for l in lines) + ']')

print('### record_initialization_delay (mod003 adaptations)')
print(repr(overlay_adaptations('mod003', m3)))

print('### overlay_initializer camera_method entries')
for e in overlay_entries('mod001', m1):
    if 'camera_method' in e['Name'] or 'native_empty_child' in e['Name'] or 'resource_upload' in e['Name'] or 'ui_transition' in e['Name']:
        print(e)

print('### worker_entry game_entries')
for e in game_entries(main):
    print(e)