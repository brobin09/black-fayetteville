// Static render smoke tests: execute application functions against a minimal in-memory DOM contract.
const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const root=path.join(__dirname,'..'),bundle=fs.readFileSync(path.join(root,'data/bundle.js'),'utf8'),guide=fs.readFileSync(path.join(root,'data/guide.js'),'utf8'),code=fs.readFileSync(path.join(root,'app.js'),'utf8');
for(const [page,search] of [['index',''],['archive','?q=Seabrook'],['archive','?mode=press&q=integration'],['directories',''],['streets','?street=Blount'],['guide',''],['institutions','?file=0'],['press','?issue=2012-03-28_ed-1'],['threads',''],['notebook',''],['sources','']]){
 const elements={};const get=s=>elements[s]??=( {value:'',innerHTML:'',hidden:true,classList:{toggle(){}},oninput:null,onchange:null,onclick:null,addEventListener(){},focus(){},scrollIntoView(){}} );
 const context={window:{},document:{body:{dataset:{page}},querySelector:get,addEventListener(){}},location:{search},URLSearchParams,encodeURIComponent,console,localStorage:{getItem:()=>null,setItem(){}},setTimeout,Date,Math,Blob,URL,confirm:()=>true};
 vm.createContext(context);vm.runInContext(bundle,context);vm.runInContext(guide,context);vm.runInContext(code,context);
 assert(elements['#main'].innerHTML.length>500,page+' empty');
 // Exercise source record modals, address modal, and newspaper page modal.
 vm.runInContext("recordModal(504);pressModal(0);addressModal('209|Moore');",context);
 assert(elements['#modal-content'].innerHTML.includes('209 Moore'));
 if(page==='guide'){vm.runInContext('guideModal(0)',context);assert(elements['#modal-content'].innerHTML.includes('1924'))}
 console.log('PASS',page,search,'render length',elements['#main'].innerHTML.length);
}
