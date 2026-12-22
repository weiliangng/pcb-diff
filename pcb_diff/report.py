"""Offline interactive report: region hit targets and one on-demand crop viewer."""
import html
import json
from pathlib import Path


STYLE = '''
:root{color-scheme:dark;font:16px/1.5 system-ui,sans-serif}
*{box-sizing:border-box}body{margin:0;background:var(--background);color:var(--text)}
main{max-width:1320px;margin:auto;padding:24px}h1{font-size:28px;margin:0 0 8px}
h2{font-size:20px;margin:0}p{margin:8px 0}.muted{color:#acb8c9}.sources{font-size:13px;overflow-wrap:anywhere}
a{color:inherit;text-underline-offset:3px}button,select{font:inherit;color:inherit;background:#182231;border:1px solid #57657b;border-radius:6px;padding:8px 12px}
button{cursor:pointer}button:hover,button:focus-visible,select:focus-visible{border-color:#ffcf70;outline:2px solid #ffcf70;outline-offset:2px}
button:disabled{opacity:.45;cursor:default}.toolbar,.links,.legend,.dialog-controls{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
.toolbar{margin:22px 0 16px}.toolbar label{display:flex;gap:8px;align-items:center}.legend{font-size:14px}.swatch{display:inline-block;width:13px;height:13px;margin-right:6px}
.layer-header{display:flex;justify-content:space-between;gap:18px;align-items:baseline;flex-wrap:wrap}.links{font-size:14px;margin:12px 0}
.canvas-shell{border:1px solid #344153;border-radius:8px;overflow:hidden;background:var(--background)}
svg{display:block;width:100%;max-height:70vh;min-height:240px}.region rect{fill:#ffcf70;fill-opacity:.025;stroke:#ffcf70;stroke-opacity:.65;stroke-width:1;vector-effect:non-scaling-stroke;cursor:pointer}
.region:hover .region-box,.region:focus .region-box,.region.selected .region-box{fill-opacity:.20;stroke-opacity:1;stroke-width:3}.region:focus{outline:none}
.region .number-bg{fill:var(--background);fill-opacity:1;stroke:#ffcf70;stroke-opacity:1;stroke-width:1;vector-effect:non-scaling-stroke}
.region .number-text{fill:#ffcf70;text-anchor:middle;dominant-baseline:central;font-weight:600;pointer-events:none}
.region .number-line{stroke:#ffcf70;stroke-opacity:.8;stroke-width:1;vector-effect:non-scaling-stroke;pointer-events:none}
.region:hover .number-bg,.region:focus .number-bg,.region.selected .number-bg{fill:#ffcf70}.region:hover .number-text,.region:focus .number-text,.region.selected .number-text{fill:var(--background)}
.hide-regions .region:not(:hover):not(:focus):not(.selected) .region-box{stroke-opacity:0;fill-opacity:0}
.hide-regions .region:not(:hover):not(:focus):not(.selected) .number-badge{display:none}
.hint{font-size:13px;margin:6px 0 12px}.region-picker{max-width:100%;min-width:130px}
details{margin:24px 0}summary{cursor:pointer}dialog{width:min(1500px,96vw);max-height:94vh;padding:20px;border:1px solid #65748b;border-radius:10px;background:var(--background);color:var(--text)}
dialog::backdrop{background:#000b}.dialog-header{display:flex;justify-content:space-between;align-items:start;gap:16px}.dialog-controls{justify-content:space-between;margin:14px 0}
.crop-image{display:block;max-width:100%;height:auto;margin:16px auto}.crop-message{padding:24px;background:#182231}.crop-message[hidden],img[hidden]{display:none}
@media(max-width:640px){main{padding:16px}.toolbar{gap:10px}.toolbar select{max-width:100%}dialog{padding:14px}.sources{font-size:12px}}
'''


