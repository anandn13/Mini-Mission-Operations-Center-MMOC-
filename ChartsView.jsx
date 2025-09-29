import React from 'react'
import { LineChart, Line, XAxis, YAxis, Tooltip, Legend, ResponsiveContainer } from 'recharts'

export default function ChartsView({telemetry}){
  const data = telemetry.slice().reverse().map((t, i)=>({
    name: i,
    battery: t.battery_v,
    temp: t.temp_c
  }))
  return (
    <div style={{height:250}} className="mt-4">
      <h3 className="font-semibold mb-2">Live charts</h3>
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={data}>
          <XAxis dataKey="name" />
          <YAxis />
          <Tooltip />
          <Legend />
          <Line type="monotone" dataKey="battery" stroke="#8884d8" dot={false} />
          <Line type="monotone" dataKey="temp" stroke="#82ca9d" dot={false} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}

