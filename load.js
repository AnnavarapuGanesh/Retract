import http from "k6/http"
import {check,sleep} from "k6"
export const options = {scenarios:{traffic:{executor:"per-vu-iterations",vus:20,iterations:1,maxDuration:"90s"}},thresholds:{http_req_duration:["p(95)<500"],http_req_failed:["rate==0"],checks:["rate==1"]}}
export default function(){
 const base="http://localhost:8787/api/"
 const first=http.get(base+"session")
 const headers={"Origin":"http://localhost:8787","Content-Type":"application/json","X-CSRF":first.json("csrf"),Cookie:"retract="+first.cookies.retract[0].value}
 const action=(name,plan="")=>http.post(base+"command",JSON.stringify({action:name,plan,passcode:"review-85"}),{headers,tags:{operation:name},timeout:"60s"})
 const created=action("start")
 check(created,{"started":r=>r.status===200})
 if(created.status!==200)return
 const plan=created.json("incident.rows.2.plan")
 for(let n=0;n<12;n++){
   const current=http.get(base+"session",{headers})
   check(current,{"session has incident":r=>!!r.json("incident.id")})
   sleep(.25)
 }
 check(action("approve",plan),{"closed":r=>r.status===200 && r.json("incident.closed")})
}