SCRIPT = '''
const data=JSON.parse(document.getElementById('report-data').textContent);
const $=id=>document.getElementById(id), ns='http://www.w3.org/2000/svg';
const layerSelect=$('layer-select'),regionSelect=$('region-select'),svg=$('board'),dialog=$('crop-dialog');
let layerIndex=0,regionIndex=-1;
const layer=()=>data.layers[layerIndex];
const asset=suffix=>`${layer().key}-${suffix}.png`;
function node(tag,attrs={}){const e=document.createElementNS(ns,tag);for(const[k,v]of Object.entries(attrs))e.setAttribute(k,v);return e}
function metrics(r){return `+${r.added_mm2.toFixed(4)} / −${r.removed_mm2.toFixed(4)} mm² beyond tolerance`}
function regionLabel(i){return `Crop ${i+1}`}
function layoutNumbers(){
  const matrix=svg.getScreenCTM();if(!matrix||!matrix.a)return;
  const scale=matrix.a,[vx,vy,vw,vh]=layer().view_box,placed=[];
  const clamp=(n,a,b)=>Math.max(a,Math.min(b,n));
  for(const target of svg.querySelectorAll('.region')){
    const i=Number(target.dataset.index),b=layer().regions[i].box_pixels;
    const left=(b[0]-vx)*scale,top=(b[1]-vy)*scale,right=(b[2]-vx)*scale,bottom=(b[3]-vy)*scale;
    const width=String(i+1).length*7+10,height=18,candidates=[];
    for(const offset of [0,-22,22,-44,44,-66,66,-88,88,-110,110,-154,154,-198,198]){
      candidates.push([right+4,top+offset],[left-width-4,top+offset]);
      candidates.push([left+offset,top-height-4],[left+offset,bottom+4]);
    }
    let best=null,bestScore=Infinity;
    for(let[x,y]of candidates){
      x=clamp(x,2,vw*scale-width-2);y=clamp(y,2,vh*scale-height-2);
      let overlap=0;for(const p of placed)overlap+=Math.max(0,Math.min(x+width+2,p.x+p.width+2)-Math.max(x-2,p.x-2))*Math.max(0,Math.min(y+height+2,p.y+p.height+2)-Math.max(y-2,p.y-2));
      const distance=Math.hypot(x+width/2-clamp(x+width/2,left,right),y+height/2-clamp(y+height/2,top,bottom));
      const score=overlap*10000+distance;if(score<bestScore){best={x,y,width,height};bestScore=score}
    }
    placed.push(best);
    const x=vx+best.x/scale,y=vy+best.y/scale,w=width/scale,h=height/scale,cx=x+w/2,cy=y+h/2;
    const badge=target.querySelector('.number-badge');
    badge.querySelector('.number-bg').setAttribute('x',x);badge.querySelector('.number-bg').setAttribute('y',y);
    badge.querySelector('.number-bg').setAttribute('width',w);badge.querySelector('.number-bg').setAttribute('height',h);badge.querySelector('.number-bg').setAttribute('rx',3/scale);
    const text=badge.querySelector('text');text.setAttribute('x',cx);text.setAttribute('y',cy);text.setAttribute('font-size',11/scale);
    const line=badge.querySelector('line');for(const[k,v]of Object.entries({x1:clamp(cx,b[0],b[2]),y1:clamp(cy,b[1],b[3]),x2:cx,y2:cy}))line.setAttribute(k,v);
  }
}
function markSelection(){for(const target of svg.querySelectorAll('.region'))target.classList.toggle('selected',Number(target.dataset.index)===regionIndex)}
function showRegion(index){
  const row=layer();if(index<0||index>=row.regions.length)return;
  regionIndex=index;regionSelect.value=String(index);markSelection();
  const r=row.regions[index],b=r.box_mm;
  $('crop-title').textContent=`${row.name} · #${index+1}`;
  $('crop-info').textContent=`X ${b[0].toFixed(2)}–${b[2].toFixed(2)} mm · Y ${b[1].toFixed(2)}–${b[3].toFixed(2)} mm · ${metrics(r)}`;
  const available=index<row.exported_crops;
  $('crop-image').hidden=!available;$('crop-file').hidden=!available;$('crop-message').hidden=available;
  if(available){const url=`${row.key}-region-${String(index+1).padStart(2,'0')}.png`;$('crop-image').src=url;$('crop-image').alt=`${row.name}, region ${index+1}: Before, tolerance-filtered Difference, After`;$('crop-file').href=url}
  else{$('crop-image').removeAttribute('src');$('crop-file').removeAttribute('href')}
  $('previous-region').disabled=index===0;$('next-region').disabled=index===row.regions.length-1;
  if(!dialog.open)dialog.showModal();
}
function setLayer(index){
  if(dialog.open)dialog.close();layerIndex=index;regionIndex=-1;layerSelect.value=String(index);
  const row=layer(),prefix=$('view-mode').value==='exact'?'exact':'tolerant';
  $('layer-name').textContent=row.name;
  $('layer-stats').textContent=`${row.regions.length} crops`;
  $('area-stats').textContent=`Exact: +${row.exact_added_mm2.toFixed(3)} / −${row.exact_removed_mm2.toFixed(3)} mm². Beyond tolerance: +${row.tolerant_added_mm2.toFixed(3)} / −${row.tolerant_removed_mm2.toFixed(3)} mm².`;
  svg.replaceChildren();svg.setAttribute('viewBox',row.view_box.join(' '));svg.setAttribute('aria-label',`${row.name}: ${row.regions.length} clickable change regions`);
  svg.append(node('image',{href:asset(`diff-${prefix}`),x:0,y:0,width:data.canvas_pixels[0],height:data.canvas_pixels[1]}));
  for(const[i,r]of row.regions.entries()){
    const b=r.box_pixels,target=node('g',{class:'region',tabindex:'0',role:'button','aria-label':regionLabel(i),'data-index':i});
    const title=node('title');title.textContent=regionLabel(i);target.append(title);
    target.append(node('rect',{class:'region-box',x:b[0],y:b[1],width:b[2]-b[0],height:b[3]-b[1]}));
    const badge=node('g',{class:'number-badge','aria-hidden':'true'});badge.append(node('line',{class:'number-line'}),node('rect',{class:'number-bg'}));const number=node('text',{class:'number-text'});number.textContent=i+1;badge.append(number);target.append(badge);
    target.addEventListener('mouseenter',()=>$('hover-hint').textContent=regionLabel(i));
    target.addEventListener('mouseleave',()=>$('hover-hint').textContent=defaultHint());
    target.addEventListener('focus',()=>$('hover-hint').textContent=regionLabel(i));
    target.addEventListener('click',()=>showRegion(i));
    target.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();showRegion(i)}});svg.append(target);
  }
  regionSelect.replaceChildren(new Option('Choose crop…',''));
  row.regions.forEach((r,i)=>regionSelect.add(new Option(regionLabel(i),String(i))));regionSelect.disabled=!row.regions.length;
  for(const[suffix,id]of [['old','before-file'],['new','after-file'],['diff-exact','exact-file'],['diff-tolerant','tolerant-file']])$(id).href=asset(suffix);
  $('hover-hint').textContent=defaultHint();
  requestAnimationFrame(layoutNumbers);
}
function defaultHint(){return layer().regions.length?'Click a numbered region.':'No changes.'}
data.layers.forEach((r,i)=>layerSelect.add(new Option(`${r.name} (${r.regions.length})`,String(i))));
layerSelect.addEventListener('change',()=>setLayer(Number(layerSelect.value)));
$('view-mode').addEventListener('change',()=>{svg.querySelector('image').setAttribute('href',asset(`diff-${$('view-mode').value}`))});
$('show-regions').addEventListener('change',()=>svg.classList.toggle('hide-regions',!$('show-regions').checked));
regionSelect.addEventListener('change',()=>{if(regionSelect.value!=='')showRegion(Number(regionSelect.value))});
$('close-crop').addEventListener('click',()=>dialog.close());
$('previous-region').addEventListener('click',()=>showRegion(regionIndex-1));$('next-region').addEventListener('click',()=>showRegion(regionIndex+1));
dialog.addEventListener('click',e=>{if(e.target===dialog){const b=dialog.getBoundingClientRect();if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom)dialog.close()}});
dialog.addEventListener('keydown',e=>{if(e.key==='ArrowLeft'&&regionIndex>0){e.preventDefault();showRegion(regionIndex-1)}if(e.key==='ArrowRight'&&regionIndex<layer().regions.length-1){e.preventDefault();showRegion(regionIndex+1)}});
setLayer(0);
new ResizeObserver(layoutNumbers).observe(svg);
'''


