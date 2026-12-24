"""Build an unscored blind packet and verify the frozen comparison."""
import csv, io, random, zipfile, json
from pathlib import Path
from statistics import mean
import numpy as np
from PIL import Image, ImageDraw

out = Path('outputs/runs/r1_close')
rows = list(csv.DictReader((out/'controlled.csv').open()))
assert len(rows) == len({(r['case'],r['method']) for r in rows}) == 800
for m in ('v4','cp','v5','batch'):
    group = [r for r in rows if r['method']==m]
    assert len(group)==200 and all(int(r['hard'])==int(r['independent'])==0 for r in group)
    if m!='v4':
        assert all(r['same_v5']=='1' and r['craft']=='0' for r in group)
    print(m, sum(r['craft']=='0' for r in group), sum(int(r['edits']) for r in group),
          mean(float(r['ms'] or 0) for r in group), mean(float(r['back_iou']) for r in group),
          mean(int(r['matched'])/int(r['planned']) for r in group))
changed = [r for r in rows if r['method']=='batch' and int(r['edits'])]
rng = random.Random(4201)
rng.shuffle(changed)
assert len(changed)==64
print('loss',sum(int(r['component_loss'])>0 for r in changed))
key = ['id,case,A,B']
form = ['id,reviewer,better_separation,better_texture,acceptable_A,acceptable_B,notes']
with np.load(out/'grids.npz') as grids, zipfile.ZipFile(out/'blind.zip','w',zipfile.ZIP_DEFLATED) as z, zipfile.ZipFile(out.parent/'r1_v5/records.zip') as archive:
    for i,r in enumerate(changed,1):
        cid = r['case']
        tag = f'P{i:02}'
        main = json.loads(archive.read('plans/'+cid+'.json'))['motifs'][1]
        pair = ['v4','batch']
        rng.shuffle(pair)
        key.append(','.join([tag,cid]+pair))
        form.append(tag+',,,,,,')
        canvas = Image.new('RGB',(860,468),'white')
        draw = ImageDraw.Draw(canvas)
        draw.text((20,8),f"{tag}   {main['motif_type']} / {main['effect']}   |   framed motif",fill='black')
        for j,m in enumerate(pair):
            g = grids[cid+m]
            rgb = np.zeros((*g.shape,3),dtype=np.uint8)
            rgb[g==0] = [240,236,227]
            rgb[g==1] = [33,52,75]
            rgb[g>1] = [168,81,35]
            x = 20+420*j
            draw.text((x,30),'AB'[j],fill='black')
            canvas.paste(Image.fromarray(rgb).resize((400,400),Image.Resampling.NEAREST),(x,50))
        buf = io.BytesIO()
        canvas.save(buf,'PNG')
        z.writestr(tag+'.png',buf.getvalue())
    z.writestr('ratings.csv','\n'.join(form)+'\n')
    z.writestr('instructions.txt','''请独立评审每对动作网格。浅色表示前床平针，深蓝表示后床平针，棕色合并其他动作。设计目标是保留边框内的主体和纹理。按图号填写匿名编号，分别判断哪张的主体与框线更容易区分、哪张的纹理更清楚（A/B/相同/无法判断）。独立评价两张图的轮廓连接是否可接受（是/否/无法判断），备注位置与原因。图像仅显示网格，请勿推断实物质量。''')
(out/'key.csv').write_text('\n'.join(key)+'\n')
