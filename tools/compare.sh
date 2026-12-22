#!/bin/bash
# side-by-side against the concept reference: tools/compare.sh out-prefix
S=/tmp/claude-0/s/704738735969/scratchpad
node tools/shot.cjs $S/rv.png "/refview.html?$1" 1024 1536 && python3 - <<P
from PIL import Image
a=Image.open('/root/.claude/uploads/9571602a-f59a-570a-800b-73a7e9c6f8fe/120ff344-image.png').convert('RGB'); b=Image.open('$S/rv.png').convert('RGB')
o=Image.new('RGB',(2048,1536)); o.paste(a,(0,0)); o.paste(b,(1024,0)); o.save('$S/cmp.png')
f=Image.new('RGB',(1700,900)); f.paste(a.crop((290,0,650,320)).resize((850,755)),(0,0)); f.paste(b.crop((290,0,650,320)).resize((850,755)),(850,0)); f.save('$S/cmpf.png')
P
