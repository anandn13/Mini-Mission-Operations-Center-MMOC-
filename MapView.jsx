import React, {useEffect} from 'react'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'

export default function MapView({telemetry}){
  useEffect(()=>{
    const map = L.map('map').setView([12.9716,77.5946], 12)
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {maxZoom:19}).addTo(map)
    const markers = []
    telemetry.forEach(t=>{
      if(t.lat && t.lon) markers.push(L.circleMarker([t.lat,t.lon],{radius:4}).addTo(map))
    })
    return ()=> map.remove()
  },[telemetry])

  return <div id="map" style={{height:300}}></div>
}

