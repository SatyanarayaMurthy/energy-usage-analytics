const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
for(const file of process.argv.slice(2)){
 const html=fs.readFileSync(file,'utf8');const payload=html.match(/<script type="application\/json" id="payload">([\s\S]*?)<\/script>/)[1];
 const js=html.match(/<script>\s*([\s\S]*?)<\/script>/)[1];
 class El{constructor(tag){this.tag=tag;this.children=[];this.value='';this.textContent='';}
 append(...items){this.children.push(...items);if(this.tag==='select'&&this.value==='')this.value=items[0].value;} setAttribute(){} replaceChildren(){this.children=[];} click(){}}
 const nodes=Object.fromEntries(['title','subtitle','source','cards','charts','insights','dataset','filter','download','count','thead','tbody','payload'].map(x=>[x,new El(x==='dataset'?'select':x)]));
 nodes.payload.textContent=payload;
 const document={getElementById:id=>nodes[id],createElement:tag=>new El(tag),createElementNS:(_,tag)=>new El(tag),querySelector:tag=>nodes[tag]};
 vm.runInNewContext(js,{document,Intl,console,Blob,URL,setTimeout});
 assert(nodes.cards.children.length>=4);assert(nodes.charts.children.length>=3);assert(nodes.tbody.children.length>0);
 nodes.filter.value='___no_matching_row___';nodes.filter.oninput();assert.equal(nodes.tbody.children.length,0);
 nodes.filter.value='';nodes.filter.oninput();assert(nodes.tbody.children.length>0);
 console.log('Dashboard DOM/render/search smoke test passed:',file);
}
