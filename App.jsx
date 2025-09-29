import React, { useEffect, useState, useRef } from 'react'
import MapView from './components/MapView'
import ChartsView from './components/ChartsView'
import CommandConsole from './components/CommandConsole'

export default function App(){
  const [telemetry, setTelemetry] = useState([])
  const bufferRef = useRef([])
  const rafRef = useRef(null)
  const ws = useRef(null)

  useEffect(()=>{
    ws.current = new WebSocket('ws://localhost:8000/ws/sim1')
    ws.current.onmessage = (ev)=>{
      const m = JSON.parse(ev.data)
      if(m.type === 'telemetry'){
        bufferRef.current.push(m.data)
        if(!rafRef.current){
          rafRef.current = requestAnimationFrame(()=>{
            if(bufferRef.current.length){
              const batch = bufferRef.current.splice(0, bufferRef.current.length)
              setTelemetry(prev => [...batch.reverse(), ...prev].slice(0,500))
            }
            rafRef.current = null
          })
        }
      }
    }
    return ()=> ws.current && ws.current.close()
  },[])

  return (
    <div className="p-4">
      <h1 className="text-2xl font-bold mb-4">🚀 MMOC — Mini Mission Operations Center</h1>
      <div className="grid grid-cols-3 gap-4">
        <div className="col-span-2 bg-white p-4 rounded shadow">
          <MapView telemetry={telemetry.slice(0,100)} />
          <ChartsView telemetry={telemetry.slice(0,200)} />
        </div>
        <div className="bg-white p-4 rounded shadow">
          <CommandConsole nodeId={'sim1'} />
          <div className="mt-4">
            <h3 className="font-semibold">Latest telemetry</h3>
            <ul className="text-sm">
              {telemetry.slice(0,10).map((t,i)=>(<li key={i}>{t.node_id} • {t.temp_c} °C • {t.battery_v} V</li>))}
            </ul>
          </div>
        </div>
      </div>
    </div>
  )
}

