import catalog from './catalog.json'
import type {Entry,Graph} from '../types'
const key='knowlens.demo.library.v1'
type RequestData = Partial<Entry> & {question?:string;graphId?:string;targetId?:string}
export function demo(path:string, method:string, body:RequestData={}) {
  if(path==='health') return {status:'ok',mode:'mock'}
  const entries:Entry[]=JSON.parse(localStorage.getItem(key)||'[]')
  function persist(){localStorage.setItem(key,JSON.stringify(entries))}
  if(path==='graphs') return entries
  if(path==='graphs/generate'){
    const question=body.question!.trim()
    const match=catalog.find(row=>row.keys.some(k=>question.toLowerCase().includes(k)))
    const graph=structuredClone(match?.graph) as unknown as Graph|undefined
    const entry:Entry={id:crypto.randomUUID(),created:new Date().toISOString(),mode:'mock',question,favorite:false,category:'',graph:graph??{
      title:question,description:'Mock 自定义主题',diagramType:'relation',nodes:[{id:'n0',label:question,type:'concept',description:'此主题尚无预置数据，可从首页选择演示主题。',expandable:false,sourceIds:[],uncertain:true}],edges:[],sources:[],verificationStatus:'unverified',suggestedQuestions:[]
    }}
    entries.unshift(entry); persist(); return entry
  }
  const id=body.graphId??path.split('/')[1]
  const index=entries.findIndex(e=>e.id===id)
  if(index<0)throw new Error('Graph not found')
  const entry=entries[index], graph=entry.graph
  if(method==='DELETE'){entries.splice(index,1);persist();return}
  if(method==='PUT'){Object.assign(entry,{graph:body.graph,category:body.category,favorite:body.favorite});persist();return entry}
  const node=graph.nodes.find(n=>n.id===body.targetId)
  if(path==='graphs/explain'){
    const edge=graph.edges.find(e=>e.id===body.targetId)
    const name=(id:string)=>graph.nodes.find(n=>n.id===id)?.label
    const mentioned=graph.nodes.filter(n=>body.question?.toLowerCase().includes(n.label.toLowerCase()))
    const detail=mentioned.length ? mentioned.map(n=>n.label+'：'+n.description).join('\n') : node?.description??(edge?[name(edge.source),edge.label,name(edge.target)].join(' → '):'')
    return {mode:'mock',answer:body.question?'Mock · '+body.question+'\n'+detail:detail}
  }
  if(path==='graphs/expand'&&node?.expandable){
    const child={...node,id:crypto.randomUUID(),label:node.label+' · 说明',expandable:false}
    delete child.position
    graph.nodes.push(child)
    graph.edges.push({id:crypto.randomUUID(),source:node.id,target:child.id,label:'相关',type:'association',sourceIds:[],uncertain:false})
    node.expandable=false;persist()
  }
  return entry
}
