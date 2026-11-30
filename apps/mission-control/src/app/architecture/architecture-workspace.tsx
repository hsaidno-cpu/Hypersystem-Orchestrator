"use client";
import dynamic from "next/dynamic";
import Link from "next/link";
import {useMemo,useState} from "react";
import {ARCHITECTURE_LEVELS,GRID_SIZE,getVisibleGraph,snapCoordinate} from "@/lib/architecture/model";
import type {ArchitectureEdge,ArchitectureLevel,ArchitectureNode,ArchitectureNodeKind} from "@/lib/architecture/model";
import {demoArchitectureGraph} from "@/lib/architecture/demo-graph";

const Scene=dynamic(()=>import("./architecture-scene"),{ssr:false,loading:()=><div className="arch-loading">Loading 3D scene…</div>});
const PALETTE: {kind:ArchitectureNodeKind;label:string}[]=[{kind:"PLUGIN",label:"Plugin"},{kind:"SERVICE",label:"Service"},{kind:"DATA",label:"Data"},{kind:"CONTRACT",label:"Contract"}];
const STATUSES: ArchitectureNode["status"][]=["VERIFIED","IN_PROGRESS","DEGRADED","BLOCKED","UNKNOWN"];
const statusClass=(s:ArchitectureNode["status"])=>"arch-status arch-status-"+s.toLowerCase();