def layer_view_box(report, row):
    """Fit the actual board for physical layers, retaining every region hit target."""
    width,height=report['canvas_pixels']
    if row['kind'] in ('document','drill-drawing'):
        return [0,0,width,height]
    outlines=[b for b in report.get('outline_bounds_mm',{}).values() if b]
    if not outlines:
        return [0,0,width,height]
    dpmm=report['options']['dpmm'];bounds=report['bounds_mm'];margin=.5
    x0=(min(b[0][0] for b in outlines)-margin-bounds[0][0])*dpmm
    x1=(max(b[1][0] for b in outlines)+margin-bounds[0][0])*dpmm
    y0=(bounds[1][1]-max(b[1][1] for b in outlines)-margin)*dpmm
    y1=(bounds[1][1]-min(b[0][1] for b in outlines)+margin)*dpmm
    for r in row['regions']:
        a,b,c,d=r['box_pixels'];x0=min(x0,a);y0=min(y0,b);x1=max(x1,c);y1=max(y1,d)
    x0=max(0,x0);y0=max(0,y0);x1=min(width,x1);y1=min(height,y1)
    return [x0,y0,x1-x0,y1-y0]


def write_report(report, folder):
    options=report['options'];palette=options['palette']
    layers=[dict(row,view_box=layer_view_box(report,row)) for row in report['layers']]
    data=json.dumps({'canvas_pixels':report['canvas_pixels'],'layers':layers},ensure_ascii=False).replace('&','\\u0026').replace('<','\\u003c').replace('>','\\u003e')
    sources='<br>'.join(f'{name}: {html.escape(report["inputs"][key])}' for name,key in [('Before','old'),('After','new')])
    legend=''.join(f'<span><i class="swatch" style="background:{palette[key]}"></i>{label}</span>' for label,key in [('Added','added'),('Removed','removed'),('Context','unchanged')])
    excluded=''.join(f'<li>{html.escape(version)}: {html.escape(item["file"])} — {html.escape(item["reason"])}</li>' for version,items in report['ignored'].items() for item in items) or '<li>No recognized layers excluded</li>'
    style_vars=';'.join(f'--{key}:{value}' for key,value in palette.items())
    content=f'''<!doctype html><html lang="en" style="{style_vars}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>PCB artwork diff</title><style>{STYLE}</style></head>
<body><main><h1>PCB diff</h1>
<div class="toolbar"><label>Layer <select id="layer-select" aria-label="Layer"></select></label><label>View <select id="view-mode" aria-label="Difference view"><option value="tolerant">{options['tolerance_mm']:g} mm tolerance</option><option value="exact">Exact</option></select></label><label><input id="show-regions" type="checkbox" checked>Regions</label><span id="layer-stats" class="muted"></span></div>
<div class="legend">{legend}</div>
<div class="canvas-shell"><svg id="board" xmlns="http://www.w3.org/2000/svg" role="group" preserveAspectRatio="xMidYMid meet"></svg></div>
<p id="hover-hint" class="hint muted" aria-live="polite"></p><select id="region-select" class="region-picker" aria-label="Change region"></select>
<details><summary>Details</summary><p class="sources muted">{sources}</p><h2 id="layer-name"></h2><p id="area-stats" class="muted"></p><div class="links"><a id="before-file">Before</a><a id="exact-file">Exact overlay</a><a id="tolerant-file">Filtered overlay</a><a id="after-file">After</a><a href="overview-exact.png">All layers</a><a href="overview-tolerant.png">Filtered overview</a><a href="results.json">Data</a></div><p>{options['dpmm']:g} pixels/mm · {options['tolerance_mm']:g} mm tolerance. Numbers match the crop files. Region outlines identify tolerance-surviving changes; Exact shows all rendered differences.</p><ul>{excluded}</ul></details>
<noscript>This interactive report requires JavaScript. Open the all-layer overview images and individual crop PNGs directly if JavaScript is disabled.</noscript>
</main><dialog id="crop-dialog" aria-labelledby="crop-title"><div class="dialog-header"><h2 id="crop-title"></h2><button id="close-crop" type="button" aria-label="Close crop">Close</button></div>
<div class="dialog-controls"><div><button id="previous-region" type="button">← Previous</button> <button id="next-region" type="button">Next →</button></div><a id="crop-file" target="_blank" rel="noopener">Open full-size crop</a></div>
<img id="crop-image" class="crop-image" alt="Before, tolerance-filtered Difference, After"><p id="crop-message" class="crop-message" hidden>This region was detected, but its crop was excluded by the explicit crop limit.</p><details><summary>Details</summary><p id="crop-info" class="muted"></p></details></dialog>
<script id="report-data" type="application/json">{data}</script><script>{SCRIPT}</script></body></html>'''
    (Path(folder)/'report.html').write_text(content,encoding='utf-8')
