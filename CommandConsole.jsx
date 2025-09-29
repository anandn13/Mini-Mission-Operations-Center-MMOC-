import React, {useState} from 'react'
import axios from 'axios'

export default function CommandConsole({nodeId}){
  const [cmd, setCmd] = useState('toggle_payload')
  const [log, setLog] = useState([])

  const send = async ()=>{
    try{
      const r = await axios.post('http://localhost:8000/command', {node_id: nodeId, cmd, params:{}})
      setLog(l=>[`Sent: ${cmd}`, ...l].slice(0,50))
    }catch(e){
      setLog(l=>[`Error: ${e.message}`, ...l].slice(0,50))
    }
  }

  return (
    <div>
      <h3 className="font-semibold">Command Console</h3>
      <div className="flex gap-2 mt-2">
        <input value={cmd} onChange={(e)=>setCmd(e.target.value)} className="border p-2 flex-1" />
        <button onClick={send} className="bg-blue-600 text-white px-3 py-2 rounded">Send</button>
      </div>
      <div className="mt-2 text-xs">
        {log.map((l,i)=>(<div key={i}>{l}</div>))}
      </div>
    </div>
  )
}

