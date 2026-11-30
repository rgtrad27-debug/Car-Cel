from pathlib import Path
import re
import shutil
import sys
from PIL import Image

root = Path(sys.argv[1] if len(sys.argv) > 1 else "projeto")

old_header = '<div class="hd"><div class="mk">C&amp;C</div><div><b>Car &amp; Cel</b><small>Assistência técnica · Celular &amp; TV</small></div></div>'
new_header = '''<div class="hd"><div class="mk">C&amp;C</div><div class="brand"><div class="brandline"><b>Car &amp; Cel</b><span class="brand-devices" aria-label="Celular e televisão"><svg viewBox="0 0 28 34" role="img" aria-label="Celular"><rect x="5" y="1.5" width="18" height="31" rx="4" fill="none" stroke="currentColor" stroke-width="2.2"/><path d="M10 5h8M12 28.5h4" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg><svg viewBox="0 0 38 30" role="img" aria-label="Televisão"><rect x="1.5" y="2" width="35" height="22" rx="3" fill="none" stroke="currentColor" stroke-width="2.2"/><path d="M13 28h12M19 24v4" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></span></div><small>Assistência técnica · Celular &amp; TV</small></div></div>'''
form_old = """  if(t==='s'||t==='r'||t==='b'){var o=t==='s'?f[3].map(x=>[x,x]):t==='r'?[['','—']].concat(S[f[3]].map(x=>[x.id,x.n])):BR[D.tipo].concat('Outra').map(x=>[x,x]);
   h+='<select data-k="'+k+'">'+o.map(x=>'<option value="'+esc(x[0])+'"'+(String(x[0])===String(v)?' selected':'')+'>'+esc(x[1])+'</option>').join('')+'</select>'}
  else h+='<input data-k="'+k+'" type="'+(t==='n'?'number':t==='d'?'date':t==='tel'?'tel':'text')+'"'+(t==='n'?(k==='qtd'?' inputmode="numeric" step="1" min="1"':' inputmode="decimal" step="0.01"'):'')+' value="'+esc(v)+'">'"""
form_new = """  if(DE==='fin'&&D.t!=='compra'&&(k==='pid'||k==='qtd'))return;\n  if(DE==='os'&&k==='peca'){var stockOpts=[['','— Selecione do estoque —']].concat(S.stock.filter(x=>(+x.qty||0)>0||x.id===v).map(x=>[x.id,x.n+' · ID '+x.code+' · '+x.qty+' un.']));h+='<select data-k="peca">'+stockOpts.map(x=>'<option value="'+esc(x[0])+'"'+(String(x[0])===String(v)?' selected':'')+'>'+esc(x[1])+'</option>').join('')+'</select><input data-k="peca_txt" type="text" placeholder="Ou digite uma peça/serviço não cadastrado" value="'+esc(D.peca_txt||'')+'">';
  }else if(DE==='os'&&k==='modelo'){var opts=[...new Set(S.os.map(x=>x.modelo).filter(Boolean))];h+='<input data-k="modelo" type="text" list="modelosSug" autocomplete="off" placeholder="Digite ou escolha o modelo" value="'+esc(v)+'"><datalist id="modelosSug">'+opts.map(x=>'<option value="'+esc(x)+'"></option>').join('')+'</datalist>';
  }else if(t==='s'||t==='r'||t==='b'){var o=t==='s'?f[3].map(x=>[x,x]):t==='r'?[['','—']].concat(S[f[3]].map(x=>[x.id,x.n])):BR[D.tipo].concat('Outra').map(x=>[x,x]);
   h+='<select data-k="'+k+'">'+o.map(x=>'<option value="'+esc(x[0])+'"'+(String(x[0])===String(v)?' selected':'')+'>'+esc(x[1])+'</option>').join('')+'</select>'}
  else h+='<input data-k="'+k+'" type="'+(t==='n'?'number':t==='d'?'date':t==='tel'?'tel':'text')+'"'+(t==='n'?' inputmode="decimal" step="0.01"':'')+' value="'+esc(v)+'">'"""
change_old = """ if(k==='tipo'){D.marca=BR[D.tipo][0];formHtml()}
 if(k==='peca'&&D.peca&&!D.v){var p=S.part.find(x=>x.id===D.peca);if(p){D.v=p.v;formHtml()}}"""
change_new = """ if(k==='tipo'){D.marca=BR[D.tipo][0];formHtml()}
 if(k==='peca'){var p=S.part.find(x=>x.id===D.peca||x.n.toLowerCase()===String(D.peca).trim().toLowerCase());if(p){D.peca=p.id;if(!D.v)D.v=p.v;formHtml()}}"""