export default function ArchitectureWorkspace(){
 const [nodes,setNodes]=useState<ArchitectureNode[]>(demoArchitectureGraph.nodes);
 const [edges,setEdges]=useState<ArchitectureEdge[]>(demoArchitectureGraph.edges);
 const [level,setLevel]=useState<ArchitectureLevel>(2);
 const [selectedId,setSelectedId]=useState<string|null>("hso");
 const [connectFrom,setConnectFrom]=useState<string|null>(null);
 const [message,setMessage]=useState("Local preview. Belum terhubung ke read-model live.");
 const graph=useMemo(()=>({...demoArchitectureGraph,nodes,edges}),[nodes,edges]);
 const visible=useMemo(()=>getVisibleGraph(graph,level),[graph,level]);
 const selected=nodes.find(n=>n.id===selectedId)??null;
 const childCount=selected?nodes.filter(n=>n.parent_id===selected.id).length:0;
 const related=selected?edges.filter(e=>e.from===selected.id||e.to===selected.id).length:0;
 const canDelete=selected?.source.state==="LOCAL_DRAFT"&&childCount===0;

 function selectNode(id:string){
  if(!id){setSelectedId(null);return;}
  if(connectFrom){
   if(id===connectFrom){setMessage("Pilih blok tujuan yang berbeda.");return;}
   const exists=edges.some(e=>e.from===connectFrom&&e.to===id&&e.kind==="RELATED_TO");
   if(!exists)setEdges(curr=>[...curr,{id:"draft-edge-"+crypto.randomUUID(),from:connectFrom,to:id,kind:"RELATED_TO",evidence_status:"UNKNOWN",evidence_ref:null}]);
   setMessage(exists?"Relasi sudah ada di draft.":"Relasi lokal dibuat, bukan dependency resmi.");
   setConnectFrom(null);
  }
  setSelectedId(id);
 }
 function addBlock(kind:ArchitectureNodeKind,label:string){
  const parent=selected&&selected.level<3?selected:nodes.find(n=>n.id==="hso");
  if(!parent)return;
  const count=nodes.filter(n=>n.parent_id===parent.id).length;
  const nextLevel=Math.min(3,parent.level+1) as ArchitectureLevel;
  const id="draft-"+crypto.randomUUID();
  const node:ArchitectureNode={id,label:label+" "+(count+1),kind,level:nextLevel,parent_id:parent.id,position:{x:snapCoordinate(parent.position.x+(count+1)*GRID_SIZE),y:0.45+nextLevel*0.9,z:snapCoordinate(parent.position.z+GRID_SIZE)},status:"UNKNOWN",summary:"Local draft; source, owner, dependency contract and evidence are not assigned.",source:{state:"LOCAL_DRAFT",ref:null},evidence_ref:null};
  setNodes(curr=>[...curr,node]);
  setEdges(curr=>[...curr,{id:"draft-edge-"+crypto.randomUUID(),from:parent.id,to:id,kind:"CONTAINS",evidence_status:"UNKNOWN",evidence_ref:null}]);
  setSelectedId(id);setLevel(curr=>Math.max(curr,nextLevel) as ArchitectureLevel);
  setMessage(node.label+" ditambahkan sebagai local draft.");
 }
 function move(dx:number,dz:number){
  if(!selected)return;
  setNodes(curr=>curr.map(n=>n.id!==selected.id?n:{...n,position:{...n.position,x:snapCoordinate(n.position.x+dx),z:snapCoordinate(n.position.z+dz)}}));
  setMessage("Posisi "+selected.label+" digeser pada grid "+GRID_SIZE+"u.");
 }
 function removeDraft(){
  if(!selected||!canDelete)return;
  setNodes(curr=>curr.filter(n=>n.id!==selected.id));
  setEdges(curr=>curr.filter(e=>e.from!==selected.id&&e.to!==selected.id));
  setSelectedId(selected.parent_id);setMessage("Draft dihapus. Node katalog tetap terkunci.");
 }
 function reset(){
  setNodes(demoArchitectureGraph.nodes);setEdges(demoArchitectureGraph.edges);setLevel(2);setSelectedId("hso");setConnectFrom(null);
  setMessage("Preview kembali ke fixture. Backend tidak berubah.");
 }
 function exportJSON(){
  const blob=new Blob([JSON.stringify({...graph,exported_at:new Date().toISOString()},null,2)],{type:"application/json"});
  const url=URL.createObjectURL(blob);const a=document.createElement("a");a.href=url;a.download="hso-360-local-draft.json";a.click();
  window.setTimeout(()=>URL.revokeObjectURL(url),1000);
 }
 return <main className="arch-shell">
  <header className="arch-topbar"><div><div className="arch-eyebrow">HSO 360° Architecture Observatory</div><h1>Lightweight 3D Rendering Core</h1><p>Susun arsitektur sebagai semantic LEGO. Setiap blok punya identitas dan provenance.</p></div><div className="arch-top-actions"><span className="arch-local-flag">LOCAL PREVIEW · NOT LIVE</span><Link className="arch-button arch-button-muted" href="/">Mission Control</Link></div></header>
  <div className="arch-truth-banner"><strong>Fixture contoh, bukan snapshot live.</strong> Seluruh node UNKNOWN. HSMART hanya referensi platform terkait. Semua perubahan hanya tersimpan di state browser.</div>
  <section className="arch-toolbar"><div className="arch-depth-control"><span>LOD</span>{ARCHITECTURE_LEVELS.map(l=><button key={l} type="button" className={level===l?"arch-chip active":"arch-chip"} onClick={()=>setLevel(l)} aria-pressed={level===l}>L{l}</button>)}<small>{visible.nodes.length}/{nodes.length} objek</small></div><div className="arch-toolbar-actions"><button type="button" className={connectFrom?"arch-button active":"arch-button"} disabled={!selected&&!connectFrom} onClick={()=>{setConnectFrom(connectFrom?null:selected?.id??null);setMessage(connectFrom?"Koneksi dibatalkan.":"Pilih blok target pada scene atau daftar.");}}>{connectFrom?"Batal koneksi":"＋ Hubungkan"}</button><button type="button" className="arch-button arch-button-muted" onClick={exportJSON}>Ekspor JSON</button><button type="button" className="arch-button arch-button-muted" onClick={reset}>Reset</button></div></section>
  <div className="arch-workbench">
   <aside className="arch-panel arch-left-panel">
    <div className="arch-panel-heading"><div><span className="arch-eyebrow">01 · Build</span><h2>Block palette</h2></div><span className="arch-small-count">{nodes.length} node</span></div>
    <p className="arch-help">Tambah blok di bawah objek terpilih. Blok baru dimulai sebagai UNKNOWN / LOCAL_DRAFT.</p>
    <div className="arch-palette-grid">{PALETTE.map(p=><button key={p.kind} type="button" className="arch-palette-item" onClick={()=>addBlock(p.kind,p.label)}><span className={"arch-brick-icon brick-"+p.kind.toLowerCase()}><i/><i/></span>{p.label}<b>＋</b></button>)}</div>
    <div className="arch-separator"/>
    <div className="arch-panel-heading"><div><span className="arch-eyebrow">02 · Hierarchy</span><h2>Object stack</h2></div></div>
    <div className="arch-object-list">{visible.nodes.map(n=><button type="button" key={n.id} className={selectedId===n.id?"arch-object-row selected":"arch-object-row"} onClick={()=>selectNode(n.id)}><span className="arch-tree-indent" style={{paddingLeft:(n.level*12)+"px"}}><i className={"arch-tree-dot dot-"+n.status.toLowerCase()}/><span className="arch-object-label">{n.label}</span></span><span className="arch-level-tag">L{n.level}</span></button>)}</div>
    <div className="arch-separator"/>
    <div className="arch-panel-heading"><div><span className="arch-eyebrow">03 · Status</span><h2>Truth legend</h2></div></div>
    <div className="arch-legend">{STATUSES.map(s=><span key={s}><i className={"arch-tree-dot dot-"+s.toLowerCase()}/>{s.replaceAll("_"," ")}</span>)}</div>
   </aside>
   <section className="arch-viewer-panel">
    <div className="arch-viewer-head"><div><span className="arch-eyebrow">Spatial graph</span><strong>Architecture workspace</strong></div><div className="arch-viewer-controls"><span>Drag: orbit · Scroll: zoom · Right-drag: pan</span><span>Snap: {GRID_SIZE}u</span></div></div>
    <div className="arch-scene-wrap"><Scene nodes={visible.nodes} edges={visible.edges} selectedId={selectedId} onSelect={selectNode}/></div>
    <div className="arch-scene-footer"><span><i className="arch-tree-dot dot-unknown"/> Fixture: UNKNOWN</span><span>{visible.edges.length} relasi · {visible.nodes.length} instanced bricks</span></div><div className="arch-message" role="status">{message}</div>
   </section>
   <aside className="arch-panel arch-inspector-panel">
    <div className="arch-panel-heading"><div><span className="arch-eyebrow">04 · Inspect</span><h2>Brick inspector</h2></div></div>
    {selected?<><div className="arch-inspector-title"><span className="arch-kind-tag">{selected.kind}</span><h3>{selected.label}</h3><span className={statusClass(selected.status)}>{selected.status.replaceAll("_"," ")}</span></div><p className="arch-inspector-summary">{selected.summary}</p>
     <dl className="arch-metadata"><div><dt>Node ID</dt><dd>{selected.id}</dd></div><div><dt>Layer / Parent</dt><dd>L{selected.level} · {selected.parent_id??"ROOT"}</dd></div><div><dt>Position</dt><dd>{selected.position.x}, {selected.position.y}, {selected.position.z}</dd></div><div><dt>Source</dt><dd>{selected.source.state} · {selected.source.ref??"not linked"}</dd></div><div><dt>Evidence / relations</dt><dd>{selected.evidence_ref??"none"} · {related}</dd></div></dl>
     <div className="arch-separator"/><div className="arch-inspector-section-title">Snap placement · {GRID_SIZE}u</div><div className="arch-nudge-grid"><span/><button type="button" onClick={()=>move(0,-GRID_SIZE)} aria-label="Move north">↑</button><span/><button type="button" onClick={()=>move(-GRID_SIZE,0)} aria-label="Move west">←</button><button type="button" disabled>•</button><button type="button" onClick={()=>move(GRID_SIZE,0)} aria-label="Move east">→</button><span/><button type="button" onClick={()=>move(0,GRID_SIZE)} aria-label="Move south">↓</button><span/></div>
     <div className="arch-inspector-actions"><button type="button" className="arch-button arch-button-danger" disabled={!canDelete} onClick={removeDraft}>Hapus local draft</button></div>{!canDelete&&<p className="arch-locked-note">Node katalog/reference dikunci. Hanya draft lokal tanpa child yang dapat dihapus.</p>}
    </>:<div className="arch-inspector-empty">Pilih satu blok untuk melihat metadata.</div>}
   </aside>
  </div>
  <footer className="arch-bottom-note"><span>Progressive LOD · Instanced geometry · On-demand frames · L0–L3</span><span>Local editing only · No backend mutation</span></footer>
 </main>;
}