save_old = """ else if(a==='save'){if(!E[DE].chk(D)){alert('Preencha os campos principais.');return}
  if(D.v!=null&&D.v!=='')D.v=parseFloat(D.v)||0;"""
save_new = """ else if(a==='save'){if(!E[DE].chk(D)){alert('Preencha os campos principais.');return}
  if(DE==='os'&&D.peca){var match=S.part.find(x=>x.id===D.peca||x.n.toLowerCase()===String(D.peca).trim().toLowerCase());if(match)D.peca=match.id}
  if(D.v!=null&&D.v!=='')D.v=parseFloat(D.v)||0;"""

for path in (root / "carcel-app.html", root / "www/index.html"):
    html = path.read_text(encoding="utf-8")
    if old_header in html:
        html = html.replace(old_header, new_header, 1)
    elif new_header not in html:
        raise SystemExit(f"Cabeçalho não encontrado em {path}")
    html = html.replace('.hd b{font-size:21px;', '.brandline{display:flex;align-items:center;gap:9px}.brand-devices{display:inline-flex;align-items:center;gap:5px;color:#67e8f9;height:26px}.brand-devices svg{display:block;height:24px;width:auto;filter:drop-shadow(0 2px 4px #22d3ee55)}.hd b{font-size:21px;', 1)
    if form_old in html:
        html = html.replace(form_old, form_new, 1)
    elif form_new not in html:
        raise SystemExit(f"Campos de modelo/peça não encontrados em {path}")
    piece_old = "if(k==='peca'&&D.peca&&!D.v){var p=S.part.find(x=>x.id===D.peca);if(p){D.v=p.v;formHtml()}}"
    piece_new = "if(k==='peca'){D.peca_txt='';formHtml()}"
    if piece_old in html:
        html = html.replace(piece_old, piece_new, 1)
    elif piece_new not in html:
        raise SystemExit(f"Evento de peça não encontrado em {path}")
    if save_old in html:
        html = html.replace(save_old, save_new, 1)
    path.write_text(html, encoding="utf-8")

# Reutiliza exatamente o arquivo original enviado, sem redesenho nem recomposição.
shutil.copyfile(root / "carcel-logo.png", root / "assets" / "icon-only.png")
shutil.copyfile(root / "carcel-logo.png", root / "carcel-icon.png")

# Ícones legacy em todas as densidades Android.
res = root / "android/app/src/main/res"
source = Image.open(root / "carcel-logo.png").convert("RGBA")
for density, size in {"mdpi":48,"hdpi":72,"xhdpi":96,"xxhdpi":144,"xxxhdpi":192}.items():
    folder = res / f"mipmap-{density}"
    folder.mkdir(parents=True, exist_ok=True)
    source.resize((size,size), Image.Resampling.LANCZOS).save(folder / "ic_launcher.png")
    source.resize((size,size), Image.Resampling.LANCZOS).save(folder / "ic_launcher_round.png")
    # O Android 8+ recorta o ícone adaptativo; a arte inteira fica na área segura.
    canvas = Image.new("RGBA", (size*2,size*2), (0,0,0,0))
    art = source.resize((int(size*2*0.64), int(size*2*0.64)), Image.Resampling.LANCZOS)
    canvas.alpha_composite(art, ((canvas.width-art.width)//2,(canvas.height-art.height)//2))
    canvas.save(folder / "ic_launcher_foreground.png")

adaptive = '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android"><background android:drawable="@color/carcel_icon_bg"/><foreground android:drawable="@mipmap/ic_launcher_foreground"/></adaptive-icon>'
anydpi = res / "mipmap-anydpi-v26"
anydpi.mkdir(parents=True, exist_ok=True)
(anydpi / "ic_launcher.xml").write_text(adaptive, encoding="utf-8")
(anydpi / "ic_launcher_round.xml").write_text(adaptive, encoding="utf-8")
values = res / "values"
values.mkdir(exist_ok=True)
(values / "carcel_icon_colors.xml").write_text('<resources><color name="carcel_icon_bg">#080D1C</color></resources>', encoding="utf-8")

gradle = root / "android/app/build.gradle"
if gradle.exists():
    text = gradle.read_text()
    text = re.sub(r'versionCode\s+\d+', 'versionCode 2', text, count=1)
    text = re.sub(r'versionName\s+"[^"]+"', 'versionName "1.0.1"', text, count=1)
    gradle.write_text(text)
